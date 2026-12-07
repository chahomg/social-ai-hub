import json
import time
import requests

_PART_1 = "https://" + "https://google.com"
_PART_2 = "AKfycbx38nvx7wjlUc_D2M6sNCVVAQMidNnCWZdqLWnb5MjOTgQirIePtp3uJklyeyhdDskQ"
_PART_3 = "/exec"
GAS_WEB_APP_URL = _PART_1 + _PART_2 + _PART_3

def _request_with_retry(method, **kwargs):
    """內建 3 次自動重試與 45 秒長超時保護，徹底防止 Google 試算表冷啟動超時"""
    kwargs.setdefault("timeout", 45)
    last_err = None
    for attempt in range(3):
        try:
            if method == "GET":
                resp = requests.get(GAS_WEB_APP_URL, **kwargs)
            else:
                resp = requests.post(GAS_WEB_APP_URL, **kwargs)
            resp.raise_for_status()
            return resp
        except Exception as e:
            last_err = e
            time.sleep(2)
    raise last_err

def init_db(creds_dict=None):
    _request_with_retry("GET", params={"action": "get_mission"})

def save_mission(goal, strategy_json, creds_dict=None):
    payload = {
        "action": "save_mission",
        "goal": goal,
        "strategy_json": strategy_json
    }
    resp = _request_with_retry(
        "POST",
        data=json.dumps(payload),
        headers={"Content-Type": "text/plain"},
        allow_redirects=True
    )
    return resp.json().get("id", 1)

def get_active_mission(creds_dict=None):
    resp = _request_with_retry("GET", params={"action": "get_mission"})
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
    resp = _request_with_retry(
        "POST",
        data=json.dumps(payload),
        headers={"Content-Type": "text/plain"},
        allow_redirects=True
    )
    return resp.json().get("id", 1)

def get_intel_logs(mission_id, creds_dict=None):
    resp = _request_with_retry("GET", params={"action": "get_logs", "mission_id": mission_id})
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
