#!/usr/bin/env python3
"""
フリーランス新法 条件明示書 PDF ジェネレーター

Usage:
  python generate_meijisho.py --config config.json --output output.pdf
"""

import argparse
import json
import sys
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.enums import TA_LEFT, TA_CENTER

# ── フォント登録 ──
import os as _os
_SKILL_DIR = Path(__file__).resolve().parent.parent  # .../skills/freelance-meijisho
_FONT_CANDIDATES = [
    str(_SKILL_DIR / "fonts" / "ipaexg.ttf"),                                       # スキル同梱 IPAexゴシック（最優先）
    "C:/Windows/Fonts/ipag.ttf",                                                    # Windows (system)
    "C:/Windows/Fonts/ipaexg.ttf",                                                  # Windows (system, IPAex)
    _os.path.expanduser("~/AppData/Local/Microsoft/Windows/Fonts/ipag.ttf"),        # Windows (user)
    _os.path.expanduser("~/AppData/Local/Microsoft/Windows/Fonts/ipaexg.ttf"),      # Windows (user, IPAex)
    "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf",  # Linux
    "/Library/Fonts/ipag.ttf",                             # macOS (system)
    _os.path.expanduser("~/Library/Fonts/ipag.ttf"),       # macOS (user)
]
FONT_PATH = next((p for p in _FONT_CANDIDATES if _os.path.exists(p)), None)
if FONT_PATH is not None:
    pdfmetrics.registerFont(TTFont("IPAGothic", FONT_PATH))
else:
    # 最終フォールバック: Windows標準のMSゴシック (TTCコレクションの先頭フェイス)
    _MSGOTHIC = "C:/Windows/Fonts/msgothic.ttc"
    if _os.path.exists(_MSGOTHIC):
        pdfmetrics.registerFont(TTFont("IPAGothic", _MSGOTHIC, subfontIndex=0))
        FONT_PATH = _MSGOTHIC
    else:
        print("Error: 日本語フォント (ipaexg.ttf / ipag.ttf / msgothic.ttc) が見つかりません。", file=sys.stderr)
        print("https://moji.or.jp/ipafont/ から IPAexゴシックをダウンロードし、", file=sys.stderr)
        print(f"{_SKILL_DIR / 'fonts' / 'ipaexg.ttf'} に配置してください。", file=sys.stderr)
        sys.exit(1)

# ── カラー定義 ──
COLOR_PRIMARY = HexColor("#1a1a2e")
COLOR_ACCENT = HexColor("#16213e")
COLOR_BORDER = HexColor("#333333")
COLOR_LIGHT_BG = HexColor("#f5f5f5")
COLOR_TEXT = HexColor("#1a1a1a")
COLOR_HEADER_BG = HexColor("#2c3e50")
COLOR_HEADER_TEXT = HexColor("#ffffff")
COLOR_SUBTLE = HexColor("#666666")

# ── ページ設定 ──
PAGE_W, PAGE_H = A4
MARGIN_LEFT = 15 * mm
MARGIN_RIGHT = 15 * mm
MARGIN_TOP = 15 * mm
MARGIN_BOTTOM = 12 * mm
CONTENT_W = PAGE_W - MARGIN_LEFT - MARGIN_RIGHT


def draw_header(c, config):
    """ページ上部のタイトルバーと基本情報を描画"""
    y = PAGE_H - MARGIN_TOP

    # タイトルバー
    bar_h = 10 * mm
    c.setFillColor(COLOR_HEADER_BG)
    c.rect(MARGIN_LEFT, y - bar_h, CONTENT_W, bar_h, fill=1, stroke=0)
    c.setFillColor(COLOR_HEADER_TEXT)
    c.setFont("IPAGothic", 14)
    c.drawCentredString(PAGE_W / 2, y - bar_h + 3.5 * mm, "条件明示書（業務委託）")
    y -= bar_h + 4 * mm

    # DATE
    c.setFillColor(COLOR_TEXT)
    c.setFont("IPAGothic", 9)
    c.drawRightString(PAGE_W - MARGIN_RIGHT, y, f"DATE（委託日）: {config['date']}")
    y -= 5 * mm

    # 委託者
    comm = config["commissioner"]
    c.drawRightString(PAGE_W - MARGIN_RIGHT, y,
                      f"委託者：{comm['company']} / {comm['name']}" if comm.get("company") else f"委託者：{comm['name']}")
    y -= 8 * mm

    return y


