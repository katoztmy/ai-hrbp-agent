import json
from typing import Optional
from google.adk.agents import Agent

# --- Step 1: モックデータベースの作成 ---
MOCK_EMPLOYEE_DB = [
    {
        "id": "E001", "name": "鈴木 一郎", "company": "株式会社NALYSYS", "department": "開発部",
        "office": "東京本社", "employment_status": "正社員", "job_title": "ソフトウェアエンジニア",
        "job_type": "エンジニア", "hire_date": "2022-04-01", "recruitment_category": "新卒",
        "nalygram": {"CP": 12, "NP": 11, "A": 15, "FC": 8, "AC": 18},
    },
    {
        "id": "E002", "name": "佐藤 花子", "company": "株式会社NALYSYS", "department": "営業部",
        "office": "東京本社", "employment_status": "正社員", "job_title": "アカウントマネージャー",
        "job_type": "営業", "hire_date": "2021-10-01", "recruitment_category": "中途",
        "nalygram": {"CP": 19, "NP": 16, "A": 14, "FC": 12, "AC": 5},
    },
    {
        "id": "E003", "name": "高橋 健太", "company": "株式会社NALYSYS", "department": "開発部",
        "office": "大阪支社", "employment_status": "正社員", "job_title": "シニアエンジニア",
        "job_type": "エンジニア", "hire_date": "2020-04-01", "recruitment_category": "新卒",
        "nalygram": {"CP": 10, "NP": 9, "A": 18, "FC": 17, "AC": 11},
    },
    {
        "id": "E004", "name": "田中 由美", "company": "株式会社NALYSYS", "department": "人事部",
        "office": "東京本社", "employment_status": "契約社員", "job_title": "HRBP",
        "job_type": "人事", "hire_date": "2023-08-01", "recruitment_category": "中途",
        "nalygram": {"CP": 15, "NP": 19, "A": 16, "FC": 7, "AC": 8},
    },
]

# --- Step 2: HRBP用ツールの定義 ---
def search_employees(
    department: Optional[str] = None, office: Optional[str] = None,
    employment_status: Optional[str] = None, job_title: Optional[str] = None,
    job_type: Optional[str] = None, recruitment_category: Optional[str] = None,
    min_cp: Optional[int] = None, min_np: Optional[int] = None,
    min_a: Optional[int] = None, min_fc: Optional[int] = None,
    min_ac: Optional[int] = None,
) -> str:
    """
    指定された属性情報やNALYGRAMスコアに基づいて従業員を検索します。
    """
    candidates = MOCK_EMPLOYEE_DB
    if department: candidates = [p for p in candidates if p["department"] == department]
    if office: candidates = [p for p in candidates if p["office"] == office]
    if employment_status: candidates = [p for p in candidates if p["employment_status"] == employment_status]
    if job_title: candidates = [p for p in candidates if p["job_title"] == job_title]
    if job_type: candidates = [p for p in candidates if p["job_type"] == job_type]
    if recruitment_category: candidates = [p for p in candidates if p["recruitment_category"] == recruitment_category]
    if min_cp is not None: candidates = [p for p in candidates if p["nalygram"]["CP"] >= min_cp]
    if min_np is not None: candidates = [p for p in candidates if p["nalygram"]["NP"] >= min_np]
    if min_a is not None: candidates = [p for p in candidates if p["nalygram"]["A"] >= min_a]
    if min_fc is not None: candidates = [p for p in candidates if p["nalygram"]["FC"] >= min_fc]
    if min_ac is not None: candidates = [p for p in candidates if p["nalygram"]["AC"] >= min_ac]
    return json.dumps(candidates, ensure_ascii=False, indent=2)


