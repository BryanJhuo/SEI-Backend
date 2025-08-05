import requests
import json

def get_headers(token, project):
    return {
        'Authorization': 'Bearer {0}'.format(token),
        'x-application-tenant': project
    }

def example():
    api_base_url = "https://cloud.geminidata.com/api/portal/api10"
    project_id = "<PROJECT_ID>"
    project_token = "<API_TOKEN>"
    headers = get_headers(project_token, project_id)
    response = requests.get('{0}/assistant/chat/list'.format(api_base_url), headers=headers)
    print('RESPONSE HEADERS:')
    print(json.dumps(dict(response.headers)))
    if response.status_code != 200:
      print(f'Error: {response.status_code} - {response.text}')
      return
    '''for chat in response.json().get('data', []):
      chatId = chat.get("_id")
      print(f'CHATID: {chat.get("_id")}: {chat.get("created")}')
    '''
    # create new chat
    newChat = requests.post('{0}/assistant/chat/create'.format(api_base_url), headers=headers, json={})
    if (newChat):
      # print(json.dumps(newChat.json()))
      chatId = newChat.json().get('data', {}).get("insertedId")
    # Or pick the first chat of the list
    # chatId = response.json().get('data', [])[0].get("_id")
    if chatId:
      data = { 'q': '我想知道有關 Azithral 500 服用的副作用、製造廠商以及服用的應注意事項。', 'streaming': False }
      print('REQUEST:')
      print(json.dumps(data))
      chatResponse = requests.post('{0}/assistant/chat/{1}'.format(api_base_url, chatId), json=data, headers=headers, stream=False)
      if chatResponse.status_code == 200:
        print('RESPONSE:')
        # get the result
        try:
          reply = chatResponse.text
          reply = reply.replace("data: ", "")
          reply = json.loads(reply).get("result", "NO ANSWER!")
        except Exception as e:
          print(e)
          reply = chatResponse.text
        if reply:
          print(reply)
      else:
        print(f'Error: {chatResponse.status_code}')
    return 

def call_llm_api(message: str) -> str:
    try:

        api_token = "<API_TOKEN>"
        project_id = "<PROJECT_ID>"
        url = "https://cloud.geminidata.com/api/portal/api10"
        
        headers = {
            'Authorization': f'Bearer {api_token}',
            'x-application-tenant': project_id,
        }
        print("=== Request Headers ===")
        print(json.dumps(headers))

        response = requests.get(
            '{0}/assistant/chat/list'.format(url), 
            headers=headers
        )
        print("=== Response Headers ===")
        print(json.dumps(dict(response.headers)))

        if response.status_code != 200:
            raise Exception(f"Error: {response.status_code} - {response.text}")

        chat_id = response.json().get('data', {}).get('insertedId')

        if not chat_id:
            raise Exception("Chat ID not found in response")
        
        data = {
            'q': f"{message}",
            'streaming': False,
        }
        print("=== Request Data ===")
        print(json.dumps(data))

        chat_response = requests.post(
            '{0}/assistant/chat/{1}'.format(url, chat_id),
            json=data,
            headers=headers,
            stream=False
        )

        if chat_response.status_code != 200:
            raise Exception(f"Error: {chat_response.status_code} - {chat_response.text}")
        
        try:
            reply = chat_response.text
            reply = reply.replace("data: ", "")
            reply = json.loads(reply).get("result", "抱歉，我無法回答這個問題。")
            return reply
        except json.JSONDecodeError:
            return "抱歉，我無法解析回應。請稍後再試。"
        except Exception as e:
            return f"發生錯誤: {str(e)}"
    
    except ValueError as ve:
        return f"配置錯誤: {str(ve)}"
    
    except requests.RequestException as re:
        return f"網絡請求錯誤: {str(re)}"
    
    except Exception as e:
        return f"發生未知錯誤: {str(e)}"

