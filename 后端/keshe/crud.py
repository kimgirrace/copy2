# backend/crud.py
from sqlalchemy import select, update, delete, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
import models
import schemas
from typing import Optional, List
from datetime import datetime, timedelta
from loguru import logger
from pathlib import Path
import cv2
import numpy as np
import base64
import os


# --- 用户操作 ---
async def get_users(db: AsyncSession, skip: int = 0, limit: int = 100, role: Optional[str] = None):
    """获取用户列表，支持按角色筛选"""
    query = select(models.User).offset(skip).limit(limit)
    
    if role:
        query = query.where(models.User.role == role)
    
    result = await db.execute(query)
    return result.scalars().all()


async def get_user_by_id(db: AsyncSession, user_id: int):
    """根据ID获取用户"""
    result = await db.execute(select(models.User).where(models.User.id == user_id))
    return result.scalar_one_or_none()


async def get_user_by_student_id(db: AsyncSession, student_id: str):
    """根据学号/工号获取用户"""
    result = await db.execute(select(models.User).where(models.User.student_id == student_id))
    return result.scalar_one_or_none()


async def create_user(db: AsyncSession, user: schemas.UserCreate):
    """创建新用户（人脸录入）"""
    try:
        # 检查学号是否已存在
        existing = await get_user_by_student_id(db, user.student_id)
        if existing:
            raise ValueError(f"学号/工号 {user.student_id} 已存在")
        
        db_user = models.User(**user.model_dump())
        db.add(db_user)
        await db.commit()
        await db.refresh(db_user)
        logger.info(f"创建用户成功: {db_user.name} ({db_user.student_id})")
        return db_user
    except Exception as e:
        await db.rollback()
        logger.error(f"创建用户失败: {str(e)}")
        raise


async def update_user(db: AsyncSession, user_id: int, user_update: schemas.UserUpdate):
    """更新用户信息"""
    try:
        update_data = user_update.model_dump(exclude_unset=True)
        if not update_data:
            return None
        
        stmt = update(models.User).where(models.User.id == user_id).values(**update_data)
        await db.execute(stmt)
        await db.commit()

        result = await db.execute(select(models.User).where(models.User.id == user_id))
        return result.scalar_one_or_none()
    except Exception as e:
        await db.rollback()
        logger.error(f"更新用户信息失败: {str(e)}")
        raise


async def update_user_permission(db: AsyncSession, user_id: int, permissions: dict):
    """更新用户权限"""
    try:
        stmt = update(models.User).where(models.User.id == user_id).values(
            is_allowed=permissions.get("is_allowed")
        )
        await db.execute(stmt)
        await db.commit()

        result = await db.execute(select(models.User).where(models.User.id == user_id))
        user = result.scalar_one_or_none()
        
        if user:
            logger.info(f"更新用户权限: {user.name} -> {'允许' if user.is_allowed else '禁止'}")
        
        return user
    except Exception as e:
        await db.rollback()
        logger.error(f"更新用户权限失败: {str(e)}")
        raise


async def delete_user(db: AsyncSession, user_id: int):
    """删除用户（同时删除人脸照片）"""
    try:
        result = await db.execute(select(models.User).where(models.User.id == user_id))
        user = result.scalar_one_or_none()
        
        if not user:
            logger.warning(f"用户 {user_id} 不存在")
            return None
        
        # 删除known_faces目录下的照片
        user_face_dir = known_faces_dir / str(user_id)
        logger.info(f"尝试删除用户 {user_id} 的照片目录: {user_face_dir}")
        
        if user_face_dir.exists():
            import shutil
            try:
                shutil.rmtree(user_face_dir)
                logger.info(f"✅ 已删除用户 {user_id} 的人脸照片目录: {user_face_dir}")
            except Exception as e:
                logger.error(f"❌ 删除照片目录失败: {e}")
        else:
            logger.warning(f"⚠️  照片目录不存在: {user_face_dir}")
        
        await db.delete(user)
        await db.commit()
        logger.info(f"✅ 删除用户成功: {user.name} (ID: {user_id})")
        
        # 重新训练模型
        try:
            train_face_recognizer()
            logger.info("✅ 删除用户后已重新训练模型")
        except Exception as e:
            logger.warning(f"⚠️  重新训练模型失败: {e}")
        
        return user
    except Exception as e:
        await db.rollback()
        logger.error(f"❌ 删除用户失败: {str(e)}")
        import traceback
        traceback.print_exc()
        raise


