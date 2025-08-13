#!/usr/bin/env python3
"""
HRBPエージェントのローカルテスト用スクリプト
"""

import sys
import os

# multi_tool_agentディレクトリを追加
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'multi_tool_agent'))

from agent import root_agent
from vertexai.preview import reasoning_engines

def main():
    """ローカルでHRBPエージェントをテストする"""
    
    print("=== HRBP エージェント ローカルテスト ===")
    print("終了するには 'quit' または 'exit' を入力してください\n")
    
    # ADK Appとセッションを作成
    app = reasoning_engines.AdkApp(
        agent=root_agent,
        enable_tracing=True
    )
    session = app.create_session(user_id="u_123")
    
    try:
        while True:
            # ユーザー入力を取得
            user_input = input("あなた: ")
            
            # 終了コマンドチェック
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("テストを終了します。")
                break
            
            # 空入力のスキップ
            if not user_input.strip():
                continue
            
            # エージェントに送信して応答を取得
            try:
                # app.stream_queryを使ってメッセージを送信
                response_parts = []
                for event in app.stream_query(
                    user_id="u_123",
                    session_id=session.id,
                    message=user_input
                ):
                    # イベントが辞書形式なので、キーでアクセス
                    if 'content' in event and event['content']:
                        content = event['content']
                        if 'parts' in content and content['parts']:
                            for part in content['parts']:
                                if 'text' in part:
                                    response_parts.append(part['text'])
                
                response = ''.join(response_parts)
                print(f"エージェント: {response}")
                print()  # 空行で区切り
                
            except Exception as e:
                print(f"エラーが発生しました: {e}")
                print()
                
    except KeyboardInterrupt:
        print("\n\nキーボード割り込みで終了します。")
    except Exception as e:
        print(f"予期せぬエラー: {e}")

if __name__ == "__main__":
    main()