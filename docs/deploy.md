# Agent Engine デプロイメント手順書

本文書は [Google ADK Agent Engine デプロイメントガイド](https://google.github.io/adk-docs/deploy/agent-engine/#get-a-specific-session-local) に基づいて作成されています。

## 概要
HRBPエージェントをGoogle Vertex AI Agent Engineにデプロイし、本番環境で利用可能にする手順です。

## 前提条件
- Python 3.9-3.13
- Google Cloud プロジェクトの設定済み
- 適切な認証設定

## デプロイメント手順

### Step 1: 必要なパッケージのインストール
**目的**: Vertex AI SDKとAgent Engine関連の依存関係をインストール
**参照**: [ドキュメント - Install the Vertex AI SDK](https://google.github.io/adk-docs/deploy/agent-engine/#install-the-vertex-ai-sdk)

```bash
pip install "google-cloud-aiplatform[adk,agent_engines]" cloudpickle
```

**説明**: 
- `google-cloud-aiplatform[adk,agent_engines]`: ADKとAgent Engine機能付きのVertex AI SDK
- `cloudpickle`: エージェントのシリアライゼーションに必要

### Step 2: Vertex AI の初期化設定
**目的**: Google Cloudプロジェクトとリージョン設定、ステージングバケットの指定
**参照**: [ドキュメント - Initialize Vertex AI](https://google.github.io/adk-docs/deploy/agent-engine/#initialize-vertex-ai)

```python
import vertexai

vertexai.init(
    project=PROJECT_ID,        # Google Cloudプロジェクト ID
    location=LOCATION,         # デプロイ先リージョン (us-central1推奨)
    staging_bucket=STAGING_BUCKET  # エージェントファイル保存用のCloud Storageバケット
)
```

**説明**:
- Agent Engineはasia-northeast1リージョンもサポート（最新情報）
- staging_bucketはエージェントコードのアップロード先として使用

### Step 3: デプロイ用エージェントの準備
**目的**: ローカルエージェントをデプロイ可能なAdkAppオブジェクトにラップ
**参照**: [ドキュメント - Prepare your agent for deployment](https://google.github.io/adk-docs/deploy/agent-engine/#prepare-your-agent-for-deployment)

```python
from vertexai.preview import reasoning_engines

app = reasoning_engines.AdkApp(
    agent=root_agent,          # 既存のエージェント定義
    enable_tracing=True        # デバッグとモニタリング用のトレース有効化
)
```

**説明**:
- `AdkApp`は本番環境での実行に必要なラッパー
- `enable_tracing=True`でログとメトリクスの収集が可能

### Step 4: Agent Engineへのデプロイ実行
**目的**: エージェントをVertex AI Agent Engineにデプロイし、本番環境で実行可能にする
**参照**: [ドキュメント - Deploy your agent to Agent Engine](https://google.github.io/adk-docs/deploy/agent-engine/#deploy-your-agent-to-agent-engine)

```python
from vertexai import agent_engines

remote_app = agent_engines.create(
    agent_engine=app,                    # Step 3で準備したAdkApp
    requirements=[                       # 本番環境で必要な依存関係
        "google-cloud-aiplatform[adk,agent_engines]"
    ]
)
```

**説明**:
- `agent_engines.create()`でクラウドインフラストラクチャを自動作成
- デプロイには数分かかる場合がある
- セッション状態は自動的に管理される

### Step 5: リモートデプロイメントのテスト
**目的**: デプロイされたエージェントが正常に動作することを確認
**参照**: [ドキュメント - Test your remote deployment](https://google.github.io/adk-docs/deploy/agent-engine/#test-your-remote-deployment)

```python
# リモートセッションの作成
remote_session = remote_app.create_session(user_id="test_user")

# クエリの送信とレスポンスの確認
for event in remote_app.stream_query(
    user_id="test_user",
    session_id=remote_session.id,
    message="テストメッセージ"
):
    print(event)
```

**説明**:
- 本番環境でのエージェントの動作確認
- セッション管理機能のテスト

### Step 6: リソースのクリーンアップ（オプション）
**目的**: 不要になったAgent Engineリソースを削除してコストを節約
**参照**: [ドキュメント - Clean up](https://google.github.io/adk-docs/deploy/agent-engine/#clean-up)

```python
# 強制削除（注意: セッション履歴も含めて全て削除される）
remote_app.delete(force=True)
```

## 注意事項
- デプロイメントには時間がかかる場合があります（数分程度）
- Agent Engineはus-central1、asia-northeast1リージョンで利用可能
- 削除時は`force=True`を使用すると全てのセッションデータも削除されます

## トラブルシューティング
- 認証エラー: `gcloud auth application-default login`を実行
- リージョンエラー: サポートされているリージョン（us-central1、asia-northeast1）を使用してください
- 依存関係エラー: requirements.txtの内容を確認してください