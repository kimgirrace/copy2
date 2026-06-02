# backend/main.py
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
import os
import base64
from datetime import datetime
from loguru import logger

# 导入模块
import models, schemas, crud, database

# 创建 FastAPI 实例
app = FastAPI(
    title="智能校园门禁系统后端 API", 
    version="2.0",
    description="基于人脸识别的智能校园门禁管理系统",
    docs_url="/docs",
    redoc_url="/redoc"
)

# --- 配置跨域 ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 配置文件上传目录 ---
UPLOAD_DIR = "uploads"
KNOWN_FACES_DIR = "known_faces"
UNKNOWN_FACES_DIR = "unknown_uploads"

for directory in [UPLOAD_DIR, KNOWN_FACES_DIR, UNKNOWN_FACES_DIR]:
    os.makedirs(directory, exist_ok=True)

# --- 挂载静态文件服务 ---
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# --- 本地视频文件路径（用于实时监控模拟）---
VIDEO_FILE_PATH = "sample_video4.mp4"  # 默认视频，可通过 /api/video/upload 更换


# --- 启动事件 ---
@app.on_event("startup")
async def on_startup():
    try:
        await database.create_tables()
        logger.info("✅ 数据库表已检查/创建完成")
        
        # 测试数据库连接
        async with database.AsyncSessionLocal() as session:
            await session.execute(select(1))
            logger.info("✅ 数据库连接测试成功")
        
        # 初始化人脸识别器
        try:
            crud.init_face_recognizer()
            logger.info("✅ 人脸识别器初始化完成")
        except Exception as e:
            logger.warning(f"⚠️ 人脸识别器初始化失败: {str(e)}")
        
        logger.info("🚀 智能校园门禁系统启动成功")
        logger.info(f"📊 数据库类型: {'MySQL' if 'mysql' in database.SQLALCHEMY_DATABASE_URL else 'SQLite'}")
    except Exception as e:
        logger.error(f"❌ 数据库初始化失败: {str(e)}")
        logger.error("请检查数据库配置和连接信息")
        raise


# --- 首页 ---
@app.get("/")
def read_root():
    return {
        "message": "欢迎使用智能校园门禁系统 API",
        "version": "2.0",
        "docs": "/docs"
    }


# ==================== 实时监控接口 ====================

@app.get("/api/recognition/results")
async def get_recognition_results(
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(database.get_db)
):
    """获取识别结果列表"""
    records = await crud.get_access_records(db, limit=limit, offset=skip)
    
    return [
        {
            "name": record.user_name,
            "type": "已注册用户",
            "time": record.timestamp.strftime("%H:%M:%S"),
            "passType": record.result
        }
        for record in records
    ]


@app.get("/api/today/stats")
async def get_today_stats(db: AsyncSession = Depends(database.get_db)):
    """获取今日统计数据"""
    return await crud.get_today_stats(db)


