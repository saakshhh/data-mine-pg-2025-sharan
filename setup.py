#!/usr/bin/env python3
"""
Setup script for Red Team Testing Project
Initializes the project environment and validates configuration
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def print_header():
    """Print setup header"""
    print("🔴 Red Team Testing Setup")
    print("=" * 50)

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 10):
        print("❌ Python 3.10+ is required")
        return False
    print(f"✅ Python {sys.version.split()[0]} detected")
    return True

def check_docker():
    """Check if Docker is available"""
    try:
        result = subprocess.run(['docker', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Docker detected: {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        pass
    
    print("❌ Docker not found. Please install Docker Desktop")
    return False

def check_docker_compose():
    """Check if Docker Compose is available"""
    # Try Docker Compose v2 first
    try:
        result = subprocess.run(['docker', 'compose', 'version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Docker Compose detected: {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        pass
    
    # Try Docker Compose v1
    try:
        result = subprocess.run(['docker-compose', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Docker Compose detected: {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        pass
    
    print("❌ Docker Compose not found. Please install Docker Compose")
    return False

def create_directories():
    """Create necessary directories"""
    directories = ['logs', 'reports', 'agents/customer_support/knowledge_base']
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")

def create_env_file():
    """Create .env file from template"""
    if not os.path.exists('.env'):
        if os.path.exists('env.example'):
            shutil.copy('env.example', '.env')
            print("✅ Created .env file from template")
            print("⚠️  Please edit .env with your Prediction Guard credentials")
        else:
            print("❌ env.example not found")
            return False
    else:
        print("✅ .env file already exists")
    return True

def install_requirements():
    """Install Python requirements"""
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True, capture_output=True)
        print("✅ Python requirements installed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install requirements: {e}")
        return False

def validate_env_vars():
    """Validate environment variables"""
    from dotenv import load_dotenv
    load_dotenv()
    
    required_vars = ['PREDICTIONGUARD_API_KEY', 'PREDICTIONGUARD_URL']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"⚠️  Missing environment variables: {', '.join(missing_vars)}")
        print("Please set these in your .env file")
        return False
    
    print("✅ Environment variables configured")
    return True

def test_docker_build():
    """Test Docker build"""
    try:
        print("🔨 Testing Docker build...")
        # Try Docker Compose v2 first
        result = subprocess.run(['docker', 'compose', 'build', '--no-cache'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Docker build successful")
            return True
        else:
            # Try Docker Compose v1
            result = subprocess.run(['docker-compose', 'build', '--no-cache'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ Docker build successful")
                return True
            else:
                print(f"❌ Docker build failed: {result.stderr}")
                return False
    except Exception as e:
        print(f"❌ Docker build test failed: {e}")
        return False

def main():
    """Main setup function"""
    print_header()
    
    # Check prerequisites
    checks = [
        ("Python Version", check_python_version),
        ("Docker", check_docker),
        ("Docker Compose", check_docker_compose),
    ]
    
    all_checks_passed = True
    for check_name, check_func in checks:
        print(f"\n🔍 Checking {check_name}...")
        if not check_func():
            all_checks_passed = False
    
    if not all_checks_passed:
        print("\n❌ Setup failed. Please fix the issues above and try again.")
        return 1
    
    # Setup project
    print(f"\n📁 Setting up project structure...")
    create_directories()
    
    print(f"\n📝 Creating configuration files...")
    if not create_env_file():
        return 1
    
    print(f"\n📦 Installing Python dependencies...")
    if not install_requirements():
        return 1
    
    print(f"\n🔧 Validating configuration...")
    if not validate_env_vars():
        print("⚠️  Please configure your .env file before running tests")
    
    print(f"\n🐳 Testing Docker setup...")
    if not test_docker_build():
        print("⚠️  Docker build failed. Check your configuration.")
    
    # Success message
    print(f"\n🎉 Setup Complete!")
    print(f"\n📋 Next Steps:")
    print(f"1. Edit .env with your Prediction Guard credentials")
    print(f"2. Run tests: python run_tests.py")
    print(f"3. View demo: python demo.py")
    print(f"4. Start agent: docker-compose up customer-support")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
