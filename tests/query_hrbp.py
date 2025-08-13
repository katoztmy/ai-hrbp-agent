#!/usr/bin/env python3
"""
HRBP AI Agentに直接クエリ
"""

from deploy_config import initialize_vertexai
from vertexai import agent_engines

# Vertex AI初期化
initialize_vertexai()

# 新しいエージェントIDでテスト
NEW_AGENT_ID = "8319573478822903808"

try:
    print(f"HRBP Agent {NEW_AGENT_ID} にクエリ中...")
    
    # エージェント取得
    remote_app = agent_engines.get(NEW_AGENT_ID)
    
    # セッション作成
    print("セッション作成中...")
    session = remote_app.create_session(user_id="hrbp_test_user")
    session_id = session["id"]
    print(f"セッション作成完了: {session_id}")
    
    # HRBP関連のクエリをテスト
    test_queries = [
        "こんにちは",
        "開発部で頭の良い人を探しています",
        "営業部でコミュニケーション能力が高い人はいますか？"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n=== クエリ {i}: {query} ===")
        
        events = []
        try:
            for event in remote_app.stream_query(
                user_id="hrbp_test_user",
                session_id=session_id,
                message=query
            ):
                events.append(event)
                if len(events) > 20:  # 最大20イベントまで
                    break
            
            print(f"受信イベント数: {len(events)}")
            for j, event in enumerate(events):
                print(f"Event {j}: {event}")
                
        except Exception as e:
            print(f"クエリエラー: {e}")

except Exception as e:
    print(f"エラー: {e}")
    
    # 古いエージェントでもテスト
    print("\n古いエージェントでテスト...")
    OLD_AGENT_ID = "1282699061056503808"
    
    try:
        old_agent = agent_engines.get(OLD_AGENT_ID)
        old_session = old_agent.create_session(user_id="old_test_user")
        
        print(f"古いエージェントでセッション作成: {old_session['id']}")
        
        for event in old_agent.stream_query(
            user_id="old_test_user",
            session_id=old_session["id"], 
            message="こんにちは"
        ):
            print(f"Old Agent Event: {event}")
            break  # 最初の1つだけ表示
            
    except Exception as old_e:
        print(f"古いエージェントもエラー: {old_e}")