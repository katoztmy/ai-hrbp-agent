#!/usr/bin/env python3
"""
新しいデプロイ状況を確認
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from deploy_config import initialize_vertexai
from vertexai.preview import reasoning_engines

# Vertex AI初期化
initialize_vertexai()

try:
    # デプロイされたエンジンをリスト
    print("デプロイされたAgent Engineをチェック中...")
    engines = reasoning_engines.ReasoningEngine.list()
    
    if not engines:
        print("デプロイされたAgent Engineが見つかりません")
    else:
        print(f"{len(engines)}個のAgent Engineが見つかりました:")
        for engine in engines:
            print(f"  ID: {engine.resource_name}")
            print(f"  表示名: {getattr(engine, 'display_name', 'N/A')}")
            print(f"  状態: {getattr(engine, 'state', 'Unknown')}")
            print(f"  作成日時: {getattr(engine, 'create_time', 'Unknown')}")
            print(f"  更新日時: {getattr(engine, 'update_time', 'Unknown')}")
            print()
            
except Exception as e:
    print(f"エラー: {e}")
    import traceback
    traceback.print_exc()