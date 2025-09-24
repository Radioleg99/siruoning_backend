from sqlalchemy import Column, Integer, DateTime, ForeignKey, Float, JSON, CheckConstraint, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base

class DispenserDevice(Base):
    __tablename__ = "dispenser_devices"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at = Column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp())
    other = Column(JSON, nullable=True)
    
    # 关联关系
    user = relationship("User", back_populates="dispenser_devices")
    medicine_slots = relationship("MedicineSlot", back_populates="dispenser")

class MedicineSlot(Base):
    __tablename__ = "medicine_slots"
    
    id = Column(Integer, primary_key=True, index=True)
    medicine_id = Column(Integer, ForeignKey("medicines.id", ondelete="RESTRICT"), nullable=False)
    dispenser_id = Column(Integer, ForeignKey("dispenser_devices.id", ondelete="CASCADE"), nullable=False)
    quantity_remaining = Column(Float, nullable=False)
    updated_at = Column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp())
    other = Column(JSON, nullable=True)
    
    __table_args__ = (
        CheckConstraint("quantity_remaining >= 0", name='check_quantity_remaining'),
    )
    
    # 关联关系
    medicine = relationship("Medicine", back_populates="medicine_slots")
    dispenser = relationship("DispenserDevice", back_populates="medicine_slots")