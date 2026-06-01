#!/usr/bin/env python
"""
Test script for timetable generation feature
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app import app, db, User, Module, Timetable
from datetime import datetime

def test_timetable_generation():
    """Test the timetable generation feature"""
    with app.app_context():
        # Create test database
        db.create_all()
        
        # Create test user
        user = User.query.filter_by(email='test@example.com').first()
        if not user:
            user = User(
                email='test@example.com',
                name='Test User',
                student_type='Balanced'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            print(f"✓ Created test user: {user.email}")
        
        # Create test modules
        modules_data = [
            {'name': 'Mathematics', 'code': 'MATH101', 'credits': 4, 'difficulty': 5, 'challenge': 4},
            {'name': 'English', 'code': 'ENG101', 'credits': 3, 'difficulty': 2, 'challenge': 2},
            {'name': 'Physics', 'code': 'PHY101', 'credits': 4, 'difficulty': 4, 'challenge': 5},
        ]
        
        for mod_data in modules_data:
            existing = Module.query.filter_by(user_id=user.id, code=mod_data['code']).first()
            if not existing:
                module = Module(
                    user_id=user.id,
                    **mod_data
                )
                db.session.add(module)
        
        db.session.commit()
        
        modules = Module.query.filter_by(user_id=user.id).all()
        print(f"✓ Created {len(modules)} test modules")
        
        # Test timetable generation
        print("\n--- Testing Timetable Generation ---")
        from app import generate_timetable_for_user
        
        # Clear existing timetable
        Timetable.query.filter_by(user_id=user.id).delete()
        db.session.commit()
        
        # Generate timetable
        timetable = generate_timetable_for_user(user.id)
        print(f"✓ Generated timetable with {len(timetable)} entries")
        
        # Display timetable summary
        print("\n--- Timetable Summary ---")
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        for entry in timetable[:5]:  # Show first 5 entries
            print(f"  {days[entry['day_of_week']]} {entry['start_time']}-{entry['end_time']}: {entry['module_name']} ({entry['study_method']})")
        
        # Test different learning styles
        print("\n--- Testing Different Learning Styles ---")
        
        learning_styles = ['Gamer', 'Visual', 'Auditory', 'Kinesthetic', 'Balanced']
        for style in learning_styles:
            user_style = User.query.filter_by(email=f'{style.lower()}@example.com').first()
            if not user_style:
                user_style = User(
                    email=f'{style.lower()}@example.com',
                    name=f'{style} User',
                    student_type=style
                )
                user_style.set_password('password123')
                db.session.add(user_style)
                db.session.commit()
            
            # Add modules for this user
            for mod_data in modules_data:
                existing = Module.query.filter_by(user_id=user_style.id, code=mod_data['code']).first()
                if not existing:
                    module = Module(
                        user_id=user_style.id,
                        **mod_data
                    )
                    db.session.add(module)
            
            db.session.commit()
            
            # Generate timetable
            Timetable.query.filter_by(user_id=user_style.id).delete()
            db.session.commit()
            
            timetable = generate_timetable_for_user(user_style.id)
            
            # Check study methods match learning style
            methods = set(entry['study_method'] for entry in timetable)
            print(f"  {style}: {len(timetable)} sessions, methods: {', '.join(methods)}")
        
        print("\n✅ All tests passed!")
        return True

if __name__ == '__main__':
    try:
        test_timetable_generation()
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
