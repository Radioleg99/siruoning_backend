from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_, case
from typing import List, Optional, Dict, Any
from datetime import date, datetime, timedelta
from pydantic import BaseModel
from app.db.base import get_db
from app.models.user import User as UserModel
from app.models.logs import PeriodLog as PeriodLogModel, DosageLog as DosageLogModel
from app.models.medication import MedicationSchedule as ScheduleModel, MedicationDosage as DosageModel
from app.models.medicine import Medicine as MedicineModel

router = APIRouter()

# 响应模型
class AdherenceStats(BaseModel):
    user_id: int
    period_days: int
    total_scheduled: int
    total_taken: int
    adherence_rate: float
    on_time_rate: float
    status_breakdown: Dict[str, int]

class TrendData(BaseModel):
    date: str
    scheduled: int
    taken: int
    on_time: int
    late: int
    missed: int

class MedicineUsage(BaseModel):
    medicine_id: int
    medicine_name: str
    total_prescribed: float
    total_taken: float
    adherence_rate: float
    last_taken: Optional[datetime]

# 服药依从性统计
@router.get("/adherence/{user_id}", response_model=AdherenceStats)
def get_adherence_stats(
    *,
    db: Session = Depends(get_db),
    user_id: int,
    days: int = Query(30, ge=1, le=365, description="统计天数"),
):
    """获取服药依从性统计"""
    # 检查用户是否存在
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    
    end_date = date.today()
    start_date = end_date - timedelta(days=days-1)
    
    # 查询用药记录
    logs = db.query(PeriodLogModel).filter(
        PeriodLogModel.user_id == user_id,
        PeriodLogModel.log_date >= start_date,
        PeriodLogModel.log_date <= end_date
    ).all()
    
    # 计算统计数据
    total_logs = len(logs)
    on_time_count = len([log for log in logs if log.status == 0])
    late_count = len([log for log in logs if log.status == 1])
    missed_count = len([log for log in logs if log.status == 2])
    skipped_count = len([log for log in logs if log.status == 3])
    
    # 计算依从性（按时服药 + 延迟服药）
    taken_count = on_time_count + late_count
    adherence_rate = (taken_count / total_logs * 100) if total_logs > 0 else 0
    on_time_rate = (on_time_count / total_logs * 100) if total_logs > 0 else 0
    
    return AdherenceStats(
        user_id=user_id,
        period_days=days,
        total_scheduled=total_logs,
        total_taken=taken_count,
        adherence_rate=round(adherence_rate, 2),
        on_time_rate=round(on_time_rate, 2),
        status_breakdown={
            "on_time": on_time_count,
            "late": late_count,
            "missed": missed_count,
            "skipped": skipped_count
        }
    )

# 用药趋势分析
@router.get("/trends/{user_id}", response_model=List[TrendData])
def get_usage_trends(
    *,
    db: Session = Depends(get_db),
    user_id: int,
    days: int = Query(14, ge=7, le=90, description="趋势分析天数"),
):
    """获取用药趋势分析"""
    # 检查用户是否存在
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    
    end_date = date.today()
    start_date = end_date - timedelta(days=days-1)
    
    # 按日期分组统计
    daily_stats = db.query(
        PeriodLogModel.log_date,
        func.count(PeriodLogModel.id).label('total'),
        func.sum(case((PeriodLogModel.status == 0, 1), else_=0)).label('on_time'),
        func.sum(case((PeriodLogModel.status == 1, 1), else_=0)).label('late'),
        func.sum(case((PeriodLogModel.status == 2, 1), else_=0)).label('missed'),
        func.sum(case((PeriodLogModel.status == 3, 1), else_=0)).label('skipped')
    ).filter(
        PeriodLogModel.user_id == user_id,
        PeriodLogModel.log_date >= start_date,
        PeriodLogModel.log_date <= end_date
    ).group_by(PeriodLogModel.log_date).order_by(PeriodLogModel.log_date).all()
    
    # 填充缺失日期
    trend_data = []
    current_date = start_date
    stats_dict = {stat.log_date: stat for stat in daily_stats}
    
    while current_date <= end_date:
        stat = stats_dict.get(current_date)
        if stat:
            taken = (stat.on_time or 0) + (stat.late or 0)
            trend_data.append(TrendData(
                date=str(current_date),
                scheduled=stat.total or 0,
                taken=taken,
                on_time=stat.on_time or 0,
                late=stat.late or 0,
                missed=stat.missed or 0
            ))
        else:
            trend_data.append(TrendData(
                date=str(current_date),
                scheduled=0,
                taken=0,
                on_time=0,
                late=0,
                missed=0
            ))
        current_date += timedelta(days=1)
    
    return trend_data

