from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.base import get_db
from app.schemas.dispenser import (
    DispenserDevice, DispenserDeviceCreate, DispenserDeviceUpdate,
    MedicineSlot, MedicineSlotCreate, MedicineSlotUpdate
)
from app.models.dispenser import DispenserDevice as DispenserModel, MedicineSlot as MedicineSlotModel
from app.models.medicine import Medicine as MedicineModel

router = APIRouter()

# 药盒设备管理接口
@router.get("/", response_model=List[DispenserDevice])
def get_dispensers(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    user_id: int = None,
):
    """获取药盒设备列表"""
    query = db.query(DispenserModel)
    
    if user_id:
        query = query.filter(DispenserModel.user_id == user_id)
    
    dispensers = query.offset(skip).limit(limit).all()
    return dispensers

@router.post("/", response_model=DispenserDevice)
def create_dispenser(
    *,
    db: Session = Depends(get_db),
    dispenser_in: DispenserDeviceCreate,
):
    """添加新分药机设备"""
    # 检查用户是否存在
    from app.models.user import User
    user = db.query(User).filter(User.id == dispenser_in.user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在，无法添加分药机设备"
        )
    
    # 检查用户是否已有分药机（通常一个用户只能有一台分药机）
    existing_dispenser = db.query(DispenserModel).filter(
        DispenserModel.user_id == dispenser_in.user_id
    ).first()
    
    if existing_dispenser:
        raise HTTPException(
            status_code=400,
            detail="该用户已拥有分药机设备，一个用户只能绑定一台分药机"
        )
    
    dispenser = DispenserModel(
        user_id=dispenser_in.user_id,
        other=dispenser_in.other
    )
    db.add(dispenser)
    db.commit()
    db.refresh(dispenser)
    return dispenser

@router.get("/{dispenser_id}", response_model=DispenserDevice)
def get_dispenser(
    *,
    db: Session = Depends(get_db),
    dispenser_id: int,
):
    """根据ID获取药盒设备"""
    dispenser = db.query(DispenserModel).filter(DispenserModel.id == dispenser_id).first()
    if not dispenser:
        raise HTTPException(
            status_code=404,
            detail="药盒设备不存在"
        )
    return dispenser

@router.put("/{dispenser_id}", response_model=DispenserDevice)
def update_dispenser(
    *,
    db: Session = Depends(get_db),
    dispenser_id: int,
    dispenser_in: DispenserDeviceUpdate,
):
    """更新药盒设备信息"""
    dispenser = db.query(DispenserModel).filter(DispenserModel.id == dispenser_id).first()
    if not dispenser:
        raise HTTPException(
            status_code=404,
            detail="药盒设备不存在"
        )
    
    update_data = dispenser_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(dispenser, field, value)
    
    db.add(dispenser)
    db.commit()
    db.refresh(dispenser)
    return dispenser

@router.delete("/{dispenser_id}")
def delete_dispenser(
    *,
    db: Session = Depends(get_db),
    dispenser_id: int,
):
    """删除药盒设备"""
    dispenser = db.query(DispenserModel).filter(DispenserModel.id == dispenser_id).first()
    if not dispenser:
        raise HTTPException(
            status_code=404,
            detail="药盒设备不存在"
        )
    
    db.delete(dispenser)
    db.commit()
    return {"message": "药盒设备删除成功"}

# 药盒槽位管理接口
@router.get("/{dispenser_id}/slots", response_model=List[MedicineSlot])
def get_dispenser_slots(
    *,
    db: Session = Depends(get_db),
    dispenser_id: int,
):
    """获取药盒槽位状态"""
    # 检查药盒是否存在
    dispenser = db.query(DispenserModel).filter(DispenserModel.id == dispenser_id).first()
    if not dispenser:
        raise HTTPException(
            status_code=404,
            detail="药盒设备不存在"
        )
    
    slots = db.query(MedicineSlotModel).filter(MedicineSlotModel.dispenser_id == dispenser_id).all()
    return slots

