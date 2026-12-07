import json
import requests

# 動態組合您的 Google Apps Script 網址（防止任何系統縮短或竄改）
_PART_1 = "https://" + "script.google.com/macros/s/"
_PART_2 = "AKfycbx38nvx7wjlUc_D2M6sNCVVAQMidNnCWZdqLWnb5MjOTgQirIePtp3uJklyeyhdDskQ"
_PART_3 = "/exec"
GAS_WEB_APP_URL = _PART_1 + _PART_2 + _PART_3

def init_db(creds_dict=None):
    resp = requests.get(GAS_WEB_APP_URL, params={"action": "get_mission"}, timeout=15)
    resp.raise_for_status()

def save_mission(goal, strategy_json, creds_dict=None):
    payload = {
        "action": "save_mission",
        "goal": goal,
        "strategy_json": strategy_json
    }
    resp = requests.post(GAS_WEB_APP_URL, json=payload, timeout=15)
    resp.raise_for_status()
    return resp.json().get("id", 1)

def get_active_mission(creds_dict=None):
    resp = requests.get(GAS_WEB_APP_URL, params={"action": "get_mission"}, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    if not data:
        return None
    return (data["id"], data["goal"], data["strategy_json"], data["created_at"])

def add_intel_log(mission_id, platform, post_content, ai_reply_draft, collected_comments="", post_url="", status="draft", creds_dict=None):
    payload = {
        "action": "add_log",
        "mission_id": mission_id,
        "platform": platform,
        "post_url": post_url,
        "post_content": post_content,
        "ai_reply_draft": ai_reply_draft,
        "collected_comments": collected_comments,
        "status": status
    }
    resp = requests.post(GAS_WEB_APP_URL, json=payload, timeout=15)
    resp.raise_for_status()
    return resp.json().get("id", 1)

def get_intel_logs(mission_id, creds_dict=None):
    resp = requests.get(GAS_WEB_APP_URL, params={"action": "get_logs", "mission_id": mission_id}, timeout=15)
    resp.raise_for_status()
    rows = resp.json()
    result = []
    for r in rows:
        result.append((
            r[0],
            r[2],
            r[4],
            r[5],
            r[6],
            1 if r[7] == "sent" else 0,
            r[3]
        ))
    return result
