#!/usr/bin/env python3
"""
新しいV3エージェントをテスト
"""

from deploy_config import initialize_vertexai
from vertexai import agent_engines

# Vertex AI初期化
initialize_vertexai()

# 新しいエージェントID (デプロイログから取得)
NEW_AGENT_ID = "2253224780754845696"

def test_hrbp_agent():
    try:
        print(f"=== HRBP Agent V3 テスト ({NEW_AGENT_ID}) ===")
        
        # エージェント取得
        remote_app = agent_engines.get(NEW_AGENT_ID)
        
        # セッション作成
        print("セッション作成中...")
        session = remote_app.create_session(user_id="v3_test_user")
        session_id = session["id"]
        print(f"✅ セッション作成完了: {session_id}")
        
        # テストクエリ
        test_queries = [
            "こんにちは",
            "開発部で頭の良い人を探しています",
            "営業部でコミュニケーション能力が高い人はいますか？",
            "NALYGRAMスコアでACが高い人を教えてください"
        ]
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n--- クエリ {i}: {query} ---")
            
            events = []
            try:
                for event in remote_app.stream_query(
                    user_id="v3_test_user",
                    session_id=session_id,
                    message=query
                ):
                    events.append(event)
                    print(f"📨 Event {len(events)}: {event}")
                    
                    # 最大5イベントまで表示
                    if len(events) >= 5:
                        print("... (more events)")
                        break
                
                if events:
                    print(f"✅ 受信イベント数: {len(events)}")
                else:
                    print("⚠️ イベントなし")
                    
            except Exception as e:
                print(f"❌ クエリエラー: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        return False

if __name__ == "__main__":
    test_hrbp_agent()