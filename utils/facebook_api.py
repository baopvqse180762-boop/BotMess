"""
Facebook Messenger API utility
Gửi tin nhắn, kick thành viên, lấy thông tin user
"""

import os
import requests
from utils.logger import log_info, log_error

PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN")
GRAPH_API = "https://graph.facebook.com/v19.0"


def send_message(recipient_id: str, text: str) -> bool:
    """Gửi tin nhắn văn bản đến người dùng hoặc nhóm"""
    url = f"{GRAPH_API}/me/messages"
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": text},
        "messaging_type": "RESPONSE"
    }
    params = {"access_token": PAGE_ACCESS_TOKEN}
    
    try:
        res = requests.post(url, json=payload, params=params, timeout=10)
        if res.status_code == 200:
            return True
        else:
            log_error(f"Gửi tin nhắn thất bại: {res.text}")
            return False
    except Exception as e:
        log_error(f"Lỗi kết nối API: {e}")
        return False


def send_group_message(thread_id: str, text: str) -> bool:
    """Gửi tin nhắn vào nhóm"""
    return send_message(thread_id, text)


def get_user_profile(user_id: str) -> dict:
    """Lấy thông tin profile của user"""
    url = f"{GRAPH_API}/{user_id}"
    params = {
        "fields": "name,first_name,last_name,profile_pic",
        "access_token": PAGE_ACCESS_TOKEN
    }
    try:
        res = requests.get(url, params=params, timeout=10)
        if res.status_code == 200:
            return res.json()
        else:
            log_error(f"Không lấy được profile user {user_id}: {res.text}")
            return {"name": f"User_{user_id[:6]}", "id": user_id}
    except Exception as e:
        log_error(f"Lỗi lấy profile: {e}")
        return {"name": f"User_{user_id[:6]}", "id": user_id}


def get_thread_members(thread_id: str) -> list:
    """Lấy danh sách thành viên trong nhóm"""
    url = f"{GRAPH_API}/{thread_id}/members"
    params = {"access_token": PAGE_ACCESS_TOKEN}
    
    try:
        res = requests.get(url, params=params, timeout=10)
        if res.status_code == 200:
            data = res.json()
            return data.get("data", [])
        else:
            log_error(f"Không lấy được danh sách thành viên: {res.text}")
            return []
    except Exception as e:
        log_error(f"Lỗi lấy thành viên: {e}")
        return []


def remove_member_from_thread(thread_id: str, user_id: str) -> bool:
    """
    Kick thành viên khỏi nhóm
    ⚠️ Yêu cầu Page có quyền quản lý thread và user đồng ý
    Hoạt động với Messenger Rooms / Workplace
    """
    url = f"{GRAPH_API}/{thread_id}/members/{user_id}"
    params = {"access_token": PAGE_ACCESS_TOKEN}
    
    try:
        res = requests.delete(url, params=params, timeout=10)
        if res.status_code == 200:
            log_info(f"Đã kick user {user_id} khỏi nhóm {thread_id}")
            return True
        else:
            log_error(f"Kick thất bại: {res.text}")
            return False
    except Exception as e:
        log_error(f"Lỗi kick member: {e}")
        return False


def get_user_name(user_id: str) -> str:
    """Lấy tên hiển thị của user"""
    profile = get_user_profile(user_id)
    return profile.get("name", f"User_{user_id[:6]}")
