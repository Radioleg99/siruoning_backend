from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.base import get_db
from app.schemas.medicine import Medicine, MedicineCreate, MedicineUpdate
from app.models.medicine import Medicine as MedicineModel

router = APIRouter()

@router.get("/", response_model=List[Medicine])
def read_medicines(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    user_id: int = None,
):
    """获取药物列表"""
    query = db.query(MedicineModel)
    
    if user_id:
        query = query.filter(MedicineModel.user_id == user_id)
    
    medicines = query.offset(skip).limit(limit).all()
    return medicines

@router.post("/", response_model=Medicine)
def create_medicine(
    *,
    db: Session = Depends(get_db),
    medicine_in: MedicineCreate,
):
    """创建新药物"""
    # 检查用户是否存在
    from app.models.user import User
    user = db.query(User).filter(User.id == medicine_in.user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    
    # 检查该用户是否已有相同的药物 (name + manufacturer 组合)
    existing_medicine = db.query(MedicineModel).filter(
        MedicineModel.user_id == medicine_in.user_id,
        MedicineModel.name == medicine_in.name,
        MedicineModel.manufacturer == medicine_in.manufacturer
    ).first()
    
    if existing_medicine:
        raise HTTPException(
            status_code=400,
            detail=f"该药物已存在：{medicine_in.name} ({medicine_in.manufacturer or '无厂商信息'})"
        )
    
    medicine = MedicineModel(
        name=medicine_in.name,
        manufacturer=medicine_in.manufacturer,
        user_id=medicine_in.user_id,
        dose_usually=medicine_in.dose_usually,
        other=medicine_in.other
    )
    db.add(medicine)
    db.commit()
    db.refresh(medicine)
    return medicine

@router.get("/{medicine_id}", response_model=Medicine)
def read_medicine(
    *,
    db: Session = Depends(get_db),
    medicine_id: int,
):
    """根据ID获取药物"""
    medicine = db.query(MedicineModel).filter(MedicineModel.id == medicine_id).first()
    if not medicine:
        raise HTTPException(
            status_code=404,
            detail="药物不存在"
        )
    return medicine

@router.put("/{medicine_id}", response_model=Medicine)
def update_medicine(
    *,
    db: Session = Depends(get_db),
    medicine_id: int,
    medicine_in: MedicineUpdate,
):
    """更新药物信息"""
    medicine = db.query(MedicineModel).filter(MedicineModel.id == medicine_id).first()
    if not medicine:
        raise HTTPException(
            status_code=404,
            detail="药物不存在"
        )
    
    update_data = medicine_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(medicine, field, value)
    
    db.add(medicine)
    db.commit()
    db.refresh(medicine)
    return medicine

@router.delete("/{medicine_id}")
def delete_medicine(
    *,
    db: Session = Depends(get_db),
    medicine_id: int,
):
    """删除药物"""
    medicine = db.query(MedicineModel).filter(MedicineModel.id == medicine_id).first()
    if not medicine:
        raise HTTPException(
            status_code=404,
            detail="药物不存在"
        )
    
    db.delete(medicine)
    db.commit()
    return {"message": "药物删除成功"}

@router.get("/user/{user_id}", response_model=List[Medicine])
def read_user_medicines(
    *,
    db: Session = Depends(get_db),
    user_id: int,
):
    """获取用户的药物列表"""
    medicines = db.query(MedicineModel).filter(MedicineModel.user_id == user_id).all()
    return medicines

@router.get("/check-duplicate/{user_id}")
def check_medicine_duplicate(
    *,
    db: Session = Depends(get_db),
    user_id: int,
    name: str,
    manufacturer: str = None,
):
    """检查药物是否已存在"""
    existing_medicine = db.query(MedicineModel).filter(
        MedicineModel.user_id == user_id,
        MedicineModel.name == name,
        MedicineModel.manufacturer == manufacturer
    ).first()
    
    return {
        "exists": existing_medicine is not None,
        "medicine_id": existing_medicine.id if existing_medicine else None,
        "message": f"药物已存在" if existing_medicine else "药物未重复，可以添加"
    }