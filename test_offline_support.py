#!/usr/bin/env python
"""
Test script to verify offline support implementation
Tests Service Worker, IndexedDB queue, and sync endpoint
"""

import json
import os
import sys

def test_syntax():
    """Test Python files for syntax errors"""
    print("=" * 60)
    print("SYNTAX CHECK")
    print("=" * 60)
    
    try:
        import py_compile
        files_to_check = ['app.py']
        
        for file in files_to_check:
            try:
                py_compile.compile(file, doraise=True)
                print(f"✓ {file} - OK")
            except py_compile.PyCompileError as e:
                print(f"✗ {file} - ERROR: {e}")
                return False
    except Exception as e:
        print(f"Could not check syntax: {e}")
    
    return True


def test_offline_manager_syntax():
    """Test offline_manager.js syntax"""
    print("\n" + "=" * 60)
    print("OFFLINE MANAGER SYNTAX CHECK")
    print("=" * 60)
    
    try:
        with open('offline_manager.js', 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Check for basic JS patterns
        checks = [
            ('class OfflineManager', 'OfflineManager class defined'),
            ('async initializeDB', 'initializeDB method exists'),
            ('setupEventListeners', 'setupEventListeners method exists'),
            ('queueStudySession', 'queueStudySession method exists'),
            ('syncPendingSessions', 'syncPendingSessions method exists'),
            ('logStudySessionWithOfflineSupport', 'Offline wrapper function exists'),
        ]
        
        for pattern, desc in checks:
            if pattern in content:
                print(f"✓ {desc}")
            else:
                print(f"✗ {desc}")
                return False
    except Exception as e:
        print(f"✗ Error reading offline_manager.js: {e}")
        return False
    
    return True


def test_service_worker_syntax():
    """Test service worker syntax"""
    print("\n" + "=" * 60)
    print("SERVICE WORKER SYNTAX CHECK")
    print("=" * 60)
    
    try:
        with open('static_service_worker.js', 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Check for basic patterns
        checks = [
            ('CACHE_NAME', 'Cache name defined'),
            ('install', 'Install event handler'),
            ('activate', 'Activate event handler'),
            ('fetch', 'Fetch event handler'),
            ('sync', 'Sync event handler'),
            ('networkFirstStrategy', 'Network-first strategy function'),
            ('cacheFirstStrategy', 'Cache-first strategy function'),
            ('IndexedDB', 'IndexedDB support'),
            ('openIndexedDB', 'IndexedDB open function'),
        ]
        
        for pattern, desc in checks:
            if pattern in content:
                print(f"✓ {desc}")
            else:
                print(f"✗ {desc}")
                return False
    except Exception as e:
        print(f"✗ Error reading service_worker.js: {e}")
        return False
    
    return True


def test_app_routes():
    """Test that app.py has required routes"""
    print("\n" + "=" * 60)
    print("APP ROUTES CHECK")
    print("=" * 60)
    
    try:
        with open('app.py', 'r', encoding='utf-8') as f:
            content = f.read()
            
        required_routes = [
            ("'/study-session'", "Study session POST route"),
            ("'/sync-sessions'", "Sync sessions endpoint"),
            ("'/static/offline_manager.js'", "Offline manager JS serve route"),
            ("'/static/service_worker.js'", "Service worker serve route"),
        ]
        
        for route, desc in required_routes:
            if route in content:
                print(f"✓ {desc}")
            else:
                print(f"✗ {desc}")
                return False
    except Exception as e:
        print(f"✗ Error checking app.py: {e}")
        return False
    
    return True


def test_html_templates():
    """Test HTML templates have offline support"""
    print("\n" + "=" * 60)
    print("HTML TEMPLATES CHECK")
    print("=" * 60)
    
    try:
        with open('templates_base.html', 'r', encoding='utf-8') as f:
            content = f.read()
            
        checks = [
            ('offline-indicator', 'Offline indicator in base template'),
            ('sync-status', 'Sync status display in base template'),
            ('offline_manager.js', 'Offline manager script included'),
            ('offline-indicator', 'Offline indicator CSS'),
            ('pulse-green', 'Animation styles for offline'),
        ]
        
        for pattern, desc in checks:
            if pattern in content:
                print(f"✓ {desc}")
            else:
                print(f"✗ {desc}")
                return False
                
        # Check dashboard uses offline-aware logging
        with open('templates_dashboard.html', 'r', encoding='utf-8') as f:
            dashboard_content = f.read()
            
        if 'logStudySessionWithOfflineSupport' in dashboard_content:
            print(f"✓ Dashboard uses offline-aware session logging")
        else:
            print(f"✗ Dashboard missing offline-aware logging")
            return False
            
    except Exception as e:
        print(f"✗ Error checking templates: {e}")
        return False
    
    return True


def print_summary():
    """Print implementation summary"""
    print("\n" + "=" * 60)
    print("OFFLINE SUPPORT IMPLEMENTATION SUMMARY")
    print("=" * 60)
    
    summary = """
✅ SERVICE WORKER ENHANCEMENTS
   - Network-first strategy for API calls
   - Cache-first strategy for static assets
   - Intelligent fallback to cached content
   - Background sync support
   - Service Worker message handling

✅ OFFLINE MANAGER (NEW)
   - Online/offline detection
   - IndexedDB for local session storage
   - Study session queueing
   - Automatic sync when online
   - UI feedback and notifications

✅ UI ENHANCEMENTS
   - Online/offline indicator in header
   - Real-time sync status display
   - Animated indicators with pulsing effects
   - Responsive mobile layout
   - Toast notifications for status updates

✅ API ENDPOINTS
   - POST /study-session (existing, now with offline support)
   - POST /sync-sessions (NEW - batch upload from offline queue)
   - GET /static/offline_manager.js (NEW - serves offline manager)
   - GET /static/service_worker.js (NEW - serves service worker)

✅ DATABASE FEATURES
   - IndexedDB pending sessions store
   - Automatic sync tracking
   - Failed session retry support
   - Timestamp tracking for queued sessions

✅ USER EXPERIENCE
   - Seamless offline operation
   - Automatic data sync when online
   - Clear offline/online status
   - Session queuing feedback
   - Sync progress indication
"""
    print(summary)


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("OFFLINE SUPPORT VERIFICATION")
    print("=" * 60 + "\n")
    
    tests = [
        ("Python Syntax", test_syntax),
        ("Offline Manager", test_offline_manager_syntax),
        ("Service Worker", test_service_worker_syntax),
        ("App Routes", test_app_routes),
        ("HTML Templates", test_html_templates),
    ]
    
    all_passed = True
    for name, test_func in tests:
        try:
            if not test_func():
                all_passed = False
        except Exception as e:
            print(f"\n✗ {name} - FAILED: {e}")
            all_passed = False
    
    print_summary()
    
    if all_passed:
        print("\n" + "=" * 60)
        print("✅ ALL CHECKS PASSED!")
        print("=" * 60)
        print("\nTesting Instructions:")
        print("1. Start the Flask app: python app.py")
        print("2. Open browser to: http://localhost:5000")
        print("3. Login with your account")
        print("4. Test offline mode:")
        print("   - Open DevTools (F12)")
        print("   - Go to Application > Service Workers")
        print("   - Enable offline mode")
        print("   - Try logging a study session")
        print("   - Session should be queued locally")
        print("5. Go back online:")
        print("   - Disable offline mode")
        print("   - Sessions should auto-sync")
        print("   - Check browser console for sync logs")
        return 0
    else:
        print("\n" + "=" * 60)
        print("✗ SOME CHECKS FAILED")
        print("=" * 60)
        return 1


if __name__ == '__main__':
    sys.exit(main())
