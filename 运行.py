import json
import requests
from yunhuSDK import Message, Start, jsonify
import re
import random
import time
from typing import Dict, List, Tuple, Set, Any, Optional
import traceback

import env
import yunhuse
import tool
sendyh=yunhuse.sendyh

# 加载配置文件zN20.json
def load_config(filename):
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        print(f"Failed to decode {filename}")
        return {}

groupset = load_config("groupset.json")
url = load_config("url.json")

class BotConfig:
    def __init__(self):
        self.groupset = groupset
        self.controlcenter = {
            'controlgroup':['908763942','934215405']
        }
        self.url=url#{
        #    'user':{'type':'token'/'url','data':'...'}
        #}
        self.percent = re.compile(r'[%]{3,7}')
        self.vote = []

    def save_groupset(self):
        with open("groupset.json", "w", encoding="utf-8") as f:
            json.dump(self.groupset, f, ensure_ascii=False, indent=4)
    def save_urlset(self):
        with open("url.json", "w", encoding="utf-8") as f:
            json.dump(self.groupset, f, ensure_ascii=False, indent=4)
# 初始化配置
config = BotConfig()

def _detect_ANY(group,sayer,sayco,saymode):
    # 提取消息内容
    if saymode == 'image' and 'imageName' in sayco:
        say = sayco['imageName']
    elif saymode == 'video' and 'videoUrl' in sayco:
        say = sayco['videoUrl']
    elif saymode == 'post':
        say = sayco.get('text', '')
    elif 'text' in sayco:
        say = sayco['text']
    else:
        say = str(sayco) if sayco else ""
    
    
    group_config = config.groupset.get(group, {})
    if saymode in ['text','markdown','html','post','form'] and 'blackword' in group_config:
        blackwords = group_config['blackword'].split()
        for word in blackwords:
            # 构建正则表达式
            if any(c in word for c in "[.$({+^*?"):
                pattern = word
            else:
                pattern = f'.*{word}.*'
            
            if re.search(pattern, say):
                return False, f'用户命中群违规词{pattern}'
    
    return True,

def _handle_deletion(group, say ,sayMD5, sayer, sayerwho, reason):
    print('detele',group, sayMD5, sayer, sayerwho)
    yunhuse.delete_say(sayMD5, group, "group")
    reply=config.groupset.get(group,{}).get('blackre','已自动拦截违规消息（默认拦截提示）')
    if reply:
        sendyh(reply.strip(), group, 'group')

def _get_probability_result(percent_str: str) -> bool:
    try:
        percent = float(percent_str)
        if percent <= 0:
            return False
        if percent >= 1:
            return True
        percent = max(0.0, min(1.0, percent))
        return random.random() < percent
    except (ValueError, TypeError):
        return False

def _ask_url_dlt_post(baseurl,postid):
    pass
    
def _dlt_post(token,postid):
    pass

def _dlt_people(baseurl,groupid,errorusr,amount):
    pass

def _ask_url_dlt_people(baseurl,groupid,errorusr,amount):
    pass

def normal(data):
    group = data["chat"]["chatId"]
    grouptype = data["chat"]["chatType"]
    sayer = data["sender"]["senderId"]
    sayernb = data['sender'].get("senderUserLevel", "")
    sayerwho = data["sender"]["senderNickname"]
    sayco = data["message"].get("content", {})
    sayMD5 = data["message"]["msgId"]
    saymode = data['message']['contentType']
    sayBYsayMD5 = data["message"].get('parentId', '')
    commandid = data["message"].get('commandId', '0')  # 默认为 '0'
    if_user = grouptype in {'bot', 'user'}

    # 拦截
    if not if_user:#群内
        cansay = _detect_ANY(group,sayer,sayco,saymode)
        if not cansay[0]:
            _handle_deletion(group, sayco.get('text',str(sayco)), sayMD5, sayer, sayerwho ,cansay[1])
    # 消息处理
    if saymode == 'post':
        return
    say = sayco.get('text','')
    if if_user:
        if say.startswith('/'):
            config.url[sayer]={'type':'url','data':say[1:]}
        elif say.startswith('|'):
            config.url[sayer]={'type':'token','data':say[1:]}
    else:
        if group in config.controlcenter['controlgroup']:# 联防处理
            if commandid==2262 and saymode=='form':
                useid=sayco.get('formJson',{}).get('xcyrif',None)
                postid=sayco.get('formJson',{}).get('ijsgyf',None)
                if useid and useid in config.url:
                    useurls=config.url[useid]
                else:
                    useurls=config.url['7384288']
                if useurls['type']=='url':
                    _ask_url_dlt_post(useurls['data'],postid)
                else:
                    _dlt_post(useurls['data'],postid)
            elif commandid==2263 and saymode=='form':
                useid=sayco.get('formJson',{}).get('duvzuj',None)
                groupid=sayco.get('formJson',{}).get('xpvxxj',None)
                errorusr=sayco.get('formJson',{}).get('yprepy',None)
                amount=float(sayco.get('formJson',{}).get('pxopzt',None))
                if useid and useid in config.url:
                    useurls=config.url[useid]
                else:
                    useurls=config.url['7384288']
                if useurls['type']=='url':
                    _ask_url_dlt_people(useurls['data'],groupid,errorusr,amount)
                else:
                    _dlt_people(useurls['data'],groupid,errorusr,amount)

@Message.Normal
def handle_normal_message(data):
    print(data)
    normal(data)

@Message.Command
def handle_command_message(data):
    print(data)
    normal(data)

@Message.BotSettings
def handle_bot_settings(data):
    print('Message.BotSettings===', data)
    group = data["groupId"]
    setting = json.loads(data["settingJson"])
    board=setting['aaaaaa']['value']
    yunhuse.setting_board(board,group,'admin')

    # 更新配置
    config.groupset[group] = {
        'board': board,
        'seid':setting['bbbbbb']['selectIndex'],
        "percent": setting['cccccc']['value'],
        "joinin": setting['dddddd']['value'],
        'blackword': setting['eeeeee']['value'],
        'blackre': setting['ffffff']['value']
    }
    config.save_groupset()

@Message.GroupJoin
def handle_group_join(data):
    print("Message.GroupJoin===", data)
    who = data["nickname"]
    uid = data["userId"]
    group = data["chatId"]
    url = data['avatarUrl']
    if group in config.groupset:
        seid = config.groupset[group].get('seid',0)
        percent = config.groupset[group].get('percent')
        if seid==0 and any(i in who for i in '0123456789'):
            return
        elif seid==1 and who.startswith('用户'):
            return
        elif _get_probability_result(percent):
            joinsay = config.groupset[group].get("joinin", '')
            if joinsay != '':
                if config.percent.search(joinsay):
                    replys = config.percent.split(joinsay)
                    replys = [reply for reply in replys if reply]
                    joinsay = random.choice(replys)
                joinsay = joinsay.replace("{name}", who)
                sendyh(joinsay.strip(), group, "group")

@Message.ButtonReportInline
def handle_button(data):
    print("Message.ButtonReportInline===", data)

@Message.API
def handle_api(data):
    api=data['header'].get('api','')
    getdata=data['data']
    if api == 'groupset':
        pass
    return jsonify({"code": -1,'information':'error_happened','return':None,"requested_api": api})

if __name__ == "__main__":
    Start(host="0.0.0.0", port=8501, debug=True)