---
name: freelance-meijisho
description: "フリーランス新法に基づく条件明示書（委託条件書）をPDFで自動生成するスキル。クリエイターへの業務委託時に必要な法定書面を作成する。「条件明示書を作って」「フリーランスへの発注書」「委託条件書」「業務委託の書面を作って」「○○さんに脚本を発注したい」「外注の契約書面」「フリーランス新法の書類」などのリクエストで必ずこのスキルを使用すること。脚本・映像制作・編集・イラスト・音楽・ナレーション・翻訳・デザインなど、あらゆるクリエイティブ業務の委託に対応。委託者情報はデフォルト値を持ち、受託者情報・委託内容・報酬等をユーザーから聞き取って生成する。"
---

# フリーランス条件明示書ジェネレーター

フリーランス新法（特定受託事業者に係る取引の適正化等に関する法律）に基づき、業務委託時に交付が義務付けられている条件明示書をPDFで生成する。

## 概要

委託者（ユーザー）がフリーランスのクリエイターに業務を発注する際に必要な条件明示書を、ヒアリング内容をもとにPDF出力する。

## 法的要件

フリーランス新法では、業務委託時に以下の事項を書面またはメール等で明示する義務がある：

1. 委託者・受託者の名称
2. 委託する業務の内容
3. 報酬の額
4. 支払期日
5. 納期
6. 納品場所
7. 検査完了日
8. 知的財産権の取扱い
9. 秘密保持
10. 反社会的勢力の排除

## ワークフロー

### Step 1: ヒアリング

以下の情報をユーザーから取得する。「★」は必須、「☆」は任意（デフォルト値あり）。

**委託者情報（デフォルト値あり — 変更がなければ確認不要）:**
- ☆ 委託者名: 架空株式会社 / 架空太郎
- ☆ 住所・連絡先: ユーザーメモリに記載の情報を使用

**受託者情報（★必須）:**
- ★ 受託者名（法人名 or 個人名）
- ☆ ペンネーム / クレジット表記（あれば）
- ☆ 住所・連絡先・口座情報（初回取引時）

**案件情報（★必須）:**
- ★ 委託内容の種類（`~/.claude/skills/freelance-meijisho/references/commission-types.md` を参照して最適なテンプレを選択）
- ★ プロジェクトタイトル / 作品名
- ☆ 原作者名（原作ありの場合）
- ★ 報酬（単価 × 数量 or 一式金額）
- ☆ 納期（未定の場合は「協議の上決定」）
- ☆ 納品方法（データ納品 / 郵送 etc.）
- ☆ 納品先
- ☆ 支払期日（デフォルト: 納品受領日から60日以内の月末日）
- ☆ 検査完了期日（デフォルト: 納品受領日から14日以内）

**権利関係:**
- ☆ 知的財産権の取扱い（デフォルト: 買い切り。カスタム条項も可）
- ☆ 秘密保持条項（デフォルト条項あり）

### Step 2: テンプレート選択

`~/.claude/skills/freelance-meijisho/references/commission-types.md` を読み、委託内容に合ったテンプレートを選択する。
テンプレートにより、委託内容の文言・知的財産権条項・納品物の定義が変わる。

### Step 3: PDF生成

`~/.claude/skills/freelance-meijisho/scripts/generate_meijisho.py` を実行してPDFを生成する。

```bash
python ~/.claude/skills/freelance-meijisho/scripts/generate_meijisho.py --config /tmp/meijisho_config.json --output ~/Desktop/meijisho_output.pdf
```

設定JSONの構造:

```json
{
  "date": "2026/4/1",
  "commissioner": {
    "company": "架空株式会社",
    "name": "架空太郎",
    "address": "",
    "phone": "",
    "email": ""
  },
  "contractor": {
    "name": "受託者名",
    "pen_name": "",
    "credit": "",
    "address": "",
    "phone": "",
    "email": "",
    "invoice_number": ""
  },
  "project": {
    "title": "作品タイトル",
    "original_author": "",
    "commission_type": "script",
    "description": "上記作品にかかる脚本の作成及び提供。",
    "unit_price": 3000,
    "unit_label": "枚",
    "estimated_quantity": "1枚～40枚（１話当たり）",
    "lump_sum": null,
    "delivery_deadline": "協議の上決定",
    "delivery_destination": "架空株式会社",
    "delivery_method": "電子データ",
    "acceptance_days": 10,
    "inspection_days": 14,
    "payment_deadline": "納品受領日から60日以内の月末日",
    "payment_method": "指定口座への送金（送金手数料は委託者負担）"
  },
  "clauses": {
    "ip_rights": "default",
    "confidentiality": "default",
    "anti_organized_crime": "default"
  },
  "notes": []
}
```

### Step 4: QA

生成後、PDFを目視確認:

```bash
pdftoppm -jpeg -r 150 meijisho_output.pdf preview
ls -1 "$PWD"/preview-*.jpg
```

確認ポイント:
- 全項目が正しく表示されているか
- 日本語が文字化けしていないか
- テーブルのレイアウトが崩れていないか
- 金額・日付が正確か

### Step 5: 納品

QAで問題なければ `/mnt/user-data/outputs/` にコピーして `present_files` で提示。
ファイル名の推奨形式: `条件明示書_[受託者名]_[日付].pdf`

## 注意事項

- このスキルが生成するのは条件明示書（法定の取引条件通知書面）であり、契約書ではない
- 法的助言ではないため、重要な取引では弁護士への確認を推奨する旨を伝えること
- 委託者のデフォルト情報はユーザーメモリから取得するが、変更がある場合は都度確認
- フォントは IPA Gothic（ipag.ttf）を使用（日本語対応）
- reportlab で PDF生成
