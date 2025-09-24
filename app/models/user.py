from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, CheckConstraint, TIMESTAMP
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    user_name = Column(Text, nullable=False)
    avatar_url = Column(Text, default='/static/default_avatar.png')
    created_time = Column(TIMESTAMP, server_default=func.current_timestamp())
    updated_time = Column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp())
    notification_mute = Column(Boolean, default=False)
    notification_mode = Column(String(20), nullable=False, default='auto')
    notification_delay_minutes = Column(Integer, default=10)
    custom_notification_times = Column(JSONB, nullable=True)
    
    __table_args__ = (
        CheckConstraint("notification_mode IN ('auto', 'manual', 'custom')", name='check_notification_mode'),
        CheckConstraint("notification_delay_minutes >= 0", name='check_notification_delay_minutes'),
    )
    
    # 关联关系
    medicines = relationship("Medicine", back_populates="user")
    dispenser_devices = relationship("DispenserDevice", back_populates="user")
    medication_schedules = relationship("MedicationSchedule", back_populates="user")
    period_logs = relationship("PeriodLog", back_populates="user")
    mood_entries = relationship("MoodEntry", back_populates="user")
    side_effect_entries = relationship("SideEffectEntry", back_populates="user") 