# --- 告警操作 ---
async def get_alarms(db: AsyncSession, alarm_type: Optional[str] = None, status: Optional[str] = None, limit: int = 100):
    """获取告警列表，支持筛选"""
    query = select(models.Alarm).order_by(models.Alarm.timestamp.desc()).limit(limit)
    
    if alarm_type:
        query = query.where(models.Alarm.alarm_type == alarm_type)
    if status:
        query = query.where(models.Alarm.status == status)
    
    result = await db.execute(query)
    return result.scalars().all()


async def create_alarm(db: AsyncSession, identity: str, alarm_type: str, location: str, 
                      image_path: Optional[str] = None, description: Optional[str] = None):
    """创建告警记录"""
    try:
        db_alarm = models.Alarm(
            name=identity, 
            alarm_type=alarm_type, 
            location=location,
            image_path=image_path,
            description=description
        )
        db.add(db_alarm)
        await db.commit()
        await db.refresh(db_alarm)
        logger.warning(f"创建告警: {alarm_type} - {identity} at {location}")
        return db_alarm
    except Exception as e:
        await db.rollback()
        logger.error(f"创建告警失败: {str(e)}")
        raise


async def update_alarm_status(db: AsyncSession, alarm_id: int, status: str, handled_by: Optional[str] = None):
    """更新告警状态"""
    try:
        values = {"status": status}
        if status in ["已处理", "已忽略"]:
            values["handled_at"] = datetime.now()
            if handled_by:
                values["handled_by"] = handled_by
        
        stmt = update(models.Alarm).where(models.Alarm.id == alarm_id).values(**values)
        await db.execute(stmt)
        await db.commit()

        result = await db.execute(select(models.Alarm).where(models.Alarm.id == alarm_id))
        alarm = result.scalar_one_or_none()
        
        if alarm:
            logger.info(f"更新告警状态: ID {alarm_id} -> {status}")
        
        return alarm
    except Exception as e:
        await db.rollback()
        logger.error(f"更新告警状态失败: {str(e)}")
        raise


# --- 访问记录操作 ---
async def create_access_record(db: AsyncSession, user_id: int, user_name: str, 
                              access_point: str, result: str, confidence: float,
                              image_path: Optional[str] = None):
    """创建访问记录"""
    try:
        record = models.AccessRecord(
            user_id=user_id,
            user_name=user_name,
            access_point=access_point,
            result=result,
            confidence=confidence,
            image_path=image_path
        )
        db.add(record)
        await db.commit()
        await db.refresh(record)
        return record
    except Exception as e:
        await db.rollback()
        logger.error(f"创建访问记录失败: {str(e)}")
        raise


async def get_access_records(db: AsyncSession, user_id: Optional[int] = None, 
                            limit: int = 100, offset: int = 0):
    """获取访问记录"""
    query = select(models.AccessRecord).order_by(
        models.AccessRecord.timestamp.desc()
    ).offset(offset).limit(limit)
    
    if user_id:
        query = query.where(models.AccessRecord.user_id == user_id)
    
    result = await db.execute(query)
    return result.scalars().all()


