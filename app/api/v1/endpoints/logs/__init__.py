from fastapi import APIRouter
from .period_logs import router as period_logs_router
from .dosage_logs import router as dosage_logs_router
from .mood_logs import router as mood_logs_router
from .side_effect_logs import router as side_effect_logs_router

# 创建主路由
router = APIRouter()

# 注册子路由
router.include_router(period_logs_router, prefix="/period", tags=["用药记录"])
router.include_router(dosage_logs_router, prefix="/dosage", tags=["剂量记录"])
router.include_router(mood_logs_router, prefix="/mood", tags=["心情记录"])
router.include_router(side_effect_logs_router, prefix="/side-effect", tags=["副作用记录"])