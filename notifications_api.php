<?php
/**
 * notifications_api.php
 * WashFlow — JSON endpoint for the customer notification bell
 * (userdashboard.php and notifications.php).
 *
 * Actions:
 *   GET  ?action=unread_count   -> { success, unread }
 *   GET  ?action=latest_id      -> { success, last_id }
 *   POST ?action=mark_read      -> { success }   (notification_id, csrf_token)
 *   POST ?action=mark_all_read  -> { success }   (csrf_token)
 */
define('APP_STARTED', true);
require_once 'session_config.php';
require_once 'db_connect.php';
require_once 'csrf_helper.php';

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');

function notif_json(array $data, int $code = 200): void {
    http_response_code($code);
    echo json_encode($data);
    exit();
}

$customer_id = (int)($_SESSION['customer_id'] ?? 0);
if ($customer_id <= 0) {
    notif_json(['success' => false, 'error' => 'Not logged in'], 401);
}

$action = $_GET['action'] ?? '';

try {
    switch ($action) {
        case 'unread_count':
            $stmt = $conn->prepare("SELECT COUNT(*) FROM notifications_user WHERE user_id = ? AND is_read = 0");
            $stmt->bind_param('i', $customer_id);
            $stmt->execute();
            $stmt->bind_result($unread);
            $stmt->fetch();
            $stmt->close();
            notif_json(['success' => true, 'unread' => (int)$unread]);

        case 'latest_id':
            $stmt = $conn->prepare("SELECT COALESCE(MAX(notif_id), 0) FROM notifications_user WHERE user_id = ?");
            $stmt->bind_param('i', $customer_id);
            $stmt->execute();
            $stmt->bind_result($last_id);
            $stmt->fetch();
            $stmt->close();
            notif_json(['success' => true, 'last_id' => (int)$last_id]);

        case 'mark_read':
        case 'mark_all_read':
            if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
                notif_json(['success' => false, 'error' => 'POST required'], 405);
            }
            if (!validate_csrf_token($_POST['csrf_token'] ?? '')) {
                notif_json(['success' => false, 'error' => 'Invalid token'], 403);
            }
            if ($action === 'mark_read') {
                $nid = (int)($_POST['notification_id'] ?? 0);
                if ($nid <= 0) {
                    notif_json(['success' => false, 'error' => 'Missing notification_id'], 400);
                }
                $stmt = $conn->prepare("UPDATE notifications_user SET is_read = 1, read_at = NOW(), status = 'read' WHERE notif_id = ? AND user_id = ?");
                $stmt->bind_param('ii', $nid, $customer_id);
            } else {
                $stmt = $conn->prepare("UPDATE notifications_user SET is_read = 1, read_at = NOW(), status = 'read' WHERE user_id = ? AND is_read = 0");
                $stmt->bind_param('i', $customer_id);
            }
            $stmt->execute();
            $stmt->close();
            notif_json(['success' => true]);

        default:
            notif_json(['success' => false, 'error' => 'Unknown action'], 400);
    }
} catch (Throwable $e) {
    error_log('notifications_api failed: ' . $e->getMessage());
    notif_json(['success' => false, 'error' => 'Server error'], 500);
}
