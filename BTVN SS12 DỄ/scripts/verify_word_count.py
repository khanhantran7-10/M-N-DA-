import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT_PATH = os.path.join(BASE_DIR, "Bao_cao_phan_tich_PNJ.md")

with open(REPORT_PATH, "r", encoding="utf-8") as f:
    lines = f.readlines()

full_text = "".join(lines)

# Separate prose lines vs markdown table lines
prose_lines = [line for line in lines if not line.lstrip().startswith("|")]
table_lines = [line for line in lines if line.lstrip().startswith("|")]

prose_text = "".join(prose_lines)
table_text = "".join(table_lines)

def count_words_clean(text: str) -> int:
    # Remove markdown formatting characters (#, *, `, ---, |, etc.) while preserving words/numbers
    cleaned = re.sub(r"[#*_`>|]", " ", text)
    cleaned = re.sub(r"\s-\s|---|–", " ", cleaned)
    tokens = [t for t in cleaned.split() if re.search(r"[0-9A-Za-zÀ-ỹ]", t)]
    return len(tokens)

def count_words_whitespace(text: str) -> int:
    return len(text.split())

prose_clean = count_words_clean(prose_text)
prose_ws = count_words_whitespace(prose_text)
table_clean = count_words_clean(table_text)
total_clean = count_words_clean(full_text)
total_ws = count_words_whitespace(full_text)

print("=" * 80)
print("KIỂM ĐẾM SỐ TỪ BÁO CÁO QUẢN TRỊ: Bao_cao_phan_tich_PNJ.md")
print("=" * 80)
print(f"- Số từ phần VĂN BẢN (không tính bảng, lọc ký hiệu Markdown): {prose_clean} từ")
print(f"- Số từ phần VĂN BẢN (không tính bảng, split khoảng trắng)  : {prose_ws} từ")
print(f"- Số từ phần BẢNG KPI (lọc ký hiệu Markdown)                : {table_clean} từ")
print(f"- TỔNG SỐ TỪ toàn tệp (cả văn bản + bảng, lọc ký hiệu MD)   : {total_clean} từ")
print(f"- TỔNG SỐ TỪ toàn tệp (cả văn bản + bảng, split thô)        : {total_ws} từ")

in_range_clean = 450 <= prose_clean <= 600
in_range_ws = 450 <= prose_ws <= 600
print(f"\n=> Trạng thái chuẩn 450–600 từ (phần văn bản - lọc MD)  : {'PASS' if in_range_clean else 'FAIL'}")
print(f"=> Trạng thái chuẩn 450–600 từ (phần văn bản - split thô): {'PASS' if in_range_ws else 'FAIL'}")
