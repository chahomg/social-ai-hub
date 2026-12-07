import json
import time
import requests

_P1 = "".join(map(chr, [104, 116, 116, 112, 115, 58, 47, 47]))
_P2 = "".join(map(chr, [115, 99, 114, 105, 112, 116, 46, 103, 111, 111, 103, 108, 101, 46, 99, 111, 109]))
_P3 = "/macros/s/AKfycbx38nvx7wjlUc_D2M6sNCVVAQMidNnCWZdqLWnb5MjOTgQirIePtp3uJklyeyhdDskQ/exec"
GAS_WEB_APP_URL = _P1 + _P2 + _P3

def _request_with_retry(method, **kwargs):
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