def call_openrouter_api(message: str) -> str:
    """
    Call the OpenRouter API with the given message.
    """
    API_KEY = "<API_KEY>"
    try:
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
        print("Status Code:", response.status_code )
        if response.status_code != 200:
            raise Exception(f"Error: {response.status_code} - {response.text}")

    except ValueError as ve:
        return f"配置錯誤: {str(ve)}"
    except requests.RequestException as re:
        return f"網絡請求錯誤: {str(re)}"
    except Exception as e:
        return f"發生未知錯誤: {str(e)}"
    return response.json()

# Test the function
if __name__ == "__main__":
    # message = "我想知道有關 Azithral 500 服用的副作用、製造廠商以及服用的應注意事項。"
    # response = call_llm_api(message)
    # print("LLM API Response:", response)
    example()
    # response = call_openrouter_api("你知道 Captain America 嗎？（用繁體中文回答我）")
    # print("OpenRouter API Response:", response)

'''
curl -X 'POST' \
  'https://demo.geminidata.com/api/portal/api10/assistant/chat/688b2246461adc40af2e4fa2' \
  -H 'accept: */*' \
  -H 'Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6IjY4OTBkMDc0MTU3ZDA2MDAyYmRmMzIwMCIsImlzQVBJIjp0cnVlLCJnX3VpZCI6IjY4NzBhOGI4MTU3ZDA2MDAyYmQ0M2E3YSIsImdfYWRtaW4iOmZhbHNlLCJnX2RlbW9hZG1pbiI6ZmFsc2UsImdfYWNjb3VudGFkbWluIjpmYWxzZSwiZ190aWQiOiI2ODcwYmVkNTE1N2QwNjAwMmJkNTRiOGI6b3duZXIiLCJnX3RpZF9wZXJtaXNzaW9uIjpbIm1ldGE6dXBkYXRlIiwibWV0YTpkZWxldGUiLCJzb3VyY2U6cmVhZCIsInNvdXJjZTp1cGRhdGUiLCJzb3VyY2U6ZGVsZXRlIiwiZ3JhcGg6cmVhZCIsImdyYXBoOnVwZGF0ZSIsImdyYXBoOmRlbGV0ZSIsImdyYXBoOmV4cGxvcmUiLCJncmFwaDpleHBvcnQiLCJjYW52YXM6YW5ub3RhdGUiLCJjYW52YXM6cGVyc29uYWxpemUiLCJkYXNoYm9hcmQ6cmVhZCIsImRhc2hib2FyZDp1cGRhdGUiLCJjYW52YXM6c2hhcGUiXSwiZ190aWRfcGFyc2VyX3NvdXJjZSI6ImFueSxhbHQiLCJnX3RpZF9mZWF0dXJlX2FkZF9vbnMiOlsiYXNzaXN0YW50Iiwib3BlbmFwaSJdLCJnX2F2YXRhciI6IjAyIiwiaXNzIjoiaHR0cHM6Ly93b3Jrc2hvcC5jbG91ZC5nZW1pbmlkYXRhLmNvbSIsInN1YiI6IjY4NzBhOGI4MTU3ZDA2MDAyYmQ0M2E3YSIsImF1ZCI6Imh0dHBzOi8vd29ya3Nob3AuY2xvdWQuZ2VtaW5pZGF0YS5jb20iLCJleHAiOjE3NTUxODUwMTIsImlhdCI6MTc1NDMyMTAxMywibmlja25hbWUiOiJicnlhbmpodW9Ac3lzdGV4LmNvbSIsImVtYWlsIjoiYnJ5YW5qaHVvQHN5c3RleC5jb20iLCJlbWFpbF92ZXJpZmllZCI6ZmFsc2V9.6fz1T_8pcqXNTfIDz7druv_Pj5E69ku09GjCjIIIlHM' \
  -H 'x-application-tenant: 6870bed5157d06002bd54b8b' \
  -H 'Content-Type: application/json' \
  -d '{
  "q": "我想知道有關 Azithral 500 服用的副作用、製造廠商以及服用的應注意事項。",
  "streaming": false
}'
'''