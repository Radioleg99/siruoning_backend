from sqlalchemy import Column, Integer, DateTime, Date, Time, ForeignKey, Float, Text, SmallInteger, CheckConstraint, UniqueConstraint, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base

class MedicationSchedule(Base):
    __tablename__ = "medication_schedules"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    interval_days = Column(Integer, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    
    __table_args__ = (
        CheckConstraint("interval_days > 0", name='check_interval_days'),
    )
    
    # 关联关系
    user = relationship("User", back_populates="medication_schedules")
    medication_periods = relationship("MedicationPeriod", back_populates="schedule", cascade="all, delete-orphan")

class MedicationPeriod(Base):
    __tablename__ = "medication_periods"
    
    id = Column(Integer, primary_key=True, index=True)
    schedule_id = Column(Integer, ForeignKey("medication_schedules.id", ondelete="CASCADE"), nullable=False)
    period = Column(SmallInteger, nullable=False)
    period_time = Column(Time, nullable=False)
    
    __table_args__ = (
        CheckConstraint("period BETWEEN 0 AND 3", name='check_period_range'),
        UniqueConstraint('schedule_id', 'period', name='unique_schedule_period'),
    )
    
    # 关联关系
    schedule = relationship("MedicationSchedule", back_populates="medication_periods")
    medication_dosages = relationship("MedicationDosage", back_populates="period", cascade="all, delete-orphan")
    period_logs = relationship("PeriodLog", back_populates="period")

class MedicationDosage(Base):
    __tablename__ = "medication_dosages"
    
    id = Column(Integer, primary_key=True, index=True)
    medicine_id = Column(Integer, ForeignKey("medicines.id", ondelete="CASCADE"), nullable=False)
    period_id = Column(Integer, ForeignKey("medication_periods.id", ondelete="CASCADE"), nullable=False)
    dose_per_period_medicine = Column(Float, nullable=False)
    other = Column(Text, nullable=True)
    
    __table_args__ = (
        CheckConstraint("dose_per_period_medicine >= 0", name='check_dose_per_period_medicine'),
        UniqueConstraint('medicine_id', 'period_id', name='unique_medicine_period'),
    )
    
    # 关联关系
    medicine = relationship("Medicine", back_populates="medication_dosages")
    period = relationship("MedicationPeriod", back_populates="medication_dosages")
    dosage_logs = relationship("DosageLog", back_populates="dosage")