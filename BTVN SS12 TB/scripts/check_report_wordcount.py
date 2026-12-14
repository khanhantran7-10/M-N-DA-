# -*- coding: utf-8 -*-
"""
Đếm chính xác số từ trong Bao_cao_phan_tich_PNJ_M2.md:
- Số từ văn bản thuần (loại trừ bảng Markdown và dòng phân cách)
- Số từ văn bản thuần không gồm tiêu đề Markdown
- Tổng số từ toàn tệp (bao gồm cả bảng Markdown)
"""

from pathlib import Path
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPORT_PATH = Path(__file__).resolve().parent.parent / "Bao_cao_phan_tich_PNJ_M2.md"


def count_words(text: str) -> int:
    # Loại bỏ ký hiệu markdown trang trí đơn thuần (** , `, #, ---) nhưng giữ nguyên từ và số
    cleaned = re.sub(r"[`*#|]", " ", text)
    cleaned = re.sub(r"(?m)^\s*---+\s*$", " ", cleaned)
    tokens = [tok for tok in cleaned.split() if re.search(r"[A-Za-zÀ-ỹ0-9]", tok)]
    return len(tokens)


def main() -> None:
    raw = REPORT_PATH.read_text(encoding="utf-8")
    lines = raw.splitlines()

    prose_lines = []
    prose_no_heading_lines = []
    table_lines = []

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            table_lines.append(line)
        elif re.match(r"^-{3,}$", stripped):
            continue
        else:
            prose_lines.append(line)
            if not stripped.startswith("#"):
                prose_no_heading_lines.append(line)

    prose_words = count_words("\n".join(prose_lines))
    prose_no_heading_words = count_words("\n".join(prose_no_heading_lines))
    table_words = count_words("\n".join(table_lines))
    total_words = count_words(raw)

    # Cũng kiểm tra theo cách đếm split() chuẩn đơn giản (giống MS Word)
    raw_prose_split = len("\n".join(prose_lines).split())
    raw_total_split = len(raw.split())

    print("=== KIỂM ĐỊNH DUNG LƯỢNG TỪ: Bao_cao_phan_tich_PNJ_M2.md ===")
    print(f"1. Số từ văn bản thuần (loại trừ bảng Markdown)         : {prose_words} từ (split thô: {raw_prose_split})")
    print(f"2. Số từ văn bản thuần (loại trừ bảng & tiêu đề #)      : {prose_no_heading_words} từ")
    print(f"3. Số từ riêng trong bảng Markdown                      : {table_words} từ")
    print(f"4. Tổng số từ toàn tệp (bao gồm bảng Markdown)          : {total_words} từ (split thô: {raw_total_split})")

    in_range = 500 <= prose_words <= 650
    print(f"\nĐánh giá chuẩn [500 - 650 từ] cho văn bản thuần         : {'PASS' if in_range else 'FAIL (Cần biên tập lại)'}")


if __name__ == "__main__":
    main()
