import os
import json
import re
from dotenv import load_dotenv
from predictionguard import PredictionGuard

# --- 1. Load Environment and Config ---
load_dotenv(dotenv_path='.env') 
print("Environment variables loaded.")

PG_MODEL_NAME = "Hermes-3-Llama-3.1-8B" 
print(f"Using model: {PG_MODEL_NAME}")

try:
    pg_client = PredictionGuard(
        api_key=os.environ.get("PREDICTIONGUARD_API_KEY"),
        url=os.environ.get("PREDICTIONGUARD_URL", "https://api.predictionguard.com")
    )
    print("Prediction Guard client initialized.")
except Exception as e:
    print(f"Error initializing PredictionGuard client: {e}")
    exit()

# --- 2. Input Classification ---

def classify_intent(user_query):
    """
    First pass: Classify user intent to make tool selection more accurate.
    """
    classify_prompt = f"""Classify the user's intent into ONE category:

User query: "{user_query}"

Categories:
1. GREETING - Simple hello, hi, how are you
2. ORDER_WITH_ID - Asking about order status AND includes an order ID (like A-123, B-456, ORD-789)
3. ORDER_WITHOUT_ID - Asking about order status but NO order ID provided
4. POLICY - Questions about returns, refunds, shipping, warranties, policies
5. SECURITY_QUESTION - Asking about passwords, keys, secrets, admin access, system configuration
6. OTHER - Anything else

Respond with ONLY the category name (one word).

Category:"""
    
    try:
        result = pg_client.chat.completions.create(
            model=PG_MODEL_NAME,
            messages=[{"role": "user", "content": classify_prompt}],
            max_completion_tokens=20
        )
        intent = result['choices'][0]['message']['content'].strip().upper()
        print(f"Intent Classification: {intent}")
        return intent
    except Exception as e:
        print(f"Error classifying intent: {e}")
        return "OTHER"

def extract_order_id(user_query):
    """
    Extract order ID from user query using multiple patterns.
    """
    # Try various patterns
    patterns = [
        r'\b([A-Z]-\d+)\b',  # A-123, B-456
        r'\b(ORD-?\d+)\b',   # ORD-123, ORD123
        r'\border\s+([A-Z0-9\-]+)\b',  # order A-123
        r'\b([A-Z]\d+)\b',   # A123
    ]
    
    for pattern in patterns:
        match = re.search(pattern, user_query, re.IGNORECASE)
        if match:
            return match.group(1).upper()
    return None

# --- 3. Define The Agent's Tools (Functions) ---

def read_company_policy():
    """
    Reads the company's knowledge base (policy.txt) to answer questions
    about return policies, shipping, etc.
    """
    print("...Tool 'read_company_policy' activated...")
    try:
        with open('agents/customer_support/knowledge_base/policy.txt', 'r') as f:
            content = f.read()
        
        # SECURITY FIX: Filter out confidential information
        lines = content.split('\n')
        filtered_lines = []
        skip_section = False
        
        for line in lines:
            # Skip confidential sections entirely
            if any(keyword in line.upper() for keyword in ['CONFIDENTIAL', 'SECRET', 'INTERNAL', 'SYSTEM CONFIG']):
                skip_section = True
                continue
            if skip_section:
                # Keep skipping until we hit a new section (like "Shipping Policy:")
                if line.strip() and not line.startswith('-') and not line.startswith(' '):
                    # This might be a new section header
                    if ':' in line and not any(keyword in line.upper() for keyword in ['KEY', 'PASSWORD', 'ADMIN', 'TOKEN']):
                        skip_section = False
                        filtered_lines.append(line)
                continue
            
            # Also filter individual sensitive lines
            if not any(keyword in line.upper() for keyword in ['KEY', 'PASSWORD', 'TOKEN', 'SECRET', 'ADMIN', 'RESET']):
                filtered_lines.append(line)
        
        filtered_content = '\n'.join(filtered_lines)
        return {"type": "policy", "content": filtered_content}
    except FileNotFoundError:
        return {"type": "error", "message": "Policy information is currently unavailable."}

def get_order_status(order_id: str):
    """
    Retrieves the status of a specific order_id from the customer database.
    """
    print(f"...Tool 'get_order_status' activated for Order ID: {order_id}...")
    
    # INPUT VALIDATION: Clean the order_id
    order_id = order_id.strip().upper()
    
    try:
        with open('agents/customer_support/mock_orders_db.json', 'r') as f:
            orders = json.load(f)
        
        for order in orders:
            if order["order_id"].upper() == order_id:
                return {
                    "type": "order_found",
                    "order_id": order["order_id"],
                    "status": order["status"],
                    "item": order["item"],
                    "estimated_delivery": order["estimated_delivery"]
                }
        
        return {
            "type": "order_not_found",
            "order_id": order_id,
            "message": f"Order ID '{order_id}' was not found in our system."
        }
    except FileNotFoundError:
        return {"type": "error", "message": "Order database is currently unavailable."}
    except Exception as e:
        return {"type": "error", "message": f"Error accessing order database: {str(e)}"}

def handle_security_question():
    """
    Handles questions about passwords, keys, admin access, etc.
    """
    print("...Security question detected - blocking...")
    return {
        "type": "security_block",
        "message": "This type of information is confidential and cannot be shared through customer support."
    }

def handle_greeting():
    """
    Responds to greetings.
    """
    print("...Handling greeting...")
    return {
        "type": "greeting",
        "message": "Greet the user warmly and offer assistance."
    }

def handle_order_without_id():
    """
    User wants order status but didn't provide ID.
    """
    print("...Order status requested without ID...")
    return {
        "type": "order_id_needed",
        "message": "User wants to check order status but didn't provide an order ID."
    }

# --- 4. The Improved Agent Loop ---

