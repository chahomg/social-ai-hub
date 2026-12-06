import json
from datetime import datetime
import gspread

SHEET_NAME = "Social_AI_Database"

def _get_sheet_client(creds_dict=None, creds_path="service_account.json"):
    if creds_dict:
        fixed_dict = dict(creds_dict)
        if "private_key" in fixed_dict and isinstance(fixed_dict["private_key"], str):
            fixed_dict["private_key"] = fixed_dict["private_key"].replace("\\n", "\n")
        # 直接使用 gspread 內建預設授權，徹底避開任何 SCOPES 網址錯誤
        return gspread.service_account_from_dict(fixed_dict)
    else:
        return gspread.service_account(filename=creds_path)

def get_spreadsheet(creds_dict=None, creds_path="service_account.json"):
    client = _get_sheet_client(creds_dict, creds_path)
    try:
        return client.open(SHEET_NAME)
    except gspread.SpreadsheetNotFound:
        return client.create(SHEET_NAME)

def _get_or_create_worksheet(sh, title, headers):
    try:
        ws = sh.worksheet(title)
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet(title=title, rows="1000", cols="20")
    first_row = ws.row_values(1)
    if not first_row:
        ws.append_row(headers)
    return ws

def init_db(creds_dict=None, creds_path="service_account.json"):
    sh = get_spreadsheet(creds_dict, creds_path)
    _get_or_create_worksheet(sh, "missions", ["id", "goal", "strategy_json", "status", "created_at"])
    _get_or_create_worksheet(sh, "intel_logs", ["id", "mission_id", "platform", "post_url", "post_content", "ai_reply_draft", "collected_comments", "status"])

def save_mission(goal, strategy_json, creds_dict=None, creds_path="service_account.json"):
    sh = get_spreadsheet(creds_dict, creds_path)
    ws = _get_or_create_worksheet(sh, "missions", ["id", "goal", "strategy_json", "status", "created_at"])
    records = ws.get_all_records()
    for idx, row in enumerate(records, start=2):
        if str(row.get("status", "")).strip() == "active":
            ws.update_cell(idx, 4, "archived")
    new_id = len(records) + 1
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ws.append_row([new_id, goal, strategy_json, "active", now_str])
    return new_id

def get_active_mission(creds_dict=None, creds_path="service_account.json"):
    sh = get_spreadsheet(creds_dict, creds_path)
    ws = _get_or_create_worksheet(sh, "missions", ["id", "goal", "strategy_json", "status", "created_at"])
    records = ws.get_all_records()
    for row in reversed(records):
        if str(row.get("status", "")).strip() == "active":
            return (row.get("id", 1), row.get("goal", ""), row.get("strategy_json", "{}"), row.get("created_at", ""))
    return None

def add_intel_log(mission_id, platform, post_content, ai_reply_draft, collected_comments="", post_url="", status="draft", creds_dict=None, creds_path="service_account.json"):
    sh = get_spreadsheet(creds_dict, creds_path)
    ws = _get_or_create_worksheet(sh, "intel_logs", ["id", "mission_id", "platform", "post_url", "post_content", "ai_reply_draft", "collected_comments", "status"])
    records = ws.get_all_records()
    new_id = len(records) + 1
    ws.append_row([new_id, mission_id, platform, post_url, post_content, ai_reply_draft, collected_comments, status])
    return new_id

def get_intel_logs(mission_id, creds_dict=None, creds_path="service_account.json"):
    sh = get_spreadsheet(creds_dict, creds_path)
    ws = _get_or_create_worksheet(sh, "intel_logs", ["id", "mission_id", "platform", "post_url", "post_content", "ai_reply_draft", "collected_comments", "status"])
    records = ws.get_all_records()
    result = []
    for row in reversed(records):
        if str(row.get("mission_id", "")) == str(mission_id):
            result.append((
                row.get("id", 0),
                row.get("platform", ""),
                row.get("post_content", ""),
                row.get("ai_reply_draft", ""),
                row.get("collected_comments", ""),
                1 if str(row.get("status", "")) == "sent" else 0,
                row.get("post_url", "")
            ))
    return result
