# Vertex AI エージェントの使用方法

## 概要

エージェントにクエリを実行するコードは、エージェントがローカルで実行されているか、リモートでデプロイされているかに関係なく同じです。このドキュメントでは、`agent` という用語は `local_agent` または `remote_agent` のいずれかを指します。

## サポートされるフレームワーク

| フレームワーク | 説明 |
|---------------|------|
| **Agent Development Kit（プレビュー）** | AI アプリケーションを構築するデベロッパーや、堅牢なエージェントベースのソリューションを迅速にプロトタイプ作成してデプロイする必要があるチーム向けに、Google の内部ベスト プラクティスに基づいて設計されています。 |
| **LangChain** | 事前定義された構成と抽象化により、基本的なユースケースですぐに使用できます。 |
| **LangGraph** | ワークフローを定義するためのグラフベースのアプローチ。高度な人間参加型機能と巻き戻し/再生機能を備えています。 |
| **AG2（旧 AutoGen）** | AG2 は、LLM ワークフローを構築するための高レベルの抽象化として、マルチエージェント会話フレームワークを提供します。 |
| **LlamaIndex（プレビュー）** | LlamaIndex のクエリ パイプラインは、検索拡張生成（RAG）ワークフローを作成するためのハイレベルなインターフェースを提供します。 |
## カスタムエージェントの使用手順

フレームワーク固有のテンプレートのいずれにも基づいていないカスタム エージェントでは、次の手順を実施します：

1. ユーザー認証を行う
2. エージェント インスタンスを取得する
3. サポートされているオペレーションを検索する
4. エージェントにクエリを実行する
5. （該当する場合）エージェントからのレスポンスをストリーミングする

> **注意:** この手順は、フレームワーク固有のテンプレートを使用して開発されたエージェントを含む、すべてのデプロイ済みエージェントに適用されます。

## ステップ 1: ユーザー認証を行う

環境の設定と同じ手順に沿って操作します。

## ステップ 2: エージェントのインスタンスを取得する

エージェントにクエリを実行するには、最初にエージェントのインスタンスが必要です。エージェントの新しいインスタンスを作成するか、既存のインスタンスを取得します。

特定のリソース ID に対応するエージェントを取得するには：

### REST API の例

```bash
curl \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "Content-Type: application/json" \
  https://LOCATION-aiplatform.googleapis.com/v1/projects/PROJECT_ID/locations/LOCATION/reasoningEngines/RESOURCE_ID
```
このセクションの残りの部分では、インスタンスが `agent` という名前であると仮定しています。

## ステップ 3: サポートされているオペレーション

エージェントをローカルで開発する場合は、エージェントがサポートするオペレーションにアクセスして知識を得ることができます。デプロイされたエージェントを使用するには、エージェントがサポートするオペレーションを列挙します。

### オペレーション一覧の取得

#### Python SDK
```python
agent.operation_schemas()
```

#### REST API
curl リクエストに対するレスポンスから `spec.class_methods` で表されます。

### オペレーションスキーマの詳細

各オペレーションのスキーマは、呼び出せるエージェントのメソッドに関する情報をドキュメント化したディクショナリです。

#### LangChain Agent の query オペレーションスキーマ例

```json
{
  'api_mode': '',
  'name': 'query',
  'description': """Queries the Agent with the given input and config.
Args:
  input (Union[str, Mapping[str, Any]]): Required. The input to be passed to the Agent.
  config (langchain_core.runnables.RunnableConfig): Optional. The config (if any) to be used for invoking the Agent.
Returns:
  The output of querying the Agent with the given input and config.
""",
  'parameters': {
    '$defs': {
      'RunnableConfig': {
        'description': 'Configuration for a Runnable.',
        'properties': {
          'configurable': {...},
          'run_id': {...},
          'run_name': {...}
        },
        'type': 'object'
      }
    },
    'properties': {
      'config': {'nullable': True},
      'input': {'anyOf': [{'type': 'string'}, {'type': 'object'}]}
    },
    'required': ['input'],
    'type': 'object'
  }
}
```

#### スキーマの構成要素

- **name**: オペレーションの名前（例: `query` オペレーションの場合は `agent.query`）
- **api_mode**: オペレーションの API モード（同期の場合は `""`、ストリーミングの場合は `"stream"`）
- **description**: メソッドの docstring に基づくオペレーションの説明
- **parameters**: OpenAPI スキーマ形式の入力引数のスキーマ
## ステップ 4: エージェントにクエリを実行する

