from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import stream_chat
import secrets
import string
import time
import requests
import json

from ..config import Config

"""
FastAPI router for handling chatroom-related operations.
This includes creating a guest user and generating a GetStream chat token.
"""

router = APIRouter()

# Request models
class CreateChannelRequest(BaseModel):
    user_id: str

class MessageRequest(BaseModel):
    channel_id: str
    user_id: str
    message: str

class ExitChatroomRequest(BaseModel):
    channel_id: str

def generate_guest_user_id():
    """產生唯一的 guest user ID"""
    # 產生 8 位隨機字串
    random_string = ''.join(secrets.choice(string.ascii_lowercase + string.digits) for _ in range(8))
    return f"guest-{random_string}"

def generate_channel_id(user_id: str):
    """產生唯一的 channel ID"""
    timestamp = int(time.time())
    random_code = ''.join(secrets.choice(string.ascii_lowercase + string.digits) for _ in range(6))
    return f"chatroom-{user_id}-{timestamp}-{random_code}"

def call_llm_api(message: str) -> str:
    """
    呼叫 Gemini LLM API 取得 ChatBot 回覆
    
    Args:
        message: 使用者輸入的訊息
    
    Returns:
        str: ChatBot 的回覆內容
    """
    try:
        # 驗證 Gemini API 配置
        Config.validate_gemini()
        
        # 設定 API 參數
        api_token = Config.GEMINI_API_TOKEN
        project_id = Config.GEMINI_PROJECT_ID
        api_base_url = Config.GEMINI_API_BASE_URL
        
        # 設定請求標頭
        headers = {
            'Authorization': f'Bearer {api_token}',
            'x-application-tenant': project_id,
            'Content-Type': 'application/json'
        }
        
        # 建立新的聊天會話
        new_chat_response = requests.post(
            f'{api_base_url}/assistant/chat/create',
            headers=headers,
            json={}
        )
        
        if new_chat_response.status_code != 200:
            raise Exception(f"Failed to create chat: {new_chat_response.status_code}")
        
        # 取得聊天 ID
        chat_id = new_chat_response.json().get('data', {}).get('insertedId')
        
        if not chat_id:
            raise Exception("Failed to get chat ID from response")
        
        # 發送訊息到 Gemini API
        chat_data = {
            'q': message,
            'streaming': False
        }
        
        chat_response = requests.post(
            f'{api_base_url}/assistant/chat/{chat_id}',
            json=chat_data,
            headers=headers,
            stream=False
        )
        
        if chat_response.status_code == 200:
            try:
                # 解析回應
                reply = chat_response.text
                reply = reply.replace("data: ", "")
                reply = json.loads(reply).get("result", "抱歉，我無法回答這個問題。")
                return reply
            except json.JSONDecodeError:
                # 如果無法解析 JSON，回傳原始文字
                return chat_response.text
            except Exception as e:
                return f"解析回應時發生錯誤：{str(e)}"
        else:
            raise Exception(f"API request failed with status: {chat_response.status_code}")
            
    except ValueError as ve:
        # 配置錯誤，回傳 mock 回應
        return f"配置錯誤，使用 mock 回應 - 您說：「{message}」"
    except Exception as e:
        # 其他錯誤，回傳 mock 回應
        return f"API 呼叫失敗，使用 mock 回應 - 您說：「{message}」（錯誤：{str(e)}）"
    
