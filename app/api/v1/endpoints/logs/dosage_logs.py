from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.base import get_db
from app.schemas.logs import DosageLog, DosageLogCreate
from app.models.logs import PeriodLog as PeriodLogModel, DosageLog as DosageLogModel
from app.models.medication import MedicationDosage as DosageModel

router = APIRouter()

# 剂量记录管理接口
@router.get("/{log_id}/dosages", response_model=List[DosageLog])
def get_log_dosages(
    *,
    db: Session = Depends(get_db),
    log_id: int,
):
    """获取用药记录的剂量详情"""
    # 检查用药记录是否存在
    log = db.query(PeriodLogModel).filter(PeriodLogModel.id == log_id).first()
    if not log:
        raise HTTPException(
            status_code=404,
            detail="用药记录不存在"
        )

    dosages = db.query(DosageLogModel).filter(DosageLogModel.period_logs_id == log_id).all()
    return dosages

@router.post("/{log_id}/dosages", response_model=DosageLog)
def create_dosage_log(
    *,
    db: Session = Depends(get_db),
    log_id: int,
    dosage_in: DosageLogCreate,
):
    """创建剂量记录"""
    # 检查用药记录是否存在
    log = db.query(PeriodLogModel).filter(PeriodLogModel.id == log_id).first()
    if not log:
        raise HTTPException(
            status_code=404,
            detail="用药记录不存在"
        )

    # 确保剂量记录属于指定的用药记录
    if dosage_in.period_logs_id != log_id:
        raise HTTPException(
            status_code=400,
            detail="剂量记录必须属于指定的用药记录"
        )

    # 如果指定了dosage_id，检查是否存在
    if dosage_in.dosage_id:
        dosage = db.query(DosageModel).filter(DosageModel.id == dosage_in.dosage_id).first()
        if not dosage:
            raise HTTPException(
                status_code=404,
                detail="用药剂量配置不存在"
            )

        # 检查是否已经存在该剂量的记录
        existing_dosage_log = db.query(DosageLogModel).filter(
            DosageLogModel.period_logs_id == log_id,
            DosageLogModel.dosage_id == dosage_in.dosage_id
        ).first()

        if existing_dosage_log:
            raise HTTPException(
                status_code=400,
                detail="该剂量记录已存在"
            )

    dosage_log = DosageLogModel(
        period_logs_id=dosage_in.period_logs_id,
        dosage_id=dosage_in.dosage_id,
        dose_per_period_actual=dosage_in.dose_per_period_actual,
        note=dosage_in.note
    )
    db.add(dosage_log)
    db.commit()
    db.refresh(dosage_log)
    return dosage_log