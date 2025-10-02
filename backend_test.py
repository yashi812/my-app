import requests
import sys
import json
from datetime import datetime, timedelta

class TaskManagementAPITester:
    def __init__(self, base_url="https://secureapp-hub.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.user_data = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        self.test_results.append({
            "test": name,
            "success": success,
            "details": details
        })

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if self.token:
            test_headers['Authorization'] = f'Bearer {self.token}'
        
        if headers:
            test_headers.update(headers)

        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers)

            success = response.status_code == expected_status
            details = f"Status: {response.status_code}, Expected: {expected_status}"
            
            if not success:
                try:
                    error_data = response.json()
                    details += f", Response: {error_data}"
                except:
                    details += f", Response: {response.text[:200]}"
            
            self.log_test(name, success, details)
            
            if success:
                try:
                    return True, response.json()
                except:
                    return True, {}
            else:
                return False, {}

        except Exception as e:
            self.log_test(name, False, f"Exception: {str(e)}")
            return False, {}

    def test_health_check(self):
        """Test API health check"""
        success, response = self.run_test(
            "API Health Check",
            "GET",
            "",
            200
        )
        return success

    def test_user_registration(self):
        """Test user registration"""
        timestamp = datetime.now().strftime('%H%M%S')
        test_user_data = {
            "name": f"Test User {timestamp}",
            "email": f"testuser{timestamp}@example.com",
            "password": "TestPass123!"
        }
        
        success, response = self.run_test(
            "User Registration",
            "POST",
            "auth/register",
            200,
            data=test_user_data
        )
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            self.user_data = response['user']
            return True
        return False

    def test_user_login(self):
        """Test user login with existing user"""
        if not self.user_data:
            return False
            
        login_data = {
            "email": self.user_data['email'],
            "password": "TestPass123!"
        }
        
        # Clear token to test fresh login
        old_token = self.token
        self.token = None
        
        success, response = self.run_test(
            "User Login",
            "POST",
            "auth/login",
            200,
            data=login_data
        )
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            return True
        else:
            self.token = old_token  # Restore token if login failed
            return False

    def test_get_user_profile(self):
        """Test getting current user profile"""
        success, response = self.run_test(
            "Get User Profile",
            "GET",
            "auth/me",
            200
        )
        return success

    def test_create_task(self):
        """Test creating a new task"""
        task_data = {
            "title": "Test Task",
            "description": "This is a test task created by automated testing",
            "priority": "high",
            "due_date": (datetime.now() + timedelta(days=7)).isoformat()
        }
        
        success, response = self.run_test(
            "Create Task",
            "POST",
            "tasks",
            200,
            data=task_data
        )
        
        if success and 'id' in response:
            self.test_task_id = response['id']
            return True
        return False

    def test_get_tasks(self):
        """Test getting all tasks"""
        success, response = self.run_test(
            "Get All Tasks",
            "GET",
            "tasks",
            200
        )
        return success

    def test_get_single_task(self):
        """Test getting a single task by ID"""
        if not hasattr(self, 'test_task_id'):
            return False
            
        success, response = self.run_test(
            "Get Single Task",
            "GET",
            f"tasks/{self.test_task_id}",
            200
        )
        return success

    def test_update_task(self):
        """Test updating a task"""
        if not hasattr(self, 'test_task_id'):
            return False
            
        update_data = {
            "title": "Updated Test Task",
            "description": "This task has been updated",
            "priority": "medium",
            "completed": True
        }
        
        success, response = self.run_test(
            "Update Task",
            "PUT",
            f"tasks/{self.test_task_id}",
            200,
            data=update_data
        )
        return success

    def test_search_tasks(self):
        """Test task search functionality"""
        success, response = self.run_test(
            "Search Tasks",
            "GET",
            "tasks?search=Test",
            200
        )
        return success

    def test_filter_tasks_by_status(self):
        """Test filtering tasks by completion status"""
        success, response = self.run_test(
            "Filter Tasks by Status (Completed)",
            "GET",
            "tasks?completed=true",
            200
        )
        return success

    def test_filter_tasks_by_priority(self):
        """Test filtering tasks by priority"""
        success, response = self.run_test(
            "Filter Tasks by Priority (High)",
            "GET",
            "tasks?priority=high",
            200
        )
        return success

    def test_delete_task(self):
        """Test deleting a task"""
        if not hasattr(self, 'test_task_id'):
            return False
            
        success, response = self.run_test(
            "Delete Task",
            "DELETE",
            f"tasks/{self.test_task_id}",
            200
        )
        return success

    def test_invalid_authentication(self):
        """Test API behavior with invalid token"""
        old_token = self.token
        self.token = "invalid_token_12345"
        
        success, response = self.run_test(
            "Invalid Authentication",
            "GET",
            "tasks",
            401
        )
        
        self.token = old_token  # Restore valid token
        return success

    def test_duplicate_registration(self):
        """Test duplicate user registration"""
        if not self.user_data:
            return False
            
        duplicate_data = {
            "name": "Duplicate User",
            "email": self.user_data['email'],  # Same email
            "password": "AnotherPass123!"
        }
        
        success, response = self.run_test(
            "Duplicate Registration",
            "POST",
            "auth/register",
            400,
            data=duplicate_data
        )
        return success

    def test_invalid_login(self):
        """Test login with wrong credentials"""
        invalid_login = {
            "email": "nonexistent@example.com",
            "password": "wrongpassword"
        }
        
        success, response = self.run_test(
            "Invalid Login",
            "POST",
            "auth/login",
            401,
            data=invalid_login
        )
        return success

    def run_all_tests(self):
        """Run all API tests in sequence"""
        print("🚀 Starting Task Management API Tests")
        print("=" * 50)
        
        # Basic connectivity
        if not self.test_health_check():
            print("❌ API health check failed - stopping tests")
            return False
        
        # Authentication tests
        if not self.test_user_registration():
            print("❌ User registration failed - stopping tests")
            return False
            
        self.test_user_login()
        self.test_get_user_profile()
        
        # Task management tests
        self.test_create_task()
        self.test_get_tasks()
        self.test_get_single_task()
        self.test_update_task()
        
        # Search and filter tests
        self.test_search_tasks()
        self.test_filter_tasks_by_status()
        self.test_filter_tasks_by_priority()
        
        # Cleanup
        self.test_delete_task()
        
        # Error handling tests
        self.test_invalid_authentication()
        self.test_duplicate_registration()
        self.test_invalid_login()
        
        # Print results
        print("\n" + "=" * 50)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed!")
            return True
        else:
            print(f"⚠️  {self.tests_run - self.tests_passed} tests failed")
            return False

def main():
    tester = TaskManagementAPITester()
    success = tester.run_all_tests()
    
    # Save detailed results
    results = {
        "timestamp": datetime.now().isoformat(),
        "total_tests": tester.tests_run,
        "passed_tests": tester.tests_passed,
        "success_rate": (tester.tests_passed / tester.tests_run * 100) if tester.tests_run > 0 else 0,
        "test_details": tester.test_results
    }
    
    with open('/app/backend_test_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())