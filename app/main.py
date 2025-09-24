from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1.api import api_router

# 测试数据库连接
def test_database_connection():
    """测试数据库连接"""
    try:
        from app.db.base import engine
        from sqlalchemy import text
        with engine.connect() as connection:
            result = connection.execute(text("SELECT NOW()")).fetchone()
            print(f"数据库连接成功! 当前时间: {result[0]}")
            return True
    except Exception as e:
        print(f"数据库连接失败: {e}")
        return False

# 在应用启动时测试连接
print("正在测试数据库连接...")
test_database_connection()


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="思若宁后端API",
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# 设置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 包含API路由
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
async def root():
    return {"message": "欢迎使用思若宁后端API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "服务运行正常"} 