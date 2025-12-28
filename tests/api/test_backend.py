import unittest
import requests
import uuid

class TestBackend(unittest.TestCase):
    BASE_URL = "http://127.0.0.1:5000"

    def setUp(self):
        self.unique_email = f"api_test_{uuid.uuid4()}@example.com"
        self.password = "password123"

    def test_01_signup(self):
        """Test POST /signup"""
        url = f"{self.BASE_URL}/signup"
        data = {
            "email": self.unique_email,
            "password": self.password
        }
        response = requests.post(url, data=data)
        
        # The README says response is "User signed up successfully! <br> <a href= />Log in</a>"
        # or "User with that email already exists"
        self.assertEqual(response.status_code, 200)
        self.assertIn("User signed up successfully", response.text)

    def test_02_login(self):
        """Test POST /login"""
        # First register
        self._signup(self.unique_email, self.password)

        url = f"{self.BASE_URL}/login"
        data = {
            "email": self.unique_email,
            "password": self.password
        }
        response = requests.post(url, data=data)
        
        # README says response is "<html>......</html> of the home page after logging in"
        # or "invalid credentials"
        self.assertEqual(response.status_code, 200)
        # Check for something unique to the logged-in page, e.g., "Registered Users"
        self.assertIn("Registered Users", response.text)

    def test_03_get_users(self):
        """Test GET /usersapi"""
        # Ensure at least one user exists
        self._signup(self.unique_email, self.password)

        url = f"{self.BASE_URL}/usersapi"
        response = requests.get(url)
        
        self.assertEqual(response.status_code, 200)
        users = response.json()
        self.assertIsInstance(users, list)
        
        # Verify our user is in the list
        found = False
        for user in users:
            if user['email'] == self.unique_email:
                found = True
                self.assertEqual(user['password'], self.password)
                self.assertIsNotNone(user['id'])
                break
        self.assertTrue(found, f"User {self.unique_email} not found in /usersapi response")

    def test_04_delete_user(self):
        """Test POST /delete/{id}"""
        # Register a user to delete
        self._signup(self.unique_email, self.password)

        # Get the user ID
        user_id = self._get_user_id(self.unique_email)
        self.assertIsNotNone(user_id, "Could not retrieve user ID for deletion test")

        # Delete the user
        url = f"{self.BASE_URL}/delete/{user_id}"
        response = requests.post(url)
        
        self.assertEqual(response.status_code, 200)
        json_response = response.json()
        self.assertTrue(json_response.get("success"), f"Delete failed: {json_response}")

        # Verify user is gone
        user_id_after = self._get_user_id(self.unique_email)
        self.assertIsNone(user_id_after, "User should not exist after deletion")

    def _signup(self, email, password):
        url = f"{self.BASE_URL}/signup"
        data = {"email": email, "password": password}
        requests.post(url, data=data)

    def _get_user_id(self, email):
        url = f"{self.BASE_URL}/usersapi"
        response = requests.get(url)
        users = response.json()
        for user in users:
            if user['email'] == email:
                return user['id']
        return None

if __name__ == "__main__":
    unittest.main()
