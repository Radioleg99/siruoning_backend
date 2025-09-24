from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date, time

# Medication Schedule schemas
class MedicationScheduleBase(BaseModel):
    user_id: int
    interval_days: int = Field(gt=0)
    start_date: date
    end_date: date

class MedicationScheduleCreate(MedicationScheduleBase):
    pass

class MedicationScheduleUpdate(BaseModel):
    interval_days: Optional[int] = Field(default=None, gt=0)
    start_date: Optional[date] = None
    end_date: Optional[date] = None

class MedicationScheduleInDBBase(MedicationScheduleBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class MedicationSchedule(MedicationScheduleInDBBase):
    pass

class MedicationScheduleInDB(MedicationScheduleInDBBase):
    pass

# Medication Period schemas
class MedicationPeriodBase(BaseModel):
    schedule_id: int
    period: int = Field(ge=0, le=3)
    period_time: time

class MedicationPeriodCreate(MedicationPeriodBase):
    pass

class MedicationPeriodUpdate(BaseModel):
    period: Optional[int] = Field(default=None, ge=0, le=3)
    period_time: Optional[time] = None

class MedicationPeriodInDBBase(MedicationPeriodBase):
    id: int
    
    class Config:
        from_attributes = True

class MedicationPeriod(MedicationPeriodInDBBase):
    pass

class MedicationPeriodInDB(MedicationPeriodInDBBase):
    pass

# Medication Dosage schemas
class MedicationDosageBase(BaseModel):
    medicine_id: int
    period_id: int
    dose_per_period_medicine: float = Field(ge=0)
    other: Optional[str] = None

class MedicationDosageCreate(MedicationDosageBase):
    pass

class MedicationDosageUpdate(BaseModel):
    dose_per_period_medicine: Optional[float] = Field(default=None, ge=0)
    other: Optional[str] = None

class MedicationDosageInDBBase(MedicationDosageBase):
    id: int
    
    class Config:
        from_attributes = True

class MedicationDosage(MedicationDosageInDBBase):
    pass

class MedicationDosageInDB(MedicationDosageInDBBase):
    pass