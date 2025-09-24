from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional
from datetime import date, datetime, timedelta
from app.db.base import get_db
from app.schemas.logs import (
    PeriodLog, PeriodLogCreate, PeriodLogUpdate,
    DosageLog, DosageLogCreate, DosageLogUpdate
)
from app.models.logs import PeriodLog as PeriodLogModel, DosageLog as DosageLogModel
from app.models.medication import MedicationPeriod as PeriodModel, MedicationDosage as DosageModel
from app.models.user import User as UserModel

router = APIRouter()

# 用药记录管理接口
@router.get("/", response_model=List[PeriodLog])
def get_logs(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    user_id: Optional[int] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    status: Optional[int] = Query(None, ge=0, le=3),
):
    """获取用药记录"""
    query = db.query(PeriodLogModel)
    
    if user_id:
        query = query.filter(PeriodLogModel.user_id == user_id)
    
    if start_date:
        query = query.filter(PeriodLogModel.log_date >= start_date)
        
    if end_date:
        query = query.filter(PeriodLogModel.log_date <= end_date)
        
    if status is not None:
        query = query.filter(PeriodLogModel.status == status)
    
    logs = query.order_by(PeriodLogModel.log_date.desc(), PeriodLogModel.created_at.desc())\
               .offset(skip).limit(limit).all()
    return logs

