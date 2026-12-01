"""
test_staff.py
Test cases for the WashFlow Staff Portal.

Modules tested:
  - Staff login and authentication (FR-006, FR-007)
  - Staff pages: dashboard, shift, walk-in, payments, inventory,
    feedback, complaints (FR-010, FR-020)
  - Role restrictions: staff cannot open admin pages (FR-008, FR-011)
"""

import os
import time
from urllib.parse import urlparse

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

TEST_STAFF_USERNAME = os.environ.get("WASHFLOW_TEST_STAFF_USERNAME", "staff_demo")


def page_name(driver):
    return urlparse(driver.current_url).path.rsplit("/", 1)[-1]


class TestStaffLogin:
    """TC-ST-01 through TC-ST-04: Staff authentication."""

    def test_st01_staff_valid_login(self, staff_login):
        """TC-ST-01: Valid staff credentials open the staff dashboard."""
        assert page_name(staff_login) == "staff_dashboard.php", \
            f"Staff should land on staff_dashboard.php, got {staff_login.current_url}"

    def test_st02_staff_wrong_password(self, driver, navigate, wait):
        """TC-ST-02: Wrong staff password stays on the login page."""
        navigate("login.php")
        wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "#wfEmail"))) \
            .send_keys(TEST_STAFF_USERNAME)
        driver.find_element(By.CSS_SELECTOR, "#wfPassword").send_keys("WrongPass!999")
        driver.execute_script(
            "arguments[0].click();", driver.find_element(By.CSS_SELECTOR, "#wfLoginBtn"))
        time.sleep(2)

        assert page_name(driver) != "staff_dashboard.php", \
            "Wrong password must not open the staff dashboard"
        assert "login" in driver.current_url.lower()

    def test_st03_staff_dashboard_without_login(self, driver, navigate):
        """TC-ST-03: Staff dashboard without login redirects to login."""
        navigate("staff_dashboard.php")
        time.sleep(2)

        assert "login" in driver.current_url.lower(), \
            "Unauthenticated users should be sent to a login page"

    def test_st04_staff_dashboard_content(self, staff_login):
        """TC-ST-04: Staff dashboard shows the staff work summary."""
        source = staff_login.page_source.lower()
        assert "my queue" in source or "dashboard" in source


STAFF_PAGES = [
    ("TC-ST-05", "staff_shift.php", "shift"),
    ("TC-ST-06", "staff_walkin.php", "walk-in"),
    ("TC-ST-07", "staff_payments.php", "payment"),
    ("TC-ST-08", "staff_inventory.php", "inventory"),
    ("TC-ST-09", "staff_feedback.php", "feedback"),
    ("TC-ST-10", "staff_complaints.php", "complaint"),
]


class TestStaffPages:
    """TC-ST-05 through TC-ST-10: Staff pages open for logged-in staff."""

    @pytest.mark.parametrize("tc_id,page,keyword", STAFF_PAGES,
                             ids=[p[0] for p in STAFF_PAGES])
    def test_staff_page_loads(self, staff_login, navigate, tc_id, page, keyword):
        navigate(page)
        time.sleep(2)

        assert page_name(staff_login) == page, \
            f"{tc_id}: staff should stay on {page}, got {staff_login.current_url}"
        assert keyword in staff_login.page_source.lower(), \
            f"{tc_id}: {page} should show '{keyword}' content"


class TestStaffWalkin:
    """TC-ST-11: Walk-in booking form."""

    def test_st11_walkin_form_fields(self, staff_login, navigate):
        """TC-ST-11: Walk-in page shows the customer and service form."""
        navigate("staff_walkin.php")
        time.sleep(2)

        forms = staff_login.find_elements(By.TAG_NAME, "form")
        inputs = staff_login.find_elements(By.CSS_SELECTOR, "form input, form select")
        assert forms and len(inputs) >= 2, \
            "Walk-in page should have a booking form with input fields"


ADMIN_ONLY_PAGES = [
    ("TC-ST-12", "dashboard.php"),
    ("TC-ST-13", "staff_management.php"),
    ("TC-ST-14", "financials.php"),
]


class TestStaffRestrictions:
    """TC-ST-12 through TC-ST-14: Staff cannot open admin-only pages."""

    @pytest.mark.parametrize("tc_id,page", ADMIN_ONLY_PAGES,
                             ids=[p[0] for p in ADMIN_ONLY_PAGES])
    def test_staff_blocked_from_admin_page(self, staff_login, navigate, tc_id, page):
        navigate(page)
        time.sleep(2)

        assert page_name(staff_login) != page, \
            f"{tc_id}: staff must not be able to open {page}"
