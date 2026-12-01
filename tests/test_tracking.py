"""
test_tracking.py
Test cases for laundry tracking (FR-026 to FR-029).

  - Admin Tracking Monitor (admin_tracking.php)
  - Customer Track Laundry page (tracking.php)
"""

import time
from urllib.parse import urlparse

STATUSES = ["scheduled", "picked up", "processing", "ready", "completed"]


def page_name(driver):
    return urlparse(driver.current_url).path.rsplit("/", 1)[-1]


class TestAdminTracking:
    """TC-TR-01 through TC-TR-03."""

    def test_tr01_admin_tracking_without_login(self, driver, navigate):
        """TC-TR-01: Tracking Monitor without login redirects to login."""
        navigate("admin_tracking.php")
        time.sleep(2)

        assert "login" in driver.current_url.lower()

    def test_tr02_admin_tracking_loads(self, admin_login, navigate):
        """TC-TR-02: Admin can open the Tracking Monitor."""
        navigate("admin_tracking.php")
        time.sleep(2)

        assert page_name(admin_login) == "admin_tracking.php"
        assert "tracking" in admin_login.page_source.lower()

    def test_tr03_all_statuses_supported(self, admin_login, navigate):
        """TC-TR-03: Tracking Monitor lists all five laundry statuses."""
        navigate("admin_tracking.php")
        time.sleep(2)

        source = admin_login.page_source.lower()
        missing = [s for s in STATUSES if s not in source]
        assert not missing, f"Statuses missing from Tracking Monitor: {missing}"


class TestCustomerTracking:
    """TC-TR-04 through TC-TR-05."""

    def test_tr04_customer_tracking_without_login(self, driver, navigate):
        """TC-TR-04: Customer tracking page without login redirects to login."""
        navigate("tracking.php")
        time.sleep(2)

        assert "login.php" in driver.current_url

    def test_tr05_customer_tracking_loads(self, customer_login, navigate):
        """TC-TR-05: Logged-in customer can view laundry status."""
        navigate("tracking.php")
        time.sleep(2)

        assert page_name(customer_login) == "tracking.php"
        assert "track" in customer_login.page_source.lower()
