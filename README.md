# 🤖 Messenger Group Bot

Bot quản lý nhóm Facebook Messenger với các tính năng:
- 📊 Thống kê tin nhắn theo thành viên
- 👥 Ghi nhận thành viên vào/ra nhóm
- 🦶 Kick thành viên (chỉ Admin)
- 🛡️ Hệ thống phân quyền Admin

---

## 📁 Cấu Trúc Project

```
messenger_bot/
├── app.py                  # Webhook server chính (Flask)
├── handlers/
│   ├── message_handler.py  # Xử lý tin nhắn & lệnh
│   └── event_handler.py    # Xử lý vào/ra nhóm
├── utils/
│   ├── database.py         # SQLite - lưu thống kê
│   ├── facebook_api.py     # Gọi Facebook Graph API
│   └── logger.py           # Ghi log
├── data/                   # Tự tạo khi chạy (DB + log)
├── .env.example            # Mẫu cấu hình
├── requirements.txt
└── render.yaml             # Deploy lên Render.com
```

---

## 🚀 Hướng Dẫn Cài Đặt

### Bước 1: Tạo Facebook App

1. Truy cập **https://developers.facebook.com**
2. Tạo App mới → chọn **"Business"**
3. Thêm sản phẩm **Messenger**
4. Vào **Messenger > Settings** → tạo **Page Access Token**
5. Ghi lại:
   - `App ID`
   - `App Secret` (trong Basic Settings)
   - `Page Access Token`

### Bước 2: Cài đặt local

```bash
# Clone / tải project về
cd messenger_bot

# Tạo môi trường ảo
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# Cài thư viện
pip install -r requirements.txt

# Tạo file .env
cp .env.example .env
# Mở .env và điền thông tin thật
```

### Bước 3: Cấu hình .env

```env
PAGE_ACCESS_TOKEN=EAAxxxxxxxxxxxxx...
VERIFY_TOKEN=my_secret_verify_token_123
APP_SECRET=your_app_secret_here
PORT=5000
```

> **VERIFY_TOKEN**: Bạn tự đặt chuỗi bất kỳ, sau đó dùng cùng chuỗi này khi cấu hình Webhook trên Facebook.

### Bước 4: Chạy server

```bash
python app.py
```

---

## 🌐 Deploy lên Render.com (miễn phí)

### Bước 1: Push code lên GitHub

```bash
git init
git add .
git commit -m "Initial bot"
git remote add origin https://github.com/yourusername/messenger-bot.git
git push -u origin main
```

### Bước 2: Deploy trên Render

1. Vào **https://render.com** → New → Web Service
2. Connect GitHub repo
3. Render tự đọc `render.yaml`
4. Vào **Environment** → thêm 3 biến:
   - `PAGE_ACCESS_TOKEN`
   - `VERIFY_TOKEN`
   - `APP_SECRET`
5. Deploy → Copy URL (VD: `https://messenger-bot.onrender.com`)

### Bước 3: Cấu hình Webhook Facebook

1. Vào **Facebook Developer > Messenger > Settings**
2. **Webhooks** → Edit callback URL:
   - URL: `https://your-render-url.onrender.com/webhook`
   - Verify Token: (chuỗi bạn đặt trong .env)
3. Subscribe các events:
   - ✅ `messages`
   - ✅ `messaging_postbacks`
   - ✅ `message_reads` (tùy chọn)

---

## 💬 Danh Sách Lệnh Bot

| Lệnh | Quyền | Mô tả |
|------|-------|-------|
| `!help` | Tất cả | Xem danh sách lệnh |
| `!stats` | Tất cả | Thống kê tin nhắn nhóm + top members |
| `!mystats` | Tất cả | Thống kê cá nhân |
| `!members` | Tất cả | Lịch sử vào/ra nhóm |
| `!admins` | Tất cả | Danh sách admin bot |
| `!addadmin <id>` | Admin | Thêm admin bot mới |
| `!removeadmin <id>` | Admin | Xóa admin bot |
| `!kick <id>` | Admin | Kick thành viên khỏi nhóm |

### Cách lấy User ID

- Vào profile Facebook → URL dạng: `facebook.com/profile.php?id=**1234567890**`
- Hoặc dùng tool: https://lookup-id.com

---

## 🛡️ Hệ Thống Admin

- **Admin đầu tiên**: Người đầu tiên gõ `!addadmin <own_id>` trong nhóm mới
- **Thêm admin**: `!addadmin 1234567890`
- **Xóa admin**: `!removeadmin 1234567890`
- Chỉ admin mới được: kick người, thêm/xóa admin khác

---

## ⚠️ Lưu Ý Quan Trọng

### Về tính năng Kick
Facebook Messenger API **có giới hạn** với tính năng kick:
- Hoạt động tốt nhất với **Workplace by Meta** (Facebook doanh nghiệp)
- Với Messenger thông thường, cần Bot là **admin của thread**
- Nếu kick thất bại → bot sẽ thông báo lý do cụ thể

### Về sự kiện vào/ra nhóm
- Facebook cần bạn **subscribe webhook event `messaging_optins`** hoặc sử dụng **Group Feed** subscription
- Với Messenger Groups, một số event cần **Page được kết nối với Group**

---

## 🧪 Test Webhook Local (không cần deploy)

Dùng **ngrok** để tạo HTTPS tunnel:

```bash
# Cài ngrok: https://ngrok.com
ngrok http 5000

# Copy URL HTTPS, VD: https://abc123.ngrok.io
# Dùng URL này làm Webhook callback trên Facebook
```

---

## 📊 Xem Thống Kê Qua Web

```
GET https://your-bot-url.onrender.com/stats
```

Trả về JSON:
```json
{
  "total_users_tracked": 25,
  "total_messages": 1042,
  "total_joins": 30,
  "total_leaves": 5
}
```