@router.post("/", response_model=PeriodLog)
def create_log(
    *,
    db: Session = Depends(get_db),
    log_in: PeriodLogCreate,
):
    """记录用药行为"""
    # 检查用户是否存在
    user = db.query(UserModel).filter(UserModel.id == log_in.user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    
    # 如果指定了period_id，检查是否存在
    if log_in.period_id:
        period = db.query(PeriodModel).filter(PeriodModel.id == log_in.period_id).first()
        if not period:
            raise HTTPException(
                status_code=404,
                detail="服药时段不存在"
            )
    
    # 检查该用户在该日期是否已经有该时段的记录
    if log_in.period_id:
        existing_log = db.query(PeriodLogModel).filter(
            PeriodLogModel.user_id == log_in.user_id,
            PeriodLogModel.period_id == log_in.period_id,
            PeriodLogModel.log_date == log_in.log_date
        ).first()
        
        if existing_log:
            raise HTTPException(
                status_code=400,
                detail="该日期该时段已经存在用药记录"
            )
    
    log = PeriodLogModel(
        user_id=log_in.user_id,
        period_id=log_in.period_id,
        log_date=log_in.log_date,
        actual_time=log_in.actual_time,
        status=log_in.status,
        note=log_in.note
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log

@router.get("/{log_id}", response_model=PeriodLog)
def get_log(
    *,
    db: Session = Depends(get_db),
    log_id: int,
):
    """根据ID获取用药记录"""
    log = db.query(PeriodLogModel).filter(PeriodLogModel.id == log_id).first()
    if not log:
        raise HTTPException(
            status_code=404,
            detail="用药记录不存在"
        )
    return log

@router.put("/{log_id}", response_model=PeriodLog)
def update_log(
    *,
    db: Session = Depends(get_db),
    log_id: int,
    log_in: PeriodLogUpdate,
):
    """更新用药记录"""
    log = db.query(PeriodLogModel).filter(PeriodLogModel.id == log_id).first()
    if not log:
        raise HTTPException(
            status_code=404,
            detail="用药记录不存在"
        )
    
    update_data = log_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(log, field, value)
    
    db.add(log)
    db.commit()
    db.refresh(log)
    return log

@router.delete("/{log_id}")
def delete_log(
    *,
    db: Session = Depends(get_db),
    log_id: int,
):
    """删除用药记录"""
    log = db.query(PeriodLogModel).filter(PeriodLogModel.id == log_id).first()
    if not log:
        raise HTTPException(
            status_code=404,
            detail="用药记录不存在"
        )
    
    db.delete(log)
    db.commit()
    return {"message": "用药记录删除成功"}

# 今日用药记录接口
@router.get("/today/{user_id}", response_model=List[PeriodLog])
def get_today_logs(
    *,
    db: Session = Depends(get_db),
    user_id: int,
):
    """获取今日用药记录"""
    # 检查用户是否存在
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    
    today = date.today()
    logs = db.query(PeriodLogModel).filter(
        PeriodLogModel.user_id == user_id,
        PeriodLogModel.log_date == today
    ).order_by(PeriodLogModel.actual_time).all()
    
    return logs

# 历史记录查询接口
@router.get("/history/{user_id}", response_model=List[PeriodLog])
def get_history_logs(
    *,
    db: Session = Depends(get_db),
    user_id: int,
    days: int = Query(7, ge=1, le=365, description="查询最近几天的记录"),
):
    """查询历史记录"""
    # 检查用户是否存在
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    
    end_date = date.today()
    start_date = end_date - timedelta(days=days-1)
    
    logs = db.query(PeriodLogModel).filter(
        PeriodLogModel.user_id == user_id,
        PeriodLogModel.log_date >= start_date,
        PeriodLogModel.log_date <= end_date
    ).order_by(
        PeriodLogModel.log_date.desc(),
        PeriodLogModel.actual_time.desc()
    ).all()
    
    return logs

# 用药统计接口
@router.get("/statistics/{user_id}")
def get_logs_statistics(
    *,
    db: Session = Depends(get_db),
    user_id: int,
    days: int = Query(30, ge=1, le=365, description="统计最近几天的数据"),
):
    """获取用药统计数据"""
    # 检查用户是否存在
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    
    end_date = date.today()
    start_date = end_date - timedelta(days=days-1)
    
    # 总记录数
    total_logs = db.query(PeriodLogModel).filter(
        PeriodLogModel.user_id == user_id,
        PeriodLogModel.log_date >= start_date,
        PeriodLogModel.log_date <= end_date
    ).count()
    
    # 按状态统计
    status_stats = db.query(
        PeriodLogModel.status,
        func.count(PeriodLogModel.id).label('count')
    ).filter(
        PeriodLogModel.user_id == user_id,
        PeriodLogModel.log_date >= start_date,
        PeriodLogModel.log_date <= end_date
    ).group_by(PeriodLogModel.status).all()
    
    # 依从性计算（状态为0表示按时服药）
    on_time_logs = db.query(PeriodLogModel).filter(
        PeriodLogModel.user_id == user_id,
        PeriodLogModel.log_date >= start_date,
        PeriodLogModel.log_date <= end_date,
        PeriodLogModel.status == 0
    ).count()
    
    adherence_rate = (on_time_logs / total_logs * 100) if total_logs > 0 else 0
    
    # 每日记录数趋势
    daily_stats = db.query(
        PeriodLogModel.log_date,
        func.count(PeriodLogModel.id).label('count')
    ).filter(
        PeriodLogModel.user_id == user_id,
        PeriodLogModel.log_date >= start_date,
        PeriodLogModel.log_date <= end_date
    ).group_by(PeriodLogModel.log_date).order_by(PeriodLogModel.log_date).all()
    
    return {
        "period": f"{days}天",
        "start_date": start_date,
        "end_date": end_date,
        "total_logs": total_logs,
        "adherence_rate": round(adherence_rate, 2),
        "status_breakdown": [
            {"status": stat.status, "count": stat.count, "description": _get_status_description(stat.status)}
            for stat in status_stats
        ],
        "daily_trend": [
            {"date": str(stat.log_date), "count": stat.count}
            for stat in daily_stats
        ]
    }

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

# 辅助函数
def _get_status_description(status: int) -> str:
    """获取状态描述"""
    status_map = {
        0: "按时服药",
        1: "延迟服药", 
        2: "忘记服药",
        3: "跳过服药"
    }
    return status_map.get(status, "未知状态")