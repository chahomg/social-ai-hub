import streamlit as st
import json
import db
import brain

st.set_page_config(page_title="社交AI 商業情報戰情室", page_icon="🤖", layout="centered")

creds_dict = dict(st.secrets["gcp_service_account"]) if "gcp_service_account" in st.secrets else None

try:
    db.init_db(creds_dict=creds_dict)
except Exception as e:
    st.error(f"⚠️ 無法連接 Google 試算表，請檢查 Secrets 設定與試算表共用權限：{str(e)}")
    st.stop()

with st.sidebar:
    st.header("⚙️ 系統設定")
    api_key = st.text_input("輸入 API Key", type="password")
    if api_key:
        st.success("✅ 金鑰已輸入")
    st.success("🟢 已連線 Google 試算表永久資料庫")

st.title("🤖 社交 AI 情報指揮中心")

active_mission = db.get_active_mission(creds_dict=creds_dict)

tab1, tab2, tab3 = st.tabs(["📊 每日戰報", "🎯 目標與策略", "💬 互動草稿與模擬"])

with tab1:
    if not active_mission:
        st.info("目前尚未設定商業目標，請先前往「🎯 目標與策略」下達指令！")
    else:
        m_id, goal, strategy_str, created_at = active_mission
        logs = db.get_intel_logs(m_id, creds_dict=creds_dict)
        
        st.subheader("📌 當前執行目標")
        st.info(goal)
        
        col1, col2, col3 = st.columns(3)
        col1.metric("已觸及貼文", f"{len(logs)} 篇")
        valid_replies = len([l for l in logs if l[4]])
        col2.metric("有效情報數", f"{valid_replies} 則")
        col3.metric("活躍平台", "FB/IG/Threads")
        
        st.divider()
        st.subheader("🧠 AI 商業需求推演分析")
        if st.button("🔄 立即生成最新分析報表", use_container_width=True, type="primary"):
            if not api_key:
                st.error("請先在左側選單輸入 API Key！")
            else:
                try:
                    with st.spinner("AI 正在分析所有收集到的網友回覆並推演商機..."):
                        report = brain.analyze_business_intel(api_key, goal, logs)
                        st.markdown(report)
                except Exception as e:
                    st.error(f"分析失敗：{str(e)}")

with tab2:
    st.subheader("🚀 下達新商業情報目標")
    new_goal = st.text_area(
        "請輸入明確的產品或市場調查目標：",
        value="針對台灣鹿角蕨玩家，收集他們對『環控系統（溫濕度、通風、自動噴霧）』的痛點、預算範圍與現有解決方案的評價，並適度引發對自動化環控的需求。",
        height=100
    )
    
    if st.button("✨ 生成三平台收集策略", use_container_width=True, type="primary"):
        if not api_key:
            st.error("請先在左側選單輸入 API Key！")
        else:
            try:
                with st.spinner("正在拆解受眾輪廓與設計 FB/IG/Threads 話術..."):
                    strategy_json = brain.generate_strategy(api_key, new_goal)
                    db.save_mission(new_goal, strategy_json, creds_dict=creds_dict)
                    st.success("策略已生成並永久存入 Google 試算表！")
                    st.rerun()
            except Exception as e:
                st.error(f"策略生成失敗：{str(e)}")

    if active_mission:
        st.divider()
        st.subheader("📋 當前執行策略細則")
        try:
            s_data = json.loads(active_mission[2])
            st.write(f"**🎭 AI 扮演人設：** {s_data.get('persona')}")
            st.write(f"**🔍 監控關鍵字：** `{', '.join(s_data.get('keywords', []))}`")
            
            for plat, p_info in s_data.get("platforms", {}).items():
                with st.expander(f"📱 {plat} 執行細則", expanded=True):
                    st.write(f"- **目標貼文**：{p_info.get('target')}")
                    st.write(f"- **語氣設定**：{p_info.get('tone')}")
                    st.write("- **引導提問庫**：")
                    for q in p_info.get("hook_questions", []):
                        st.write(f"  - *{q}*")
        except Exception as e:
            st.text(active_mission[2])

with tab3:
    st.subheader("🧪 測試 AI 角色扮演與情報收集")
    st.caption("爬蟲抓回來的草稿也會同步顯示在此處與您的 Google 試算表中。")
    
    if not active_mission:
        st.warning("請先在「目標與策略」建立目標。")
    else:
        m_id, goal, strategy_str, _ = active_mission
        with st.form("test_interaction"):
            plat = st.selectbox("選擇平台", ["Threads", "Facebook", "Instagram"])
            sample_post = st.text_area("貼上看到的網友貼文內容：", placeholder="例如：最近天氣好悶，陽台的亞猴葉子又黑了一塊，到底要怎麼控制濕度跟通風啊好崩潰...")
            sample_replies = st.text_area("（選填）模擬或貼上收集到的網友後續回覆：", placeholder="例如：網友A：我用小米溫濕度計配智能插座開風扇，大概花一千多。網友B：自動噴霧很容易把牆壁弄發黴，如果能偵測濕度再噴就好了。")
            submitted = st.form_submit_button("生成 AI 留言並存入情報庫", use_container_width=True)
            
            if submitted and sample_post:
                if not api_key:
                    st.error("請先在左側選單輸入 API Key！")
                else:
                    try:
                        with st.spinner("AI 正在思考最自然的回覆..."):
                            ai_reply = brain.generate_roleplay_reply(api_key, plat, strategy_str, sample_post)
                            db.add_intel_log(m_id, plat, sample_post, ai_reply, sample_replies, creds_dict=creds_dict)
                            st.success("已生成草稿並永久存入 Google 試算表！")
                            st.rerun()
                    except Exception as e:
                        st.error(f"生成回覆失敗：{str(e)}")

        st.divider()
        st.subheader("🗂️ 已收集的情報紀錄")
        logs = db.get_intel_logs(m_id, creds_dict=creds_dict)
        for log in logs:
            with st.container(border=True):
                st.caption(f"平台：**{log[1]}** | 編號：#{log[0]}")
                st.write(f"**原文：** {log[2]}")
                st.info(f"**🤖 AI 留言草稿：** {log[3]}")
                if log[4]:
                    st.success(f"**📥 收集到的網友回覆：** {log[4]}")
