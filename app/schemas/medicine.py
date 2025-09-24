from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class MedicineBase(BaseModel):
    name: str
    manufacturer: Optional[str] = None
    dose_usually: Optional[int] = None
    other: Optional[Dict[str, Any]] = None

class MedicineCreate(MedicineBase):
    user_id: int

class MedicineUpdate(BaseModel):
    name: Optional[str] = None
    manufacturer: Optional[str] = None
    dose_usually: Optional[int] = None
    other: Optional[Dict[str, Any]] = None

class MedicineInDBBase(MedicineBase):
    id: int
    user_id: int
    
    class Config:
        from_attributes = True

class Medicine(MedicineInDBBase):
    pass 