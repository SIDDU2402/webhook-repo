#!/usr/bin/env python3
"""
Setup verification script
Checks if all dependencies are properly installed and configured
"""

import sys

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 7:
        print("✅ Python version: {}.{}.{}".format(version.major, version.minor, version.micro))
        return True
    else:
        print("❌ Python 3.7+ required. Current: {}.{}.{}".format(version.major, version.minor, version.micro))
        return False

def check_dependencies():
    """Check if required packages are installed"""
    required = ['flask', 'flask_cors', 'flask_pymongo', 'pymongo', 'requests']
    missing = []
    
    for package in required:
        try:
            __import__(package)
            print(f"✅ {package} installed")
        except ImportError:
            print(f"❌ {package} not installed")
            missing.append(package)
    
    return len(missing) == 0

def check_mongodb():
    """Check MongoDB connection"""
    try:
        from pymongo import MongoClient
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=2000)
        client.server_info()
        print("✅ MongoDB is running and accessible")
        return True
    except Exception as e:
        print(f"❌ MongoDB connection failed: {str(e)}")
        print("   Make sure MongoDB is installed and running:")
        print("   macOS: brew services start mongodb-community")
        print("   Linux: sudo systemctl start mongodb")
        return False

def check_flask_app():
    """Check if Flask app can be imported"""
    try:
        from app import create_app
        app = create_app()
        print("✅ Flask app can be created")
        return True
    except Exception as e:
        print(f"❌ Flask app creation failed: {str(e)}")
        return False

def main():
    print("=" * 60)
    print("GitHub Webhook Receiver - Setup Verification")
    print("=" * 60)
    print()
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("MongoDB", check_mongodb),
        ("Flask App", check_flask_app)
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\nChecking {name}...")
        print("-" * 40)
        results.append(check_func())
        print()
    
    print("=" * 60)
    if all(results):
        print("🎉 All checks passed! You're ready to go!")
        print()
        print("Next steps:")
        print("1. Run the app: python run.py")
        print("2. Open UI: http://127.0.0.1:5000/webhook/")
        print("3. Test it: python test_webhook.py")
    else:
        print("⚠️  Some checks failed. Please fix the issues above.")
        print()
        print("Quick fixes:")
        print("- Install dependencies: pip install -r requirements.txt")
        print("- Start MongoDB: brew services start mongodb-community")
    print("=" * 60)

if __name__ == "__main__":
    main()
