import os
import shutil
import zipfile
import sys

# Ensure UTF-8 console output on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

WORKSPACE_DIR = os.getcwd()
TARGET_FOLDER_NAME = "BTVN SS3 DA KHÁ"
TARGET_DIR = os.path.join(WORKSPACE_DIR, TARGET_FOLDER_NAME)
ZIP_PATH = os.path.join(WORKSPACE_DIR, f"{TARGET_FOLDER_NAME}.zip")

# Danh sách sản phẩm bàn giao cần gom
DELIVERABLE_FILES = [
    "BAO_CAO_PHAN_TICH_HIGHLANDS_M3.md",
    "highlands_merged_clean_data.csv",
    "highlands_merged_clean_data.xlsx",
    "step1_data_audit.py",
    "step2_merge_and_correlation.py",
    "step3_visualizations.py",
]
DELIVERABLE_DIRS = [
    "charts",
]
EMPTY_SUBDIRS = [
    "screenshots",
]

print("=" * 80)
print(f"ĐÓNG GÓI SẢN PHẨM BÀN GIAO VÀO THƯ MỤC: '{TARGET_FOLDER_NAME}'")
print("=" * 80)

# 1. Tạo mới (hoặc làm sạch nếu đã tồn tại để tránh file rác cũ, giữ nguyên ảnh trong screenshots nếu có)
os.makedirs(TARGET_DIR, exist_ok=True)
print(f"[1] Đã tạo/xác nhận thư mục đích: {TARGET_DIR}")

# 2. Copy các file sản phẩm bàn giao
copied_files = []
missing_items = []

print("\n[2] Sao chép các tệp sản phẩm bàn giao:")
for fname in DELIVERABLE_FILES:
    src = os.path.join(WORKSPACE_DIR, fname)
    dst = os.path.join(TARGET_DIR, fname)
    if os.path.isfile(src):
        shutil.copy2(src, dst)
        size_kb = os.path.getsize(dst) / 1024
        copied_files.append(fname)
        print(f"  + [OK] {fname} ({size_kb:.1f} KB)")
    else:
        missing_items.append(fname)
        print(f"  ! [MISSING] Không tìm thấy: {fname}")

# Copy các thư mục biểu đồ (charts/)
for dname in DELIVERABLE_DIRS:
    src_dir = os.path.join(WORKSPACE_DIR, dname)
    dst_dir = os.path.join(TARGET_DIR, dname)
    if os.path.isdir(src_dir):
        if os.path.exists(dst_dir):
            shutil.rmtree(dst_dir)
        shutil.copytree(src_dir, dst_dir)
        n_files = sum(len(files) for _, _, files in os.walk(dst_dir))
        print(f"  + [OK] {dname}/ ({n_files} tệp)")
    else:
        missing_items.append(dname)
        print(f"  ! [MISSING] Không tìm thấy thư mục: {dname}/")

# Tạo thư mục con trống screenshots/
for sub in EMPTY_SUBDIRS:
    sub_path = os.path.join(TARGET_DIR, sub)
    os.makedirs(sub_path, exist_ok=True)
    print(f"  + [OK] Tạo thư mục con trống: {sub}/")

# 3. Đóng gói file nén .zip bằng thư viện zipfile (giữ cả thư mục trống screenshots/)
print(f"\n[3] Đóng gói bản nén dự phòng bằng zipfile: {os.path.basename(ZIP_PATH)}")
with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for root, dirs, files in os.walk(TARGET_DIR):
        rel_root = os.path.relpath(root, WORKSPACE_DIR).replace("\\", "/")
        # Ghi nhận thư mục trống (như screenshots/) vào file zip
        if not dirs and not files:
            zf.writestr(rel_root + "/", "")
        for f in sorted(files):
            full_path = os.path.join(root, f)
            arcname = os.path.relpath(full_path, WORKSPACE_DIR).replace("\\", "/")
            zf.write(full_path, arcname)

zip_size_kb = os.path.getsize(ZIP_PATH) / 1024
print(f"  + [OK] Đã tạo tệp nén: {ZIP_PATH} ({zip_size_kb:.1f} KB)")

# 4. In cấu trúc cây thư mục (Directory Tree) của 'BTVN SS3 DA KHÁ'
print("\n[4] CẤU TRÚC CÂY THƯ MỤC (DIRECTORY TREE):")
print("-" * 80)

def print_tree(dir_path: str, prefix: str = ""):
    entries = sorted(os.listdir(dir_path), key=lambda x: (not os.path.isdir(os.path.join(dir_path, x)), x.lower()))
    for idx, entry in enumerate(entries):
        full_path = os.path.join(dir_path, entry)
        is_last = idx == len(entries) - 1
        connector = "└── " if is_last else "├── "
        if os.path.isdir(full_path):
            sub_entries = os.listdir(full_path)
            tag = " (trống - sẵn sàng thả ảnh minh chứng)" if len(sub_entries) == 0 else f" ({len(sub_entries)} tệp)"
            print(f"{prefix}{connector}{entry}/{tag}")
            extension = "    " if is_last else "│   "
            print_tree(full_path, prefix + extension)
        else:
            size_kb = os.path.getsize(full_path) / 1024
            print(f"{prefix}{connector}{entry} ({size_kb:.1f} KB)")

print(f"{TARGET_FOLDER_NAME}/")
print_tree(TARGET_DIR)

if missing_items:
    print(f"\nCẢNH BÁO: Có {len(missing_items)} mục bị thiếu: {missing_items}")
else:
    print("\n=> XÁC NHẬN: Đã gom ĐẦY ĐỦ 100% sản phẩm bàn giao, không thiếu tệp nào!")
