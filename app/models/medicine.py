from sqlalchemy import Column, Integer, String, Text, DateTime, Date, JSON, ForeignKey, CheckConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base

class Medicine(Base):
    __tablename__ = "medicines"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(Text, nullable=False)
    manufacturer = Column(Text, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    dose_usually = Column(Integer, nullable=True)
    other = Column(JSON, nullable=True)
    
    __table_args__ = (
        CheckConstraint("dose_usually >= 0 OR dose_usually IS NULL", name='check_dose_usually'),
        # 防止重复药物：同一用户不能有相同的 name + manufacturer 组合
        # 注意：manufacturer 可能为 NULL，需要处理 NULL 值的情况
    )
    
    # 关联关系
    user = relationship("User", back_populates="medicines")
    medicine_slots = relationship("MedicineSlot", back_populates="medicine")
    medication_dosages = relationship("MedicationDosage", back_populates="medicine") 