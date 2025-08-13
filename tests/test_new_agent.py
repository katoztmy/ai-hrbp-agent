#!/usr/bin/env python3
"""
新しいエージェントをテスト
"""

from deploy_config import initialize_vertexai
from vertexai import agent_engines

# Vertex AI初期化
initialize_vertexai()

# 新しいエージェントID (デプロイログから取得)
NEW_AGENT_ID = "8319573478822903808"

try:
    # 新しいエージェントに接続
    print(f"新しいAgent Engine {NEW_AGENT_ID} に接続中...")
    remote_app = agent_engines.get(NEW_AGENT_ID)
    
    # セッション作成
    print("セッションを作成中...")
    remote_session = remote_app.create_session(user_id="test_user_new")
    print(f"セッション作成完了: {remote_session['id']}")

    # 挨拶テスト
    print("\n挨拶テスト:")
    events = list(remote_app.stream_query(
        user_id="test_user_new",
        session_id=remote_session["id"],
        message="こんにちは",
    ))
    
    print(f"受信したイベント数: {len(events)}")
    for i, event in enumerate(events):
        print(f"Event {i}: {event}")
        
    if events:
        print("\n--- 成功: エージェントから応答を受信しました！ ---")
        
        # HRBPクエリテスト
        print("\nHRBPクエリテスト:")
        events2 = list(remote_app.stream_query(
            user_id="test_user_new",
            session_id=remote_session["id"],
            message="開発部で頭の良い人を探しています",
        ))
        
        print(f"HRBP応答イベント数: {len(events2)}")
        for i, event in enumerate(events2):
            print(f"HRBP Event {i}: {event}")

except Exception as e:
    print(f"エラー: {e}")
    import traceback
    traceback.print_exc()