# --- 统计功能 ---
async def get_today_stats(db: AsyncSession) -> dict:
    """获取今日统计数据（前端实时监控页面使用）"""
    try:
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        # 今日总通行数
        total_result = await db.execute(
            select(func.count()).select_from(models.AccessRecord).where(
                models.AccessRecord.timestamp >= today_start
            )
        )
        total = total_result.scalar() or 0
        
        # 今日正常通行
        normal_result = await db.execute(
            select(func.count()).select_from(models.AccessRecord).where(
                and_(
                    models.AccessRecord.timestamp >= today_start,
                    models.AccessRecord.result == "allowed"
                )
            )
        )
        normal = normal_result.scalar() or 0
        
        # 今日异常事件
        abnormal_result = await db.execute(
            select(func.count()).select_from(models.Alarm).where(
                models.Alarm.timestamp >= today_start
            )
        )
        abnormal = abnormal_result.scalar() or 0
        
        # 今日禁止通行
        denied_result = await db.execute(
            select(func.count()).select_from(models.AccessRecord).where(
                and_(
                    models.AccessRecord.timestamp >= today_start,
                    models.AccessRecord.result == "denied"
                )
            )
        )
        denied = denied_result.scalar() or 0
        
        return {
            "total": total,
            "normal": normal,
            "abnormal": abnormal,
            "denied": denied
        }
    except Exception as e:
        logger.error(f"获取今日统计失败: {str(e)}")
        raise


async def get_report_stats(db: AsyncSession) -> dict:
    """获取报表统计数据（前端统计报表页面使用）"""
    try:
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        # 今日通行总数
        total_pass_result = await db.execute(
            select(func.count()).select_from(models.AccessRecord).where(
                models.AccessRecord.timestamp >= today_start
            )
        )
        total_pass = total_pass_result.scalar() or 0
        
        # 异常总数
        abnormal_result = await db.execute(
            select(func.count()).select_from(models.Alarm)
        )
        abnormal_count = abnormal_result.scalar() or 0
        
        # 在线设备数（固定值）
        online_devices = 24
        
        return {
            "totalPass": total_pass,
            "abnormalCount": abnormal_count,
            "lateCount": 0,  # 可以根据实际业务逻辑计算
            "onlineDevices": online_devices
        }
    except Exception as e:
        logger.error(f"获取报表统计失败: {str(e)}")
        raise


async def get_attendance_data(db: AsyncSession) -> List[dict]:
    """获取考勤统计数据"""
    try:
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        # 正常通行
        normal_result = await db.execute(
            select(func.count()).select_from(models.AccessRecord).where(
                and_(
                    models.AccessRecord.timestamp >= today_start,
                    models.AccessRecord.result == "allowed"
                )
            )
        )
        normal_count = normal_result.scalar() or 0
        
        # 迟到（示例：早上8点后的记录）
        late_time = today_start.replace(hour=8, minute=30)
        late_result = await db.execute(
            select(func.count()).select_from(models.AccessRecord).where(
                and_(
                    models.AccessRecord.timestamp >= today_start,
                    models.AccessRecord.timestamp <= late_time,
                    models.AccessRecord.result == "allowed"
                )
            )
        )
        late_count = late_result.scalar() or 0
        
        # 早退（示例：下午5点前的记录）
        early_time = today_start.replace(hour=17, minute=0)
        early_result = await db.execute(
            select(func.count()).select_from(models.AccessRecord).where(
                and_(
                    models.AccessRecord.timestamp >= today_start,
                    models.AccessRecord.timestamp <= early_time,
                    models.AccessRecord.result == "allowed"
                )
            )
        )
        early_count = early_result.scalar() or 0
        
        total = normal_count + late_count + early_count
        if total == 0:
            total = 1  # 避免除以0
        
        return [
            {"status": "正常通行", "count": normal_count, "percent": int(normal_count / total * 100)},
            {"status": "迟到", "count": late_count, "percent": int(late_count / total * 100)},
            {"status": "早退", "count": early_count, "percent": int(early_count / total * 100)}
        ]
    except Exception as e:
        logger.error(f"获取考勤数据失败: {str(e)}")
        raise


