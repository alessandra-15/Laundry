"""
test_access_control.py
Cross-role and record-level access tests
(NFR-014, NFR-016 to NFR-018, NFR-033, NFR-035).
"""

import time
from urllib.parse import urlparse


def page_name(driver):
    return urlparse(driver.current_url).path.rsplit("/", 1)[-1]


class TestAccessControl:
    """TC-AC-01 through TC-AC-05."""

    def test_ac01_customer_blocked_from_admin(self, customer_login, navigate):
        """TC-AC-01: A customer cannot open the admin dashboard."""
        navigate("dashboard.php")
        time.sleep(2)

        assert page_name(customer_login) != "dashboard.php"

    def test_ac02_customer_blocked_from_staff(self, customer_login, navigate):
        """TC-AC-02: A customer cannot open the staff dashboard."""
        navigate("staff_dashboard.php")
        time.sleep(2)

        assert page_name(customer_login) != "staff_dashboard.php"

    def test_ac03_other_booking_not_shown(self, customer_login, navigate):
        """TC-AC-03: A booking that is not the customer's is not shown."""
        navigate("booking_details.php?id=99999999")
        time.sleep(2)

        assert page_name(customer_login) == "my_bookings.php", \
            "Opening a booking that is not yours should return to My Bookings"

    def test_ac04_payment_proof_requires_login(self, driver, navigate):
        """TC-AC-04: Payment proofs cannot be opened without login."""
        navigate("view_proof.php?id=1")
        time.sleep(2)

        assert "please log in" in driver.page_source.lower()

    def test_ac05_other_payment_proof_hidden(self, customer_login, navigate):
        """TC-AC-05: A customer cannot open a proof that is not theirs."""
        navigate("view_proof.php?id=99999999")
        time.sleep(2)

        assert "not found" in customer_login.page_source.lower()
