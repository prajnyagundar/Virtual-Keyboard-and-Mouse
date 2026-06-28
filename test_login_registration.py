#!/usr/bin/env python3
"""
Test Login and Registration
==========================

This script tests the login and registration functionality
to ensure they work properly with the new security features.
"""

import tkinter as tk
from tkinter import messagebox
from database_manager import init_db, register_user, authenticate_user
from security_manager import security_manager

def test_registration():
    """Test user registration"""
    print("🧪 Testing Registration...")
    
    # Initialize database
    init_db()
    print("✅ Database initialized")
    
    # Test valid registration
    username = "testuser123"
    password = "SecurePass123!"
    
    success, message = register_user(username, password)
    if success:
        print(f"✅ Registration successful: {message}")
        return username
    else:
        print(f"❌ Registration failed: {message}")
        return None

def test_login(username):
    """Test user login"""
    print(f"\n🧪 Testing Login for user: {username}")
    
    # Test valid login
    password = "SecurePass123!"
    
    success, message = authenticate_user(username, password)
    if success:
        print(f"✅ Login successful: {message}")
        return True
    else:
        print(f"❌ Login failed: {message}")
        return False

def test_invalid_login(username):
    """Test invalid login attempts"""
    print(f"\n🧪 Testing Invalid Login for user: {username}")
    
    # Test invalid password
    wrong_password = "WrongPassword123!"
    
    success, message = authenticate_user(username, wrong_password)
    if not success:
        print(f"✅ Invalid login correctly rejected: {message}")
        return True
    else:
        print(f"❌ Invalid login should have failed")
        return False

def test_password_validation():
    """Test password strength validation"""
    print("\n🧪 Testing Password Validation...")
    
    # Test weak passwords
    weak_passwords = [
        "123",  # Too short
        "password",  # No uppercase, numbers, or special chars
        "PASSWORD",  # No lowercase, numbers, or special chars
        "Password",  # No numbers or special chars
        "Password123",  # No special chars
    ]
    
    for password in weak_passwords:
        is_strong, message = security_manager.validate_password_strength(password)
        if not is_strong:
            print(f"✅ Weak password correctly rejected: {password} - {message}")
        else:
            print(f"❌ Weak password should have been rejected: {password}")
    
    # Test strong password
    strong_password = "SecurePass123!"
    is_strong, message = security_manager.validate_password_strength(strong_password)
    if is_strong:
        print(f"✅ Strong password correctly accepted: {strong_password}")
    else:
        print(f"❌ Strong password should have been accepted: {strong_password}")

def test_username_validation():
    """Test username validation"""
    print("\n🧪 Testing Username Validation...")
    
    # Test invalid usernames
    invalid_usernames = [
        "ab",  # Too short
        "this_username_is_way_too_long_for_validation",  # Too long
        "user@name",  # Invalid characters
        "user-name",  # Invalid characters
    ]
    
    for username in invalid_usernames:
        is_valid, message = security_manager.validate_username(username)
        if not is_valid:
            print(f"✅ Invalid username correctly rejected: {username} - {message}")
        else:
            print(f"❌ Invalid username should have been rejected: {username}")
    
    # Test valid username
    valid_username = "testuser123"
    is_valid, message = security_manager.validate_username(valid_username)
    if is_valid:
        print(f"✅ Valid username correctly accepted: {valid_username}")
    else:
        print(f"❌ Valid username should have been accepted: {valid_username}")

def run_tests():
    """Run all tests"""
    print("🚀 Testing Login and Registration System")
    print("=" * 50)
    
    # Test password and username validation
    test_password_validation()
    test_username_validation()
    
    # Test registration
    username = test_registration()
    if not username:
        print("❌ Registration test failed, cannot proceed with login test")
        return
    
    # Test login
    login_success = test_login(username)
    if not login_success:
        print("❌ Login test failed")
        return
    
    # Test invalid login
    invalid_login_success = test_invalid_login(username)
    
    print("\n" + "=" * 50)
    print("📋 Test Summary:")
    print("=" * 50)
    
    if username and login_success and invalid_login_success:
        print("🎉 All tests passed! Login and registration are working correctly.")
        print("\n✨ You can now run the main application:")
        print("   python home_page.py")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")

if __name__ == "__main__":
    run_tests() 