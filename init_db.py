#!/usr/bin/env python3
"""
数据库初始化脚本
创建数据库表结构
"""
from app.db.base import engine, Base
from app.models import *

def create_tables():
    """创建所有数据库表"""
    print("正在创建数据库表...")
    
    # 导入所有模型以确保它们被注册到Base.metadata
    from app.models.user import User
    from app.models.medicine import Medicine
    from app.models.dispenser import DispenserDevice, MedicineSlot
    from app.models.medication import MedicationSchedule, MedicationPeriod, MedicationDosage
    from app.models.logs import PeriodLog, DosageLog
    
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    print("数据库表创建完成！")

if __name__ == "__main__":
    create_tables()