async def get_statistics(db: AsyncSession) -> dict:
    """获取系统统计数据"""
    try:
        # 总用户数
        user_count = await db.execute(select(func.count()).select_from(models.User))
        total_users = user_count.scalar() or 0
        
        # 总告警数
        alarm_count = await db.execute(select(func.count()).select_from(models.Alarm))
        total_alarms = alarm_count.scalar() or 0
        
        # 今日访问数
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_access = await db.execute(
            select(func.count()).select_from(models.AccessRecord).where(
                models.AccessRecord.timestamp >= today_start
            )
        )
        today_access_count = today_access.scalar() or 0
        
        # 今日拒绝数
        today_denied = await db.execute(
            select(func.count()).select_from(models.AccessRecord).where(
                and_(
                    models.AccessRecord.timestamp >= today_start,
                    models.AccessRecord.result == "denied"
                )
            )
        )
        today_denied_count = today_denied.scalar() or 0
        
        # 最近7天告警趋势
        alarm_trend = []
        for i in range(6, -1, -1):
            day_start = today_start - timedelta(days=i)
            day_end = day_start + timedelta(days=1)
            count = await db.execute(
                select(func.count()).select_from(models.Alarm).where(
                    and_(
                        models.Alarm.timestamp >= day_start,
                        models.Alarm.timestamp < day_end
                    )
                )
            )
            alarm_trend.append(count.scalar() or 0)
        
        # 24小时访问分布（简化版）
        access_peak_hours = [0] * 24
        recent_records = await db.execute(
            select(models.AccessRecord).order_by(
                models.AccessRecord.timestamp.desc()
            ).limit(1000)
        )
        records = recent_records.scalars().all()
        for record in records:
            hour = record.timestamp.hour
            access_peak_hours[hour] += 1
        
        return {
            "total_users": total_users,
            "total_alarms": total_alarms,
            "today_access": today_access_count,
            "today_denied": today_denied_count,
            "online_devices": 24,
            "alarm_trend": alarm_trend,
            "access_peak_hours": access_peak_hours
        }
    except Exception as e:
        logger.error(f"获取统计数据失败: {str(e)}")
        raise


# 初始化LBPH人脸识别器
face_recognizer = None
face_cascade = None
known_faces_dir = Path("known_faces")
# 用于映射训练标签到用户ID
global_label_map = {}

def init_face_recognizer():
    """初始化人脸识别器"""
    global face_recognizer, face_cascade
    
    try:
        # 加载Haar Cascade人脸检测器 - 尝试多种方法获取路径
        cascade_found = False
        
        # 方法1: 使用cv2.data.haarcascades
        if hasattr(cv2, 'data') and hasattr(cv2.data, 'haarcascades'):
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            logger.info(f"尝试加载: {cascade_path}")
            if os.path.exists(cascade_path):
                face_cascade = cv2.CascadeClassifier(cascade_path)
                if not face_cascade.empty():
                    cascade_found = True
                    logger.info(f"✅ Haar Cascade分类器加载成功 (方法1)")
        
        # 方法2: 如果方法1失败，使用当前目录的备用文件
        if not cascade_found:
            local_cascade = "haarcascade_frontalface_default.xml"
            if os.path.exists(local_cascade):
                face_cascade = cv2.CascadeClassifier(local_cascade)
                if not face_cascade.empty():
                    cascade_found = True
                    logger.info(f"✅ Haar Cascade分类器加载成功 (方法2-本地文件)")
        
        # 方法3: 从site-packages直接查找
        if not cascade_found:
            import site
            for site_pkg in site.getsitepackages():
                cascade_path = os.path.join(site_pkg, 'cv2', 'data', 'haarcascade_frontalface_default.xml')
                if os.path.exists(cascade_path):
                    face_cascade = cv2.CascadeClassifier(cascade_path)
                    if not face_cascade.empty():
                        cascade_found = True
                        logger.info(f"✅ Haar Cascade分类器加载成功 (方法3)")
                        break
        
        if not cascade_found or face_cascade is None or face_cascade.empty():
            logger.error("❌ 无法加载Haar Cascade分类器")
            logger.error("请确保已安装 opencv-python 或 opencv-contrib-python")
            raise RuntimeError("Haar Cascade分类器加载失败")
        
        # 检查是否有contrib模块（LBPH）
        if not hasattr(cv2, 'face'):
            logger.error("❌ OpenCV contrib模块未安装！")
            logger.error("请运行: pip install opencv-contrib-python")
            raise ImportError("缺少opencv-contrib-python模块")
        
        # 创建LBPH人脸识别器
        face_recognizer = cv2.face.LBPHFaceRecognizer_create(
            radius=1,
            neighbors=8,
            grid_x=8,
            grid_y=8,
            threshold=80
        )
        logger.info("✅ LBPH人脸识别器创建成功")
        
        # 训练已知人脸
        train_face_recognizer()
        
    except Exception as e:
        logger.error(f"人脸识别器初始化失败: {e}")
        raise

