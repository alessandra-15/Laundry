"""
test_complaints.py
Test cases for complaints (FR-033 to FR-035).

  - Customer files a complaint (my_complaints.php)
  - Admin views complaints and export (complaints.php)
"""

import time
from urllib.parse import urlparse

from selenium.webdriver.common.by import By


def page_name(driver):
    return urlparse(driver.current_url).path.rsplit("/", 1)[-1]


class TestCustomerComplaints:
    """TC-CP-01 through TC-CP-04."""

    def test_cp01_without_login(self, driver, navigate):
        """TC-CP-01: My Complaints without login redirects to login."""
        navigate("my_complaints.php")
        time.sleep(2)

        assert "login.php" in driver.current_url

    def test_cp02_page_loads(self, customer_login, navigate):
        """TC-CP-02: Logged-in customer can open My Complaints."""
        navigate("my_complaints.php")
        time.sleep(2)

        assert page_name(customer_login) == "my_complaints.php"

    def test_cp03_form_fields(self, customer_login, navigate):
        """TC-CP-03: Complaint form has a required description field."""
        navigate("my_complaints.php")
        time.sleep(2)

        desc = customer_login.find_element(
            By.CSS_SELECTOR, "#fileForm textarea[name='issue_description']")
        assert desc.get_attribute("required") is not None

    def test_cp04_submit_complaint(self, customer_login, navigate):
        """TC-CP-04: Customer can submit a complaint."""
        navigate("my_complaints.php")
        time.sleep(2)

        subject = f"Automated test complaint {int(time.time())}"
        customer_login.execute_script(
            """
            const f = document.getElementById('fileForm');
            const s = f.querySelector("[name='subject']");
            if (s) s.value = arguments[0];
            f.querySelector("[name='issue_description']").value =
                'Automated test: shirt came back with a stain. ' + arguments[0];
            f.submit();
            """,
            subject,
        )
        time.sleep(3)

        source = customer_login.page_source
        assert "Complaint submitted" in source or subject in source, \
            "A success message or the new complaint should be shown"


class TestAdminComplaints:
    """TC-CP-05 through TC-CP-07."""

    def test_cp05_admin_without_login(self, driver, navigate):
        """TC-CP-05: Admin complaints page without login redirects to login."""
        navigate("complaints.php")
        time.sleep(2)

        assert "login" in driver.current_url.lower()

    def test_cp06_admin_views_complaints(self, admin_login, navigate):
        """TC-CP-06: Admin can open the complaints page."""
        navigate("complaints.php")
        time.sleep(2)

        assert page_name(admin_login) == "complaints.php"
        assert "complaint" in admin_login.page_source.lower()

    def test_cp07_export_available(self, admin_login, navigate):
        """TC-CP-07: Complaints can be exported to CSV."""
        navigate("complaints.php")
        time.sleep(2)

        assert "export csv" in admin_login.page_source.lower(), \
            "Export CSV option should be shown"
