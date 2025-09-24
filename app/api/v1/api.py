from fastapi import APIRouter
from app.api.v1.endpoints import users, auth, medicines, dispensers, schedules, notifications, analytics
from app.api.v1.endpoints.logs import router as logs_router

api_router = APIRouter()

# 包含各个模块的路由
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(users.router, prefix="/users", tags=["用户"])
api_router.include_router(medicines.router, prefix="/medicines", tags=["药物管理"])
api_router.include_router(dispensers.router, prefix="/dispensers", tags=["药盒设备管理"])
api_router.include_router(schedules.router, prefix="/schedules", tags=["用药计划管理"])
api_router.include_router(logs_router, prefix="/logs", tags=["日志记录管理"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["通知管理"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["数据统计分析"]) 