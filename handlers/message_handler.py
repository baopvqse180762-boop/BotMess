"""
Message Handler - Xử lý tin nhắn và các lệnh trong nhóm
"""

from utils.database import (
    increment_message_count, get_top_senders, get_user_stats,
    get_member_history, get_join_leave_count, is_admin,
    add_admin, remove_admin, log_command
)
from utils.facebook_api import (
    send_message, get_user_name, remove_member_from_thread
)
from utils.logger import log_info


COMMANDS = {
    "!help":        "Hiển thị danh sách lệnh",
    "!stats":       "Thống kê tin nhắn trong nhóm",
    "!mystats":     "Xem thống kê cá nhân của bạn",
    "!members":     "Lịch sử vào/ra nhóm gần đây",
    "!kick @userID":"[Admin] Kick thành viên khỏi nhóm",
    "!addadmin @id":"[Admin] Thêm admin bot",
    "!removeadmin": "[Admin] Xóa admin bot",
    "!admins":      "Xem danh sách admin bot",
}


def handle_message(messaging: dict, sender_id: str, thread_id: str):
    """Entry point xử lý mọi tin nhắn"""
    message = messaging.get("message", {})
    text = message.get("text", "").strip()

    if not text:
        return

    # Lấy tên người gửi
    user_name = get_user_name(sender_id)

    # Ghi nhận tin nhắn vào thống kê
    increment_message_count(sender_id, user_name, thread_id)
    log_info(f"[MSG] {user_name} ({sender_id}): {text[:50]}")

    # Xử lý lệnh
    if text.startswith("!"):
        handle_command(text, sender_id, user_name, thread_id)


def handle_command(text: str, sender_id: str, user_name: str, thread_id: str):
    """Phân luồng xử lý lệnh"""
    parts = text.split()
    cmd = parts[0].lower()

    # ─── Lệnh công khai ───────────────────────────────────────────────────────

    if cmd == "!help":
        reply = build_help_text()
        send_message(thread_id, reply)
        log_command(sender_id, thread_id, "!help")

    elif cmd == "!stats":
        reply = build_stats_text(thread_id)
        send_message(thread_id, reply)
        log_command(sender_id, thread_id, "!stats")

    elif cmd == "!mystats":
        reply = build_my_stats_text(sender_id, user_name, thread_id)
        send_message(thread_id, reply)
        log_command(sender_id, thread_id, "!mystats")

    elif cmd == "!members":
        reply = build_member_history_text(thread_id)
        send_message(thread_id, reply)
        log_command(sender_id, thread_id, "!members")

    elif cmd == "!admins":
        from utils.database import get_admins
        admins = get_admins(thread_id)
        if admins:
            reply = "👑 Danh sách Admin Bot:\n" + "\n".join(
                [f"  • {get_user_name(uid)} (ID: {uid})" for uid in admins]
            )
        else:
            reply = "⚠️ Chưa có admin nào được đăng ký. Dùng !addadmin để thêm."
        send_message(thread_id, reply)

    # ─── Lệnh Admin ───────────────────────────────────────────────────────────

    elif cmd == "!kick":
        if not is_admin(sender_id, thread_id):
            send_message(thread_id, "⛔ Bạn không có quyền dùng lệnh này. Chỉ Admin mới được kick.")
            return

        if len(parts) < 2:
            send_message(thread_id, "⚠️ Cú pháp: !kick <user_id>\nVí dụ: !kick 1234567890")
            return

        target_id = parts[1].replace("@", "").strip()
        target_name = get_user_name(target_id)

        success = remove_member_from_thread(thread_id, target_id)
        if success:
            reply = f"✅ Đã kick {target_name} ({target_id}) khỏi nhóm."
        else:
            reply = (
                f"❌ Không thể kick {target_name}.\n"
                "Lý do có thể:\n"
                "  • Bot không có quyền quản lý nhóm\n"
                "  • User ID không đúng\n"
                "  • API không hỗ trợ với loại nhóm này"
            )
        send_message(thread_id, reply)
        log_command(sender_id, thread_id, "!kick", target_id)

    elif cmd == "!addadmin":
        if not is_admin(sender_id, thread_id) and not _is_first_admin(thread_id):
            send_message(thread_id, "⛔ Chỉ Admin mới có thể thêm Admin mới.")
            return

        if len(parts) < 2:
            send_message(thread_id, "⚠️ Cú pháp: !addadmin <user_id>")
            return

        target_id = parts[1].replace("@", "").strip()
        target_name = get_user_name(target_id)
        add_admin(target_id, thread_id)
        send_message(thread_id, f"✅ Đã thêm {target_name} vào danh sách Admin Bot.")
        log_command(sender_id, thread_id, "!addadmin", target_id)

    elif cmd == "!removeadmin":
        if not is_admin(sender_id, thread_id):
            send_message(thread_id, "⛔ Chỉ Admin mới có thể xóa Admin.")
            return

        if len(parts) < 2:
            send_message(thread_id, "⚠️ Cú pháp: !removeadmin <user_id>")
            return

        target_id = parts[1].replace("@", "").strip()
        target_name = get_user_name(target_id)
        remove_admin(target_id, thread_id)
        send_message(thread_id, f"✅ Đã xóa {target_name} khỏi danh sách Admin Bot.")
        log_command(sender_id, thread_id, "!removeadmin", target_id)

    else:
        # Lệnh không rõ
        send_message(thread_id, f"❓ Lệnh '{cmd}' không tồn tại. Gõ !help để xem danh sách lệnh.")


