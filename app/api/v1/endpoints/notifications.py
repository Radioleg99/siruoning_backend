from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime, time
from pydantic import BaseModel, Field
from app.db.base import get_db
from app.models.user import User as UserModel
from app.models.medication import MedicationPeriod as PeriodModel, MedicationSchedule as ScheduleModel

router = APIRouter()

# 通知设置 Schema
class NotificationSettings(BaseModel):
    user_id: int
    notification_mute: bool = False
    notification_mode: str = Field(default="auto", pattern="^(auto|manual|custom)$")
    notification_delay_minutes: int = Field(default=10, ge=0)
    
class NotificationSettingsUpdate(BaseModel):
    notification_mute: Optional[bool] = None
    notification_mode: Optional[str] = Field(default=None, pattern="^(auto|manual|custom)$")
    notification_delay_minutes: Optional[int] = Field(default=None, ge=0)

# 通知记录 Schema
class NotificationRecord(BaseModel):
    id: Optional[int] = None
    user_id: int
    message: str
    notification_type: str = Field(description="通知类型: medication, reminder, system")
    sent_at: Optional[datetime] = None
    status: str = Field(default="pending", description="状态: pending, sent, failed")
    metadata: Optional[Dict[str, Any]] = None

class NotificationCreate(BaseModel):
    message: str
    notification_type: str = Field(description="通知类型: medication, reminder, system")
    metadata: Optional[Dict[str, Any]] = None

# 通知设置管理接口
@router.get("/settings/{user_id}")
def get_notification_settings(
    *,
    db: Session = Depends(get_db),
    user_id: int,
):
    """获取用户通知设置"""
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    
    return {
        "user_id": user.id,
        "notification_mute": user.notification_mute,
        "notification_mode": user.notification_mode,
        "notification_delay_minutes": user.notification_delay_minutes
    }

