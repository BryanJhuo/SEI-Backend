import requests
import json

def get_headers(token, project):
    return {
        'Authorization': 'Bearer {0}'.format(token),
        'x-application-tenant': project
    }

def example():
    api_base_url = "https://workshop.cloud.geminidata.com/api/portal/api10"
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
        url = "https://workshop.cloud.geminidata.com/api/portal/api10"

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

        print("=== Response Status Code {} ===".format(response.status_code))
        if response.status_code != 200:
            raise Exception(f"Error: {response.status_code} - {response.text}")

        chat_id = response.json().get('data', [])[0].get('_id')

        if not chat_id:
            raise Exception("Chat ID not found in response")
        print("=== Chat ID (First Chat) {} ===".format(chat_id))
    
    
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

        print("Response Status Code:", chat_response.status_code)
        if chat_response.status_code != 200:
            raise Exception(f"Error: {chat_response.status_code} - {chat_response.text}")
        
        try:
            result = chat_response.text
            result = result.replace("data: ", "")
            result = json.loads(result).get("result", "NO ANSWER!")
            return result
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
    message = "我想知道有關 Azithral 500 服用的副作用、製造廠商以及服用的應注意事項。"
    response = call_llm_api(message)
    print("LLM API Response:", response)
    