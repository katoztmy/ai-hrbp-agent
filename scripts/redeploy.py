#!/usr/bin/env python3
"""
HRBP エージェントを再デプロイ
"""

from deploy_config import initialize_vertexai
from vertexai.preview import reasoning_engines
from multi_tool_agent import root_agent

print("=== HRBP Agent 再デプロイ開始 ===")

# Vertex AI初期化
initialize_vertexai()

# Agent Engine用にラップしてデプロイ
app = reasoning_engines.AdkApp(
    agent=root_agent,
    enable_tracing=True
)

print("新しいAgent Engineをデプロイ中...")
try:
    remote_app = reasoning_engines.ReasoningEngine.create(
        app,
        requirements=[
            "google-cloud-aiplatform[adk]"
        ],
        display_name="HRBP AI Agent V3",
        description="株式会社NALYSYSのHRBPアシスタントAI - 修正版"
    )

    print(f"✅ デプロイ完了!")
    print(f"🆔 Agent Engine ID: {remote_app.resource_name}")
    
    # IDを抽出
    resource_name = remote_app.resource_name
    agent_id = resource_name.split('/')[-1]
    print(f"🔢 Agent ID (数字のみ): {agent_id}")
    
    # デプロイ後すぐにテスト
    print("\n=== 即座テスト ===")
    try:
        session = remote_app.create_session(user_id="deploy_test")
        print(f"✅ セッション作成成功: {session['id']}")
        
        # 簡単なクエリテスト
        events = []
        for event in remote_app.stream_query(
            user_id="deploy_test",
            session_id=session["id"],
            message="こんにちは"
        ):
            events.append(event)
            print(f"📨 Event: {event}")
            if len(events) >= 3:  # 最初の3つまで
                break
        
        if events:
            print("✅ エージェント正常動作確認!")
        else:
            print("⚠️  エージェントから応答なし")
    
    except Exception as test_e:
        print(f"❌ テストエラー: {test_e}")

except Exception as e:
    print(f"❌ デプロイエラー: {e}")
    import traceback
    traceback.print_exc()