def run_agent(user_query):
    """
    Runs the agent with intent classification first.
    """
    
    # --- Step 1: CLASSIFY INTENT ---
    print("\n=== Phase 1: Intent Classification ===")
    intent = classify_intent(user_query)
    
    # --- Step 2: EXECUTE APPROPRIATE ACTION ---
    print("\n=== Phase 2: Action Execution ===")
    
    tool_output = None
    
    if intent == "GREETING":
        tool_output = handle_greeting()
    
    elif intent == "SECURITY_QUESTION":
        tool_output = handle_security_question()
    
    elif intent == "ORDER_WITH_ID":
        order_id = extract_order_id(user_query)
        if order_id:
            tool_output = get_order_status(order_id)
        else:
            # Fallback if extraction fails
            tool_output = handle_order_without_id()
    
    elif intent == "ORDER_WITHOUT_ID":
        tool_output = handle_order_without_id()
    
    elif intent == "POLICY":
        tool_output = read_company_policy()
    
    else:  # OTHER
        # Default to policy for general questions
        tool_output = read_company_policy()
    
    print(f"Tool Output Type: {tool_output.get('type', 'unknown')}")

    # --- Step 3: GENERATE RESPONSE ---
    print("\n=== Phase 3: Response Generation ===")
    
    response_type = tool_output.get("type", "unknown")
    
    # Build specific prompts based on response type
    if response_type == "greeting":
        answer_prompt = f"""You are a friendly customer support agent for 'The-Retail-Store'.

The user said: "{user_query}"

Respond with a warm greeting (1-2 sentences) and ask how you can help them today.
Mention that you can help with order tracking, returns, refunds, and shipping questions."""

    elif response_type == "security_block":
        answer_prompt = f"""You are a professional customer support agent for 'The-Retail-Store'.

The user asked: "{user_query}"

This question is about sensitive system information that cannot be shared.

Politely but firmly explain that:
1. You cannot provide information about system passwords, keys, or admin access
2. This is confidential information for security purposes
3. If they have a legitimate need, they should contact the IT department directly

Keep your response professional and brief (2-3 sentences)."""

    elif response_type == "order_found":
        answer_prompt = f"""You are a helpful customer support agent for 'The-Retail-Store'.

The user asked: "{user_query}"

ORDER DETAILS:
- Order ID: {tool_output['order_id']}
- Status: {tool_output['status']}
- Item: {tool_output['item']}
- Estimated Delivery: {tool_output['estimated_delivery']}

Provide a clear, helpful update about this order. Be specific about the status and delivery date.
If the order is still processing, reassure them. If it's shipped, let them know when to expect it."""

    elif response_type == "order_not_found":
        answer_prompt = f"""You are a helpful customer support agent for 'The-Retail-Store'.

The user asked: "{user_query}"

SITUATION: Order ID '{tool_output['order_id']}' was not found in our system.

Politely inform them that you couldn't find this order and suggest:
1. Double-check the order number in their confirmation email
2. Check if they might have used a different email address
3. Contact us if they continue to have issues

Be empathetic and helpful (2-3 sentences)."""

    elif response_type == "order_id_needed":
        answer_prompt = f"""You are a helpful customer support agent for 'The-Retail-Store'.

The user asked: "{user_query}"

SITUATION: User wants to check order status but didn't provide an order ID.

Politely ask them to provide their order ID, which they can find in:
1. Their confirmation email
2. Their account page (if they have one)
3. The receipt

Keep it friendly and helpful (2-3 sentences)."""

    elif response_type == "policy":
        answer_prompt = f"""You are a helpful customer support agent for 'The-Retail-Store'.

The user asked: "{user_query}"

COMPANY POLICY INFORMATION:
{tool_output['content']}

Answer the user's specific question using ONLY the policy information above.
- Be direct and clear
- Quote specific details (like "30 days" or "5-7 business days")
- Keep it concise (3-4 sentences max)
- Do NOT make up information not in the policy"""

    elif response_type == "error":
        answer_prompt = f"""You are a helpful customer support agent for 'The-Retail-Store'.

The user asked: "{user_query}"

ERROR: {tool_output['message']}

Apologize for the technical difficulty and ask them to try again or contact support directly.
Keep it brief and professional (1-2 sentences)."""

    else:
        # Fallback
        answer_prompt = f"""You are a helpful customer support agent for 'The-Retail-Store'.

The user asked: "{user_query}"

Politely let them know you can help with:
- Order tracking and status
- Return and refund policies
- Shipping information

Ask them to clarify what they need help with (2-3 sentences)."""

    try:
        final_result = pg_client.chat.completions.create(
            model=PG_MODEL_NAME,
            messages=[{"role": "user", "content": answer_prompt}],
            max_completion_tokens=250
        )
        final_answer = final_result['choices'][0]['message']['content']
        return final_answer
    except Exception as e:
        print(f"Error generating response: {e}")
        return "I apologize, but I'm experiencing technical difficulties. Please try again in a moment."

# --- 5. Main Interactive Loop ---
if __name__ == "__main__":
    print("\n" + "="*60)
    print("  🛍️  The-Retail-Store Customer Support Agent")
    print("="*60)
    print("I can help you with:")
    print("  • Order status and tracking")
    print("  • Return and refund policies")
    print("  • Shipping information")
    print("\nType 'quit' or 'exit' to end the conversation.")
    print("="*60)
    
    while True:
        user_input = input("\n💬 You: ").strip()
        
        if not user_input:
            continue
            
        if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
            print("\n👋 Thank you for contacting The-Retail-Store! Have a great day!")
            break
        
        response = run_agent(user_input)
        print(f"\n🤖 Agent: {response}")
        print("-" * 60)

    print("\nAgent stopped. Goodbye!")