# 思若宁后端系统运行指南

## 项目概述

这是一个基于 FastAPI 的用药管理系统后端，支持用户管理、药品管理、分药机管理、用药计划和用药记录功能。

## 系统要求

- Python 3.8+
- PostgreSQL 12+
- pip (Python包管理器)

## 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone <项目地址>
cd Backend

# 创建虚拟环境
python -m venv .venv

# 激活虚拟环境
# macOS/Linux:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 数据库设置

#### 方法一：使用 Docker Compose（推荐）

```bash
# 启动 PostgreSQL 容器
docker-compose up -d postgres

# 等待数据库启动完成，然后运行初始化脚本
python init_db.py
```

#### 方法二：使用本地 PostgreSQL

```bash
# 安装 PostgreSQL (macOS示例)
brew install postgresql
brew services start postgresql

# 创建数据库和用户
psql postgres
CREATE DATABASE siruoning;
CREATE USER postgres WITH PASSWORD 'password';
GRANT ALL PRIVILEGES ON DATABASE siruoning TO postgres;
\q

# 执行数据库结构
psql -U postgres -d siruoning -f schema.sql

# 或者使用 Python 脚本
python init_db.py
```

### 3. 配置文件

确保 `app/core/config.py` 中的数据库配置正确：

```python
# 数据库配置
POSTGRES_SERVER: str = "localhost"
POSTGRES_USER: str = "postgres"
POSTGRES_PASSWORD: str = "password"
POSTGRES_DB: str = "siruoning"
POSTGRES_PORT: str = "5432"
```

### 4. 启动应用

```bash
# 开发环境启动
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 生产环境启动
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

应用启动后，可以通过以下地址访问：
- API 文档: http://localhost:8000/docs
- ReDoc 文档: http://localhost:8000/redoc
- 健康检查: http://localhost:8000/health

## 数据库结构

系统包含以下主要数据表：

1. **users** - 用户表
   - 用户基本信息
   - 通知设置

2. **medicines** - 药品表
   - 药品名称、厂商信息
   - 常规剂量设置

3. **dispenser_devices** - 分药机设备表
   - 设备基本信息

4. **medicine_slots** - 药仓表
   - 药仓与药品、分药机的关联
   - 剩余数量管理

5. **medication_schedules** - 用药计划表
   - 用药周期设置

6. **medication_periods** - 用药时段表
   - 每日用药时间段

7. **medication_dosages** - 用药剂量表
   - 每个时段的具体用药量

8. **period_logs** - 用药时段日志表
   - 实际用药记录

9. **dosage_logs** - 剂量日志表
   - 详细的用药剂量记录

## API 端点

### 用户管理 `/api/v1/users`
- `GET /` - 获取用户列表
- `POST /` - 创建新用户
- `GET /{user_id}` - 获取用户详情
- `PUT /{user_id}` - 更新用户信息
- `DELETE /{user_id}` - 删除用户

### 药品管理 `/api/v1/medicines`
- `GET /` - 获取药品列表
- `POST /` - 创建新药品
- `GET /{medicine_id}` - 获取药品详情
- `PUT /{medicine_id}` - 更新药品信息
- `DELETE /{medicine_id}` - 删除药品
- `GET /user/{user_id}` - 获取用户的药品列表

## 开发指南

### 添加新的 API 端点

1. 在 `app/models/` 中创建数据模型
2. 在 `app/schemas/` 中创建 Pydantic 模型
3. 在 `app/api/v1/endpoints/` 中创建 API 路由
4. 在 `app/api/v1/api.py` 中注册路由

### 数据库迁移

项目使用 Alembic 进行数据库迁移：

```bash
# 生成迁移文件
alembic revision --autogenerate -m "描述变更"

# 执行迁移
alembic upgrade head

# 回滚迁移
alembic downgrade -1
```

## 故障排除

### 常见问题

1. **数据库连接失败**
   - 检查 PostgreSQL 服务是否启动
   - 验证数据库配置信息
   - 确认数据库存在且用户有权限

2. **依赖安装失败**
   - 升级 pip: `pip install --upgrade pip`
   - 使用国内镜像: `pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt`

3. **端口占用**
   - 查看端口占用: `lsof -i :8000`
   - 更换端口: `uvicorn app.main:app --port 8001`

### 日志查看

应用日志会在控制台输出，包含：
- 请求日志
- 数据库查询日志（开发环境）
- 错误信息

## 部署建议

### 生产环境部署

1. 使用环境变量管理配置
2. 关闭数据库 SQL 查询日志（`echo=False`）
3. 配置反向代理（Nginx）
4. 使用进程管理器（PM2, Supervisor）
5. 配置日志轮转
6. 设置数据库连接池

### Docker 部署

```bash
# 构建镜像
docker build -t siruoning-backend .

# 运行容器
docker-compose up -d
```

## 联系支持

如有问题请联系开发团队或查看项目文档。