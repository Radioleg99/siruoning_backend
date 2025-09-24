from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import datetime, time, date
from pydantic import BaseModel
from app.db.base import get_db
from app.schemas.medication import (
    MedicationSchedule, MedicationScheduleCreate, MedicationScheduleUpdate,
    MedicationPeriod, MedicationPeriodCreate, MedicationPeriodUpdate,
    MedicationDosage, MedicationDosageCreate, MedicationDosageUpdate
)
from app.models.medication import (
    MedicationSchedule as ScheduleModel,
    MedicationPeriod as PeriodModel,
    MedicationDosage as DosageModel
)
from app.models.user import User as UserModel
from app.models.medicine import Medicine as MedicineModel
from app.models.logs import PeriodLog as PeriodLogModel

router = APIRouter()

# 用药计划管理接口
@router.get("/", response_model=List[MedicationSchedule])
def get_schedules(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    user_id: int = None,
):
    """获取用药计划列表"""
    query = db.query(ScheduleModel)
    
    if user_id:
        query = query.filter(ScheduleModel.user_id == user_id)
    
    schedules = query.offset(skip).limit(limit).all()
    return schedules

@router.post("/", response_model=MedicationSchedule)
def create_schedule(
    *,
    db: Session = Depends(get_db),
    schedule_in: MedicationScheduleCreate,
):
    """创建用药计划"""
    # 检查用户是否存在
    user = db.query(UserModel).filter(UserModel.id == schedule_in.user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    
    # 验证日期范围
    if schedule_in.start_date >= schedule_in.end_date:
        raise HTTPException(
            status_code=400,
            detail="开始日期必须早于结束日期"
        )
    
    schedule = ScheduleModel(
        user_id=schedule_in.user_id,
        interval_days=schedule_in.interval_days,
        start_date=schedule_in.start_date,
        end_date=schedule_in.end_date
    )
    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return schedule

@router.get("/{schedule_id}", response_model=MedicationSchedule)
def get_schedule(
    *,
    db: Session = Depends(get_db),
    schedule_id: int,
):
    """根据ID获取用药计划"""
    schedule = db.query(ScheduleModel).filter(ScheduleModel.id == schedule_id).first()
    if not schedule:
        raise HTTPException(
            status_code=404,
            detail="用药计划不存在"
        )
    return schedule

@router.put("/{schedule_id}", response_model=MedicationSchedule)
def update_schedule(
    *,
    db: Session = Depends(get_db),
    schedule_id: int,
    schedule_in: MedicationScheduleUpdate,
):
    """更新用药计划"""
    schedule = db.query(ScheduleModel).filter(ScheduleModel.id == schedule_id).first()
    if not schedule:
        raise HTTPException(
            status_code=404,
            detail="用药计划不存在"
        )
    
    update_data = schedule_in.dict(exclude_unset=True)
    
    # 如果更新了日期，需要验证日期范围
    if "start_date" in update_data or "end_date" in update_data:
        start_date = update_data.get("start_date", schedule.start_date)
        end_date = update_data.get("end_date", schedule.end_date)
        if start_date >= end_date:
            raise HTTPException(
                status_code=400,
                detail="开始日期必须早于结束日期"
            )
    
    for field, value in update_data.items():
        setattr(schedule, field, value)
    
    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return schedule

@router.delete("/{schedule_id}")
def delete_schedule(
    *,
    db: Session = Depends(get_db),
    schedule_id: int,
):
    """删除用药计划"""
    schedule = db.query(ScheduleModel).filter(ScheduleModel.id == schedule_id).first()
    if not schedule:
        raise HTTPException(
            status_code=404,
            detail="用药计划不存在"
        )
    
    db.delete(schedule)
    db.commit()
    return {"message": "用药计划删除成功"}

# 用药时段管理接口
@router.get("/{schedule_id}/periods", response_model=List[MedicationPeriod])
def get_schedule_periods(
    *,
    db: Session = Depends(get_db),
    schedule_id: int,
):
    """获取计划时段"""
    # 检查计划是否存在
    schedule = db.query(ScheduleModel).filter(ScheduleModel.id == schedule_id).first()
    if not schedule:
        raise HTTPException(
            status_code=404,
            detail="用药计划不存在"
        )
    
    periods = db.query(PeriodModel).filter(PeriodModel.schedule_id == schedule_id).all()
    return periods

@router.post("/{schedule_id}/periods", response_model=MedicationPeriod)
def create_period(
    *,
    db: Session = Depends(get_db),
    schedule_id: int,
    period_in: MedicationPeriodCreate,
):
    """创建服药时段"""
    # 检查计划是否存在
    schedule = db.query(ScheduleModel).filter(ScheduleModel.id == schedule_id).first()
    if not schedule:
        raise HTTPException(
            status_code=404,
            detail="用药计划不存在"
        )
    
    # 确保时段属于指定的计划
    if period_in.schedule_id != schedule_id:
        raise HTTPException(
            status_code=400,
            detail="时段必须属于指定的用药计划"
        )
    
    # 检查该计划是否已经有该时段
    existing_period = db.query(PeriodModel).filter(
        PeriodModel.schedule_id == schedule_id,
        PeriodModel.period == period_in.period
    ).first()
    
    if existing_period:
        raise HTTPException(
            status_code=400,
            detail="该计划已经存在该时段"
        )
    
    period = PeriodModel(
        schedule_id=period_in.schedule_id,
        period=period_in.period,
        period_time=period_in.period_time
    )
    db.add(period)
    db.commit()
    db.refresh(period)
    return period

@router.put("/{schedule_id}/periods/{period_id}", response_model=MedicationPeriod)
def update_period(
    *,
    db: Session = Depends(get_db),
    schedule_id: int,
    period_id: int,
    period_in: MedicationPeriodUpdate,
):
    """更新服药时段"""
    # 检查时段是否存在且属于指定计划
    period = db.query(PeriodModel).filter(
        PeriodModel.id == period_id,
        PeriodModel.schedule_id == schedule_id
    ).first()
    
    if not period:
        raise HTTPException(
            status_code=404,
            detail="服药时段不存在或不属于该用药计划"
        )
    
    update_data = period_in.dict(exclude_unset=True)
    
    # 如果更新了period字段，检查是否冲突
    if "period" in update_data:
        existing_period = db.query(PeriodModel).filter(
            PeriodModel.schedule_id == schedule_id,
            PeriodModel.period == update_data["period"],
            PeriodModel.id != period_id
        ).first()
        
        if existing_period:
            raise HTTPException(
                status_code=400,
                detail="该计划已经存在该时段"
            )
    
    for field, value in update_data.items():
        setattr(period, field, value)
    
    db.add(period)
    db.commit()
    db.refresh(period)
    return period

@router.delete("/{schedule_id}/periods/{period_id}")
def delete_period(
    *,
    db: Session = Depends(get_db),
    schedule_id: int,
    period_id: int,
):
    """删除服药时段"""
    # 检查时段是否存在且属于指定计划
    period = db.query(PeriodModel).filter(
        PeriodModel.id == period_id,
        PeriodModel.schedule_id == schedule_id
    ).first()
    
    if not period:
        raise HTTPException(
            status_code=404,
            detail="服药时段不存在或不属于该用药计划"
        )
    
    db.delete(period)
    db.commit()
    return {"message": "服药时段删除成功"}

# 用药剂量管理接口
@router.get("/{schedule_id}/dosages", response_model=List[MedicationDosage])
def get_schedule_dosages(
    *,
    db: Session = Depends(get_db),
    schedule_id: int,
):
    """获取用药剂量配置"""
    # 检查计划是否存在
    schedule = db.query(ScheduleModel).filter(ScheduleModel.id == schedule_id).first()
    if not schedule:
        raise HTTPException(
            status_code=404,
            detail="用药计划不存在"
        )
    
    # 获取该计划下所有时段的剂量配置
    dosages = db.query(DosageModel).join(PeriodModel).filter(
        PeriodModel.schedule_id == schedule_id
    ).all()
    return dosages

@router.post("/{schedule_id}/dosages", response_model=MedicationDosage)
def create_dosage(
    *,
    db: Session = Depends(get_db),
    schedule_id: int,
    dosage_in: MedicationDosageCreate,
):
    """创建用药剂量配置"""
    # 检查时段是否存在且属于指定计划
    period = db.query(PeriodModel).filter(
        PeriodModel.id == dosage_in.period_id,
        PeriodModel.schedule_id == schedule_id
    ).first()
    
    if not period:
        raise HTTPException(
            status_code=404,
            detail="服药时段不存在或不属于该用药计划"
        )
    
    # 检查药物是否存在
    medicine = db.query(MedicineModel).filter(MedicineModel.id == dosage_in.medicine_id).first()
    if not medicine:
        raise HTTPException(
            status_code=404,
            detail="药物不存在"
        )
    
    # 检查该时段是否已经有该药物的剂量配置
    existing_dosage = db.query(DosageModel).filter(
        DosageModel.period_id == dosage_in.period_id,
        DosageModel.medicine_id == dosage_in.medicine_id
    ).first()
    
    if existing_dosage:
        raise HTTPException(
            status_code=400,
            detail="该时段已经存在该药物的剂量配置"
        )
    
    dosage = DosageModel(
        medicine_id=dosage_in.medicine_id,
        period_id=dosage_in.period_id,
        dose_per_period_medicine=dosage_in.dose_per_period_medicine,
        other=dosage_in.other
    )
    db.add(dosage)
    db.commit()
    db.refresh(dosage)
    return dosage

@router.put("/{schedule_id}/dosages/{dosage_id}", response_model=MedicationDosage)
def update_dosage(
    *,
    db: Session = Depends(get_db),
    schedule_id: int,
    dosage_id: int,
    dosage_in: MedicationDosageUpdate,
):
    """更新用药剂量配置"""
    # 检查剂量配置是否存在且属于指定计划
    dosage = db.query(DosageModel).join(PeriodModel).filter(
        DosageModel.id == dosage_id,
        PeriodModel.schedule_id == schedule_id
    ).first()
    
    if not dosage:
        raise HTTPException(
            status_code=404,
            detail="用药剂量配置不存在或不属于该用药计划"
        )
    
    update_data = dosage_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(dosage, field, value)
    
    db.add(dosage)
    db.commit()
    db.refresh(dosage)
    return dosage

@router.delete("/{schedule_id}/dosages/{dosage_id}")
def delete_dosage(
    *,
    db: Session = Depends(get_db),
    schedule_id: int,
    dosage_id: int,
):
    """删除用药剂量配置"""
    # 检查剂量配置是否存在且属于指定计划
    dosage = db.query(DosageModel).join(PeriodModel).filter(
        DosageModel.id == dosage_id,
        PeriodModel.schedule_id == schedule_id
    ).first()
    
    if not dosage:
        raise HTTPException(
            status_code=404,
            detail="用药剂量配置不存在或不属于该用药计划"
        )
    
    db.delete(dosage)
    db.commit()
    return {"message": "用药剂量配置删除成功"}


@router.get("/user/{user_id}", response_model=List[MedicationSchedule])
def get_user_schedules(
    *,
    db: Session = Depends(get_db),
    user_id: int,
):
    """获取用户的所有用药计划"""
    schedules = db.query(ScheduleModel).filter(ScheduleModel.user_id == user_id).all()
    return schedules


# =============================================================================
# 整合型高级接口 - 减少前端API调用
# =============================================================================

class CompleteScheduleData(BaseModel):
    """完整的用药计划数据 - 用于一次性操作"""
    # 基本信息
    user_id: int = None  # 创建时必填，更新时忽略
    start_date: date
    end_date: date
    interval_days: int = 1
    
    # 服药时间列表
    times: List[str]  # ["08:00", "14:00", "20:00"]
    
    # 药物配置列表
    medicines: List[Dict[str, Any]]  # [{"medicine_id": 1, "dose": 1.0, "time_indices": [0, 2]}]

@router.post("/complete-create", response_model=Dict[str, Any])
def create_complete_schedule_v2(
    *,
    db: Session = Depends(get_db),
    schedule_data: CompleteScheduleData,
):
    """整合接口：一次性创建完整的用药计划"""
    try:
        if not schedule_data.user_id:
            raise HTTPException(400, "创建计划时必须提供用户ID")
            
        # 验证用户存在
        user = db.query(UserModel).filter(UserModel.id == schedule_data.user_id).first()
        if not user:
            raise HTTPException(404, "用户不存在")
        
        # 验证日期
        if schedule_data.start_date >= schedule_data.end_date:
            raise HTTPException(400, "开始日期必须早于结束日期")
        
        # 验证药物存在
        medicine_ids = [med["medicine_id"] for med in schedule_data.medicines]
        if medicine_ids:
            medicines = db.query(MedicineModel).filter(MedicineModel.id.in_(medicine_ids)).all()
            if len(medicines) != len(set(medicine_ids)):
                raise HTTPException(404, "部分药物不存在")
        
        # 创建计划
        schedule = ScheduleModel(
            user_id=schedule_data.user_id,
            interval_days=schedule_data.interval_days,
            start_date=schedule_data.start_date,
            end_date=schedule_data.end_date
        )
        db.add(schedule)
        db.flush()
        
        # 创建时段
        periods = []
        for i, time_str in enumerate(schedule_data.times):
            period_time = datetime.strptime(time_str, "%H:%M").time()
            period = PeriodModel(
                schedule_id=schedule.id,
                period=i,
                period_time=period_time
            )
            db.add(period)
            db.flush()
            periods.append(period)
        
        # 创建剂量配置
        dosages_created = 0
        for medicine_config in schedule_data.medicines:
            medicine_id = medicine_config["medicine_id"]
            dose = medicine_config.get("dose", 1.0)
            time_indices = medicine_config.get("time_indices", list(range(len(periods))))
            
            for time_index in time_indices:
                if 0 <= time_index < len(periods):
                    dosage = DosageModel(
                        medicine_id=medicine_id,
                        period_id=periods[time_index].id,
                        dose_per_period_medicine=dose,
                        other=medicine_config.get("other")
                    )
                    db.add(dosage)
                    dosages_created += 1
        
        db.commit()
        db.refresh(schedule)
        
        return {
            "success": True,
            "message": "用药计划创建成功",
            "data": {
                "schedule_id": schedule.id,
                "periods_count": len(periods),
                "medicines_count": len(schedule_data.medicines),
                "dosages_count": dosages_created,
                "schedule": {
                    "id": schedule.id,
                    "user_id": schedule.user_id,
                    "start_date": str(schedule.start_date),
                    "end_date": str(schedule.end_date),
                    "interval_days": schedule.interval_days,
                    "times": schedule_data.times
                }
            }
        }
        
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(500, f"创建用药计划失败: {str(e)}")

@router.put("/{schedule_id}/complete-update", response_model=Dict[str, Any])
def update_complete_schedule(
    *,
    db: Session = Depends(get_db),
    schedule_id: int,
    schedule_data: CompleteScheduleData,
):
    """整合接口：一次性更新整个用药计划"""
    try:
        # 获取现有计划
        schedule = db.query(ScheduleModel).filter(ScheduleModel.id == schedule_id).first()
        if not schedule:
            raise HTTPException(404, "用药计划不存在")
        
        # 验证日期
        if schedule_data.start_date >= schedule_data.end_date:
            raise HTTPException(400, "开始日期必须早于结束日期")
        
        # 验证药物存在
        medicine_ids = [med["medicine_id"] for med in schedule_data.medicines]
        if medicine_ids:
            medicines = db.query(MedicineModel).filter(MedicineModel.id.in_(medicine_ids)).all()
            if len(medicines) != len(set(medicine_ids)):
                raise HTTPException(404, "部分药物不存在")
        
        # 更新计划基本信息
        schedule.start_date = schedule_data.start_date
        schedule.end_date = schedule_data.end_date
        schedule.interval_days = schedule_data.interval_days
        db.add(schedule)
        
        # 获取要删除的period_ids用于删除相关记录
        period_ids = [p.id for p in db.query(PeriodModel).filter(PeriodModel.schedule_id == schedule_id).all()]
        
        # 删除相关的period_logs (个性化提醒时间记录)
        if period_ids:
            db.query(PeriodLogModel).filter(
                PeriodLogModel.period_id.in_(period_ids),
                PeriodLogModel.status == 0  # 只删除未执行的计划记录
            ).delete(synchronize_session='fetch')
        
        # 删除所有旧的剂量和时段数据
        db.query(DosageModel).filter(
            DosageModel.period_id.in_(period_ids)
        ).delete(synchronize_session='fetch')
        
        db.query(PeriodModel).filter(PeriodModel.schedule_id == schedule_id).delete()
        
        # 重新创建时段
        periods = []
        for i, time_str in enumerate(schedule_data.times):
            period_time = datetime.strptime(time_str, "%H:%M").time()
            period = PeriodModel(
                schedule_id=schedule.id,
                period=i,
                period_time=period_time
            )
            db.add(period)
            db.flush()
            periods.append(period)
        
        # 重新创建剂量配置
        dosages_created = 0
        for medicine_config in schedule_data.medicines:
            medicine_id = medicine_config["medicine_id"]
            dose = medicine_config.get("dose", 1.0)
            time_indices = medicine_config.get("time_indices", list(range(len(periods))))
            
            for time_index in time_indices:
                if 0 <= time_index < len(periods):
                    dosage = DosageModel(
                        medicine_id=medicine_id,
                        period_id=periods[time_index].id,
                        dose_per_period_medicine=dose,
                        other=medicine_config.get("other")
                    )
                    db.add(dosage)
                    dosages_created += 1
        
        db.commit()
        
        return {
            "success": True,
            "message": "用药计划更新成功",
            "data": {
                "schedule_id": schedule_id,
                "periods_count": len(periods),
                "medicines_count": len(schedule_data.medicines),
                "dosages_count": dosages_created,
                "updated_fields": ["times", "medicines", "basic_info"]
            }
        }
        
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(500, f"更新用药计划失败: {str(e)}")

@router.get("/{schedule_id}/complete-info", response_model=Dict[str, Any])
def get_complete_schedule_info(
    *,
    db: Session = Depends(get_db),
    schedule_id: int,
):
    """整合接口：一次性获取完整的用药计划信息"""
    try:
        # 获取计划基本信息
        schedule = db.query(ScheduleModel).filter(ScheduleModel.id == schedule_id).first()
        if not schedule:
            raise HTTPException(404, "用药计划不存在")
        
        # 获取时段信息
        periods = db.query(PeriodModel).filter(
            PeriodModel.schedule_id == schedule_id
        ).order_by(PeriodModel.period).all()
        
        # 获取剂量配置
        dosages = db.query(DosageModel).join(PeriodModel).filter(
            PeriodModel.schedule_id == schedule_id
        ).all()
        
        # 整理时间列表
        times = [period.period_time.strftime("%H:%M") for period in periods]
        
        # 按药物整理剂量信息
        medicines_dict = {}
        for dosage in dosages:
            medicine_id = dosage.medicine_id
            if medicine_id not in medicines_dict:
                medicines_dict[medicine_id] = {
                    "medicine_id": medicine_id,
                    "dose": dosage.dose_per_period_medicine,
                    "time_indices": [],
                    "other": dosage.other
                }
            medicines_dict[medicine_id]["time_indices"].append(dosage.period.period)
        
        medicines = list(medicines_dict.values())
        
        return {
            "success": True,
            "data": {
                "schedule_id": schedule_id,
                "basic_info": {
                    "user_id": schedule.user_id,
                    "start_date": str(schedule.start_date),
                    "end_date": str(schedule.end_date),
                    "interval_days": schedule.interval_days,
                    "created_at": schedule.created_at
                },
                "times": times,
                "medicines": medicines,
                "summary": {
                    "total_periods": len(periods),
                    "total_medicines": len(medicines),
                    "total_dosages": len(dosages)
                }
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"获取用药计划失败: {str(e)}")

@router.post("/{schedule_id}/duplicate", response_model=Dict[str, Any])
def duplicate_schedule(
    *,
    db: Session = Depends(get_db),
    schedule_id: int,
    new_start_date: date,
    new_end_date: date,
    new_user_id: int = None,  # 可选：复制给其他用户
):
    """整合接口：复制现有用药计划"""
    try:
        # 获取原计划的完整信息
        original_info = get_complete_schedule_info(db=db, schedule_id=schedule_id)
        if not original_info["success"]:
            raise HTTPException(404, "原用药计划不存在")
        
        data = original_info["data"]
        target_user_id = new_user_id or data["basic_info"]["user_id"]
        
        # 构建新的计划数据
        new_schedule_data = CompleteScheduleData(
            user_id=target_user_id,
            start_date=new_start_date,
            end_date=new_end_date,
            interval_days=data["basic_info"]["interval_days"],
            times=data["times"],
            medicines=data["medicines"]
        )
        
        # 创建新计划
        result = create_complete_schedule_v2(db=db, schedule_data=new_schedule_data)
        
        # 添加复制信息
        result["data"]["duplicated_from"] = {
            "original_schedule_id": schedule_id,
            "original_user_id": data["basic_info"]["user_id"],
            "copied_to_user_id": target_user_id
        }
        result["message"] = f"用药计划复制成功 (原ID: {schedule_id} -> 新ID: {result['data']['schedule_id']})"
        
        return result
        
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(500, f"复制用药计划失败: {str(e)}")