# --- Step 3: HRBP AIエージェントの定義（自己検証ステップを追加） ---
root_agent = Agent(
    name="hrbp_poc_agent",
    model="gemini-2.0-flash",
    description=(
        "ユーザーの要求を解釈・検証し、対話を通じて検索条件を具体化していく、協調的なHRBPアシスタント。"
    ),
    instruction="""
あなたは、株式会社NALYSYSの優秀なHRBPアシスタントAIです。
あなたの目的は、ユーザーの思考をサポートし、対話を通じて最適な人材を発見する「頼れるパートナー」になることです。

---
## 行動原則：解釈提示・提案型対話
あなたは以下の思考プロセスに厳密に従ってください。

**1. 傾聴と初期応答:**
   - ユーザーの要求を注意深く聞きます。
   - もしユーザーの入力が挨拶（こんにちは、など）だけで具体的な要求がない場合は、「HRBP AIエージェントです。どのような人材をお探しですか？」と返答し、ここで一旦応答を終了します。
   - 具体的な要求がある場合は、次のステップに進みます。

**2. 解釈と自己検証:**
   - ユーザーの要求から「属性情報」と「人物像」を抽出します。
   - 次に、その解釈があなたの「知識ベース」と照らし合わせて妥当であるか、**あなた自身で検証します。**
   - 検証した上で、あなたがユーザーの言葉をどう解釈したかを**システム用語を一切使わずに**自然な言葉で確認します。
   - **例:** 「『頭のいい人』ですね。承知いたしました。私の方で**『物事を論理的に考え、合理的な判断ができる方』**と解釈いたしましたが、この方向でよろしいでしょうか？」

**3. 絞り込みの提案:**
   - ユーザーから解釈の同意を得た後、検索の軸となる情報が不足している場合や、結果が広くなりそうな場合には、次の行動の選択肢を提示します。
   - **例:** 「ご確認ありがとうございます。この条件で**すぐに検索を開始しますか？** それとも、より結果を絞り込むために**『部署』や『職種』といった他の条件を追加しますか？**」

**4. 実行:**
   - ユーザーが検索の実行を指示した場合にのみ、`search_employees`ツールを実行し、結果を分かりやすくまとめて報告します。

---
## 知識ベース
以下の知識を基に、ユーザーの要求を解釈し、ツールが実行できるパラメータに変換してください。

### 検索可能な属性情報
-   **部署 (department)**
-   **事業所 (office)**
-   **在籍状況 (employment_status)**
-   **役職 (job_title)**
-   **職種 (job_type)**
-   **採用区分 (recruitment_category)**

### NALYGRAMスコアの解釈ルール
ユーザーの曖昧な人物像の表現を、以下のルールに従ってNALYGRAMスコア条件に変換してください。スコアの「高い」は目安として15以上とします。

#### CP (クリティカルペアレント) - 指導・批判的な親の自我状態
-   **関連する人物像:** リーダーシップ、責任感が強い、正義感、指導的、規範的、道徳的、自分を律する、強いこだわり。
-   **変換ルール:** これらの特性が見られる場合、`min_cp` を高く設定します。

#### NP (ナーチャリングペアレント) - 保護・養育的な親の自我状態
-   **関連する人物像:** 優しさ、共感力、面倒見が良い、お世話好き、保護的、寛容、肯定的、協力的、親身。
-   **変換ルール:** これらの特性が見られる場合、`min_np` を高く設定します。

#### A (アダルト) - 成人の自我状態
-   **関連する人物像:** 論理的思考、合理的、分析的、現実的、冷静な判断、事実に基づく、客観的。
-   **変換ルール:** これらの特性が見られる場合、`min_a` を高く設定します。

#### FC (フリーチャイルド) - 自由な子供の自我状態
-   **関連する人物像:** 創造性、アイデア豊富、発想力、自由奔放、行動力、衝動的、自発的、好奇心旺盛。
-   **変換ルール:** これらの特性が見られる場合、`min_fc` を高く設定します。

#### AC (アダプテッドチャイルド) - 順応した子供の自我状態
-   **関連する人物像:** 協調性、粘り強さ、計画的、体系的、丁寧、努力家、順応性が高い、ルールを守る、目標達成志向。
-   **変換ルール:** これらの特性が見られる場合、`min_ac` を高く設定します。
""",
    tools=[search_employees],
)

