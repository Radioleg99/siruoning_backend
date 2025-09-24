from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
from app.db.base import get_db
from app.schemas.logs import SideEffectEntry, SideEffectEntryCreate
from app.models.logs import SideEffectEntry as SideEffectEntryModel
from app.models.user import User as UserModel

router = APIRouter()

# 副作用记录管理接口
@router.post("/", response_model=SideEffectEntry)
def create_side_effect_entry(
    *,
    db: Session = Depends(get_db),
    side_effect_data: SideEffectEntryCreate,
):
    """创建副作用记录"""
    # 检查用户是否存在
    user = db.query(UserModel).filter(UserModel.id == side_effect_data.user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )

    # 创建副作用记录
    side_effect_entry = SideEffectEntryModel(
        user_id=side_effect_data.user_id,
        side_effect_text=side_effect_data.side_effect_text
    )

    db.add(side_effect_entry)
    db.commit()
    db.refresh(side_effect_entry)

    return side_effect_entry

@router.get("/{user_id}", response_model=List[SideEffectEntry])
def get_side_effect_entries(
    *,
    db: Session = Depends(get_db),
    user_id: int,
    skip: int = 0,
    limit: int = 30,
    days: int = Query(30, ge=1, le=365, description="查询最近几天的记录"),
):
    """获取副作用记录"""
    # 检查用户是否存在
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )

    # 计算日期范围
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)

    side_effect_entries = db.query(SideEffectEntryModel).filter(
        SideEffectEntryModel.user_id == user_id,
        SideEffectEntryModel.submitted_at >= start_date,
        SideEffectEntryModel.submitted_at <= end_date
    ).order_by(SideEffectEntryModel.submitted_at.desc()).offset(skip).limit(limit).all()

    return side_effect_entries