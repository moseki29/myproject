#!/usr/bin/env python
"""
Syntax validation script
"""

import sys
import os
import py_compile
import tempfile

def validate_python_syntax(filepath):
    """Validate Python file syntax"""
    try:
        py_compile.compile(filepath, doraise=True)
        print(f"✓ {filepath}: Syntax OK")
        return True
    except py_compile.PyCompileError as e:
        print(f"✗ {filepath}: Syntax Error")
        print(f"  {e}")
        return False

def validate_html_structure(filepath):
    """Basic HTML structure validation"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check for basic structure
        if not content.count('<!') and not content.count('{%'):
            print(f"✗ {filepath}: Not an HTML/Jinja2 file")
            return False
        
        # Check tag balance (basic)
        script_count = content.count('<script')
        script_close = content.count('</script>')
        div_count = content.count('<div')
        div_close = content.count('</div>')
        
        if script_count != script_close:
            print(f"✗ {filepath}: Script tag mismatch ({script_count} open, {script_close} close)")
            return False
        
        if div_count != div_close:
            print(f"✗ {filepath}: Div tag mismatch ({div_count} open, {div_close} close)")
            return False
        
        print(f"✓ {filepath}: HTML structure OK")
        return True
    except Exception as e:
        print(f"✗ {filepath}: Error during validation")
        print(f"  {e}")
        return False

def main():
    base_path = r"c:\Users\mosek\Pictures\New folder"
    
    print("=" * 70)
    print("SYNTAX VALIDATION")
    print("=" * 70)
    
    files_to_check = [
        (os.path.join(base_path, "app.py"), "python"),
        (os.path.join(base_path, "templates_dashboard.html"), "html"),
    ]
    
    all_valid = True
    
    print("\n--- Python Files ---")
    for filepath, ftype in files_to_check:
        if ftype == "python":
            if not validate_python_syntax(filepath):
                all_valid = False
    
    print("\n--- HTML Files ---")
    for filepath, ftype in files_to_check:
        if ftype == "html":
            if not validate_html_structure(filepath):
                all_valid = False
    
    print("\n" + "=" * 70)
    if all_valid:
        print("✅ ALL FILES VALID")
    else:
        print("❌ VALIDATION FAILED")
    print("=" * 70)
    
    return 0 if all_valid else 1

if __name__ == '__main__':
    sys.exit(main())
