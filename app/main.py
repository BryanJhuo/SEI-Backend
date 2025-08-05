from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .router import chatroom_router

# 建立 FastAPI 應用程式
app = FastAPI(
    title="SEI Backend API",
    description="SEI Backend 聊天機器人 API 服務",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 設定 CORS 中介軟體（允許前端跨域請求）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生產環境中應該指定具體的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 註冊聊天室路由
app.include_router(
    chatroom_router,
    prefix="/api/chatroom",
    tags=["Chatroom"]
)

# 根路徑
@app.get("/", tags=["System"])
async def root():
    """
    API 根路徑，確認服務運行狀態
    """
    return {
        "message": "SEI Backend API is running",
        "version": "1.0.0",
        "docs": "/docs"
    }

# 健康檢查端點
@app.get("/health", tags=["System"])
async def health_check():
    """
    健康檢查端點，用於監控服務狀態
    """
    return {
        "status": "healthy",
        "service": "SEI Backend"
    }

# API 列表端點
@app.get("/api", tags=["System"])
async def api_info():
    """
    顯示可用的 API 端點
    """
    return {
        "available_apis": {
            "chatroom": {
                "create_guest_user": "POST /api/chatroom/create-guest-user",
                "create_chat_channel": "POST /api/chatroom/create-chat-channel", 
                "send_message": "POST /api/chatroom/message",
                "exit_chatroom": "POST /api/chatroom/exit-chatroom"
            }
        },
        "documentation": {
            "swagger": "/docs",
            "redoc": "/redoc"
        }
    }