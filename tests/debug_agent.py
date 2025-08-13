#!/usr/bin/env python3
"""
エージェントの詳細情報をデバッグ
"""

from deploy_config import initialize_vertexai
from vertexai.preview import reasoning_engines
from vertexai import agent_engines
import json

# Vertex AI初期化
initialize_vertexai()

AGENT_ID = "1282699061056503808"

try:
    print("=== エージェント詳細情報 ===")
    
    # ReasoningEngineオブジェクトとして取得
    reasoning_engine = reasoning_engines.ReasoningEngine(f"projects/940934971000/locations/asia-northeast1/reasoningEngines/{AGENT_ID}")
    
    print(f"Resource Name: {reasoning_engine.resource_name}")
    print(f"Display Name: {getattr(reasoning_engine, 'display_name', 'N/A')}")
    print(f"Description: {getattr(reasoning_engine, 'description', 'N/A')}")
    print(f"State: {getattr(reasoning_engine, 'state', 'N/A')}")
    print(f"Create Time: {getattr(reasoning_engine, 'create_time', 'N/A')}")
    print(f"Update Time: {getattr(reasoning_engine, 'update_time', 'N/A')}")
    
    # より詳細な情報を取得
    if hasattr(reasoning_engine, '_gca_resource'):
        gca = reasoning_engine._gca_resource
        print(f"\n=== GCA Resource Info ===")
        print(f"State: {gca.state if hasattr(gca, 'state') else 'N/A'}")
        if hasattr(gca, 'spec') and gca.spec:
            print(f"Spec: {gca.spec}")
        if hasattr(gca, 'status') and gca.status:
            print(f"Status: {gca.status}")
    
    print("\n=== エージェントエンジンとして詳細確認 ===")
    agent_engine = agent_engines.get(AGENT_ID)
    
    # 利用可能なメソッドを確認
    methods = [method for method in dir(agent_engine) if not method.startswith('_')]
    print(f"Available methods: {methods}")
    
    # セッション一覧を確認
    print("\n=== セッション一覧 ===")
    try:
        sessions = agent_engine.list_sessions(user_id="hrbp_session_test")
        print(f"Sessions: {sessions}")
    except Exception as e:
        print(f"セッション一覧取得エラー: {e}")
    
    # 新しいセッションでより詳細なテスト
    print("\n=== 詳細テスト ===")
    test_session = agent_engine.create_session(user_id="debug_user")
    print(f"Test session created: {test_session}")
    
    # ストリーミングの詳細デバッグ
    print("\n=== ストリーミングデバッグ ===")
    query_generator = agent_engine.stream_query(
        user_id="debug_user",
        session_id=test_session["id"],
        message="テスト"
    )
    
    print(f"Stream query generator type: {type(query_generator)}")
    print("Starting iteration...")
    
    import time
    count = 0
    start_time = time.time()
    
    for event in query_generator:
        count += 1
        print(f"Event {count}: {type(event)} -> {event}")
        
        # 30秒または10イベントで停止
        if count >= 10 or (time.time() - start_time) > 30:
            print("Stopping iteration...")
            break
    
    print(f"Total events received: {count}")
    
except Exception as e:
    print(f"エラー: {e}")
    import traceback
    traceback.print_exc()