@router.post("/{dispenser_id}/slots", response_model=MedicineSlot)
def create_slot(
    *,
    db: Session = Depends(get_db),
    dispenser_id: int,
    slot_in: MedicineSlotCreate,
):
    """为分药机添加药物仓位"""
    # 检查分药机是否存在
    dispenser = db.query(DispenserModel).filter(DispenserModel.id == dispenser_id).first()
    if not dispenser:
        raise HTTPException(
            status_code=404,
            detail="分药机设备不存在"
        )
    
    # 检查药物是否存在
    medicine = db.query(MedicineModel).filter(MedicineModel.id == slot_in.medicine_id).first()
    if not medicine:
        raise HTTPException(
            status_code=404,
            detail="药物不存在"
        )
    
    # 确保仓位属于指定的分药机
    if slot_in.dispenser_id != dispenser_id:
        raise HTTPException(
            status_code=400,
            detail="仓位必须属于指定的分药机设备"
        )
    
    # 允许同种药物放在不同仓位（不同批次、不同库存等）
    # 所以不需要检查药物重复
    
    slot = MedicineSlotModel(
        medicine_id=slot_in.medicine_id,
        dispenser_id=slot_in.dispenser_id,
        quantity_remaining=slot_in.quantity_remaining,
        other=slot_in.other
    )
    db.add(slot)
    db.commit()
    db.refresh(slot)
    return slot

@router.put("/{dispenser_id}/slots/{slot_id}", response_model=MedicineSlot)
def update_slot(
    *,
    db: Session = Depends(get_db),
    dispenser_id: int,
    slot_id: int,
    slot_in: MedicineSlotUpdate,
):
    """更新槽位药物信息"""
    # 检查槽位是否存在且属于指定药盒
    slot = db.query(MedicineSlotModel).filter(
        MedicineSlotModel.id == slot_id,
        MedicineSlotModel.dispenser_id == dispenser_id
    ).first()
    
    if not slot:
        raise HTTPException(
            status_code=404,
            detail="槽位不存在或不属于该药盒设备"
        )
    
    update_data = slot_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(slot, field, value)
    
    db.add(slot)
    db.commit()
    db.refresh(slot)
    return slot

@router.delete("/{dispenser_id}/slots/{slot_id}")
def delete_slot(
    *,
    db: Session = Depends(get_db),
    dispenser_id: int,
    slot_id: int,
):
    """删除槽位"""
    # 检查槽位是否存在且属于指定药盒
    slot = db.query(MedicineSlotModel).filter(
        MedicineSlotModel.id == slot_id,
        MedicineSlotModel.dispenser_id == dispenser_id
    ).first()
    
    if not slot:
        raise HTTPException(
            status_code=404,
            detail="槽位不存在或不属于该药盒设备"
        )
    
    db.delete(slot)
    db.commit()
    return {"message": "槽位删除成功"}

@router.post("/{dispenser_id}/sync")
def sync_dispenser(
    *,
    db: Session = Depends(get_db),
    dispenser_id: int,
):
    """设备状态同步接口"""
    # 检查分药机是否存在
    dispenser = db.query(DispenserModel).filter(DispenserModel.id == dispenser_id).first()
    if not dispenser:
        raise HTTPException(
            status_code=404,
            detail="分药机设备不存在"
        )
    
    # 获取仓位信息
    slots = db.query(MedicineSlotModel).filter(MedicineSlotModel.dispenser_id == dispenser_id).all()
    
    # TODO: 这里将来添加与硬件设备同步的逻辑
    # 比如发送请求到IoT设备获取最新状态
    
    return {
        "message": "设备同步成功",
        "dispenser_id": dispenser_id,
        "slots_count": len(slots),
        "sync_time": dispenser.updated_at
    }

@router.get("/user/{user_id}", response_model=List[DispenserDevice])  
def get_user_dispensers(
    *,
    db: Session = Depends(get_db),
    user_id: int,
):
    """获取用户的所有药盒设备"""
    dispensers = db.query(DispenserModel).filter(DispenserModel.user_id == user_id).all()
    return dispensers