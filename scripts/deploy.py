#!/usr/bin/env python3
"""
HRBPエージェントをAgent Engineにデプロイ
"""

from deploy_config import initialize_vertexai
from vertexai.preview import reasoning_engines
from multi_tool_agent import root_agent

# Vertex AI初期化
initialize_vertexai()

# Agent Engine用にラップしてデプロイ
from vertexai.preview.reasoning_engines import AdkApp

app = AdkApp(
    agent=root_agent,
    enable_tracing=True
)

print("Agent Engineにデプロイ中...")
remote_app = reasoning_engines.ReasoningEngine.create(
    app,
    requirements=[
        "google-cloud-aiplatform[adk]"
    ],
    display_name="HRBP AI Agent V2",
    description="株式会社NALYSYSのHRBPアシスタントAI - 再デプロイ版"
)

print(f"デプロイ完了! Agent Engine ID: {remote_app.resource_name}")
print(f"エンドポイント: {remote_app.resource_name}")