# SEI Backend API

## 環境設定

1. 安裝依賴套件：
```bash
pip install -r requirements.txt
```

2. 設定環境變數：
複製 `.env` 檔案並填入您的 API 憑證：
```
# GetStream Configuration
STREAM_API_KEY=your_actual_stream_api_key
STREAM_API_SECRET=your_actual_stream_api_secret

# Gemini API Configuration
GEMINI_API_TOKEN=your_actual_gemini_api_token
GEMINI_PROJECT_ID=your_actual_gemini_project_id
```

3. 啟動應用程式：
```bash
# 方法 1: 使用 uvicorn 直接啟動
uvicorn app.main:app --reload

# 方法 2: 使用啟動腳本
python run.py

# 方法 3: 指定主機和端口
python run.py
# 或設定環境變數
HOST=0.0.0.0 PORT=8080 python run.py
```

4. 查看 API 文件：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- API 資訊: http://localhost:8000/api

## API 文件

### POST /api/chatroom/create-guest-user

建立訪客使用者並產生 GetStream chat token。

**Request:**
- Method: POST
- URL: `/api/chatroom/create-guest-user`
- Body: 無需提供

**Response:**
```json
{
  "user_id": "guest-a1b2c3d4",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Error Response:**
```json
{
  "detail": "Error creating guest user: [error message]"
}
```

**範例使用：**
```bash
curl -X POST http://localhost:8000/api/chatroom/create-guest-user
```

### POST /api/chatroom/create-chat-channel

為使用者建立一對一聊天頻道，包含使用者和聊天機器人。

**Request:**
- Method: POST
- URL: `/api/chatroom/create-chat-channel`
- Body:
```json
{
  "user_id": "guest-a1b2c3d4"
}
```

**Response:**
```json
{
  "channel_id": "chatroom-guest-a1b2c3d4-1722528000-abc123",
  "members": ["guest-a1b2c3d4", "chatbot-system"]
}
```

**Error Response:**
```json
{
  "detail": "Error creating chat channel: [error message]"
}
```

**範例使用：**
```bash
curl -X POST http://localhost:8000/api/chatroom/create-chat-channel \
  -H "Content-Type: application/json" \
  -d '{"user_id": "guest-a1b2c3d4"}'
```

### POST /api/chatroom/message

發送訊息到聊天頻道並取得 ChatBot 自動回覆。

**Request:**
- Method: POST
- URL: `/api/chatroom/message`
- Body:
```json
{
  "channel_id": "chatroom-guest-a1b2c3d4-1722528000-abc123",
  "user_id": "guest-a1b2c3d4",
  "message": "你好，我需要幫助"
}
```

**Response:**
```json
{
  "status": "ok",
  "user_message_id": "msg-user-12345",
  "bot_message_id": "msg-bot-67890",
  "bot_reply": "這是 AI 回覆的內容（mock）- 您說：「你好，我需要幫助」"
}
```

**Error Response:**
```json
{
  "detail": "Error sending message: [error message]"
}
```

**範例使用：**
```bash
curl -X POST http://localhost:8000/api/chatroom/message \
  -H "Content-Type: application/json" \
  -d '{
    "channel_id": "chatroom-guest-a1b2c3d4-1722528000-abc123",
    "user_id": "guest-a1b2c3d4",
    "message": "你好，我需要幫助"
  }'
```

### POST /api/chatroom/exit-chatroom

刪除聊天頻道並結束對話。

**Request:**
- Method: POST
- URL: `/api/chatroom/exit-chatroom`
- Body:
```json
{
  "channel_id": "chatroom-guest-a1b2c3d4-1722528000-abc123"
}
```

**Response:**
```json
{
  "status": "ok",
  "channel_id": "chatroom-guest-a1b2c3d4-1722528000-abc123"
}
```

**Error Response:**
```json
{
  "detail": "Error deleting chat channel: [error message]"
}
```

**範例使用：**
```bash
curl -X POST http://localhost:8000/api/chatroom/exit-chatroom \
  -H "Content-Type: application/json" \
  -d '{"channel_id": "chatroom-guest-a1b2c3d4-1722528000-abc123"}'
```

## 注意事項

- 請確保在 `.env` 檔案中正確設定 GetStream 和 Gemini API 憑證
- Guest user ID 格式為 `guest-[8位隨機字串]`
- Channel ID 格式為 `chatroom-{user_id}-{timestamp}-{6位隨機字串}`
- 聊天機器人的 user_id 固定為 `chatbot-system`
- ChatBot 現在使用 Gemini API 提供真實的 AI 回覆
- 如果 Gemini API 配置錯誤或呼叫失敗，系統會自動回退到 mock 回應
- 所有錯誤都會回傳 HTTP 500 狀態碼
- 使用流程：
  1. 呼叫 `/create-guest-user` 取得 user_id 和 token
  2. 呼叫 `/create-chat-channel` 建立聊天頻道
  3. 呼叫 `/message` 發送訊息並取得 AI 回覆
  4. 呼叫 `/exit-chatroom` 結束對話並刪除頻道
