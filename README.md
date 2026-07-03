# フリーランス条件明示書ジェネレーター

フリーランス新法（特定受託事業者に係る取引の適正化等に関する法律）に基づく**条件明示書**をPDFで自動生成するツールです。

## 条件明示書とは

2024年11月施行のフリーランス新法により、フリーランスへの業務委託時に取引条件を書面で明示することが義務化されました。このツールは、必要な法定項目を含む条件明示書をJSON設定ファイルからPDF出力します。

## Claude Codeスキルとして使う（推奨）

このリポジトリにはClaude Codeのスキル定義（`SKILL.md`）が含まれています。スキルとして導入すると、「条件明示書を作って」と話しかけるだけで、**AIが対話形式でヒアリング→テンプレート選択→JSON作成→PDF生成まで自動で実行**します。

### アーキテクチャ

このツールは2層構造になっています：

| レイヤー | 役割 | ファイル |
|---|---|---|
| **AIスキル層** | ユーザーとの対話・ヒアリング・JSON組み立て | `SKILL.md` |
| **PDF生成層** | JSONを受け取りPDFをレンダリング | `scripts/generate_meijisho.py` |

ヒアリング機能はPythonスクリプト内ではなく、Claude CodeのAIが`SKILL.md`の指示に従って実行します。Pythonスクリプトに`input()`等の対話コードがないのはこのためです。

### セットアップ

```bash
# 1. リポジトリをクローン
git clone https://github.com/yama-kiyo/freelance-meijisho.git ~/.claude/skills/freelance-meijisho

# 2. 依存ライブラリをインストール
pip install reportlab

# 3. IPA Gothicフォントをインストール（未導入の場合）
brew install font-ipafont
```

### 使い方

Claude Codeに以下のように話しかけるだけです：

- 「条件明示書を作って」
- 「○○さんに脚本を発注したい」
- 「フリーランスへの発注書を作りたい」

### ヒアリングの流れ（実際の対話例）

```
ユーザー: 佐藤さんに脚本を発注したいんだけど、条件明示書作って

AI: 了解です。いくつか確認させてください。
    1. 委託者（発注元）の会社名とお名前は？
    2. 作品タイトルは？
    3. 報酬はどのくらいですか？（枚単価 or 一式）
    4. 納期は決まっていますか？

ユーザー: うちの会社から。タイトルは「夜明けの街」、1枚3000円で、納期は来月末

AI: 設定JSONを作成してPDFを生成します...
    → 条件明示書_佐藤_20260401.pdf を出力しました。
```

AIが`SKILL.md`に定義された必須項目（★）を確認し、任意項目（☆）にはデフォルト値を適用します。委託種別に応じた知的財産権条項なども自動で選択されます。

## 対応する委託種別

| 種別 | 用途 |
|---|---|
| script | 脚本 |
| video_production | 映像制作 |
| editing | 映像編集 |
| illustration | イラスト・キャラクターデザイン |
| music | 音楽制作・作曲・編曲 |
| narration | ナレーション・声優 |
| translation | 翻訳・ローカライズ |
| design | グラフィックデザイン・Webデザイン |
| consulting | コンサルティング・企画 |
| other | その他（自由記述） |

各種別ごとに、委託内容・知的財産権条項・納品物定義のテンプレートが用意されています。詳細は `references/commission-types.md` を参照してください。

## 必要環境

- Python 3.8+
- reportlab (`pip install reportlab`)
- IPA Gothicフォント (ipag.ttf)

### フォントのインストール

```bash
# macOS (Homebrew)
brew install font-ipafont

# または手動ダウンロード
# https://moji.or.jp/ipafont/
```

## 手動で使う（Claude Code不要）

スキルを使わず、JSONを自分で書いてPDF生成することもできます。

### 1. 設定JSONを作成

```json
{
  "date": "2026/4/1",
  "commissioner": {
    "company": "株式会社サンプル",
    "name": "山田太郎"
  },
  "contractor": {
    "name": "佐藤花子"
  },
  "project": {
    "title": "プロジェクト名",
    "commission_type": "script",
    "description": "上記作品にかかる脚本の作成及び提供。",
    "unit_price": 3000,
    "unit_label": "枚",
    "estimated_quantity": "1枚～40枚（１話当たり）",
    "delivery_deadline": "協議の上決定",
    "delivery_destination": "株式会社サンプル",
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
  }
}
```

### 2. PDF生成

```bash
python scripts/generate_meijisho.py --config config.json --output 条件明示書.pdf
```

## PDF出力項目

フリーランス新法で義務付けられている以下の項目を含みます：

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

## 注意事項

- このツールが生成するのは条件明示書（法定の取引条件通知書面）であり、契約書ではありません
- 法的助言ではないため、重要な取引では弁護士への確認を推奨します
- テンプレートの法的条項は一般的な内容です。個別の取引事情に応じて適宜修正してください

## ライセンス

MIT
