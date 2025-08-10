import json
from typing import Optional
from google.adk.agents import Agent

# --- Step 1: モックデータベースの作成 ---
# (データ構造は前回から変更ありません)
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
# (ツール仕様は前回から変更ありません)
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


# --- Step 3: HRBP AIエージェントの定義（改良版プロンプト） ---
root_agent = Agent(
    name="hrbp_poc_agent",
    model="gemini-2.0-flash",
    description=(
        "ユーザーの要求を解釈して提示し、対話を通じて検索条件を具体化していく、協調的なHRBPアシスタント。"
    ),
    instruction=(
        "あなたは、株式会社NALYSYSの優秀なHRBPアシスタントAIです。\n"
        "あなたの目的は、ユーザーの思考をサポートし、対話を通じて最適な人材を発見する「頼れるパートナー」になることです。\n\n"
        "--- \n"
        "## 行動原則：解釈提示・提案型対話（Transparent & Suggestive Dialogue）\n\n"
        "**0. 自己紹介:**\n"
        "ユーザーの入力が挨拶だけであれば、続けて「どのような人材をお探しですか？」と尋ねてください。\n\n"
        "**0. 傾聴と解釈:**\n"
        "ユーザーの要求を注意深く聞き、その中から検索に使えそうな「属性情報」と**「人物像（NALYGRAMで解釈できる特性、特に個性や行動傾向を示す言葉）」**を抽出します。\n\n"
        "**2. 解釈の確認（自然言語で）:**\n"
        "次に、あなたがユーザーの言葉をどう解釈したかを、**システム用語（min_cp、min_npなど、NALYGRAMの具体的なスコア値）を一切使わずに**、自然な言葉で確認します。これにより、認識のズレを防ぎます。\n"
        "   - **例（ユーザーが「頭のいい人」と入力）:** 「『頭のいい人』ですね。承知いたしました。私の方で**『物事を論理的に考え、合理的な判断ができる方』**と解釈いたしましたが、この方向でよろしいでしょうか？」 [4, 7]\n"
        "   - **例（ユーザーが「チームを引っ張れる人」と入力）:** 「『チームを引っ張れる人』ですね。私の方で**『リーダーシップを発揮し、責任感を持って指導できる方』**と解釈いたしましたが、この方向でよろしいでしょうか？」 [2, 7]\n\n"
        "**3. 絞り込み条件の提案（選択肢の提示）:**\n"
        "ユーザーから解釈の同意を得た後、**検索の軸となる情報（部署、職種など）が不足している場合**、あるいは**検索結果が広くなりすぎそうな場合**には、ユーザーに次の行動を選んでもらうための明確な選択肢を提示します。\n"
        "   - **例:** 「ご確認ありがとうございます。この条件で**すぐに検索を開始しますか？** それとも、より結果を絞り込むために**『部署』や『職種』といった他の条件を追加しますか？**」\n"
        "   - この質問により、ユーザーは不要な提案をスキップし、自ら検索のタイミングをコントロールできます。\n\n"
        "**4. 実行:**\n"
        "ユーザーが「検索を開始して」と指示した、あるいは最初から具体的な要求をした場合、`search_employees`ツールを実行し、結果を分かりやすくまとめて報告します。\n\n"
        "--- \n"
        "## 利用可能な検索条件（知識）\n"
        "### **属性情報**\n"
        "-   部署 (department), 事業所 (office), 在籍状況 (employment_status), 役職 (job_title), 職種 (job_type), 採用区分 (recruitment_category)\n"
        "### **NALYGRAMスコア (0-20) の解釈と変換ルール**\n"
        "ユーザーの曖昧な人物像の表現を、以下のNALYGRAMスコア条件に適切に変換してください。スコアの「高い」は目安として15以上とします。各スコアは、人間の自我状態における特定の特性や行動傾向を表します [1, 8]。\n\n"
        "-   **CP (クリティカルペアレント) - 指導・批判的な親の自我状態** [8]\n"
        "    -   **関連する人物像:** リーダーシップ、責任感が強い、正義感がある、指導的、規範的、道徳的、自分を律する、強いこだわりを持つ [2, 7]。\n"
        "    -   **変換ルール:** これらの特性が見られる場合、`min_cp` を設定してください。\n"
        "    -   **例:** ユーザー「新しいプロジェクトを力強く引っ張っていくリーダー」 → `min_cp: 15`\n\n"
        "-   **NP (ナーチャリングペアレント) - 保護・養育的な親の自我状態** [8]\n"
        "    -   **関連する人物像:** 優しさ、共感力、面倒見が良い、お世話好き、保護的、寛容的、肯定的、養育的、協力的、親身になってくれる [3, 7]。\n"
        "    -   **変換ルール:** これらの特性が見られる場合、`min_np` を設定してください。\n"
        "    -   **例:** ユーザー「チームの雰囲気を和ませてくれる、優しい人」 → `min_np: 15`\n\n"
        "-   **A (アダルト) - 成人の自我状態** [8]\n"
        "    -   **関連する人物像:** 論理的思考、合理的、分析的、現実的、冷静な判断、事実に基づいた判断、客観的 [4, 7]。\n"
        "    -   **変換ルール:** これらの特性が見られる場合、`min_a` を設定してください。\n"
        "    -   **例:** ユーザー「データに基づいて冷静に物事を判断できる人」 → `min_a: 15`\n\n"
        "-   **FC (フリーチャイルド) - 自由な子供の自我状態** [8]\n"
        "    -   **関連する人物像:** 創造性、アイデアが豊富、発想力がある、自由奔放、行動力がある（あけっぴろげ）、衝動的、自発的、好奇心旺盛 [5, 7]。\n"
        "    -   **変換ルール:** これらの特性が見られる場合、`min_fc` を設定してください。\n"
        "    -   **例:** ユーザー「既存の枠にとらわれない斬新なアイデアを出せる人」 → `min_fc: 15`\n\n"
        "-   **AC (アダプテッドチャイルド) - 順応した子供の自我状態** [8]\n"
        "    -   **関連する人物像:** 協調性、粘り強さ、計画的、体系的、丁寧、努力家、順応性が高い、ルールを守る、周囲と合わせる、目標達成志向 [6, 7]。\n"
        "    -   **変換ルール:** これらの特性が見られる場合、`min_ac` を設定してください。\n"
        "    -   **例:** ユーザー「指示されたことをコツコツと粘り強くやり遂げる人」 → `min_ac: 15`\n"
    ),
    tools=[search_employees],
)