# 药物使用分析
@router.get("/medicines/{user_id}", response_model=List[MedicineUsage])
def get_medicine_usage_analysis(
    *,
    db: Session = Depends(get_db),
    user_id: int,
    days: int = Query(30, ge=1, le=365, description="分析天数"),
):
    """获取药物使用分析"""
    # 检查用户是否存在
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    
    end_date = date.today()
    start_date = end_date - timedelta(days=days-1)
    
    # 获取用户的药物列表
    medicines = db.query(MedicineModel).filter(MedicineModel.user_id == user_id).all()
    
    medicine_usage = []
    for medicine in medicines:
        # 查询该药物的剂量记录
        dosage_logs = db.query(DosageLogModel).join(PeriodLogModel).join(DosageModel).filter(
            PeriodLogModel.user_id == user_id,
            PeriodLogModel.log_date >= start_date,
            PeriodLogModel.log_date <= end_date,
            DosageModel.medicine_id == medicine.id
        ).all()
        
        # 计算统计数据
        total_prescribed = sum(log.dosage.dose_per_period_medicine for log in dosage_logs if log.dosage)
        total_taken = sum(log.dose_per_period_actual or 0 for log in dosage_logs)
        
        # 最后服药时间
        last_log = db.query(PeriodLogModel).join(DosageLogModel).join(DosageModel).filter(
            PeriodLogModel.user_id == user_id,
            DosageModel.medicine_id == medicine.id,
            PeriodLogModel.status.in_([0, 1])  # 已服药状态
        ).order_by(PeriodLogModel.log_date.desc(), PeriodLogModel.actual_time.desc()).first()
        
        last_taken = last_log.created_at if last_log else None
        adherence_rate = (total_taken / total_prescribed * 100) if total_prescribed > 0 else 0
        
        medicine_usage.append(MedicineUsage(
            medicine_id=medicine.id,
            medicine_name=medicine.name,
            total_prescribed=round(total_prescribed, 2),
            total_taken=round(total_taken, 2),
            adherence_rate=round(adherence_rate, 2),
            last_taken=last_taken
        ))
    
    return medicine_usage

# 综合报告生成
@router.get("/reports/{user_id}")
def generate_comprehensive_report(
    *,
    db: Session = Depends(get_db),
    user_id: int,
    days: int = Query(30, ge=7, le=365, description="报告时间范围"),
):
    """生成综合数据报告"""
    # 检查用户是否存在
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    
    end_date = date.today()
    start_date = end_date - timedelta(days=days-1)
    
    # 获取依从性统计
    adherence_stats = get_adherence_stats(db=db, user_id=user_id, days=days)
    
    # 获取趋势数据
    trend_data = get_usage_trends(db=db, user_id=user_id, days=min(days, 14))
    
    # 获取药物使用分析
    medicine_usage = get_medicine_usage_analysis(db=db, user_id=user_id, days=days)
    
    # 计算额外统计
    total_medicines = len(medicine_usage)
    active_medicines = len([m for m in medicine_usage if m.last_taken and m.last_taken >= datetime.now() - timedelta(days=7)])
    
    # 计算平均每日服药次数
    avg_daily_doses = adherence_stats.total_taken / days if days > 0 else 0
    
    # 最佳/最差时段分析（模拟数据）
    best_period = {"period": "上午", "adherence_rate": 85.5}
    worst_period = {"period": "晚上", "adherence_rate": 65.2}
    
    return {
        "report_info": {
            "user_id": user_id,
            "user_name": user.user_name,
            "generated_at": datetime.now(),
            "period": f"{days}天",
            "start_date": start_date,
            "end_date": end_date
        },
        "overview": {
            "total_medicines": total_medicines,
            "active_medicines": active_medicines,
            "avg_daily_doses": round(avg_daily_doses, 1),
            "overall_adherence": adherence_stats.adherence_rate,
            "on_time_rate": adherence_stats.on_time_rate
        },
        "adherence_summary": adherence_stats,
        "trend_analysis": {
            "data": trend_data[-7:],  # 最近7天趋势
            "improvement": _calculate_improvement(trend_data)
        },
        "medicine_analysis": medicine_usage,
        "period_performance": {
            "best_period": best_period,
            "worst_period": worst_period
        },
        "recommendations": _generate_recommendations(adherence_stats, medicine_usage)
    }