def call_openrouter_api(message: str) -> str:
    """
    呼叫 OpenRouter API 取得 ChatBot 回覆

    Args:
        message: 使用者輸入的訊息
    Returns:
        str: ChatBot 的回覆內容
    """
    try:
        # 驗證 OpenRouter API 配置
        Config.validate_openrouter()
        API_KEY = Config.OPENROUTER_API_KEY
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        }
        data=json.dumps({
            "model": "meta-llama/llama-3.1-405b-instruct:free",
            "messages": [{
                "role": "user",
                "content": f"{message}"
            }],
        })
        response = requests.post(url, headers=headers, data=data)
        print("Status Code:", response.status_code)
        if response.status_code != 200:
            raise Exception(f"Error: {response.status_code} - {response.text}")
        print(json.dumps(response.json(), indent=2))

        # 解析回應
        try:
            reply = response.json().get("choices", [{}])[0].get("message", {}).get("content", "抱歉，我無法回答這個問題。")
            return reply
        except (json.JSONDecodeError, KeyError):
            return "抱歉，我無法解析回應。請稍後再試。"
        except Exception as e:
            return f"發生錯誤: {str(e)}"

    except ValueError as ve:
        return f"配置錯誤: {str(ve)}"
    except requests.RequestException as re:
        return f"網絡請求錯誤: {str(re)}"
    except Exception as e:
        return f"發生錯誤: {str(e)}"

# MARK: Create guest user endpoint
@router.post("/create-guest-user")
async def create_guest_user():
    """
    建立訪客使用者並產生 GetStream chat token
    
    Returns:
        JSON: 包含 user_id 和 token
    """
    try:
        # 驗證配置
        Config.validate()
        
        # 確保 API key 和 secret 存在
        api_key = Config.STREAM_API_KEY
        api_secret = Config.STREAM_API_SECRET
        
        if not api_key or not api_secret:
            raise ValueError("GetStream API credentials are not properly configured")
        
        # 產生唯一的 guest user ID
        user_id = generate_guest_user_id()
        
        # 初始化 GetStream client
        client = stream_chat.StreamChat(
            api_key=api_key,
            api_secret=api_secret
        )
        
        # 建立或更新使用者
        client.update_user({
            "id": user_id,
            "name": f"Guest {user_id.split('-')[1]}",
            "role": "user"
        })
        
        # 產生 token
        token = client.create_token(user_id)
        
        return JSONResponse(
            status_code=200,
            content={
                "user_id": user_id,
                "token": token
            }
        )
        
    except ValueError as ve:
        # 配置錯誤
        raise HTTPException(
            status_code=500,
            detail=f"Configuration error: {str(ve)}"
        )
    except Exception as e:
        # 其他錯誤
        raise HTTPException(
            status_code=500,
            detail=f"Error creating guest user: {str(e)}"
        )

# MARK: Create chat channel endpoint
@router.post("/create-chat-channel")
async def create_chat_channel(request: CreateChannelRequest):
    """
    建立一對一聊天頻道，包含使用者和聊天機器人
    
    Args:
        request: 包含 user_id 的請求
    
    Returns:
        JSON: 包含 channel_id 和 members
    """
    try:
        # 驗證配置
        Config.validate()
        
        # 確保 API key 和 secret 存在
        api_key = Config.STREAM_API_KEY
        api_secret = Config.STREAM_API_SECRET
        
        if not api_key or not api_secret:
            raise ValueError("GetStream API credentials are not properly configured")
        
        # 檢查 user_id 是否提供
        if not request.user_id:
            raise ValueError("user_id is required")
        
        # 初始化 GetStream client
        client = stream_chat.StreamChat(
            api_key=api_key,
            api_secret=api_secret
        )
        
        # 產生唯一的 channel ID
        channel_id = generate_channel_id(request.user_id)
        
        # 定義聊天機器人 user_id
        chatbot_user_id = "chatbot-system"
        
        # 確保聊天機器人使用者存在
        client.update_user({
            "id": chatbot_user_id,
            "name": "AI Assistant",
            "role": "admin"
        })
        
        # 建立頻道
        channel = client.channel(
            channel_type="messaging",
            channel_id=channel_id,
            data={
                "created_by_id": request.user_id,
                "members": [request.user_id, chatbot_user_id]
            }
        )
        
        # 建立頻道
        channel.create(request.user_id)
        
        # 準備回傳的成員列表
        members = [request.user_id, chatbot_user_id]
        
        return JSONResponse(
            status_code=200,
            content={
                "channel_id": channel_id,
                "members": members
            }
        )
        
    except ValueError as ve:
        # 配置或參數錯誤
        raise HTTPException(
            status_code=500,
            detail=f"Configuration/Parameter error: {str(ve)}"
        )
    except Exception as e:
        # 其他錯誤
        raise HTTPException(
            status_code=500,
            detail=f"Error creating chat channel: {str(e)}"
        )

