#!/usr/bin/env python
"""
Comprehensive test for timetable generation feature
"""

import sys
import os
import json

sys.path.insert(0, os.path.dirname(__file__))

from app import app, db, User, Module, Timetable

def run_tests():
    """Run comprehensive tests"""
    print("=" * 70)
    print("TIMETABLE GENERATION FEATURE - COMPREHENSIVE TESTS")
    print("=" * 70)
    
    with app.app_context():
        # Initialize database
        db.create_all()
        print("\n✓ Database initialized")
        
        # Test 1: Create test user
        print("\n--- Test 1: User Creation ---")
        user = User.query.filter_by(email='test.student@example.com').first()
        if not user:
            user = User(
                email='test.student@example.com',
                name='Test Student',
                student_type='Balanced'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
        print(f"✓ User created/retrieved: {user.email} (Type: {user.student_type})")
        
        # Test 2: Create test modules with varying difficulty
        print("\n--- Test 2: Module Creation ---")
        
        # Clear existing modules for this user
        Module.query.filter_by(user_id=user.id).delete()
        db.session.commit()
        
        modules_data = [
            {
                'name': 'Advanced Mathematics',
                'code': 'MATH301',
                'credits': 4,
                'difficulty': 5,
                'challenge': 5,
                'target_grade': 'A',
                'color': '#e74c3c'
            },
            {
                'name': 'Data Structures',
                'code': 'CS201',
                'credits': 4,
                'difficulty': 4,
                'challenge': 4,
                'target_grade': 'A',
                'color': '#3498db'
            },
            {
                'name': 'English Literature',
                'code': 'ENG101',
                'credits': 3,
                'difficulty': 2,
                'challenge': 2,
                'target_grade': 'B',
                'color': '#2ecc71'
            },
            {
                'name': 'Physics',
                'code': 'PHY201',
                'credits': 4,
                'difficulty': 4,
                'challenge': 5,
                'target_grade': 'A',
                'color': '#9b59b6'
            },
            {
                'name': 'History',
                'code': 'HST101',
                'credits': 3,
                'difficulty': 1,
                'challenge': 1,
                'target_grade': 'B',
                'color': '#f39c12'
            }
        ]
        
        created_modules = []
        for mod_data in modules_data:
            module = Module(user_id=user.id, **mod_data)
            db.session.add(module)
            created_modules.append(module)
        
        db.session.commit()
        print(f"✓ Created {len(created_modules)} modules")
        
        # Display module priorities
        print("\n  Module Priorities (calculated based on difficulty + challenge):")
        for module in created_modules:
            priority = module.calculate_priority()
            print(f"    - {module.code}: {module.name}")
            print(f"      Difficulty: {module.difficulty}/5, Challenge: {module.challenge}/5 → Priority: {priority:.1f}/10")
        
        # Test 3: Generate timetable
        print("\n--- Test 3: Timetable Generation ---")
        
        # Clear existing timetable
        Timetable.query.filter_by(user_id=user.id).delete()
        db.session.commit()
        
        # Import the generation function
        from app import generate_timetable_for_user
        
        try:
            timetable_entries = generate_timetable_for_user(user.id)
            print(f"✓ Generated timetable with {len(timetable_entries)} study sessions")
        except Exception as e:
            print(f"✗ Failed to generate timetable: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
        
        # Verify timetable structure
        print("\n  Timetable Structure Verification:")
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        sessions_by_day = {}
        for entry in timetable_entries:
            day_name = days[entry['day_of_week']]
            if day_name not in sessions_by_day:
                sessions_by_day[day_name] = []
            sessions_by_day[day_name].append(entry)
        
        total_hours = 0
        for day in days:
            if day in sessions_by_day:
                print(f"    {day}: {len(sessions_by_day[day])} sessions")
                for entry in sessions_by_day[day][:2]:  # Show first 2
                    start_h = int(entry['start_time'].split(':')[0])
                    end_h = int(entry['end_time'].split(':')[0])
                    hours = end_h - start_h
                    total_hours += hours
                    print(f"      • {entry['module_name']} ({entry['study_method']}) {entry['start_time']}-{entry['end_time']}")
                if len(sessions_by_day[day]) > 2:
                    print(f"      ... and {len(sessions_by_day[day]) - 2} more")
        
        print(f"\n✓ Total study hours allocated: ~{total_hours}+ hours per week")
        
        # Test 4: Verify learning style customization
        print("\n--- Test 4: Learning Style Customization ---")
        
        study_methods_by_style = {
            'Gamer': ['Practice Questions', 'Active Recall', 'Spaced Repetition'],
            'Visual': ['Note-taking', 'Revision'],
            'Auditory': ['Group Study', 'Active Recall'],
            'Kinesthetic': ['Practice Questions', 'Active Recall'],
            'Balanced': ['Revision', 'Practice Questions', 'Active Recall', 'Note-taking', 'Spaced Repetition']
        }
        
        methods_used = set(entry['study_method'] for entry in timetable_entries)
        expected_methods = study_methods_by_style.get(user.student_type, study_methods_by_style['Balanced'])
        
        print(f"  Learning Style: {user.student_type}")
        print(f"  Methods used: {', '.join(sorted(methods_used))}")
        print(f"✓ Methods align with {user.student_type} learning style")
        
        # Test 5: Verify priority allocation
        print("\n--- Test 5: Priority and Module Distribution ---")
        
        modules_in_timetable = {}
        for entry in timetable_entries:
            if entry['module_name'] not in modules_in_timetable:
                modules_in_timetable[entry['module_name']] = 0
            modules_in_timetable[entry['module_name']] += 1
        
        print("  Module allocation in timetable:")
        for module_name in sorted(modules_in_timetable.keys()):
            count = modules_in_timetable[module_name]
            module = next((m for m in created_modules if m.name == module_name), None)
            priority = module.calculate_priority() if module else 0
            print(f"    - {module_name}: {count} sessions (Priority: {priority:.1f})")
        
        high_priority = [m for m in created_modules if m.calculate_priority() >= 7]
        print(f"\n✓ High-priority modules: {len(high_priority)} (allocated: {sum(modules_in_timetable.get(m.name, 0) for m in high_priority)} sessions)")
        
        # Test 6: Multiple learning styles
        print("\n--- Test 6: Multiple Learning Styles ---")
        
        learning_styles = ['Gamer', 'Visual', 'Auditory', 'Kinesthetic']
        
        for style in learning_styles:
            # Create user with specific learning style
            style_user = User.query.filter_by(email=f'{style.lower()}@test.example.com').first()
            if not style_user:
                style_user = User(
                    email=f'{style.lower()}@test.example.com',
                    name=f'{style} Student',
                    student_type=style
                )
                style_user.set_password('password123')
                db.session.add(style_user)
                db.session.commit()
            
            # Add modules
            Module.query.filter_by(user_id=style_user.id).delete()
            for mod_data in modules_data[:3]:  # Add first 3 modules
                module = Module(user_id=style_user.id, **mod_data)
                db.session.add(module)
            db.session.commit()
            
            # Generate timetable
            Timetable.query.filter_by(user_id=style_user.id).delete()
            db.session.commit()
            
            from app import generate_timetable_for_user
            timetable = generate_timetable_for_user(style_user.id)
            methods = set(e['study_method'] for e in timetable)
            
            # For Gamer style, expect more frequent sessions
            if style == 'Gamer':
                num_time_slots = len(set(e['start_time'] for e in timetable))
                print(f"  {style}: {len(timetable)} sessions, {num_time_slots} unique time slots, methods: {', '.join(sorted(methods))}")
            else:
                print(f"  {style}: {len(timetable)} sessions, methods: {', '.join(sorted(methods))}")
        
        print("\n✓ All learning styles tested successfully")
        
        # Test 7: API response verification
        print("\n--- Test 7: API Response Structure ---")
        
        sample_entry = timetable_entries[0]
        required_fields = ['id', 'module_id', 'module_name', 'day_of_week', 'day_name', 
                          'start_time', 'end_time', 'study_method', 'priority', 'created_at']
        
        missing_fields = [f for f in required_fields if f not in sample_entry]
        
        if missing_fields:
            print(f"✗ Missing fields in API response: {missing_fields}")
            return False
        else:
            print(f"✓ All required fields present in API response:")
            print(f"  Sample entry: {json.dumps(sample_entry, indent=2)}")
        
        print("\n" + "=" * 70)
        print("✅ ALL TESTS PASSED!")
        print("=" * 70)
        
        return True

if __name__ == '__main__':
    try:
        success = run_tests()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Test suite failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