def draw_table_row(c, y, num, label, value, is_long=False):
    """テーブル行を描画。is_long=True の場合、値を複数行で折り返す"""
    row_min_h = 6.5 * mm
    num_w = 8 * mm
    label_w = 38 * mm
    value_w = CONTENT_W - num_w - label_w

    # 値テキストの折り返し計算
    font_name = "IPAGothic"
    font_size = 7
    if is_long and value:
        lines = wrap_text(value, font_name, font_size, value_w - 4 * mm)
    else:
        lines = [value] if value else [""]

    line_h = 3.2 * mm
    row_h = max(row_min_h, len(lines) * line_h + 3.5 * mm)

    # ページ下端チェック
    if y - row_h < MARGIN_BOTTOM:
        return y, True  # 改ページが必要

    x = MARGIN_LEFT

    # 番号セル
    c.setStrokeColor(COLOR_BORDER)
    c.setLineWidth(0.5)
    c.setFillColor(COLOR_LIGHT_BG)
    c.rect(x, y - row_h, num_w, row_h, fill=1, stroke=1)
    c.setFillColor(COLOR_TEXT)
    c.setFont(font_name, 7)
    if num:
        c.drawCentredString(x + num_w / 2, y - row_h / 2 - 1.2 * mm + (row_h - row_min_h) / 2, str(num))
    x += num_w

    # ラベルセル
    c.setFillColor(COLOR_LIGHT_BG)
    c.rect(x, y - row_h, label_w, row_h, fill=1, stroke=1)
    c.setFillColor(COLOR_TEXT)
    c.setFont(font_name, 7)
    # ラベルを折り返し
    label_lines = wrap_text(label, font_name, 7, label_w - 3 * mm)
    label_y_start = y - 3.5 * mm
    for i, ll in enumerate(label_lines):
        c.drawString(x + 1.5 * mm, label_y_start - i * line_h, ll)
    x += label_w

    # 値セル
    c.setFillColor(HexColor("#ffffff"))
    c.rect(x, y - row_h, value_w, row_h, fill=1, stroke=1)
    c.setFillColor(COLOR_TEXT)
    c.setFont(font_name, font_size)
    text_y = y - 3.5 * mm
    for i, line in enumerate(lines):
        c.drawString(x + 2 * mm, text_y - i * line_h, line)

    return y - row_h, False


def wrap_text(text, font_name, font_size, max_width):
    """テキストを指定幅で折り返す（行頭禁則処理付き）"""
    if not text:
        return [""]
    # 行頭禁則文字（行頭に来てはいけない文字）
    _k = ("\u3001\u3002\uff0c\uff0e\u30fb\uff1a\uff1b\uff1f\uff01"  # 、。，．・：；？！
          "\u309b\u309c\u00b4\uff40\u00a8\uff3e\uffe3\uff3f"        # ゛゜´｀¨＾￣＿
          "\u30fd\u30fe\u309d\u309e\u3003"                           # ヽヾゝゞ〃
          "\u3005\u3006\u3007\u30fc\u2015\u2010"                     # 々〆〇ー―‐
          "\uff0f\uff3c\uff5e\u2016\uff5c\u2026\u2025"              # ／＼～∥｜…‥
          "\u2019\u201d\uff09\u3015\uff3d\uff5d\u3009\u300b"        # '"）〕］｝〉》
          "\u300d\u300f\u3011"                                       # 」』】
          "\u00b0\u2032\u2033\u2103\u00a2\uff05\u2030"              # °′″℃¢％‰
          ")}].,;:?!"                                                # ASCII
          "\u3063\u3083\u3085\u3087\u3041\u3043\u3045\u3047\u3049"  # っゃゅょぁぃぅぇぉ
          "\u30c3\u30e3\u30e5\u30e7\u30a1\u30a3\u30a5\u30a7\u30a9") # ッャュョァィゥェォ
    KINSOKU_HEAD = set(_k)
    lines = []
    for raw_line in text.split("\n"):
        current = ""
        for i, ch in enumerate(raw_line):
            test = current + ch
            w = pdfmetrics.stringWidth(test, font_name, font_size)
            if w > max_width and current:
                # 次の文字が禁則文字なら、現在の文字を次行に送る
                next_ch = raw_line[i] if i < len(raw_line) else ""
                if next_ch in KINSOKU_HEAD and len(current) > 1:
                    # 末尾1文字を次行に繰り下げて禁則文字と一緒にする
                    carry = current[-1]
                    lines.append(current[:-1])
                    current = carry + ch
                else:
                    lines.append(current)
                    current = ch
            else:
                current = test
        if current:
            lines.append(current)
    return lines if lines else [""]


