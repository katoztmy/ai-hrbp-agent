#!/usr/bin/env python3
"""
最も簡単なエージェントテスト
"""

from deploy_config import initialize_vertexai
from vertexai import agent_engines

# Vertex AI初期化
initialize_vertexai()

AGENT_ID = "1282699061056503808"

try:
    print("=== 最小テスト ===")
    
    agent_engine = agent_engines.get(AGENT_ID)
    
    # 新しいセッション
    session = agent_engine.create_session(user_id="minimal_test")
    session_id = session["id"]
    print(f"Session: {session_id}")
    
    # 異なるstrem_queryの呼び方を試す
    print("\n1. 通常の呼び方:")
    try:
        query_gen = agent_engine.stream_query(
            user_id="minimal_test",
            session_id=session_id,
            message="Hello"
        )
        print(f"Generator created: {query_gen}")
        
        # 手動でnext()を試す
        try:
            first_event = next(query_gen)
            print(f"First event: {first_event}")
        except StopIteration:
            print("Generator is empty (StopIteration)")
        except Exception as e:
            print(f"Next() error: {e}")
            
    except Exception as e:
        print(f"Stream query error: {e}")
    
    # 2. streaming_agent_run_with_eventsを試す
    print("\n2. streaming_agent_run_with_events:")
    try:
        import json
        request_json = json.dumps({
            "user_id": "minimal_test",
            "session_id": session_id,
            "message": "Hello"
        })
        
        events_gen = agent_engine.streaming_agent_run_with_events(
            request_json=request_json
        )
        
        try:
            first_event = next(events_gen)
            print(f"Events first: {first_event}")
        except StopIteration:
            print("Events generator is empty")
        except Exception as e:
            print(f"Events next() error: {e}")
            
    except Exception as e:
        print(f"streaming_agent_run_with_events error: {e}")

except Exception as e:
    print(f"Main error: {e}")
    import traceback
    traceback.print_exc()