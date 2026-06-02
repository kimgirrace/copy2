"""
测试删除用户功能
"""
import requests
import sys

# 配置
BASE_URL = "http://localhost:8000"

def test_delete_user(user_id):
    """测试删除指定用户"""
    print(f"\n{'='*60}")
    print(f"测试删除用户 ID: {user_id}")
    print(f"{'='*60}\n")
    
    # 1. 检查照片目录是否存在
    from pathlib import Path
    face_dir = Path(f"known_faces/{user_id}")
    if face_dir.exists():
        print(f"✅ 找到照片目录: {face_dir}")
        files = list(face_dir.glob("*.jpg"))
        print(f"   包含 {len(files)} 张照片")
    else:
        print(f"❌ 照片目录不存在: {face_dir}")
    
    # 2. 调用删除API
    try:
        response = requests.delete(f"{BASE_URL}/api/users/{user_id}")
        
        if response.status_code == 200:
            print(f"\n✅ API返回成功: {response.json()}")
        else:
            print(f"\n❌ API返回错误: {response.status_code}")
            print(f"   {response.text}")
            return
        
        # 3. 检查照片目录是否被删除
        if face_dir.exists():
            print(f"\n⚠️  警告: 照片目录仍然存在！")
            print(f"   路径: {face_dir}")
        else:
            print(f"\n✅ 照片目录已被删除")
            
    except Exception as e:
        print(f"\n❌ 请求失败: {e}")
        print(f"   请确保服务正在运行: {BASE_URL}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        user_id = sys.argv[1]
        test_delete_user(user_id)
    else:
        print("使用方法: python test_delete.py <用户ID>")
        print("例如: python test_delete.py 10")
