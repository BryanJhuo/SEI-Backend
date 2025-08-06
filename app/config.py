import os
from dotenv import load_dotenv

# 載入環境變數
load_dotenv()

class Config:
    STREAM_API_KEY = os.getenv("STREAM_API_KEY")
    STREAM_API_SECRET = os.getenv("STREAM_API_SECRET")
    
    # Gemini API 設定
    GEMINI_API_TOKEN = os.getenv("GEMINI_API_TOKEN")
    GEMINI_PROJECT_ID = os.getenv("GEMINI_PROJECT_ID")
    GEMINI_API_BASE_URL = "https://workshop.cloud.geminidata.com/api/portal/api10"

    # OpenRouter API 設定
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
    
    @classmethod
    def validate(cls):
        """驗證必要的配置是否存在"""
        if not cls.STREAM_API_KEY:
            raise ValueError("STREAM_API_KEY is required")
        if not cls.STREAM_API_SECRET:
            raise ValueError("STREAM_API_SECRET is required")
        return True
    
    @classmethod
    def validate_gemini(cls):
        """驗證 Gemini API 配置是否存在"""
        if not cls.GEMINI_API_TOKEN:
            raise ValueError("GEMINI_API_TOKEN is required")
        if not cls.GEMINI_PROJECT_ID:
            raise ValueError("GEMINI_PROJECT_ID is required")
        return True
    
    @classmethod
    def validate_openrouter(cls):
        """驗證 OpenRouter API 配置是否存在"""
        if not cls.OPENROUTER_API_KEY:
            raise ValueError("OPENROUTER_API_KEY is required")
        return True
