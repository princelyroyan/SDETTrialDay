import unittest
import time
import uuid
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class TestFrontend(unittest.TestCase):
    BASE_URL = "http://127.0.0.1:5000"

    def setUp(self):
        # Initialize Chrome WebDriver
        options = webdriver.ChromeOptions()
        # options.add_argument("--headless") # Comment out to see the browser
        self.driver = webdriver.Chrome(options=options)
        self.driver.implicitly_wait(10)
        self.unique_email = f"test_{uuid.uuid4()}@example.com"
        self.password = "password123"

    def tearDown(self):
        self.driver.quit()

    def test_01_register_user(self):
        """User Story 1: As an unregistered user, I would like to register as a new account."""
        driver = self.driver
        driver.get(self.BASE_URL)

        # Open Signup Modal
        signup_link = driver.find_element(By.ID, "signupLink")
        signup_link.click()

        # Wait for modal to be visible
        WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.ID, "signupModal"))
        )

        # Fill Signup Form
        # Using CSS selectors to distinguish from login form inputs which might have same IDs
        email_input = driver.find_element(By.CSS_SELECTOR, "#signupModal input[name='email']")
        password_input = driver.find_element(By.CSS_SELECTOR, "#signupModal input[name='password']")
        submit_btn = driver.find_element(By.CSS_SELECTOR, "#signupModal input[type='submit']")

        email_input.send_keys(self.unique_email)
        password_input.send_keys(self.password)
        submit_btn.click()

        # Verify success message or redirection
        # Based on README: "User signed up successfully! <br> <a href= />Log in</a>"
        # But let's check what actually happens. It might redirect or show a message.
        # If it stays on page with message:
        body_text = driver.find_element(By.TAG_NAME, "body").text
        self.assertIn("User signed up successfully", body_text)

    def test_02_login_user(self):
        """User Story 2: As a registered user, I want to login to the system."""
        # First, register a user to ensure one exists
        self._register_user(self.unique_email, self.password)

        driver = self.driver
        driver.get(self.BASE_URL)

        # Fill Login Form
        # The login form is directly on the landing page
        # Using specific selectors to avoid the hidden signup modal inputs
        email_input = driver.find_element(By.CSS_SELECTOR, ".login-form input[name='email']")
        password_input = driver.find_element(By.CSS_SELECTOR, ".login-form input[name='password']")
        submit_btn = driver.find_element(By.CSS_SELECTOR, ".login-form input[type='submit']")

        email_input.send_keys(self.unique_email)
        password_input.send_keys(self.password)
        submit_btn.click()

        # Verify login success (User List screen displayed)
        WebDriverWait(driver, 5).until(
            EC.title_contains("Registered Users")
        )
        self.assertIn("Registered Users", driver.page_source)
        self.assertIn(self.unique_email, driver.page_source)

    def test_03_delete_user(self):
        """User Story 3: As a logged in user, I want to be able to delete other users."""
        # Register and Login
        self._register_user(self.unique_email, self.password)
        self._login_user(self.unique_email, self.password)

        driver = self.driver
        
        # Find the delete button for the current user (or another user)
        # Since we just registered self.unique_email, let's try to delete it.
        # We need to find the row containing the email, then the delete button in that row.
        
        # XPath to find the row with the email and then the delete button
        delete_btn_xpath = f"//td[contains(text(), '{self.unique_email}')]/following-sibling::td/button"
        
        delete_btn = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, delete_btn_xpath))
        )
        delete_btn.click()

        # Handle Alert if any (The code uses onclick="deleteUser", likely JS fetch/reload, check script.js if needed)
        # Assuming it just reloads or removes the row.
        
        # Wait for the email to disappear
        WebDriverWait(driver, 5).until(
            EC.invisibility_of_element_located((By.XPATH, f"//td[contains(text(), '{self.unique_email}')]"))
        )
        
        self.assertNotIn(self.unique_email, driver.page_source)

    def _register_user(self, email, password):
        driver = self.driver
        driver.get(self.BASE_URL)
        driver.find_element(By.ID, "signupLink").click()
        WebDriverWait(driver, 5).until(EC.visibility_of_element_located((By.ID, "signupModal")))
        driver.find_element(By.CSS_SELECTOR, "#signupModal input[name='email']").send_keys(email)
        driver.find_element(By.CSS_SELECTOR, "#signupModal input[name='password']").send_keys(password)
        driver.find_element(By.CSS_SELECTOR, "#signupModal input[type='submit']").click()
        # Wait for success message
        WebDriverWait(driver, 5).until(EC.text_to_be_present_in_element((By.TAG_NAME, "body"), "User signed up successfully"))

    def _login_user(self, email, password):
        driver = self.driver
        driver.get(self.BASE_URL)
        driver.find_element(By.CSS_SELECTOR, ".login-form input[name='email']").send_keys(email)
        driver.find_element(By.CSS_SELECTOR, ".login-form input[name='password']").send_keys(password)
        driver.find_element(By.CSS_SELECTOR, ".login-form input[type='submit']").click()
        WebDriverWait(driver, 5).until(EC.title_contains("Registered Users"))

if __name__ == "__main__":
    unittest.main()