def train_face_recognizer():
    """训练人脸识别器 - 从known_faces目录加载已录入的人脸"""
    global face_recognizer, global_label_map
    
    if not known_faces_dir.exists():
        logger.warning(f"已知人脸目录不存在: {known_faces_dir}")
        return
    
    faces = []
    labels = []
    label_map = {}
    
    # 读取所有已知用户的人脸图片
    for user_dir in known_faces_dir.iterdir():
        if user_dir.is_dir():
            user_id = user_dir.name
            for img_path in user_dir.glob("*.jpg"):
                img = cv2.imread(str(img_path), cv2.IMREAD_GRAYSCALE)
                if img is not None:
                    # 图像预处理：直方图均衡化增强对比度
                    img_equalized = cv2.equalizeHist(img)
                    
                    # 检测人脸区域
                    detected_faces = face_cascade.detectMultiScale(
                        img_equalized, 
                        scaleFactor=1.1,
                        minNeighbors=5,
                        minSize=(40, 40)
                    )
                    
                    for (x, y, w, h) in detected_faces:
                        face_roi = img_equalized[y:y+h, x:x+w]
                        face_roi = cv2.resize(face_roi, (250, 250))
                        faces.append(face_roi)
                        labels.append(len(label_map))
                        label_map[len(label_map)] = user_id
                        break  # 每张图片只取一个人脸
    
    if len(faces) > 0:
        face_recognizer.train(faces, np.array(labels))
        global_label_map = label_map
        logger.info(f"人脸识别器训练完成，共 {len(faces)} 张人脸图片")
        logger.info(f"标签映射: {global_label_map}")
    else:
        logger.warning("未找到任何已知人脸图片进行训练")

async def retrain_face_recognizer():
    """重新训练人脸识别器 - 可在添加新用户后调用"""
    logger.info("开始重新训练人脸识别器...")
    train_face_recognizer()
    logger.info("人脸识别器重新训练完成")


