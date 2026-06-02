"""
清理孤立的人脸照片目录（数据库中不存在的用户）
"""
from pathlib import Path
import sys
sys.path.insert(0, '.')

from sqlalchemy import select
import asyncio
from database import AsyncSessionLocal
import models

async def cleanup_orphaned_faces():
    """清理孤立的照片目录"""
    known_faces_dir = Path("known_faces")
    
    # 获取数据库中所有用户的ID
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(models.User.id))
        db_user_ids = set([row[0] for row in result.all()])
    
    print(f"数据库中共有 {len(db_user_ids)} 个用户")
    print(f"用户ID列表: {sorted(db_user_ids)}\n")
    
    # 检查known_faces目录
    orphaned_dirs = []
    for user_dir in known_faces_dir.iterdir():
        if user_dir.is_dir():
            try:
                user_id = int(user_dir.name)
                if user_id not in db_user_ids:
                    orphaned_dirs.append(user_dir)
                    print(f"⚠️  发现孤立目录: {user_dir.name} (不在数据库中)")
            except ValueError:
                print(f"⚠️  无效目录名: {user_dir.name}")
    
    if orphaned_dirs:
        print(f"\n共发现 {len(orphaned_dirs)} 个孤立目录")
        response = input("是否删除这些目录？(y/n): ")
        
        if response.lower() == 'y':
            import shutil
            for dir_path in orphaned_dirs:
                shutil.rmtree(dir_path)
                print(f"✅ 已删除: {dir_path}")
            print("\n清理完成！请重启服务。")
        else:
            print("\n已取消操作")
    else:
        print("\n✅ 没有发现孤立的照片目录")

if __name__ == "__main__":
    asyncio.run(cleanup_orphaned_faces())