def draw_note(c, y, note_num, text):
    """注釈を描画。描画前に必要高さを計算し、入りきらなければ何も描かずに改ページを要求する
    （ページ境界での部分描画→再描画による二重描画を防止）"""
    font_name = "IPAGothic"
    font_size = 5.5
    max_w = CONTENT_W - 4 * mm
    prefix = f"※{note_num}" if note_num else ""
    full_text = f"{prefix}{text}"
    lines = wrap_text(full_text, font_name, font_size, max_w)
    line_h = 2.8 * mm

    # 事前高さチェック: このページに全行入らなければ描画せず改ページ要求
    if y - len(lines) * line_h < MARGIN_BOTTOM:
        return y, True

    c.setFont(font_name, font_size)
    c.setFillColor(COLOR_SUBTLE)
    for line in lines:
        c.drawString(MARGIN_LEFT + 2 * mm, y, line)
        y -= line_h

    return y, False


def draw_contractor_section(c, y, contractor):
    """受託者情報セクション。描画前に必要高さを計算し、入りきらなければ何も描かずに
    改ページを要求する（部分描画→再描画による二重描画を防止）"""
    items = []
    if contractor.get("pen_name"):
        items.append(f"ペンネーム：{contractor['pen_name']}")
    if contractor.get("credit"):
        items.append(f"クレジット表記：{contractor['credit']}")
    items.append(f"受託者：{contractor['name']}")
    if contractor.get("address"):
        items.append(f"住所：{contractor['address']}")
    if contractor.get("phone"):
        items.append(f"電話番号：{contractor['phone']}")
    if contractor.get("email"):
        items.append(f"メールアドレス：{contractor['email']}")
    if contractor.get("invoice_number"):
        items.append(f"インボイス：{contractor['invoice_number']}")

    # 事前高さチェック
    if y - len(items) * 4 * mm < MARGIN_BOTTOM:
        return y, True

    c.setFont("IPAGothic", 8)
    c.setFillColor(COLOR_TEXT)
    for item in items:
        c.drawString(MARGIN_LEFT, y, item)
        y -= 4 * mm

    return y, False


def draw_bank_section(c, y, contractor=None):
    """口座情報記入欄"""
    c.setFont("IPAGothic", 7)
    c.setFillColor(COLOR_TEXT)
    c.drawString(MARGIN_LEFT, y, "受託者口座情報（初回お取引またはお振込口座に変更のある方）：")
    y -= 4 * mm

    bank_name = (contractor or {}).get("bank_name", "")
    if bank_name:
        lines = [
            f"{bank_name}・{(contractor or {}).get('bank_branch', '')}",
            f"{(contractor or {}).get('account_number', '')}・{(contractor or {}).get('account_type', '')}",
            f"{(contractor or {}).get('account_holder', '')}",
        ]
    else:
        lines = [
            "●●銀行・●●支店",
            "口座番号・口座種類（普通, 当座など）",
            "口座名義（読み仮名含む）",
        ]
    for line in lines:
        c.setFillColor(COLOR_SUBTLE if not bank_name else COLOR_TEXT)
        c.setFont("IPAGothic", 6.5)
        c.drawString(MARGIN_LEFT + 5 * mm, y, line)
        y -= 3.5 * mm

    return y