async def recognize_face(image_data: str, db: AsyncSession, access_point: str = "主校门"):
    """
    人脸识别逻辑 - 使用 OpenCV LBPH 进行真实识别
    """
    try:
        # 步骤1: 解码 Base64 图片
        try:
            # 移除可能的 data URI 前缀
            if ',' in image_data:
                image_data = image_data.split(',')[1]
            
            image_bytes = base64.b64decode(image_data)
            image_np = np.frombuffer(image_bytes, np.uint8)
            image = cv2.imdecode(image_np, cv2.IMREAD_COLOR)
            
            if image is None:
                logger.error("图片解码失败")
                raise ValueError("无效的图片格式")
        except Exception as e:
            logger.error(f"图片解码错误: {str(e)}")
            raise ValueError("图片格式错误")
        
        # 步骤2: 转换为灰度图并预处理
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)
        
        # 步骤3: 检测人脸 - 使用更严格的参数
        if face_cascade is None or face_cascade.empty():
            logger.error("Haar Cascade分类器未初始化")
            raise RuntimeError("人脸识别器未正确初始化，请检查后端启动日志")
        
        faces = face_cascade.detectMultiScale(
            gray, 
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(40, 40)
        )
        
        if len(faces) == 0:
            logger.info("未检测到人脸")
            return {
                "success": False,
                "name": "未知人员",
                "student_id": None,
                "pass_type": "denied",
                "confidence": 0.0,
                "message": "未检测到人脸"
            }
        
        # 步骤4: 对检测到的人脸进行识别
        best_match = None
        best_confidence = float('inf')
        
        if face_recognizer is not None:
            try:
                for (x, y, w, h) in faces:
                    face_roi = gray[y:y+h, x:x+w]
                    # 使用与训练时相同的250x250尺寸
                    face_roi = cv2.resize(face_roi, (250, 250))
                    label, confidence = face_recognizer.predict(face_roi)
                    
                    logger.debug(f"人脸匹配 - Label: {label}, Confidence: {confidence}")
                    
                    # LBPH的confidence值越小表示匹配度越高
                    # Label=-1 表示无法识别，confidence会是极大值
                    if label != -1 and confidence < best_confidence:
                        best_confidence = confidence
                        best_match = label
                        logger.info(f"找到更好匹配 - Label: {label}, Confidence: {confidence:.2f}")
            except Exception as e:
                logger.warning(f"人脸识别预测失败: {e}")
        
        # 步骤5: 根据识别结果处理
        if best_match is not None:
            # 识别成功，通过global_label_map查找真实的用户ID
            real_user_id_str = global_label_map.get(best_match, "0")
            real_user_id = int(real_user_id_str)
            
            logger.info(f"匹配到标签 {best_match}, 对应用户ID: {real_user_id}")
            
            result = await db.execute(select(models.User).where(models.User.id == real_user_id))
            user = result.scalar_one_or_none()
            
            if user:
                # 将confidence转换为百分比形式（用于显示）
                display_confidence = max(0, 100 - best_confidence) / 100.0
                
                # 检查用户权限
                if user.is_allowed:
                    # 记录访问
                    await create_access_record(
                        db=db,
                        user_id=user.id,
                        user_name=user.name,
                        access_point=access_point,
                        result="allowed",
                        confidence=display_confidence
                    )
                    
                    logger.info(f"✅ 识别成功: {user.name} (置信度: {display_confidence:.2f})")
                    
                    return {
                        "success": True,
                        "name": user.name,
                        "student_id": user.student_id,
                        "pass_type": "allowed",
                        "confidence": round(display_confidence, 2),
                        "message": f"欢迎 {user.name}！"
                    }
                else:
                    # 黑名单用户
                    await create_alarm(
                        db=db,
                        identity=user.name,
                        alarm_type="黑名单",
                        location=access_point,
                        description=f"黑名单用户尝试进入: {user.student_id}"
                    )
                    
                    await create_access_record(
                        db=db,
                        user_id=user.id,
                        user_name=user.name,
                        access_point=access_point,
                        result="denied",
                        confidence=display_confidence
                    )
                    
                    logger.warning(f"⚠️ 黑名单用户: {user.name}")
                    
                    return {
                        "success": False,
                        "name": user.name,
                        "student_id": user.student_id,
                        "pass_type": "denied",
                        "confidence": round(display_confidence, 2),
                        "message": "拒绝访问：黑名单用户"
                    }
        
        # 陌生人
        logger.info("❌ 陌生人尝试进入")
        await create_alarm(
            db=db,
            identity="未知人员",
            alarm_type="陌生人",
            location=access_point,
            description=f"陌生人在 {access_point} 尝试进入"
        )

        return {
            "success": False,
            "name": "未知人员",
            "student_id": None,
            "pass_type": "denied",
            "confidence": 0.0,
            "message": "拒绝访问：未识别的人员"
        }
        
    except Exception as e:
        logger.error(f"人脸识别失败: {str(e)}")
        raise
