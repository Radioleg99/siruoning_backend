from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date, time

# Period Log schemas
class PeriodLogBase(BaseModel):
    user_id: int
    period_id: Optional[int] = None
    log_date: date
    actual_time: Optional[time] = None
    status: int = Field(ge=0, le=3)
    note: Optional[str] = None

class PeriodLogCreate(PeriodLogBase):
    pass

class PeriodLogUpdate(BaseModel):
    actual_time: Optional[time] = None
    status: Optional[int] = Field(default=None, ge=0, le=3)
    note: Optional[str] = None

class PeriodLogInDBBase(PeriodLogBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class PeriodLog(PeriodLogInDBBase):
    pass

class PeriodLogInDB(PeriodLogInDBBase):
    pass

# Dosage Log schemas
class DosageLogBase(BaseModel):
    period_logs_id: int
    dosage_id: Optional[int] = None
    dose_per_period_actual: Optional[float] = Field(default=None, ge=0)
    note: Optional[str] = None

class DosageLogCreate(DosageLogBase):
    pass

class DosageLogUpdate(BaseModel):
    dose_per_period_actual: Optional[float] = Field(default=None, ge=0)
    note: Optional[str] = None

class DosageLogInDBBase(DosageLogBase):
    id: int
    
    class Config:
        from_attributes = True

class DosageLog(DosageLogInDBBase):
    pass

class DosageLogInDB(DosageLogInDBBase):
    pass