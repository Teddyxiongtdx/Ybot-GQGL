import requests
import json
import env
import re

def delete_say(msgId,chatId,chatType):
    Webhook = 'https://chat-go.jwzhd.com/open-apis/v1/bot/recall?token='
    api_url = Webhook + env.token
    headers = {"Content-Type": "application/json; charset=utf-8", }
    data = {
        "msgId": msgId,
        "chatId": chatId,
        "chatType": chatType
    }
    response = requests.post(api_url, headers=headers, data=json.dumps(data))
    return json.loads(response.text) 

def detect(s:str):
    # 定义占位符（确保原始文本中不会出现这些字符串）
    MULTILINE_CODE_PLACEHOLDER = "!@&MULTILINECODE&@!"
    INLINE_CODE_PLACEHOLDER = "!@&INLINECODE&@!"
    
    if '`' in s:
        backtick_count = s.count('`')
        if backtick_count % 2 != 0:
            return 'text'# 如果反引号数量是奇数，说明存在未闭合的行内代码，避免出错，直接返回 'text'
        
        # Step 1: 替换多行代码块（三个反引号或波浪线）
        multiline_code_pattern = r'(```|~~~).*?\1'
        cleaned = re.sub(multiline_code_pattern, MULTILINE_CODE_PLACEHOLDER, s, flags=re.DOTALL)
        
        # Step 2: 替换行内代码（单个反引号包裹）
        inline_code_pattern = r'`[^`]*`'
        cleaned = re.sub(inline_code_pattern, INLINE_CODE_PLACEHOLDER, cleaned)
        result_detect=detect(cleaned)
        if result_detect=='text':
            return 'markdown'
        else:
            return result_detect
    
    if '<' in s and '>' in s:
        s_label=s.split('<')[1].split('>')[0]
        if '"' in s_label: 
            s_label_prefix=s_label[:s_label.index('"')].strip()
            if s_label_prefix.endswith(' ') or s_label_prefix.endswith('='):
                pass
            else:
                return 'markdown'
        else:
            if not ' ' in s_label:
                if ':' in s_label or '.' in s_label:
                    return 'markdown'
                    

    # Step 3: 检测HTML标签
    html_tag_pattern = r'</?[a-zA-Z][a-zA-Z0-9]*(?:\s+[^>]*)?(\/?)>'
    if re.search(html_tag_pattern, s):
        return 'html'
    
    # Step 4: 检测Markdown特征（在非代码/非链接区域）
    markdown_patterns = [
        r'^\s*#{1,6}\s+.*',      # 标题
        r'^\s*>\s+',              # 引用块
        r'^\s*[-*+]\s+',          # 无序列表
        r'^\s*[-*+]\s+\[[ xX]\]',# 任务列表
        r'\*\*[^*]+\*\*',         # 加粗
        r'__[^_]+__',             # 加粗（替代语法）
        r'\*[^*]+\*',             # 斜体
        r'_[^_]+_',               # 斜体（替代语法）
        r'!\[[^\]]*\]\([^)]*\)',  # 图片
        r'\[[^\]]*\]\([^)]*\)',   # 链接
        r'\|\s*[^|]+\s*\|',       # 表格
        r'~~[^~]+~~',             # 删除线
        r'^\s*`{3,}\w*$',         # 代码块起始行
    ]
    
    for pattern in markdown_patterns:
        if re.search(pattern, s, flags=re.MULTILINE):
            return 'markdown'

    # Step 5: 默认返回文本类型
    return 'text'


def bysendyh(a,b,c,sayBYsayMD5):
    if a!='':
        d=detect(a)
        api_url = f"https://chat-go.jwzhd.com/open-apis/v1/bot/send?token={env.token}"
        payload = json.dumps({
            "recvId": str(b),
            "recvType": str(c),
            "contentType": d,
            "content": {
                "text": a
            },
            "parentId": sayBYsayMD5
        })
        headers = {
            'Content-Type': 'application/json'
        }
        
        response = requests.post(api_url, headers=headers, data=payload)
        data=json.loads(response.text)
        try:
            return data['data']['messageInfo']['msgId']
        except:
            return data


def sendyh(a,b,c):
    if a!='':
        d=detect(a)
        api_url = f"https://chat-go.jwzhd.com/open-apis/v1/bot/send?token={env.token}"
        payload = json.dumps({
            "recvId": str(b),
            "recvType": str(c),
            "contentType": d,
            "content": {
                "text": a
            }
        })
        headers = {
            'Content-Type': 'application/json'
        }
        
        response = requests.post(api_url, headers=headers, data=payload)
        data=json.loads(response.text)
        try:
            return data['data']['messageInfo']['msgId']
        except:
            return data
    
    
def setting_board(board,group,within):
    a=board
    b=group
    if within=='admin':
        tokento=env.token
    else:
        tokento=within
    if a!="":
        d=detect(a)
        api_url = f"https://chat-go.jwzhd.com/open-apis/v1/bot/board?token={tokento}"
        payload = json.dumps({
            "recvId": str(b),
            "recvType": 'group',
            "contentType": d,
            "content": a
        })
        headers = {
            'Content-Type': 'application/json; charset=utf-8'
        }
        response = requests.post(api_url, headers=headers, data=payload)
        return response
    else:
        api_url = f"https://chat-go.jwzhd.com/open-apis/v1/bot/board-dismiss?token={tokento}"
        payload = json.dumps({
            "recvId": str(b),
            "recvType": 'group'
        })
        headers = {
            'Content-Type': 'application/json; charset=utf-8'
        }
        response = requests.post(api_url, headers=headers, data=payload)
        return response

def change_message(msgId,recvId,recvType,contentType,content):
    api_url = f"https://chat-go.jwzhd.com/open-apis/v1/bot/edit?token={env.token}"
    payload = json.dumps({
        "msgId": msgId,
        "recvId": recvId,# 群id
        'recvType': recvType,# group?user?
        'contentType': contentType,# html?
        'content': {
            "text": content
        }
    })
    headers = {
        'Content-Type': 'application/json; charset=utf-8'
    }
    response = requests.post(api_url, headers=headers, data=payload)
    return response

def yunhulist(group_id, message_id=None, before=None, after=None):
    """通用的消息获取函数，符合API文档规范"""
    base_url = "https://chat-go.jwzhd.com/open-apis/v1/bot/messages"
    headers = {"Content-Type": "application/json; charset=utf-8"}
    
    params = {
        "token": env.token,
        "chat-id": group_id,
        "chat-type": "group"  # 当前只支持群聊
    }
    
    # 根据文档添加可选参数
    if message_id is not None:
        params["message-id"] = message_id
    if before is not None:
        params["before"] = before
    if after is not None:
        params["after"] = after
    
    try:
        response = requests.get(
            base_url,
            params=params,
            headers=headers,
            timeout=10
        )
        
        # 记录详细错误信息
        if response.status_code != 200:
            print(f"HTTP 错误({response.status_code}) for group {group_id}: {response.text}")
            return []
        
        data = response.json()
        if data.get("code") != 1:
            print(f"API 错误({data.get('code')}) for group {group_id}: {data.get('msg', '未知错误')}")
            return []
            
        # 返回消息列表和总数（根据文档规范）
        return data.get("data", {}).get("list", [])
    
    except requests.exceptions.RequestException as e:
        print(f"请求失败 for group {group_id}: {str(e)}")
        return []
    except Exception as e:
        print(f"处理消息时发生意外错误 for group {group_id}: {str(e)}")
        return []