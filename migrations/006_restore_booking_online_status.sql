-- 006_restore_booking_online_status.sql
-- Undoes 003_simplify_status.sql.
--
-- 003 changed booking_online.status to ENUM('Active','Inactive'), but every
-- page (booking_management.php, admin_booking.php, booking.php, ...) writes
-- 'Pending', 'Processing', 'Ready', 'Completed' or 'Cancelled'. MySQL stores
-- those as '' (blank), so online booking status updates were silently lost.
--
-- Safe to run more than once. Back up the database first.
-- HOW TO RUN: phpMyAdmin -> select the database -> SQL tab -> paste -> Go.

-- 1. Allow both the old and the correct values while converting.
ALTER TABLE booking_online
  MODIFY COLUMN status ENUM('Pending','Processing','Ready','Completed','Cancelled','Active','Inactive','')
  NOT NULL DEFAULT 'Pending';

-- 2. Give blank / Active / Inactive rows a real status.
UPDATE booking_online SET status = 'Completed'
 WHERE status IN ('', 'Active', 'Inactive') AND completed_at IS NOT NULL;
UPDATE booking_online SET status = 'Pending'
 WHERE status IN ('', 'Active', 'Inactive');

-- 3. Keep only the values the application uses.
ALTER TABLE booking_online
  MODIFY COLUMN status ENUM('Pending','Processing','Ready','Completed','Cancelled')
  NOT NULL DEFAULT 'Pending';
