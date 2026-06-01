#!/usr/bin/env python3
"""
Setup script to organize project structure and prepare the app
"""

import os
import shutil
import sys

def setup_project():
    """Setup project directories and move files"""
    
    print("📦 Setting up Study Assistant App...")
    
    # Create directories
    dirs_to_create = ['templates', 'static']
    for dir_name in dirs_to_create:
        dir_path = os.path.join(os.getcwd(), dir_name)
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
            print(f"✅ Created directory: {dir_name}/")
        else:
            print(f"ℹ️  Directory already exists: {dir_name}/")
    
    # Move template files
    template_files = {
        'templates_base.html': 'templates/base.html',
        'templates_login.html': 'templates/login.html',
        'templates_signup.html': 'templates/signup.html',
        'templates_dashboard.html': 'templates/dashboard.html',
        'templates_setup_modules.html': 'templates/setup_modules.html',
        'templates_admin_dashboard.html': 'templates/admin_dashboard.html',
    }
    
    for src, dst in template_files.items():
        src_path = os.path.join(os.getcwd(), src)
        dst_path = os.path.join(os.getcwd(), dst)
        
        if os.path.exists(src_path) and not os.path.exists(dst_path):
            shutil.move(src_path, dst_path)
            print(f"✅ Moved {src} → {dst}")
        elif os.path.exists(dst_path):
            print(f"ℹ️  File already in place: {dst}")
            if os.path.exists(src_path):
                os.remove(src_path)
    
    # Move static files
    static_files = {
        'static_service_worker.js': 'static/service_worker.js',
    }
    
    for src, dst in static_files.items():
        src_path = os.path.join(os.getcwd(), src)
        dst_path = os.path.join(os.getcwd(), dst)
        
        if os.path.exists(src_path) and not os.path.exists(dst_path):
            shutil.move(src_path, dst_path)
            print(f"✅ Moved {src} → {dst}")
        elif os.path.exists(dst_path):
            print(f"ℹ️  File already in place: {dst}")
            if os.path.exists(src_path):
                os.remove(src_path)
    
    print("\n✨ Setup complete!")
    print("\n📖 Next steps:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Run the app: python app.py")
    print("3. Open browser: http://localhost:5000")
    print("\n🔐 Demo credentials:")
    print("   Email: admin@studyassistant.com")
    print("   Password: admin123")

if __name__ == '__main__':
    try:
        setup_project()
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)
