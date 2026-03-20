"""
Event Handler - Xử lý sự kiện thành viên vào/rời nhóm
"""

from utils.database import log_member_event
from utils.facebook_api import send_group_message, get_user_name
from utils.logger import log_info


def handle_member_join(user_id: str, thread_id: str):
    """Xử lý khi có thành viên mới vào nhóm"""
    user_name = get_user_name(user_id)
    log_member_event(user_id, user_name, thread_id, "join")
    log_info(f"[JOIN] {user_name} ({user_id}) vào nhóm {thread_id}")

    welcome_msg = (
        f"👋 Chào mừng {user_name} đã tham gia nhóm!\n"
        "📌 Gõ !help để xem các lệnh hữu ích của bot."
    )
    send_group_message(thread_id, welcome_msg)


def handle_member_leave(user_id: str, thread_id: str):
    """Xử lý khi thành viên rời nhóm"""
    user_name = get_user_name(user_id)
    log_member_event(user_id, user_name, thread_id, "leave")
    log_info(f"[LEAVE] {user_name} ({user_id}) rời nhóm {thread_id}")

    farewell_msg = f"👋 {user_name} đã rời khỏi nhóm. Tạm biệt!"
    send_group_message(thread_id, farewell_msg)
