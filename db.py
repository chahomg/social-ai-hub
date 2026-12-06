import json
from datetime import datetime
import gspread
from google.oauth2.service_account import Credentials

BASE_AUTH = "https://www.googleapis" + ".com/auth/"
SCOPES = [
    BASE_AUTH + "spreadsheets",
    BASE_AUTH + "drive"
]

SHEET_NAME = "Social_AI_Database"

def _get_sheet_client(creds_dict=None, creds_path="service_account.json"):
    if creds_dict:
        fixed_dict = dict(creds_dict)
        if "private_key" in fixed_dict and isinstance(fixed_dict["private_key"], str):
            fixed_dict["private_key"] = fixed_dict["private_key"].replace("\\n", "\n")
        creds = Credentials.from_service_account_info(fixed_dict, scopes=SCOPES)
    else:
        creds = Credentials.from_service_account_file(creds_path, scopes=SCOPES)
    return gspread.authorize(creds)

def get_spreadsheet(creds_dict=None, creds_path="service_account.json"):
    client = _get_sheet_client(creds_dict, creds_path)
    return client.open(SHEET_NAME)

def init_db(creds_dict=None, creds_path="service_account.json"):
    sh = get_spreadsheet(creds_dict, creds_path)
    ws_m = sh.worksheet("missions")
    if not ws_m.row_values(1):
        ws_m.append_row(["id", "goal", "strategy_json", "status", "created_at"])
    ws_l = sh.worksheet("intel_logs")
    if not ws_l.row_values(1):
        ws_l.append_row(["id", "mission_id", "platform", "post_url", "post_content", "ai_reply_draft", "collected_comments", "status"])

def save_mission(goal, strategy_json, creds_dict=None, creds_path="service_account.json"):
    sh = get_spreadsheet(creds_dict, creds_path)
    ws = sh.worksheet("missions")
    records = ws.get_all_records()
    for idx, row in enumerate(records, start=2):
        if row.get("status") == "active":
            ws.update_cell(idx, 4, "archived")
    new_id = len(records) + 1
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ws.append_row([new_id, goal, strategy_json, "active", now_str])
    return new_id

def get_active_mission(creds_dict=None, creds_path="service_account.json"):
    sh = get_spreadsheet(creds_dict, creds_path)
    ws = sh.worksheet("missions")
    records = ws.get_all_records()
    for row in reversed(records):
        if row.get("status") == "active":
            return (row["id"], row["goal"], row["strategy_json"], row["created_at"])
    return None

def add_intel_log(mission_id, platform, post_content, ai_reply_draft, collected_comments="", post_url="", status="draft", creds_dict=None, creds_path="service_account.json"):
    sh = get_spreadsheet(creds_dict, creds_path)
    ws = sh.worksheet("intel_logs")
    records = ws.get_all_records()
    new_id = len(records) + 1
    ws.append_row([new_id, mission_id, platform, post_url, post_content, ai_reply_draft, collected_comments, status])
    return new_id

def get_intel_logs(mission_id, creds_dict=None, creds_path="service_account.json"):
    sh = get_spreadsheet(creds_dict, creds_path)
    ws = sh.worksheet("intel_logs")
    records = ws.get_all_records()
    result = []
    for row in reversed(records):
        if str(row.get("mission_id")) == str(mission_id):
            result.append((
                row.get("id"),
                row.get("platform"),
                row.get("post_content"),
                row.get("ai_reply_draft"),
                row.get("collected_comments"),
                1 if row.get("status") == "sent" else 0,
                row.get("post_url", "")
            ))
    return result
