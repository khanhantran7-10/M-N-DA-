import os
import shutil
import zipfile
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

WORKSPACE = os.getcwd()
PACKAGE_NAME = "BTVN SS3 DA KHÁ"
DEST_DIR = os.path.join(WORKSPACE, PACKAGE_NAME)
ZIP_PATH = os.path.join(WORKSPACE, f"{PACKAGE_NAME}.zip")

print("=" * 85)
print(f"ĐÓNG GÓI BÀI LÀM VÀO THƯ MỤC: {PACKAGE_NAME}")
print("=" * 85)

# 1. Tạo thư mục đích (giữ lại ảnh trong screenshots/ nếu người dùng đã thả sẵn khi chạy lại để re-zip)
os.makedirs(DEST_DIR, exist_ok=True)
screenshots_dir = os.path.join(DEST_DIR, "screenshots")
os.makedirs(screenshots_dir, exist_ok=True)

# Dọn sạch các tệp/thư mục cũ trừ screenshots/ để tránh file rác thừa
for item in os.listdir(DEST_DIR):
    if item == "screenshots":
        continue
    item_path = os.path.join(DEST_DIR, item)
    if os.path.isdir(item_path):
        shutil.rmtree(item_path)
    else:
        os.remove(item_path)

# 2. Danh sách các file sản phẩm bàn giao cần gom & copy
copied_items = []

# 2.1 Báo cáo Markdown / PDF
for fname in sorted(os.listdir(WORKSPACE)):
    if fname.startswith("BAO_CAO_PHAN_TICH_HIGHLANDS_M3") and fname.lower().endswith((".md", ".pdf")):
        src = os.path.join(WORKSPACE, fname)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(DEST_DIR, fname))
            copied_items.append(fname)

# 2.2 Dữ liệu đã làm sạch / bảng tổng hợp
for fname in ["highlands_merged_clean_data.csv", "highlands_merged_clean_data.xlsx"]:
    src = os.path.join(WORKSPACE, fname)
    if os.path.isfile(src):
        shutil.copy2(src, os.path.join(DEST_DIR, fname))
        copied_items.append(fname)

# 2.3 Toàn bộ thư mục biểu đồ charts/
charts_src = os.path.join(WORKSPACE, "charts")
charts_dst = os.path.join(DEST_DIR, "charts")
if os.path.isdir(charts_src):
    shutil.copytree(charts_src, charts_dst)
    copied_items.append("charts/")

# 2.4 Các script Python phân tích cốt lõi (.py)
for fname in ["step1_data_audit.py", "step2_merge_and_correlation.py", "step3_visualizations.py"]:
    src = os.path.join(WORKSPACE, fname)
    if os.path.isfile(src):
        shutil.copy2(src, os.path.join(DEST_DIR, fname))
        copied_items.append(fname)

# 3. Đóng gói thêm file nén .zip bằng thư viện zipfile (bao gồm cả thư mục trống screenshots/)
with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for root, dirs, files in os.walk(DEST_DIR):
        rel_root = os.path.relpath(root, WORKSPACE)
        if not files and not dirs:
            # Bảo toàn thư mục trống (screenshots/) bên trong file zip
            zf.writestr(rel_root.replace("\\", "/") + "/", "")
        for f in sorted(files):
            full_path = os.path.join(root, f)
            arcname = os.path.relpath(full_path, WORKSPACE).replace("\\", "/")
            zf.write(full_path, arcname)

print(f"\n[1] Đã gom {len(copied_items)} hạng mục vào thư mục: {DEST_DIR}")
print(f"[2] Đã tạo sẵn file nén dự phòng (.zip): {ZIP_PATH} ({os.path.getsize(ZIP_PATH)/1024:.1f} KB)")

# 4. In cấu trúc cây thư mục (Directory Tree) của BTVN SS3 DA KHÁ
def print_tree(start_path: str, prefix: str = ""):
    entries = sorted(os.listdir(start_path), key=lambda x: (not os.path.isdir(os.path.join(start_path, x)), x.lower()))
    for idx, entry in enumerate(entries):
        full_path = os.path.join(start_path, entry)
        is_last = idx == len(entries) - 1
        connector = "└── " if is_last else "├── "
        if os.path.isdir(full_path):
            sub_count = len(os.listdir(full_path))
            suffix = " (thư mục trống — sẵn sàng thả ảnh minh chứng)" if sub_count == 0 else f" ({sub_count} tệp)"
            print(f"{prefix}{connector}{entry}/{suffix}")
            extension = "    " if is_last else "│   "
            print_tree(full_path, prefix + extension)
        else:
            size_kb = os.path.getsize(full_path) / 1024
            print(f"{prefix}{connector}{entry}  ({size_kb:.1f} KB)")

print("\n[3] CẤU TRÚC CÂY THƯ MỤC (DIRECTORY TREE):")
print("-" * 85)
print(f"{PACKAGE_NAME}/")
print_tree(DEST_DIR)
print("-" * 85)

# Xác nhận danh sách nội dung trong file zip
with zipfile.ZipFile(ZIP_PATH, "r") as zf:
    print(f"\n[4] KIỂM TRA NỘI DUNG TRONG FILE NÉN ({os.path.basename(ZIP_PATH)} — {len(zf.namelist())} mục):")
    for info in zf.infolist():
        print(f"  - {info.filename} ({info.file_size/1024:.1f} KB)")
