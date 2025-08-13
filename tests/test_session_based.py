#!/usr/bin/env python3
"""
セッションベースでHRBP AI Agentをテスト
"""

from deploy_config import initialize_vertexai
from vertexai import agent_engines
import time

# Vertex AI初期化
initialize_vertexai()

AGENT_ID = "1282699061056503808"

try:
    print(f"HRBP Agent {AGENT_ID} をセッションベースでテスト...")
    
    # エージェント取得
    remote_app = agent_engines.get(AGENT_ID)
    
    # セッション作成
    print("セッション作成中...")
    session = remote_app.create_session(user_id="hrbp_session_test")
    session_id = session["id"]
    print(f"✅ セッション作成完了: {session_id}")
    
    # ストリーミングクエリでテスト
    query = "こんにちは"
    print(f"\n📤 クエリ送信: '{query}'")
    print("📥 応答待機中...")
    
    event_count = 0
    start_time = time.time()
    
    for event in remote_app.stream_query(
        user_id="hrbp_session_test",
        session_id=session_id,
        message=query
    ):
        event_count += 1
        print(f"📨 Event {event_count}: {event}")
        
        # 10秒またはイベント10個で打ち切り
        if event_count >= 10 or (time.time() - start_time) > 10:
            print("⏱️ タイムアウトまたは最大イベント数到達")
            break
    
    if event_count == 0:
        print("⚠️ イベントが1つも返されませんでした")
        
    # 2番目のクエリもテスト
    print(f"\n📤 2番目のクエリ: '開発部で頭の良い人を探しています'")
    
    event_count2 = 0
    for event in remote_app.stream_query(
        user_id="hrbp_session_test",
        session_id=session_id,
        message="開発部で頭の良い人を探しています"
    ):
        event_count2 += 1
        print(f"📨 HRBP Event {event_count2}: {event}")
        
        if event_count2 >= 5:  # 5個まで
            break

except Exception as e:
    print(f"❌ エラー: {e}")
    import traceback
    traceback.print_exc()