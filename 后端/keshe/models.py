from sqlalchemy import Integer, String, DateTime, Boolean, Text, Float, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base
from typing import Optional


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), index=True, comment="姓名")
    student_id: Mapped[str] = mapped_column(String(20), unique=True, index=True, comment="学号/工号")
    role: Mapped[str] = mapped_column(String(20), default="student", comment="角色：student/teacher/visitor")
    gender: Mapped[str] = mapped_column(String(10), default="男", comment="性别")
    is_allowed: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否允许通行")
    face_encoding: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="人脸特征向量(JSON)")
    avatar_path: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="头像路径")
    department: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, comment="院系/部门")
    phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, comment="联系电话")

    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(),
                                                 comment="更新时间")

    access_records = relationship("AccessRecord", back_populates="user", cascade="all, delete-orphan")


class Alarm(Base):
    __tablename__ = "alarms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(50), comment="人员姓名")
    alarm_type: Mapped[str] = mapped_column(String(50), comment="告警类型：黑名单/陌生人/多次尝试")
    location: Mapped[str] = mapped_column(String(100), comment="地点")
    status: Mapped[str] = mapped_column(String(20), default="未处理", comment="状态：未处理/已处理/已忽略")
    image_path: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="抓拍图片路径")
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="详细描述")
    timestamp: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now(), comment="发生时间")
    handled_at: Mapped[Optional[DateTime]] = mapped_column(DateTime, nullable=True, comment="处理时间")
    handled_by: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="处理人")


class AccessRecord(Base):
    __tablename__ = "access_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), comment="用户ID")
    user_name: Mapped[str] = mapped_column(String(50), comment="用户姓名")
    access_point: Mapped[str] = mapped_column(String(100), comment="门禁点位")
    result: Mapped[str] = mapped_column(String(20), comment="结果：allowed/denied")
    confidence: Mapped[float] = mapped_column(Float, comment="置信度")
    image_path: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="抓拍图片路径")
    timestamp: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now(), comment="访问时间")

    user = relationship("User", back_populates="access_records")
