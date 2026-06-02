# backend/schemas.py
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# --- 用户相关 ---
class UserBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50, description="姓名")
    student_id: str = Field(..., min_length=1, max_length=20, description="学号/工号")
    role: str = Field(default="student", description="角色：student/teacher/visitor")
    gender: str = Field(default="男", description="性别")
    department: Optional[str] = Field(None, max_length=100, description="院系/部门")
    phone: Optional[str] = Field(None, max_length=20, description="联系电话")


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    student_id: Optional[str] = Field(None, min_length=1, max_length=20)
    avatar_path: Optional[str] = None
    role: Optional[str] = None
    gender: Optional[str] = None
    is_allowed: Optional[bool] = None
    department: Optional[str] = None
    phone: Optional[str] = None


class UserResponse(UserBase):
    id: int
    is_allowed: bool
    avatar_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# --- 告警相关 ---
class AlarmResponse(BaseModel):
    id: int
    name: str
    alarm_type: str
    location: str
    status: str
    image_path: Optional[str] = None
    description: Optional[str] = None
    timestamp: datetime
    handled_at: Optional[datetime] = None
    handled_by: Optional[str] = None

    class Config:
        from_attributes = True


class AlarmUpdate(BaseModel):
    status: str
    handled_by: Optional[str] = None


# --- 识别相关 ---
class RecognitionRequest(BaseModel):
    image_data: str = Field(..., description="Base64编码的图片数据")
    access_point: str = Field(default="主校门", description="门禁点位")


class RecognitionResponse(BaseModel):
    success: bool
    name: Optional[str] = None
    student_id: Optional[str] = None
    pass_type: str
    confidence: float
    message: str


# --- 访问记录相关 ---
class AccessRecordResponse(BaseModel):
    id: int
    user_id: int
    user_name: str
    access_point: str
    result: str
    confidence: float
    image_path: Optional[str] = None
    timestamp: datetime

    class Config:
        from_attributes = True


# --- 统计相关 ---
class TodayStatsResponse(BaseModel):
    total: int
    normal: int
    abnormal: int
    denied: int


class ReportStatsResponse(BaseModel):
    totalPass: int
    abnormalCount: int
    lateCount: int
    onlineDevices: int


class AttendanceItem(BaseModel):
    status: str
    count: int
    percent: int


class StatisticsResponse(BaseModel):
    total_users: int
    total_alarms: int
    today_access: int
    today_denied: int
    online_devices: int
    alarm_trend: List[int] = Field(description="最近7天告警趋势")
    access_peak_hours: List[int] = Field(description="24小时访问高峰分布")


# --- 文件上传响应 ---
class UploadResponse(BaseModel):
    success: bool
    file_path: str
    message: str


# --- 权限日志 ---
class PermissionLogResponse(BaseModel):
    time: str
    operator: str
    type: str
    targetUser: str
    content: str
    result: str
