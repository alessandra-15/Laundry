"""
test_notifications.py
Test cases for customer notifications (FR-030 to FR-032).
"""

import time
from urllib.parse import urlparse

from selenium.webdriver.common.by import By


def page_name(driver):
    return urlparse(driver.current_url).path.rsplit("/", 1)[-1]


class TestNotifications:
    """TC-NT-01 through TC-NT-05."""

    def test_nt01_without_login(self, driver, navigate):
        """TC-NT-01: Notifications page without login redirects to login."""
        navigate("notifications.php")
        time.sleep(2)

        assert "login.php" in driver.current_url

    def test_nt02_page_loads(self, customer_login, navigate):
        """TC-NT-02: Logged-in customer can open the notifications page."""
        navigate("notifications.php")
        time.sleep(2)

        assert page_name(customer_login) == "notifications.php"
        assert "notifications" in customer_login.page_source.lower()

    def test_nt03_filter_tabs(self, customer_login, navigate):
        """TC-NT-03: Notifications can be filtered by type."""
        navigate("notifications.php")
        time.sleep(2)

        tabs = customer_login.find_elements(By.CSS_SELECTOR, "a[href*='type=']")
        assert len(tabs) >= 2, "Notification type filters should be shown"

    def test_nt04_mark_all_button(self, customer_login, navigate):
        """TC-NT-04: 'Mark all as read' button is present."""
        navigate("notifications.php")
        time.sleep(2)

        buttons = customer_login.find_elements(By.CSS_SELECTOR, "button[name='mark_all_read']")
        assert buttons, "'Mark all as read' button should be shown"

    def test_nt05_mark_all_as_read(self, customer_login, navigate):
        """TC-NT-05: Marking all as read returns to the page without errors."""
        navigate("notifications.php")
        time.sleep(2)

        button = customer_login.find_element(By.CSS_SELECTOR, "button[name='mark_all_read']")
        customer_login.execute_script("arguments[0].click();", button)
        time.sleep(2)

        assert page_name(customer_login) == "notifications.php"
        source = customer_login.page_source.lower()
        assert "fatal error" not in source and "warning:" not in source