@router.post("/settings")
def update_notification_settings(
    *,
    db: Session = Depends(get_db),
    settings_in: NotificationSettings,
):
    """更新通知设置"""
    user = db.query(UserModel).filter(UserModel.id == settings_in.user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    
    # 更新用户通知设置
    user.notification_mute = settings_in.notification_mute
    user.notification_mode = settings_in.notification_mode
    user.notification_delay_minutes = settings_in.notification_delay_minutes
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return {
        "message": "通知设置更新成功",
        "settings": {
            "user_id": user.id,
            "notification_mute": user.notification_mute,
            "notification_mode": user.notification_mode,
            "notification_delay_minutes": user.notification_delay_minutes
        }
    }

@router.put("/settings/{user_id}")
def partial_update_notification_settings(
    *,
    db: Session = Depends(get_db),
    user_id: int,
    settings_in: NotificationSettingsUpdate,
):
    """部分更新通知设置"""
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    
    update_data = settings_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return {
        "message": "通知设置更新成功",
        "settings": {
            "user_id": user.id,
            "notification_mute": user.notification_mute,
            "notification_mode": user.notification_mode,
            "notification_delay_minutes": user.notification_delay_minutes
        }
    }

# 推送通知接口
@router.post("/send/{user_id}")
def send_notification(
    *,
    db: Session = Depends(get_db),
    user_id: int,
    notification_in: NotificationCreate,
):
    """发送通知"""
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    
    # 检查用户是否开启通知
    if user.notification_mute:
        return {
            "message": "用户已静音，通知未发送",
            "status": "muted"
        }
    
    # 这里应该实际发送通知到微信小程序
    # 模拟发送逻辑
    try:
        # 调用微信小程序推送API
        success = _send_wechat_notification(
            user_id=user_id,
            message=notification_in.message,
            notification_type=notification_in.notification_type,
            metadata=notification_in.metadata
        )
        
        status = "sent" if success else "failed"
        
        return {
            "message": "通知发送成功" if success else "通知发送失败",
            "status": status,
            "notification": {
                "user_id": user_id,
                "message": notification_in.message,
                "type": notification_in.notification_type,
                "sent_at": datetime.now(),
                "status": status
            }
        }
        
    except Exception as e:
        return {
            "message": f"通知发送异常: {str(e)}",
            "status": "failed"
        }

@router.post("/test/{user_id}")
def test_notification(
    *,
    db: Session = Depends(get_db),
    user_id: int,
):
    """测试通知"""
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    
    test_notification = NotificationCreate(
        message=f"这是一条测试通知，发送时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        notification_type="system",
        metadata={"test": True}
    )
    
    return send_notification(db=db, user_id=user_id, notification_in=test_notification)



# 辅助函数
def _send_wechat_notification(
    user_id: int,
    message: str,
    notification_type: str,
    metadata: Optional[Dict[str, Any]] = None
) -> bool:
    """发送微信小程序通知（模拟实现）"""
    try:
        # 这里应该调用微信小程序的消息推送API
        # 例如：订阅消息、模板消息等
        
        # 模拟发送成功/失败
        import random
        success_rate = 0.9  # 90% 成功率
        
        if random.random() < success_rate:
            print(f"✅ 通知发送成功 - 用户: {user_id}, 消息: {message}")
            return True
        else:
            print(f"❌ 通知发送失败 - 用户: {user_id}, 消息: {message}")
            return False
            
    except Exception as e:
        print(f"⚠️ 通知发送异常 - 用户: {user_id}, 错误: {e}")
        return False

# =============================================================================
# 简化的通知时间管理接口 - 核心CRUD操作
# =============================================================================

class NotificationTimeUpdate(BaseModel):
    """更新通知时间"""
    notification_time: time

def _get_custom_time_key(period_id: int) -> str:
    """生成custom_notification_times中的key"""
    return f"period_{period_id}"

def _get_user_notification_time(user: UserModel, period: PeriodModel) -> Dict[str, Any]:
    """获取用户的个性化通知时间"""
    custom_times = user.custom_notification_times or {}
    time_key = _get_custom_time_key(period.id)
    
    if time_key in custom_times:
        # 有个性化设置
        custom_setting = custom_times[time_key]
        return {
            "time": datetime.strptime(custom_setting["time"], "%H:%M").time(),
            "is_customized": True
        }
    else:
        # 使用默认的period时间
        return {
            "time": period.period_time,
            "is_customized": False
        }

@router.get("/times/{user_id}")
def get_user_notification_times(
    *,
    db: Session = Depends(get_db),
    user_id: int,
):
    """获取用户的所有通知时间设置"""
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(404, "用户不存在")
    
    # 获取用户的所有periods
    periods = db.query(PeriodModel).join(PeriodModel.schedule).filter(
        PeriodModel.schedule.has(user_id=user_id)
    ).order_by(PeriodModel.period_time).all()
    
    notification_times = []
    
    for period in periods:
        time_info = _get_user_notification_time(user, period)
        
        notification_times.append({
            "period_id": period.id,
            "schedule_id": period.schedule_id,
            "period_index": period.period,
            "schedule_time": period.period_time.strftime("%H:%M"),
            "notification_time": time_info["time"].strftime("%H:%M"),
            "is_customized": time_info["is_customized"]
        })
    
    return {
        "user_id": user_id,
        "notification_times": notification_times,
        "total": len(notification_times)
    }

@router.post("/times/period/{period_id}")
def update_period_notification_time(
    *,
    db: Session = Depends(get_db),
    period_id: int,
    user_id: int,
    update_data: NotificationTimeUpdate,
):
    """更新单个period的通知时间"""
    # 验证period存在且属于用户
    period = db.query(PeriodModel).join(PeriodModel.schedule).filter(
        PeriodModel.id == period_id,
        PeriodModel.schedule.has(user_id=user_id)
    ).first()
    
    if not period:
        raise HTTPException(404, "服药时段不存在或不属于该用户")
    
    # 获取用户记录
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(404, "用户不存在")
    
    # 验证时间合理性
    notification_time = update_data.notification_time
    if notification_time.hour > 23 or notification_time.minute > 59:
        raise HTTPException(400, "时间格式不正确")
    
    # 更新个性化设置
    custom_times = user.custom_notification_times or {}
    time_key = _get_custom_time_key(period_id)
    
    custom_times[time_key] = {
        "time": notification_time.strftime("%H:%M"),
        "updated_at": datetime.now().isoformat()
    }
    
    # 保存到数据库
    user.custom_notification_times = custom_times
    db.add(user)
    db.commit()
    
    # TODO: 通知便携仓设备更新时间 - 预留接口
    # _notify_device_time_change(user_id, period.schedule_id)
    
    return {
        "message": "通知时间更新成功",
        "data": {
            "period_id": period_id,
            "schedule_time": period.period_time.strftime("%H:%M"),
            "notification_time": update_data.notification_time.strftime("%H:%M"),
            "is_customized": True
        }
    }


# =============================================================================
# 设备通知预留接口 - TODO: 后续实现便携仓设备同步
# =============================================================================

def _notify_device_time_change(user_id: int, schedule_id: int):
    """通知便携仓设备时间变更 - 预留接口"""
    # TODO: 实现设备通知逻辑
    # 1. 获取用户绑定的设备列表
    # 2. 构建通知消息 
    # 3. 通过MQTT/HTTP等方式通知设备
    # 4. 记录通知结果
    print(f"TODO: 通知设备 - 用户:{user_id}, 计划:{schedule_id}")
    pass