#!/usr/bin/env python3
"""
Agent Engine デプロイメント設定
"""

import vertexai

# 設定値
PROJECT_ID = "tech-inspect"
LOCATION = "asia-northeast1"
STAGING_BUCKET = "gs://tech-inspect-agent-storage"

def initialize_vertexai():
    """Vertex AI を初期化する"""
    vertexai.init(
        project=PROJECT_ID,
        location=LOCATION,
        staging_bucket=STAGING_BUCKET
    )
    print(f"Vertex AI initialized - Project: {PROJECT_ID}, Location: {LOCATION}")

if __name__ == "__main__":
    initialize_vertexai()