def generate_pdf(config, output_path):
    """条件明示書PDFを生成"""
    c = canvas.Canvas(str(output_path), pagesize=A4)
    c.setTitle("条件明示書（業務委託）")
    c.setAuthor(config["commissioner"].get("name", ""))

    proj = config["project"]
    contractor = config["contractor"]

    # ── ヘッダー ──
    y = draw_header(c, config)

    # ── 「合意対象事項」ヘッダー ──
    c.setFont("IPAGothic", 10)
    c.setFillColor(COLOR_PRIMARY)
    c.drawString(MARGIN_LEFT, y, "【合意対象事項】")
    y -= 6 * mm

    # ── テーブル行 ──
    rows = []

    # 1. タイトル
    rows.append((1, "タイトル", proj.get("title", ""), False))

    # 2. 原作者（あれば）
    if proj.get("original_author"):
        rows.append((2, "原作者", proj["original_author"], False))
        next_num = 3
    else:
        next_num = 2

    # 委託内容
    rows.append((next_num, "委託内容", proj.get("description", ""), True))
    next_num += 1

    # 納期
    rows.append((next_num, "納期（データ受領日）",
                 proj.get("delivery_deadline", "協議の上決定") + "　※１", False))
    deadline_num = next_num
    next_num += 1

    # 納品場所
    rows.append((next_num, "納品場所（提出先）",
                 proj.get("delivery_destination", ""), False))
    next_num += 1

    # 納品受領日
    acc_days = proj.get("acceptance_days", 10)
    acc_unit = "営業日" if proj.get("acceptance_business_days", False) else "日"
    rows.append((next_num, "納品受領日",
                 f"納期から{acc_days}{acc_unit}以内　※２", False))
    next_num += 1

    # 検査完了期日
    insp_days = proj.get("inspection_days", 14)
    insp_unit = "営業日" if proj.get("inspection_business_days", False) else "日"
    rows.append((next_num, "検査完了期日",
                 f"納品受領日から{insp_days}{insp_unit}以内　※３", False))
    next_num += 1

    # 報酬
    fee_num = next_num
    if proj.get("lump_sum") is not None:
        fee_text = f"一式：{proj['lump_sum']:,}円"
    elif proj.get("unit_price"):
        unit = proj.get("unit_label", "枚")
        qty = proj.get("estimated_quantity", "")
        fee_text = f"単価：{proj['unit_price']:,}円\n想定数量：{qty}"
    else:
        fee_text = "別途協議の上決定"
    rows.append((next_num, "業務委託料", fee_text + "　※４", True))
    next_num += 1

    # 支払期日
    rows.append((next_num, "支払期日",
                 proj.get("payment_deadline",
                          "納品受領日から60日以内の月末日（土日祝日の場合はその前営業日）"),
                 True))
    next_num += 1

    # 支払方法
    rows.append((next_num, "支払方法",
                 proj.get("payment_method",
                          "ご指定いただく口座への送金によるものとし、送金手数料は委託者の負担とします。"),
                 True))
    next_num += 1

    # 知的財産権
    ip_text = config.get("clauses", {}).get("ip_rights_text", "")
    if not ip_text:
        ip_text = "本委託により作成された成果物の著作権（著作権法第27条及び第28条の権利を含む）は、報酬の支払いをもって受託者から委託者に移転するものとします。"
    rows.append((next_num, "知的財産権", ip_text, True))
    next_num += 1

    # 秘密保持
    conf_text = config.get("clauses", {}).get("confidentiality_text", "")
    if not conf_text:
        conf_text = ("本委託条件の内容及び合意履行の過程で知り得たお互いの情報は、相手方の同意なく第三者に"
                     "提供しないことと合意いたします。また、お互いに名誉及びプライバシーを尊重することとし、"
                     "SNS等のインターネットの利用にあたっては、第三者の知的財産権、肖像権及びプライバシー権"
                     "並びに名誉・信用を害することとなるような投稿その他誹謗中傷等社会通念上不相当な投稿を"
                     "行わないようお互いに注意するものと合意いたします。")
    rows.append((next_num, "秘密保持等", conf_text, True))
    next_num += 1

    # 反社排除
    anti_text = config.get("clauses", {}).get("anti_organized_crime_text", "")
    if not anti_text:
        anti_text = ("委託者及び受託者は、暴力団員、暴力団員でなくなった日から５年を経過しない者その他これに"
                     "準ずる者（以下併せて「反社会的勢力」という。）のいずれにも該当しないこと、反社会的勢力"
                     "と一切の関係を有しておらず今後も有しないこと及び反社会的勢力を利用し若しくは利用されない"
                     "ことを表明し保証いたします。委託者又は受託者が、万が一、上記保証を違えた場合には、催告"
                     "その他の手続を要せず、直ちに相手方により、当事者間における全ての契約が解除されることに"
                     "同意いたします。")
    rows.append((next_num, "反社会的勢力の排除に\n関する事項についての同意", anti_text, True))

    # テーブル描画
    for num, label, value, is_long in rows:
        y, need_page = draw_table_row(c, y, num, label, value, is_long)
        if need_page:
            c.showPage()
            y = PAGE_H - MARGIN_TOP
            y, need_page = draw_table_row(c, y, num, label, value, is_long)
            if need_page:
                # 新しいページでも入りきらない＝法定記載事項が黙って欠落するため即エラー
                raise RuntimeError(
                    f"項目 {num}「{label}」が1ページに収まりません。"
                    f"テキストを短くするか分割してください（無言の欠落防止のため中断）。"
                )

    y -= 4 * mm

    # ── 受託者情報 ──
    y, need_page = draw_contractor_section(c, y, contractor)
    if need_page:
        c.showPage()
        y = PAGE_H - MARGIN_TOP
        y, need_page = draw_contractor_section(c, y, contractor)
        if need_page:
            raise RuntimeError("受託者情報セクションが1ページに収まりません（無言の欠落防止のため中断）。")

    y -= 3 * mm

    # ── 口座記入欄 ──
    y = draw_bank_section(c, y, contractor)
    y -= 4 * mm

    # ── 注釈 ──
    notes = config.get("notes", [])
    default_notes = [
        (1, "納期及び数量は、委託者・受託者間の協議を通じて形成されていく事項になります。"
            "設定にあたっては、受託者の意向及び作業進捗を十分に考慮し、互いに協議の上、"
            "合意するものとします。なお、単価には修正作業料も含まれます。"),
        (2, f"電子データにより提出された成果物を受領した後、{proj.get('acceptance_days', 10)}日以内の間に"
            "委託者は、当該成果物が委託データとしての一定水準を満たしていることを確認した時点で"
            "納品と認定（受領）するものと合意します。"),
        (3, "検査の合格には、委託者の確認通過が必要になります。"),
        (4, "業務委託料及び支払期日は、納期及び数量が確定した後、直ちに通知いたします。"),
    ]

    if not notes:
        notes = default_notes

    for note_num, text in notes:
        y, need_page = draw_note(c, y, note_num, text)
        if need_page:
            c.showPage()
            y = PAGE_H - MARGIN_TOP
            y, need_page = draw_note(c, y, note_num, text)
            if need_page:
                raise RuntimeError(f"注釈※{note_num}が1ページに収まりません（無言の欠落防止のため中断）。")

    c.save()
    print(f"PDF生成完了: {output_path}")


def main():
    parser = argparse.ArgumentParser(description="条件明示書PDF生成")
    parser.add_argument("--config", required=True, help="設定JSONファイルのパス")
    parser.add_argument("--output", required=True, help="出力PDFファイルのパス")
    args = parser.parse_args()

    config_path = Path(args.config)
    if not config_path.exists():
        print(f"Error: {config_path} が見つかりません", file=sys.stderr)
        sys.exit(1)

    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)

    generate_pdf(config, args.output)


if __name__ == "__main__":
    main()
