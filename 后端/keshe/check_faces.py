import os
from pathlib import Path

known_faces_dir = Path("known_faces")
total_images = 0

print("=== 已知人脸目录统计 ===\n")
for user_dir in sorted(known_faces_dir.iterdir()):
    if user_dir.is_dir():
        jpg_files = list(user_dir.glob("*.jpg"))
        count = len(jpg_files)
        total_images += count
        print(f"用户 {user_dir.name}: {count} 张照片")

print(f"\n总计: {total_images} 张照片")
print(f"用户数: {len(list(known_faces_dir.iterdir()))} 人")
print(f"平均每人: {total_images / len(list(known_faces_dir.iterdir())):.1f} 张")