@app.post("/api/recognize/", response_model=schemas.RecognitionResponse)
async def recognize_face(
    request: schemas.RecognitionRequest,
    db: AsyncSession = Depends(database.get_db)
):
    """实时人脸识别"""
    try:
        result = await crud.recognize_face(
            image_data=request.image_data,
            db=db,
            access_point=request.access_point
        )
        return result
    except Exception as e:
        logger.error(f"识别接口错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"识别失败: {str(e)}")


@app.post("/api/recognize/upload/")
async def recognize_from_upload(
    file: UploadFile = File(...),
    access_point: str = "主校门",
    db: AsyncSession = Depends(database.get_db)
):
    """通过上传图片进行人脸识别"""
    try:
        # 保存上传的文件
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{file.filename}"
        filepath = os.path.join(UNKNOWN_FACES_DIR, filename)
        
        with open(filepath, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # 转换为base64
        base64_image = base64.b64encode(content).decode("utf-8")
        
        # 调用识别
        result = await crud.recognize_face(
            image_data=base64_image,
            db=db,
            access_point=access_point
        )
        
        return {
            "result": result,
            "image_path": filepath
        }
        
    except Exception as e:
        logger.error(f"上传识别失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"识别失败: {str(e)}")


# 本地视频流接口（模拟实时监控）
@app.get("/api/video/stream")
async def get_video_stream():
    """获取本地视频流（模拟摄像头）"""
    if not os.path.exists(VIDEO_FILE_PATH):
        logger.error(f"视频文件不存在: {VIDEO_FILE_PATH}")
        raise HTTPException(status_code=404, detail="视频文件不存在")
    
    logger.info(f"正在返回视频流: {VIDEO_FILE_PATH}")
    
    return FileResponse(
        VIDEO_FILE_PATH,
        media_type="video/mp4",
        headers={
            "Accept-Ranges": "bytes",
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0"
        }
    )


@app.get("/api/video/info")
async def get_video_info():
    """获取视频文件信息"""
    if not os.path.exists(VIDEO_FILE_PATH):
        return {
            "exists": False,
            "message": "视频文件不存在"
        }
    
    file_size = os.path.getsize(VIDEO_FILE_PATH)
    return {
        "exists": True,
        "path": VIDEO_FILE_PATH,
        "size": file_size,
        "stream_url": "/api/video/stream"
    }


@app.post("/api/video/upload")
async def upload_video(file: UploadFile = File(...)):
    """上传新视频文件替换当前监控视频"""
    global VIDEO_FILE_PATH

    if not file.filename or not file.filename.lower().endswith(('.mp4', '.avi', '.mov', '.mkv', '.webm')):
        raise HTTPException(status_code=400, detail="仅支持 mp4/avi/mov/mkv/webm 格式")

    videos_dir = os.path.join(os.path.dirname(__file__), "videos")
    os.makedirs(videos_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{file.filename}"
    filepath = os.path.join(videos_dir, filename)

    with open(filepath, "wb") as buffer:
        content = await file.read()
        buffer.write(content)

    VIDEO_FILE_PATH = filepath
    logger.info(f"视频已更换: {filepath}")

    return {
        "success": True,
        "message": "视频已更换",
        "path": filepath,
        "size": os.path.getsize(filepath)
    }


# ==================== 人脸录入接口 ====================

@app.post("/api/enroll/", status_code=201)
async def submit_enrollment(
    name: str = Form(..., description="姓名"),
    student_id: str = Form(..., description="学号/工号"),
    role: str = Form(default="student", description="角色"),
    gender: str = Form(default="男", description="性别"),
    department: Optional[str] = Form(None, description="院系/部门"),
    phone: Optional[str] = Form(None, description="联系电话"),
    files: List[UploadFile] = File(..., description="人脸照片（可多张）"),
    db: AsyncSession = Depends(database.get_db)
):
    """人脸录入（提交用户信息和照片）"""
    try:
        # 验证必填字段
        if not name or not name.strip():
            raise HTTPException(status_code=400, detail="姓名不能为空")
        
        if not student_id or not student_id.strip():
            raise HTTPException(status_code=400, detail="学号/工号不能为空")
        
        if not files or len(files) == 0:
            raise HTTPException(status_code=400, detail="请上传人脸照片")

        # 创建用户
        user_data = schemas.UserCreate(
            name=name,
            student_id=student_id,
            role=role,
            gender=gender,
            department=department,
            phone=phone,
        )

        user = await crud.create_user(db, user_data)

        # 保存所有上传的照片到 known_faces/{user_id}/ 目录
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        user_face_dir = os.path.join(KNOWN_FACES_DIR, str(user.id))
        os.makedirs(user_face_dir, exist_ok=True)

        first_filepath = None
        for i, file in enumerate(files):
            if not file.filename:
                continue
            ext = os.path.splitext(file.filename)[1].lower()
            if ext not in ('.png', '.jpg', '.jpeg', '.bmp'):
                continue
            filename = f"{timestamp}_{i}_{file.filename}"
            filepath = os.path.join(user_face_dir, filename)
            with open(filepath, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
            logger.info(f"照片已保存: {filepath}")
            if first_filepath is None:
                first_filepath = filepath

        if first_filepath is None:
            raise HTTPException(status_code=400, detail="未上传有效的图片文件")

        # 更新头像路径为第一张图片
        await crud.update_user(db, user.id, schemas.UserUpdate(avatar_path=first_filepath))
        
        # 重新训练人脸识别器
        try:
            await crud.retrain_face_recognizer()
            logger.info("人脸识别器已重新训练")
        except Exception as e:
            logger.warning(f"重新训练识别器失败: {str(e)}")
        
        logger.info(f"人脸录入成功: {name} ({student_id})")
        
        return {
            "success": True,
            "message": "录入成功",
            "user_id": user.id,
            "avatar_path": first_filepath
        }
        
    except HTTPException:
        raise
    except ValueError as e:
        logger.error(f"录入数据错误: {str(e)}")
        raise HTTPException(status_code=400, detail=f"数据格式错误: {str(e)}")
    except Exception as e:
        logger.error(f"人脸录入失败: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"录入失败: {str(e)}")


@app.post("/api/retrain/")
async def retrain_model():
    """手动重新训练人脸识别模型"""
    try:
        await crud.retrain_face_recognizer()
        return {
            "success": True,
            "message": "人脸识别模型重新训练完成"
        }
    except Exception as e:
        logger.error(f"重新训练模型失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"重新训练失败: {str(e)}")


# ==================== 告警管理接口 ====================

@app.get("/api/alarms/")
async def get_alarm_list(
    alarm_type: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 100,
    db: AsyncSession = Depends(database.get_db)
):
    """获取告警列表"""
    alarms = await crud.get_alarms(db, alarm_type=alarm_type, status=status, limit=limit)
    
    return [
        {
            "id": f"{alarm.timestamp.strftime('%Y%m%d')}{alarm.id:03d}",
            "identity": alarm.name,
            "type": alarm.alarm_type,
            "time": alarm.timestamp.strftime("%H:%M:%S"),
            "location": alarm.location,
            "status": alarm.status
        }
        for alarm in alarms
    ]


@app.put("/api/alarms/{alarm_id}/status")
async def handle_alarm(
    alarm_id: int,
    action: str,  # processed / ignored
    handled_by: Optional[str] = None,
    db: AsyncSession = Depends(database.get_db)
):
    """处理告警"""
    status = "已处理" if action == "processed" else "已忽略"
    alarm = await crud.update_alarm_status(db, alarm_id, status, handled_by)
    
    if not alarm:
        raise HTTPException(status_code=404, detail="告警记录未找到")
    
    return {
        "success": True,
        "message": "操作完成"
    }


# ==================== 权限管理接口 ====================

@app.get("/api/users/")
async def get_user_list(
    skip: int = 0,
    limit: int = 100,
    role: Optional[str] = None,
    db: AsyncSession = Depends(database.get_db)
):
    """获取用户列表（权限管理）"""
    users = await crud.get_users(db, skip=skip, limit=limit, role=role)
    
    return [
        {
            "id": user.id,
            "name": user.name,
            "role": user.role,
            "permissions": {
                "area": user.department or "校门/宿舍",
                "time": "全天" if user.is_allowed else "禁止通行",
                "status": "启用" if user.is_allowed else "禁用"
            }
        }
        for user in users
    ]


@app.get("/api/users/{user_id}", response_model=schemas.UserResponse)
async def get_user(user_id: int, db: AsyncSession = Depends(database.get_db)):
    """获取单个用户信息"""
    user = await crud.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户未找到")
    return user


@app.put("/api/users/{user_id}")
async def update_user(
    user_id: int,
    user_update: schemas.UserUpdate,
    db: AsyncSession = Depends(database.get_db)
):
    """更新用户信息"""
    user = await crud.update_user(db, user_id, user_update)
    if not user:
        raise HTTPException(status_code=404, detail="用户未找到")
    return {"success": True, "message": "更新成功"}


@app.put("/api/users/{user_id}/permission")
async def update_permission(
    user_id: int,
    permissions: dict,
    db: AsyncSession = Depends(database.get_db)
):
    """更新用户通行权限"""
    if "is_allowed" not in permissions:
        raise HTTPException(status_code=400, detail="请求体必须包含 is_allowed 字段")
    
    user = await crud.update_user_permission(db, user_id, permissions)
    if not user:
        raise HTTPException(status_code=404, detail="用户未找到")
    
    return {
        "success": True,
        "message": "权限已保存并同步至闸机"
    }


@app.delete("/api/users/{user_id}")
async def delete_user(user_id: int, db: AsyncSession = Depends(database.get_db)):
    """删除用户"""
    user = await crud.delete_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户未找到")
    return {"message": "用户删除成功"}


@app.get("/api/permission/logs")
async def get_permission_logs(db: AsyncSession = Depends(database.get_db)):
    """获取权限变更日志（示例数据）"""
    # 这里返回示例日志，实际应该从数据库查询
    return [
        {
            "time": "2026-05-27 10:00",
            "operator": "管理员A",
            "type": "权限修改",
            "targetUser": "张三",
            "content": "通行时段变更为全天",
            "result": "成功"
        },
        {
            "time": "2026-05-27 10:05",
            "operator": "管理员B",
            "type": "临时授权",
            "targetUser": "访客001",
            "content": "有效期2小时",
            "result": "成功"
        }
    ]


# ==================== 统计报表接口 ====================

@app.get("/api/report/stats")
async def get_report_stats(db: AsyncSession = Depends(database.get_db)):
    """获取报表统计数据"""
    return await crud.get_report_stats(db)


@app.get("/api/report/attendance")
async def get_attendance_data(db: AsyncSession = Depends(database.get_db)):
    """获取考勤统计数据"""
    return await crud.get_attendance_data(db)


@app.get("/api/report/alerts")
async def get_report_alerts(
    limit: int = 20,
    db: AsyncSession = Depends(database.get_db)
):
    """获取最新异常通行告警"""
    alarms = await crud.get_alarms(db, limit=limit)
    
    return [
        {
            "time": alarm.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "name": alarm.name,
            "id": "20260001",  # 示例学号
            "location": alarm.location,
            "type": alarm.alarm_type,
            "status": alarm.status
        }
        for alarm in alarms
    ]


@app.get("/api/stats/summary", response_model=schemas.StatisticsResponse)
async def get_stats(db: AsyncSession = Depends(database.get_db)):
    """获取系统统计数据"""
    return await crud.get_statistics(db)


# ==================== 健康检查 ====================

@app.get("/health")
def health_check():
    """健康检查接口"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }


if __name__ == "__main__":
    import uvicorn
    logger.add("logs/app_{time:YYYY-MM-DD}.log", rotation="00:00", retention="30 days")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
