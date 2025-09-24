from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime

class DispenserDeviceBase(BaseModel):
    user_id: int
    other: Optional[Dict[str, Any]] = None

class DispenserDeviceCreate(DispenserDeviceBase):
    pass

class DispenserDeviceUpdate(BaseModel):
    other: Optional[Dict[str, Any]] = None

class DispenserDeviceInDBBase(DispenserDeviceBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class DispenserDevice(DispenserDeviceInDBBase):
    pass

class DispenserDeviceInDB(DispenserDeviceInDBBase):
    pass

# Medicine Slot schemas
class MedicineSlotBase(BaseModel):
    medicine_id: int
    dispenser_id: int
    quantity_remaining: float = Field(ge=0)
    other: Optional[Dict[str, Any]] = None

class MedicineSlotCreate(MedicineSlotBase):
    pass

class MedicineSlotUpdate(BaseModel):
    quantity_remaining: Optional[float] = Field(default=None, ge=0)
    other: Optional[Dict[str, Any]] = None

class MedicineSlotInDBBase(MedicineSlotBase):
    id: int
    updated_at: datetime
    
    class Config:
        from_attributes = True

class MedicineSlot(MedicineSlotInDBBase):
    pass

class MedicineSlotInDB(MedicineSlotInDBBase):
    pass