from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
from app.db.base import get_db
from app.schemas.logs import MoodEntry, MoodEntryCreate
from app.models.logs import MoodEntry as MoodEntryModel
from app.models.user import User as UserModel

router = APIRouter()

# 心情记录管理接口
@router.post("/", response_model=MoodEntry)
def create_mood_entry(
    *,
    db: Session = Depends(get_db),
    mood_data: MoodEntryCreate,
):
    """创建心情记录"""
    # 检查用户是否存在
    user = db.query(UserModel).filter(UserModel.id == mood_data.user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )

    # 创建心情记录
    mood_entry = MoodEntryModel(
        user_id=mood_data.user_id,
        mood=mood_data.mood
    )

    db.add(mood_entry)
    db.commit()
    db.refresh(mood_entry)

    return mood_entry

@router.get("/{user_id}", response_model=List[MoodEntry])
def get_mood_entries(
    *,
    db: Session = Depends(get_db),
    user_id: int,
    skip: int = 0,
    limit: int = 30,
    days: int = Query(7, ge=1, le=365, description="查询最近几天的记录"),
):
    """获取心情记录"""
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

    mood_entries = db.query(MoodEntryModel).filter(
        MoodEntryModel.user_id == user_id,
        MoodEntryModel.submitted_at >= start_date,
        MoodEntryModel.submitted_at <= end_date
    ).order_by(MoodEntryModel.submitted_at.desc()).offset(skip).limit(limit).all()

    return mood_entries

def _get_mood_description(mood: int) -> str:
    """获取心情描述"""
    mood_map = {
        1: "很不好",
        2: "不好",
        3: "一般",
        4: "好",
        5: "很好"
    }
    return mood_map.get(mood, "未知")