サポートされているオペレーション（`query` など）のいずれかを使用してエージェントにクエリを実行します。

### REST API を使用したクエリ実行

```bash
curl \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "Content-Type: application/json" \
  https://LOCATION-aiplatform.googleapis.com/v1/projects/PROJECT_ID/locations/LOCATION/reasoningEngines/RESOURCE_ID:query \
  -d '{
    "class_method": "query",
    "input": {
      "input": "What is the exchange rate from US dollars to Swedish Krona today?"
    }
  }'
```

### レスポンス例

クエリのレスポンスは、ローカル アプリケーション テストの出力に似た文字列になります：

```json
{
  "input": "What is the exchange rate from US dollars to Swedish Krona today?",
  "output": "For 1 US dollar you will get 10.7345 Swedish Krona."
}
```
## ステップ 5: エージェントからのレスポンスをストリーミングする

必要に応じて、いずれかのオペレーション（`stream_query` など）を使用して、エージェントからのレスポンスをストリーミングできます。

### ストリーミングクエリの実行

```bash
curl \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "Content-Type: application/json" \
  https://LOCATION-aiplatform.googleapis.com/v1/projects/PROJECT_ID/locations/LOCATION/reasoningEngines/RESOURCE_ID:streamQuery?alt=sse \
  -d '{
    "class_method": "stream_query",
    "input": {
      "input": "What is the exchange rate from US dollars to Swedish Krona today?"
    }
  }'
```

### ストリーミングレスポンス例

Vertex AI Agent Engine は、反復的に生成されたオブジェクトのシーケンスとしてレスポンスをストリーミングします：

```json
// 最初のレスポンス
{"actions": [{"tool": "get_exchange_rate", ...}]}

// 2番目のレスポンス
{"steps": [{"action": {"tool": "get_exchange_rate", ...}}]}

// 最終レスポンス
{"output": "The exchange rate is 11.0117 SEK per USD as of 2024-12-03."}
```
## ステップ 6: エージェントに非同期でクエリを実行する

エージェントの開発時に `async_query` オペレーションを定義した場合は、Vertex AI SDK for Python でエージェントのクライアントサイド非同期クエリがサポートされます。

### Python SDK での非同期クエリ

```python
agent = agent_engines.get("projects/PROJECT_ID/locations/LOCATION/reasoningEngines/RESOURCE_ID")

response = await agent.async_query(
    input="What is the exchange rate from US dollars to Swedish Krona today?"
)
print(response)
```

### 非同期クエリのレスポンス例

クエリのレスポンスは、ローカルテストの出力と同じ辞書になります：

```json
{
  "input": "What is the exchange rate from US dollars to Swedish Krona today?",
  "output": "For 1 US dollar you will get 10.7345 Swedish Krona."
}
```
## ステップ 7: エージェントからのレスポンスを非同期でストリーミングする

エージェントの開発時に `async_stream_query` オペレーションを定義した場合は、エージェントからのレスポンスを非同期でストリーミングできます。

### Python SDK での非同期ストリーミング

```python
agent = agent_engines.get("projects/PROJECT_ID/locations/LOCATION/reasoningEngines/RESOURCE_ID")

async for response in agent.async_stream_query(
    input="What is the exchange rate from US dollars to Swedish Krona today?"
):
    print(response)
```

### 非同期ストリーミングレスポンス例

`async_stream_query` オペレーションは、内部で同じ `streamQuery` エンドポイントを呼び出し、反復的に生成されたオブジェクトのシーケンスとしてレスポンスを非同期でストリーミングします：

```json
// 最初のレスポンス
{"actions": [{"tool": "get_exchange_rate", ...}]}

// 2番目のレスポンス
{"steps": [{"action": {"tool": "get_exchange_rate", ...}}]}

// 最終レスポンス
{"output": "The exchange rate is 11.0117 SEK per USD as of 2024-12-03."}
```

> **注意:** レスポンスは、ローカル テストで生成されたレスポンスと同じである必要があります。

## 次のステップ

- [LangChain エージェントを使用する]()
- [LangGraph エージェントを使用する]()
- [AG2 エージェントを使用する]()
- [LlamaIndex Query Pipeline エージェントを使用する]()
- [エージェントを評価する]()
- [デプロイされたエージェントを管理する]()
- [サポートを利用する]()

---

*このドキュメントは Vertex AI エージェントの使用方法について説明しています。*
