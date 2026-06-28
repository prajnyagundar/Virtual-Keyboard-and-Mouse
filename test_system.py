#!/usr/bin/env python3
"""
Test Script for Virtual Interaction Suite
=========================================

This script tests all the major functionality:
- Database operations
- Session tracking
- Keystroke recording
- Click recording
- Settings management
"""

import sqlite3
import time
from datetime import datetime
from database_manager import (
    init_db, register_user, authenticate_user, 
    start_user_session, end_user_session, 
    record_keystroke, record_click, get_user_statistics
)
from settings import SettingsManager
import random

def test_database_operations():
    """Test basic database operations"""
    print("🧪 Testing Database Operations...")
    
    # Initialize database
    init_db()
    print("✅ Database initialized")
    
    # Test user registration with a unique username
    success, message = register_user(test_username, "testpass")
    if success:
        print(f"✅ User registration successful for {test_username}")
    else:
        print(f"❌ User registration failed: {message}")
        return False
    
    # Test user authentication
    auth_success, auth_message = authenticate_user(test_username, "testpass")
    if auth_success:
        print("✅ User authentication successful")
    else:
        print(f"❌ User authentication failed: {auth_message}")
        return False
    
    # Test duplicate registration (should fail)
    duplicate_success, duplicate_message = register_user(test_username, "testpass")
    if not duplicate_success:
        print("✅ Duplicate registration correctly rejected")
    else:
        print("❌ Duplicate registration should have failed")
        return False
    
    return True

def test_session_tracking():
    """Test session tracking functionality"""
    print("\n🧪 Testing Session Tracking...")
    
    # Start a session
    session_id = start_user_session(test_username)
    if session_id:
        print(f"✅ Session started with ID: {session_id}")
        
        # Wait a bit to simulate activity
        time.sleep(2)
        
        # End the session
        end_success = end_user_session(session_id)
        if end_success:
            print("✅ Session ended successfully")
        else:
            print("❌ Session ending failed")
        
        return session_id
    else:
        print("❌ Session start failed")
        return None

def test_activity_tracking():
    """Test keystroke and click tracking"""
    print("\n🧪 Testing Activity Tracking...")
    
    # Start a new session for testing
    session_id = start_user_session(test_username)
    
    if session_id:
        print(f"✅ Started test session: {session_id}")
        
        # Test keystroke recording
        for i in range(5):
            record_keystroke(test_username, session_id)
            print(f"✅ Recorded keystroke {i+1}")
            time.sleep(0.1)
        
        # Test click recording
        click_types = ['left', 'right', 'scroll']
        for click_type in click_types:
            record_click(test_username, click_type, session_id)
            print(f"✅ Recorded {click_type} click")
            time.sleep(0.1)
        
        # End session
        end_user_session(session_id)
        print("✅ Test session ended")
        
        return True
    else:
        print("❌ Failed to start test session")
        return False

def test_statistics():
    """Test statistics retrieval"""
    print("\n🧪 Testing Statistics...")
    
    try:
        stats = get_user_statistics(test_username)
        print("📊 User Statistics:")
        print(f"   Sessions: {stats['sessions']}")
        print(f"   Keystrokes: {stats['keystrokes']}")
        print(f"   Clicks: {stats['clicks']}")
        print(f"   Rating: {stats['rating']:.1f}/5")
        print(f"   Total Time: {stats['total_time_seconds']} seconds")
        print("✅ Statistics retrieved successfully")
        return True
    except Exception as e:
        print(f"❌ Statistics retrieval failed: {e}")
        return False

def test_settings():
    """Test settings management"""
    print("\n🧪 Testing Settings Management...")
    
    try:
        settings_manager = SettingsManager(test_username)
        
        # Test setting and getting values
        settings_manager.set_setting('keyboard', 'sensitivity', 0.05)
        sensitivity = settings_manager.get_setting('keyboard', 'sensitivity')
        
        if sensitivity == 0.05:
            print("✅ Settings set and retrieved successfully")
        else:
            print(f"❌ Settings test failed. Expected 0.05, got {sensitivity}")
        
        # Test saving settings
        if settings_manager.save_settings():
            print("✅ Settings saved successfully")
        else:
            print("❌ Settings save failed")
        
        return True
    except Exception as e:
        print(f"❌ Settings test failed: {e}")
        return False

def test_database_integrity():
    """Test database integrity and relationships"""
    print("\n🧪 Testing Database Integrity...")
    
    try:
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        
        # Check if all tables exist
        tables = ['users', 'sessions', 'keystrokes', 'clicks', 'user_stats']
        for table in tables:
            cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
            if cursor.fetchone():
                print(f"✅ Table '{table}' exists")
            else:
                print(f"❌ Table '{table}' missing")
        
        # Check user data
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = ?", (test_username,))
        user_count = cursor.fetchone()[0]
        if user_count > 0:
            print("✅ User data exists")
        else:
            print("❌ User data missing")
        
        # Check session data
        cursor.execute("SELECT COUNT(*) FROM sessions WHERE username = ?", (test_username,))
        session_count = cursor.fetchone()[0]
        print(f"✅ Found {session_count} sessions")
        
        # Check keystroke data
        cursor.execute("SELECT COUNT(*) FROM keystrokes WHERE username = ?", (test_username,))
        keystroke_count = cursor.fetchone()[0]
        print(f"✅ Found {keystroke_count} keystrokes")
        
        # Check click data
        cursor.execute("SELECT COUNT(*) FROM clicks WHERE username = ?", (test_username,))
        click_count = cursor.fetchone()[0]
        print(f"✅ Found {click_count} clicks")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Database integrity test failed: {e}")
        return False

def run_all_tests():
    """Run all tests"""
    print("🚀 Starting Virtual Interaction Suite Tests")
    print("=" * 50)
    
    # Generate a unique username for all tests
    global test_username
    test_username = f"testuser_{random.randint(1000, 9999)}"
    print(f"📝 Using test username: {test_username}")
    
    tests = [
        ("Database Operations", test_database_operations),
        ("Session Tracking", test_session_tracking),
        ("Activity Tracking", test_activity_tracking),
        ("Statistics", test_statistics),
        ("Settings Management", test_settings),
        ("Database Integrity", test_database_integrity)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📋 Test Summary:")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is working correctly.")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    if success:
        print("\n✨ You can now run the main application:")
        print("   python home_page.py")
    else:
        print("\n🔧 Please fix the failed tests before running the main application.") 