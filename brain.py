import os
import json
from google import genai
from google.genai import types

def get_client(api_key):
    return genai.Client(api_key=api_key.strip())

def _get_available_models(client):
    """自動向您的 API Key 查詢目前帳號真正可用的最新生成模型清單"""
    preferred = [
        "gemini-2.5-flash",
        "gemini-3.5-flash",
        "gemini-3.5-flash-lite",
        "gemini-3-flash-preview",
        "gemini-2.5-pro"
    ]
    available = []
    try:
        for m in client.models.list():
            name = m.name.replace("models/", "")
            methods = getattr(m, "supported_generation_methods", []) or []
            if "generateContent" in methods or "flash" in name or "pro" in name:
                if "embedding" not in name and "imagen" not in name and "veo" not in name:
                    available.append(name)
    except Exception:
        return preferred

    ordered = [m for m in preferred if m in available]
    for m in available:
        if m not in ordered:
            ordered.append(m)
    return ordered if ordered else preferred

def _generate_with_fallback(client, prompt, config):
    models_to_try = _get_available_models(client)
    last_error = None
    for model_name in models_to_try:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=config
            )
            if response and response.text:
                return response.text
        except Exception as e:
            last_error = f"[{model_name}] {str(e)}"
            continue
    raise RuntimeError(f"所有可用模型皆呼叫失敗，詳細原因：{last_error}")

def generate_strategy(api_key: str, goal: str) -> str:
    client = get_client(api_key)
    prompt = f"""
    你是一位頂尖的台灣社群行銷與商業情報分析專家。
    使用者下達了以下商業情報收集與需求引導目標：
    「{goal}」

    請為此目標設計一套完整的三平台（Facebook、Instagram、Threads）自動化小號角色扮演與情報收集策略。
    請嚴格以 JSON 格式輸出，包含以下欄位（全數使用繁體中文，語氣貼近台灣真實社群用戶）：
    {{
        "persona": "小號人設描述（年齡、職業、痛點背景、說話風格）",
        "keywords": ["搜尋關鍵字1", "搜尋關鍵字2", "搜尋關鍵字3", "搜尋關鍵字4"],
        "platforms": {{
            "Threads": {{
                "target": "Threads 尋找的貼文類型",
                "tone": "台灣脆友語氣設定（簡短、口語、不用全形標點）",
                "hook_questions": ["引發需求的自然提問1", "引發需求的自然提問2"]
            }},
            "Facebook": {{
                "target": "FB 社團或貼文類型",
                "tone": "虛心請教的新手語氣",
                "hook_questions": ["收集規格與預算的提問1", "收集規格與預算的提問2"]
            }},
            "Instagram": {{
                "target": "IG 標籤與貼文類型",
                "tone": "注重美感與居家環境的同好語氣",
                "hook_questions": ["詢問環境維持與外觀需求的提問1", "提問2"]
            }}
        }},
        "action_rules": ["執行細則1", "執行細則2", "執行細則3"]
    }}
    """
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        temperature=0.7
    )
    raw_text = _generate_with_fallback(client, prompt, config).strip()
    if raw_text.startswith("```json"):
        raw_text = raw_text[7:]
    if raw_text.startswith("```"):
        raw_text = raw_text[3:]
    if raw_text.endswith("```"):
        raw_text = raw_text[:-3]
    return raw_text.strip()

def generate_roleplay_reply(api_key: str, platform: str, strategy_json: str, post_content: str) -> str:
    client = get_client(api_key)
    prompt = f"""
    你現在正在扮演以下人設進行社群互動：
    {strategy_json}

    目標平台：{platform}
    你剛滑到這篇貼文內容：「{post_content}」

    請寫出一則要留在此貼文底下的留言。
    規則：
    1. 先針對貼文內容給予真誠、具體的讚美或共鳴。
    2. 順勢帶出你的痛點，並提出一個能引發原PO或其他網友討論商業需求的開放式問題。
    3. 絕對不能像廣告或機器人，嚴禁推銷產品。
    4. 如果是 Threads，字數請控制在 50 字以內，口語化且可用空格代替標點符號。
    5. 直接輸出留言文字即可，不要有任何多餘解釋。
    """
    config = types.GenerateContentConfig(temperature=0.8)
    return _generate_with_fallback(client, prompt, config).strip()

def analyze_business_intel(api_key: str, goal: str, logs_data: list) -> str:
    client = get_client(api_key)
    formatted_logs = "\n".join([
        f"- [{row[1]}] 原文: {row[2]} | 我方提問: {row[3]} | 收集到網友回覆: {row[4]}"
        for row in logs_data if row[4]
    ])
    
    if not formatted_logs:
        return "目前尚未收集到足夠的網友回覆數據，請先執行互動收集或輸入測試資料。"

    prompt = f"""
    原始商業目標：{goal}
    
    以下是近期在社群平台上收集到的真實互動與網友回覆紀錄：
    {formatted_logs}

    請產出一份給決策者看的《每日商業情報與需求推演戰報》（使用 Markdown 格式，適合手機閱讀）：
    1. **核心痛點歸納**（網友最常抱怨或困擾的問題排行）
    2. **潛在商業需求與規格推演**（消費者真正願意掏錢買單的功能、價格帶或外觀偏好）
    3. **各平台反應對比**（FB / IG / Threads 哪裡討論最熱烈、含金量最高）
    4. **下一步 AI 策略修正建議**（建議機器人接下來該調整什麼提問方向或關鍵字）
    """
    config = types.GenerateContentConfig(temperature=0.4)
    return _generate_with_fallback(client, prompt, config)
