#!/usr/bin/env python
"""
Syntax and Import Validation
Ensures all Python code is syntactically correct
"""

import sys
import ast

def validate_python_syntax(filename):
    """Validate Python file syntax using AST parser"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            source_code = f.read()
        
        # Try to parse the file as valid Python
        ast.parse(source_code)
        return True, "OK"
    except SyntaxError as e:
        return False, f"Syntax Error at line {e.lineno}: {e.msg}\n{e.text}"
    except Exception as e:
        return False, str(e)


def main():
    """Run syntax validation"""
    print("\n" + "=" * 70)
    print("PYTHON SYNTAX VALIDATION")
    print("=" * 70 + "\n")
    
    files_to_check = [
        'app.py',
        'config.py',
        'setup.py',
    ]
    
    all_valid = True
    
    for filename in files_to_check:
        try:
            valid, message = validate_python_syntax(filename)
            if valid:
                print(f"✅ {filename:30} - VALID")
            else:
                print(f"❌ {filename:30} - INVALID")
                print(f"   {message}")
                all_valid = False
        except FileNotFoundError:
            print(f"⚠️  {filename:30} - FILE NOT FOUND")
    
    print("\n" + "=" * 70)
    
    if all_valid:
        print("✅ ALL PYTHON FILES ARE SYNTACTICALLY VALID")
        print("=" * 70)
        
        # Now try to import app
        print("\nAttempting to import Flask app...\n")
        try:
            # Set up minimal environment
            import os
            os.environ.setdefault('FLASK_ENV', 'development')
            
            from app import app, db
            print("✅ Flask app imported successfully!")
            print(f"✅ Database configured: {app.config['SQLALCHEMY_DATABASE_URI']}")
            print(f"✅ Secret key configured: {'Yes' if app.config['SECRET_KEY'] else 'No'}")
            
            print("\n" + "=" * 70)
            print("✅ APP VALIDATION SUCCESSFUL - READY FOR TESTING")
            print("=" * 70)
            return 0
            
        except ImportError as e:
            print(f"⚠️  Import Warning (not critical): {e}")
            print("\n(This is expected if dependencies aren't installed)")
            print("Run: pip install -r requirements.txt")
            return 1
        except Exception as e:
            print(f"❌ Error importing app: {e}")
            return 1
    else:
        print("❌ SOME FILES HAVE SYNTAX ERRORS")
        print("=" * 70)
        return 1


if __name__ == '__main__':
    sys.exit(main())