# MARK: Send message endpoint
@router.post("/message")
async def send_message(request: MessageRequest):
    """
    發送訊息到聊天頻道並取得 ChatBot 回覆
    
    Args:
        request: 包含 channel_id, user_id, message 的請求
    
    Returns:
        JSON: 包含狀態、訊息 ID 和 bot 回覆
    """
    try:
        # 驗證配置
        Config.validate()
        
        # 確保 API key 和 secret 存在
        api_key = Config.STREAM_API_KEY
        api_secret = Config.STREAM_API_SECRET
        
        if not api_key or not api_secret:
            raise ValueError("GetStream API credentials are not properly configured")
        
        # 檢查必要欄位
        if not request.channel_id:
            raise ValueError("channel_id is required")
        if not request.user_id:
            raise ValueError("user_id is required")
        if not request.message:
            raise ValueError("message is required")
        
        # 初始化 GetStream client
        client = stream_chat.StreamChat(
            api_key=api_key,
            api_secret=api_secret
        )
        
        # 取得頻道
        channel = client.channel("messaging", request.channel_id)
        
        # 1. 發送使用者訊息
        user_message_response = channel.send_message({
            "text": request.message
        }, request.user_id)
        
        user_message_id = user_message_response["message"]["id"]
        
        # 2. 呼叫 LLM API 取得 ChatBot 回覆
        # bot_reply = call_llm_api(request.message) 

        # Call OpenRouter API to get ChatBot reply
        bot_reply = call_openrouter_api(request.message)
        
        # 3. 發送 ChatBot 回覆訊息
        chatbot_user_id = "chatbot-system"
        bot_message_response = channel.send_message({
            "text": bot_reply
        }, chatbot_user_id)
        
        bot_message_id = bot_message_response["message"]["id"]
        
        return JSONResponse(
            status_code=200,
            content={
                "status": "ok",
                "user_message_id": user_message_id,
                "bot_message_id": bot_message_id,
                "bot_reply": bot_reply
            }
        )
        
    except ValueError as ve:
        # 配置或參數錯誤
        raise HTTPException(
            status_code=500,
            detail=f"Configuration/Parameter error: {str(ve)}"
        )
    except Exception as e:
        # 其他錯誤
        raise HTTPException(
            status_code=500,
            detail=f"Error sending message: {str(e)}"
        )

# MARK: Exit chatroom endpoint
@router.post("/exit-chatroom")
async def exit_chatroom(request: ExitChatroomRequest):
    """
    刪除聊天頻道並結束對話
    
    Args:
        request: 包含 channel_id 的請求
    
    Returns:
        JSON: 包含狀態和已刪除的 channel_id
    """
    try:
        # 驗證配置
        Config.validate()
        
        # 確保 API key 和 secret 存在
        api_key = Config.STREAM_API_KEY
        api_secret = Config.STREAM_API_SECRET
        
        if not api_key or not api_secret:
            raise ValueError("GetStream API credentials are not properly configured")
        
        # 檢查必要欄位
        if not request.channel_id:
            raise ValueError("channel_id is required")
        
        # 初始化 GetStream client
        client = stream_chat.StreamChat(
            api_key=api_key,
            api_secret=api_secret
        )
        
        # 取得頻道並刪除
        channel = client.channel("messaging", request.channel_id)
        
        # 刪除頻道
        channel.delete()
        
        return JSONResponse(
            status_code=200,
            content={
                "status": "ok",
                "channel_id": request.channel_id
            }
        )
        
    except ValueError as ve:
        # 配置或參數錯誤
        raise HTTPException(
            status_code=500,
            detail=f"Configuration/Parameter error: {str(ve)}"
        )
    except Exception as e:
        # 其他錯誤（包括找不到 channel 等）
        raise HTTPException(
            status_code=500,
            detail=f"Error deleting chat channel: {str(e)}"
        )