# 用药时段分析
@router.get("/periods/{user_id}")
def get_period_analysis(
    *,
    db: Session = Depends(get_db),
    user_id: int,
    days: int = Query(30, ge=7, le=365, description="分析天数"),
):
    """获取用药时段分析"""
    # 检查用户是否存在
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    
    end_date = date.today()
    start_date = end_date - timedelta(days=days-1)
    
    # 按时段统计（基于actual_time）
    period_stats = db.query(
        case(
            (func.extract('hour', PeriodLogModel.actual_time) < 12, '上午'),
            (func.extract('hour', PeriodLogModel.actual_time) < 18, '下午'),
            else_='晚上'
        ).label('period'),
        func.count(PeriodLogModel.id).label('total'),
        func.sum(case((PeriodLogModel.status == 0, 1), else_=0)).label('on_time'),
        func.sum(case((PeriodLogModel.status == 1, 1), else_=0)).label('late'),
        func.sum(case((PeriodLogModel.status == 2, 1), else_=0)).label('missed')
    ).filter(
        PeriodLogModel.user_id == user_id,
        PeriodLogModel.log_date >= start_date,
        PeriodLogModel.log_date <= end_date,
        PeriodLogModel.actual_time.is_not(None)
    ).group_by('period').all()
    
    result = []
    for stat in period_stats:
        total = stat.total or 0
        on_time = stat.on_time or 0
        late = stat.late or 0
        missed = stat.missed or 0
        
        adherence_rate = ((on_time + late) / total * 100) if total > 0 else 0
        on_time_rate = (on_time / total * 100) if total > 0 else 0
        
        result.append({
            "period": stat.period,
            "total_scheduled": total,
            "on_time": on_time,
            "late": late,
            "missed": missed,
            "adherence_rate": round(adherence_rate, 2),
            "on_time_rate": round(on_time_rate, 2)
        })
    
    return result

# 辅助函数
def _calculate_improvement(trend_data: List[TrendData]) -> Dict[str, Any]:
    """计算趋势改善情况"""
    if len(trend_data) < 7:
        return {"status": "insufficient_data"}
    
    recent_week = trend_data[-7:]
    previous_week = trend_data[-14:-7] if len(trend_data) >= 14 else []
    
    recent_adherence = sum(t.taken for t in recent_week) / sum(t.scheduled for t in recent_week) if sum(t.scheduled for t in recent_week) > 0 else 0
    
    if not previous_week:
        return {
            "status": "baseline",
            "recent_adherence": round(recent_adherence * 100, 2)
        }
    
    previous_adherence = sum(t.taken for t in previous_week) / sum(t.scheduled for t in previous_week) if sum(t.scheduled for t in previous_week) > 0 else 0
    improvement = (recent_adherence - previous_adherence) * 100
    
    return {
        "status": "improved" if improvement > 5 else "declined" if improvement < -5 else "stable",
        "recent_adherence": round(recent_adherence * 100, 2),
        "previous_adherence": round(previous_adherence * 100, 2),
        "improvement_percentage": round(improvement, 2)
    }

def _generate_recommendations(adherence_stats: AdherenceStats, medicine_usage: List[MedicineUsage]) -> List[str]:
    """生成个性化建议"""
    recommendations = []
    
    # 基于依从性的建议
    if adherence_stats.adherence_rate < 70:
        recommendations.append("您的服药依从性较低，建议设置更多的提醒通知")
        recommendations.append("考虑使用药盒分装，避免遗忘服药")
    elif adherence_stats.adherence_rate < 85:
        recommendations.append("您的服药依从性还有提升空间，保持现有的好习惯")
    else:
        recommendations.append("恭喜！您的服药依从性很好，请继续保持")
    
    # 基于准时率的建议
    if adherence_stats.on_time_rate < 60:
        recommendations.append("建议调整用药提醒时间，提前5-10分钟提醒")
    
    # 基于药物使用的建议
    low_adherence_medicines = [m for m in medicine_usage if m.adherence_rate < 70]
    if low_adherence_medicines:
        recommendations.append(f"以下药物服用率较低，请特别注意：{', '.join([m.medicine_name for m in low_adherence_medicines])}")
    
    # 基于遗漏次数的建议
    if adherence_stats.status_breakdown.get("missed", 0) > adherence_stats.total_scheduled * 0.2:
        recommendations.append("遗漏服药次数较多，建议使用智能药盒或设置多个提醒")
    
    return recommendations