from sqlalchemy import Column, Integer, DateTime, Date, Time, ForeignKey, Float, Text, CheckConstraint, UniqueConstraint, TIMESTAMP, SmallInteger
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base

class PeriodLog(Base):
    __tablename__ = "period_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    period_id = Column(Integer, ForeignKey("medication_periods.id", ondelete="SET NULL"), nullable=True)
    log_date = Column(Date, nullable=False)
    actual_time = Column(Time, nullable=True)
    status = Column(Integer, nullable=False)
    note = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    
    __table_args__ = (
        CheckConstraint("status BETWEEN 0 AND 3", name='check_status_range'),
        UniqueConstraint('period_id', 'log_date', name='unique_period_log_per_day'),
    )
    
    # 关联关系
    user = relationship("User", back_populates="period_logs")
    period = relationship("MedicationPeriod", back_populates="period_logs")
    dosage_logs = relationship("DosageLog", back_populates="period_log", cascade="all, delete-orphan")

class DosageLog(Base):
    __tablename__ = "dosage_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    period_logs_id = Column(Integer, ForeignKey("period_logs.id", ondelete="CASCADE"), nullable=False)
    dosage_id = Column(Integer, ForeignKey("medication_dosages.id", ondelete="SET NULL"), nullable=True)
    dose_per_period_actual = Column(Float, nullable=True)
    note = Column(Text, nullable=True)
    
    __table_args__ = (
        CheckConstraint("dose_per_period_actual >= 0 OR dose_per_period_actual IS NULL", name='check_dose_per_period_actual'),
        UniqueConstraint('period_logs_id', 'dosage_id', name='unique_dosage_log'),
    )
    
    # 关联关系
    period_log = relationship("PeriodLog", back_populates="dosage_logs")
    dosage = relationship("MedicationDosage", back_populates="dosage_logs")