def _is_first_admin(thread_id: str) -> bool:
    """Cho phép đăng ký admin đầu tiên nếu nhóm chưa có admin nào"""
    from utils.database import get_admins
    return len(get_admins(thread_id)) == 0


# ─── Text Builders ────────────────────────────────────────────────────────────

def build_help_text() -> str:
    lines = ["🤖 MESSENGER GROUP BOT - DANH SÁCH LỆNH\n"]
    lines.append("═" * 35)
    for cmd, desc in COMMANDS.items():
        lines.append(f"  {cmd}\n    → {desc}")
    lines.append("═" * 35)
    lines.append("💡 Tip: ID người dùng có thể lấy từ URL profile Facebook.")
    return "\n".join(lines)


def build_stats_text(thread_id: str) -> str:
    top = get_top_senders(thread_id, limit=10)
    counts = get_join_leave_count(thread_id)

    lines = ["📊 THỐNG KÊ NHÓM\n"]
    lines.append("═" * 30)
    lines.append(f"👥 Lượt vào nhóm : {counts['join']}")
    lines.append(f"🚪 Lượt rời nhóm : {counts['leave']}\n")
    lines.append("🏆 TOP NHẮN NHIỀU NHẤT:")

    if not top:
        lines.append("  (Chưa có dữ liệu)")
    else:
        medals = ["🥇", "🥈", "🥉"] + ["  " for _ in range(10)]
        for i, user in enumerate(top):
            name = user["user_name"] or f"User_{user['user_id'][:6]}"
            lines.append(f"  {medals[i]} {name}: {user['message_count']} tin nhắn")

    lines.append("═" * 30)
    return "\n".join(lines)


def build_my_stats_text(user_id: str, user_name: str, thread_id: str) -> str:
    stats = get_user_stats(user_id, thread_id)
    if not stats:
        return f"📭 {user_name}, bạn chưa có dữ liệu trong nhóm này."

    last_msg = stats["last_message_at"] or "N/A"
    lines = [
        f"📈 THỐNG KÊ CÁ NHÂN",
        "═" * 28,
        f"👤 Tên      : {stats['user_name'] or user_name}",
        f"💬 Tin nhắn : {stats['message_count']}",
        f"🕐 Lần cuối : {last_msg}",
        "═" * 28,
    ]
    return "\n".join(lines)


def build_member_history_text(thread_id: str) -> str:
    history = get_member_history(thread_id, limit=15)

    lines = ["👥 LỊCH SỬ VÀO/RA NHÓM (15 gần nhất)\n"]
    lines.append("═" * 35)

    if not history:
        lines.append("  (Chưa có dữ liệu)")
    else:
        for event in history:
            icon = "➕" if event["event_type"] == "join" else "➖"
            name = event["user_name"] or f"User_{event['user_id'][:6]}"
            time = str(event["event_time"])[:16]
            lines.append(f"  {icon} {name}")
            lines.append(f"     📅 {time}")

    lines.append("═" * 35)
    return "\n".join(lines)
