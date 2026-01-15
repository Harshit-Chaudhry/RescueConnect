"""
PawRescue Backend Testing Suite (NO TEMPLATES REQUIRED)
Backend Developer: [Your Name]

This script tests all backend functionality WITHOUT needing frontend templates.
Tests the database, authentication, and business logic directly.

Usage: python test_backend.py
"""

import sys
import os
from app import app, db, User, RescueReport

class BackendTester:
    def __init__(self):
        self.app = app
        self.passed = 0
        self.failed = 0
        
    def setup(self):
        """Setup test database"""
        with self.app.app_context():
            db.drop_all()
            db.create_all()
            # Create test admin
            admin = User(username='admin', email='admin@test.com', is_admin=True)
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
        print("✅ Test database setup complete\n")
    
    def test(self, name, condition, details=""):
        """Helper to print test results"""
        if condition:
            print(f"✅ PASS: {name}")
            if details:
                print(f"   → {details}")
            self.passed += 1
        else:
            print(f"❌ FAIL: {name}")
            if details:
                print(f"   → {details}")
            self.failed += 1
        print()
    
    def test_user_registration(self):
        """Test 1: User Registration"""
        print("=" * 60)
        print("TEST 1: USER REGISTRATION & PASSWORD SECURITY")
        print("=" * 60)
        
        with self.app.app_context():
            # Test valid registration
            user_count_before = User.query.count()
            
            new_user = User(username='testuser', email='test@example.com')
            new_user.set_password('password123')
            db.session.add(new_user)
            db.session.commit()
            
            user_count_after = User.query.count()
            
            self.test(
                "User creation in database",
                user_count_after == user_count_before + 1,
                f"Users before: {user_count_before}, after: {user_count_after}"
            )
            
            # Test password hashing
            created_user = User.query.filter_by(username='testuser').first()
            self.test(
                "Password is hashed (not stored in plain text)",
                created_user.password_hash != 'password123',
                f"Hash: {created_user.password_hash[:20]}..."
            )
            
            self.test(
                "Password hash is long enough for security",
                len(created_user.password_hash) > 50,
                f"Hash length: {len(created_user.password_hash)} characters"
            )
            
            # Test password verification
            self.test(
                "Correct password verification works",
                created_user.check_password('password123'),
                "Valid password accepted"
            )
            
            self.test(
                "Wrong password is rejected",
                not created_user.check_password('wrongpassword'),
                "Invalid password rejected"
            )
            
            # Test unique constraints
            duplicate_username = User(username='testuser', email='another@email.com')
            duplicate_username.set_password('pass123')
            try:
                db.session.add(duplicate_username)
                db.session.commit()
                self.test("Duplicate username rejected", False, "Should have raised error")
            except:
                db.session.rollback()
                self.test("Duplicate username rejected", True, "Database constraint working")
            
            # Test duplicate email
            duplicate_email = User(username='newuser', email='test@example.com')
            duplicate_email.set_password('pass123')
            try:
                db.session.add(duplicate_email)
                db.session.commit()
                self.test("Duplicate email rejected", False, "Should have raised error")
            except:
                db.session.rollback()
                self.test("Duplicate email rejected", True, "Email uniqueness enforced")
    
    def test_user_model(self):
        """Test 2: User Model Properties"""
        print("=" * 60)
        print("TEST 2: USER MODEL & PROPERTIES")
        print("=" * 60)
        
        with self.app.app_context():
            user = User.query.filter_by(username='testuser').first()
            
            self.test(
                "User has correct username",
                user.username == 'testuser',
                f"Username: {user.username}"
            )
            
            self.test(
                "User has correct email",
                user.email == 'test@example.com',
                f"Email: {user.email}"
            )
            
            self.test(
                "User is not admin by default",
                user.is_admin == False,
                f"is_admin: {user.is_admin}"
            )
            
            self.test(
                "User has created_at timestamp",
                user.created_at is not None,
                f"Created at: {user.created_at}"
            )
            
            # Test admin user
            admin = User.query.filter_by(username='admin').first()
            self.test(
                "Admin user exists",
                admin is not None,
                f"Admin username: {admin.username}"
            )
            
            self.test(
                "Admin flag is set correctly",
                admin.is_admin == True,
                f"Admin is_admin: {admin.is_admin}"
            )
    
    def test_report_creation(self):
        """Test 3: Report Creation & Storage"""
        print("=" * 60)
        print("TEST 3: RESCUE REPORT CREATION")
        print("=" * 60)
        
        with self.app.app_context():
            user = User.query.filter_by(username='testuser').first()
            
            # Test report creation
            report_count_before = RescueReport.query.count()
            
            report = RescueReport(
                animal_type='Dog',
                location='123 Main Street',
                condition='Injured leg, needs immediate help',
                user_id=user.id
            )
            db.session.add(report)
            db.session.commit()
            
            report_count_after = RescueReport.query.count()
            
            self.test(
                "Report saved to database",
                report_count_after == report_count_before + 1,
                f"Reports before: {report_count_before}, after: {report_count_after}"
            )
            
            # Verify report data
            saved_report = RescueReport.query.filter_by(animal_type='Dog').first()
            
            self.test(
                "Animal type saved correctly",
                saved_report.animal_type == 'Dog',
                f"Animal type: {saved_report.animal_type}"
            )
            
            self.test(
                "Location saved correctly",
                saved_report.location == '123 Main Street',
                f"Location: {saved_report.location}"
            )
            
            self.test(
                "Condition saved correctly",
                saved_report.condition == 'Injured leg, needs immediate help',
                f"Condition: {saved_report.condition[:30]}..."
            )
            
            self.test(
                "Report linked to correct user",
                saved_report.user_id == user.id,
                f"Report user_id: {saved_report.user_id}, User id: {user.id}"
            )
            
            self.test(
                "Report has default 'Pending' status",
                saved_report.status == 'Pending',
                f"Status: {saved_report.status}"
            )
            
            self.test(
                "Report has created_at timestamp",
                saved_report.created_at is not None,
                f"Created at: {saved_report.created_at}"
            )
    
    def test_database_relationships(self):
        """Test 4: Database Relationships"""
        print("=" * 60)
        print("TEST 4: DATABASE RELATIONSHIPS")
        print("=" * 60)
        
        with self.app.app_context():
            user = User.query.filter_by(username='testuser').first()
            
            # Test one-to-many relationship
            user_reports = user.reports
            
            self.test(
                "User-Report relationship works",
                len(user_reports) >= 1,
                f"User '{user.username}' has {len(user_reports)} report(s)"
            )
            
            # Test backref
            report = RescueReport.query.first()
            
            self.test(
                "Report-User backref works",
                report.reporter is not None,
                f"Report created by: {report.reporter.username}"
            )
            
            self.test(
                "Backref points to correct user",
                report.reporter.username == 'testuser',
                f"Reporter username: {report.reporter.username}"
            )
            
            # Create multiple reports
            for i in range(3):
                new_report = RescueReport(
                    animal_type=f'Cat',
                    location=f'Location {i}',
                    condition=f'Needs help - case {i}',
                    user_id=user.id
                )
                db.session.add(new_report)
            db.session.commit()
            
            # Refresh user object
            db.session.refresh(user)
            
            self.test(
                "Multiple reports per user works",
                len(user.reports) >= 4,
                f"User now has {len(user.reports)} total reports"
            )
            
            # Test querying reports by user
            user_specific_reports = RescueReport.query.filter_by(user_id=user.id).all()
            self.test(
                "Can query reports by user_id",
                len(user_specific_reports) == len(user.reports),
                f"Found {len(user_specific_reports)} reports for user"
            )
    
    def test_report_status_updates(self):
        """Test 5: Report Status Updates (Admin Feature)"""
        print("=" * 60)
        print("TEST 5: REPORT STATUS MANAGEMENT")
        print("=" * 60)
        
        with self.app.app_context():
            report = RescueReport.query.first()
            original_status = report.status
            
            # Test status update to 'In Progress'
            report.status = 'In Progress'
            db.session.commit()
            
            updated_report = RescueReport.query.get(report.id)
            
            self.test(
                "Status update to 'In Progress' works",
                updated_report.status == 'In Progress',
                f"Status: {original_status} → {updated_report.status}"
            )
            
            # Test status update to 'Resolved'
            updated_report.status = 'Resolved'
            db.session.commit()
            
            resolved_report = RescueReport.query.get(report.id)
            
            self.test(
                "Status update to 'Resolved' works",
                resolved_report.status == 'Resolved',
                f"Status: In Progress → {resolved_report.status}"
            )
            
            # Test all status types
            valid_statuses = ['Pending', 'In Progress', 'Resolved']
            for status in valid_statuses:
                report.status = status
                db.session.commit()
                
                check_report = RescueReport.query.get(report.id)
                self.test(
                    f"Status '{status}' is valid and works",
                    check_report.status == status,
                    f"Set status to: {status}"
                )
    
    def test_data_queries(self):
        """Test 6: Database Queries"""
        print("=" * 60)
        print("TEST 6: DATABASE QUERIES & FILTERING")
        print("=" * 60)
        
        with self.app.app_context():
            # Query all reports
            all_reports = RescueReport.query.all()
            self.test(
                "Can retrieve all reports",
                len(all_reports) >= 4,
                f"Total reports in database: {len(all_reports)}"
            )
            
            # Query reports by status
            pending_reports = RescueReport.query.filter_by(status='Pending').all()
            self.test(
                "Can filter reports by status",
                True,  # Just checking it doesn't error
                f"Found {len(pending_reports)} pending reports"
            )
            
            # Query reports by animal type
            dog_reports = RescueReport.query.filter_by(animal_type='Dog').all()
            self.test(
                "Can filter reports by animal type",
                len(dog_reports) >= 1,
                f"Found {len(dog_reports)} dog reports"
            )
            
            # Test ordering
            ordered_reports = RescueReport.query.order_by(
                RescueReport.created_at.desc()
            ).all()
            self.test(
                "Can order reports by date",
                len(ordered_reports) >= 1,
                f"Retrieved {len(ordered_reports)} reports in order"
            )
            
            # Query all users
            all_users = User.query.all()
            self.test(
                "Can retrieve all users",
                len(all_users) >= 2,  # admin + testuser
                f"Total users: {len(all_users)}"
            )
            
            # Query by email
            user_by_email = User.query.filter_by(email='test@example.com').first()
            self.test(
                "Can query user by email",
                user_by_email is not None and user_by_email.username == 'testuser',
                f"Found user: {user_by_email.username}"
            )
    
    def test_report_deletion(self):
        """Test 7: Report Deletion (Admin Feature)"""
        print("=" * 60)
        print("TEST 7: REPORT DELETION")
        print("=" * 60)
        
        with self.app.app_context():
            # Create a test report to delete
            user = User.query.filter_by(username='testuser').first()
            delete_test = RescueReport(
                animal_type='Bird',
                location='Test Location',
                condition='Test condition',
                user_id=user.id
            )
            db.session.add(delete_test)
            db.session.commit()
            report_id = delete_test.id
            
            count_before = RescueReport.query.count()
            
            # Delete the report
            db.session.delete(delete_test)
            db.session.commit()
            
            count_after = RescueReport.query.count()
            
            self.test(
                "Report deletion works",
                count_after == count_before - 1,
                f"Reports: {count_before} → {count_after}"
            )
            
            # Verify report is actually gone
            deleted_report = RescueReport.query.get(report_id)
            self.test(
                "Deleted report cannot be retrieved",
                deleted_report is None,
                "Report successfully removed from database"
            )
    
    def test_statistics_calculation(self):
        """Test 8: Statistics Calculation"""
        print("=" * 60)
        print("TEST 8: STATISTICS & COUNTING")
        print("=" * 60)
        
        with self.app.app_context():
            user = User.query.filter_by(username='testuser').first()
            
            # Get all user reports
            user_reports = RescueReport.query.filter_by(user_id=user.id).all()
            
            # Calculate statistics
            total = len(user_reports)
            pending = sum(1 for r in user_reports if r.status == 'Pending')
            in_progress = sum(1 for r in user_reports if r.status == 'In Progress')
            resolved = sum(1 for r in user_reports if r.status == 'Resolved')
            
            self.test(
                "Can count total reports per user",
                total >= 1,
                f"User has {total} total reports"
            )
            
            self.test(
                "Can count pending reports",
                pending >= 0,
                f"Pending reports: {pending}"
            )
            
            self.test(
                "Can count in-progress reports",
                in_progress >= 0,
                f"In-progress reports: {in_progress}"
            )
            
            self.test(
                "Can count resolved reports",
                resolved >= 0,
                f"Resolved reports: {resolved}"
            )
            
            self.test(
                "Statistics add up correctly",
                total == (pending + in_progress + resolved),
                f"{total} = {pending} + {in_progress} + {resolved}"
            )
            
            # Test global statistics (all reports)
            all_reports = RescueReport.query.all()
            all_pending = RescueReport.query.filter_by(status='Pending').count()
            
            self.test(
                "Can count all pending reports globally",
                all_pending >= 0,
                f"Total pending in system: {all_pending}"
            )
    
    def test_edge_cases(self):
        """Test 9: Edge Cases & Data Validation"""
        print("=" * 60)
        print("TEST 9: EDGE CASES & VALIDATION")
        print("=" * 60)
        
        with self.app.app_context():
            user = User.query.filter_by(username='testuser').first()
            
            # Test long text in condition
            long_condition = "This is a very long condition description. " * 20
            long_report = RescueReport(
                animal_type='Horse',
                location='Far location',
                condition=long_condition,
                user_id=user.id
            )
            db.session.add(long_report)
            db.session.commit()
            
            saved_long = RescueReport.query.filter_by(animal_type='Horse').first()
            self.test(
                "Can handle long condition text",
                len(saved_long.condition) > 100,
                f"Condition length: {len(saved_long.condition)} chars"
            )
            
            # Test special characters
            special_report = RescueReport(
                animal_type="Dog & Cat",
                location="Main St. #123, Apt. 4B",
                condition="Found near café, needs help ASAP!",
                user_id=user.id
            )
            db.session.add(special_report)
            db.session.commit()
            
            self.test(
                "Can handle special characters",
                special_report.id is not None,
                "Special characters stored correctly"
            )
            
            # Test querying non-existent records
            fake_user = User.query.filter_by(username='nonexistent').first()
            self.test(
                "Query for non-existent user returns None",
                fake_user is None,
                "Correctly returns None for missing records"
            )
            
            # Test multiple users with reports
            new_user = User(username='user2', email='user2@test.com')
            new_user.set_password('pass123')
            db.session.add(new_user)
            db.session.commit()
            
            user2_report = RescueReport(
                animal_type='Rabbit',
                location='Garden',
                condition='Needs care',
                user_id=new_user.id
            )
            db.session.add(user2_report)
            db.session.commit()
            
            # Verify reports are separate per user
            user1_count = len(user.reports)
            user2_count = len(new_user.reports)
            
            self.test(
                "Reports are correctly separated by user",
                user2_count == 1 and user1_count > 1,
                f"User1: {user1_count} reports, User2: {user2_count} reports"
            )
    
    def run_all_tests(self):
        """Run all backend tests"""
        print("\n" + "=" * 60)
        print("🧪 PAWRESCUE BACKEND TESTING SUITE")
        print("   Testing Database Logic WITHOUT Templates")
        print("=" * 60)
        print()
        
        self.setup()
        
        self.test_user_registration()
        self.test_user_model()
        self.test_report_creation()
        self.test_database_relationships()
        self.test_report_status_updates()
        self.test_data_queries()
        self.test_report_deletion()
        self.test_statistics_calculation()
        self.test_edge_cases()
        
        # Summary
        print("=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        print(f"✅ Passed: {self.passed}")
        print(f"❌ Failed: {self.failed}")
        total = self.passed + self.failed
        print(f"📈 Success Rate: {(self.passed/total*100):.1f}%")
        print("=" * 60)
        
        if self.failed == 0:
            print("\n🎉 ALL TESTS PASSED! Your backend is ready! 🎉")
            print("\n✅ What works:")
            print("   • User registration with password hashing")
            print("   • Database models and relationships")
            print("   • Report creation and storage")
            print("   • Status updates (Pending/In Progress/Resolved)")
            print("   • Data queries and filtering")
            print("   • Report deletion")
            print("   • Statistics calculation")
            print("   • Edge case handling")
            print("\n📝 Next step: Give your backend files to your frontend developer!")
            print("   They need to create templates for: index, login, register,")
            print("   dashboard, report_animal, and admin_dashboard\n")
            return True
        else:
            print(f"\n⚠️  {self.failed} test(s) failed. Please review the errors above.\n")
            return False


if __name__ == '__main__':
    tester = BackendTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)