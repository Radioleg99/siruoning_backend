# 思若宁后端

基于FastAPI和PostgreSQL的后端API服务，使用Docker进行部署。

## 技术栈

- **后端框架**: FastAPI
- **数据库**: PostgreSQL （ 现在用supabase）
- **ORM**: SQLAlchemy
- **数据库迁移**: Alembic
- **容器化**: Docker & Docker Compose
- **API文档**: 自动生成的Swagger UI

## 项目结构

```
思若宁后端/
├── app/                    # 应用主目录
│   ├── api/               # API路由
│   │   └── v1/           # API版本1
│   │       ├── api.py    # 主路由
│   │       └── endpoints/ # 具体端点
│   ├── core/             # 核心配置
│   │   └── config.py     # 应用配置
│   ├── db/               # 数据库相关
│   │   └── base.py       # 数据库配置
│   ├── models/           # 数据库模型
│   │   └── user.py       # 用户模型
│   ├── schemas/          # Pydantic模型
│   │   └── user.py       # 用户Schema
│   └── main.py           # 应用入口
├── alembic/              # 数据库迁移 
├── requirements.txt      # Python依赖
├── Dockerfile           # Docker镜像配置
├── docker-compose.yml   # Docker Compose配置
└── README.md           # 项目说明
```

## 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd 思若宁后端
```

### 2. 环境配置

复制环境变量示例文件：

```bash
cp env.example .env
```

根据需要修改 `.env` 文件中的配置。

### 3. 使用Docker启动

```bash
# 构建并启动所有服务
docker-compose up --build

# 后台运行
docker-compose up -d --build
```

### 4. 数据库迁移

```bash
# 进入容器
docker-compose exec web bash

```

### 5. 访问服务

- **API服务**: http://localhost:8000
- **API文档**: http://localhost:8000/docs
- **数据库管理**: http://localhost:5050 (pgAdmin)
  - 邮箱: admin@example.com
  - 密码: admin

## API端点

### 认证相关
- `POST /api/v1/auth/register` - 用户注册
- `POST /api/v1/auth/login` - 用户登录
- `GET /api/v1/auth/me` - 获取当前用户信息

### 用户管理
- `GET /api/v1/users/` - 获取用户列表
- `POST /api/v1/users/` - 创建用户
- `GET /api/v1/users/{user_id}` - 获取特定用户
- `PUT /api/v1/users/{user_id}` - 更新用户
- `DELETE /api/v1/users/{user_id}` - 删除用户

## 开发指南

### 本地开发

1. 安装Python依赖：
```bash
pip install -r requirements.txt
```

2. 启动本地数据库（需要安装PostgreSQL）或使用Docker：
```bash
docker-compose up db
```

3. 运行应用：
```bash
uvicorn app.main:app --reload
```

### 添加新模型

1. 在 `app/models/` 目录下创建新的模型文件
2. 在 `app/schemas/` 目录下创建对应的Pydantic模型
3. 在 `app/api/v1/endpoints/` 目录下创建API端点
4. 在 `app/api/v1/api.py` 中注册新的路由
5. 创建数据库迁移：
```bash
alembic revision --autogenerate -m "Add new model"
alembic upgrade head
```
## 部署

### 生产环境

1. 修改 `docker-compose.yml` 中的环境变量
2. 设置强密码和安全的SECRET_KEY
3. 配置反向代理（如Nginx）
4. 设置SSL证书
5. 配置数据库备份

### 环境变量

主要的环境变量包括：

- `POSTGRES_SERVER`: 数据库服务器地址
- `POSTGRES_USER`: 数据库用户名
- `POSTGRES_PASSWORD`: 数据库密码
- `POSTGRES_DB`: 数据库名称
- `SECRET_KEY`: JWT密钥
- `BACKEND_CORS_ORIGINS`: 允许的CORS源

## 🚧 开发待办事项

### 核心功能模块实现

#### ✅ 已完成
- [x] 基础框架搭建 (FastAPI + SQLAlchemy + Supabase)
- [x] 数据库模型定义和关系配置
- [x] 微信小程序登录认证
- [x] 用户基础管理接口
- [x] 药物基础管理接口

#### 🔄 进行中
- [ ] **药盒设备管理模块** (`/api/v1/dispensers`)
  - [ ] 设备列表查询和管理
  - [ ] 药盒槽位状态管理
  - [ ] 设备状态同步接口
  
#### 📋 待开发
- [ ] **用药计划管理模块** (`/api/v1/schedules`)
  - [ ] 用药计划CRUD操作
  - [ ] 服药时段配置
  - [ ] 用药剂量设置
  
- [ ] **用药记录管理模块** (`/api/v1/logs`) 
  - [ ] 用药记录的创建和查询
  - [ ] 今日用药状态接口
  - [ ] 历史记录统计分析
  
- [ ] **消息通知管理模块** (`/api/v1/notifications`)
  - [ ] 通知设置管理
  - [ ] 推送消息接口
  - [ ] 通知历史记录
  
- [ ] **数据统计分析模块** (`/api/v1/analytics`)
  - [ ] 服药依从性统计
  - [ ] 用药趋势分析
  - [ ] 数据报告生成

#### 🔧 技术优化
- [ ] JWT token认证完善
- [ ] API接口权限控制
- [ ] 数据库迁移脚本
- [ ] 单元测试编写
- [ ] API文档完善
- [ ] 错误处理和日志系统

#### 🌟 高级功能
- [ ] 微信小程序消息推送
- [ ] 数据导出功能
- [ ] 用药提醒智能算法
- [ ] 多设备数据同步
- [ ] 数据备份和恢复

---

## 数据库

-- 1. users
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    user_name TEXT NOT NULL,
    avatar_url TEXT DEFAULT '/static/default_avatar.png',
    created_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notification_mute BOOLEAN DEFAULT FALSE,
    notification_mode VARCHAR(20) NOT NULL CHECK (notification_mode IN ('auto', 'manual', 'custom')),
    notification_delay_minutes INT DEFAULT 10 CHECK (notification_delay_minutes >= 0) 
);

--2. medicines
CREATE TABLE medicines (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,                            -- 药品名称（必填）
    manufacturer TEXT,                             -- 制药厂商（可选）
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,  -- 所属用户
    dose_usually INT CHECK (dose_usually >= 0),  -- 常规剂量（单位不定，看系统设定）
    other JSONB                                     -- 其他附加信息（自由结构）
);

--3. 药仓
CREATE TABLE medicine_slots (
    id SERIAL PRIMARY KEY,                                  -- slot_id
    medicine_id INT NOT NULL REFERENCES medicines(id) ON DELETE RESTRICT,  -- 存放的药
    dispenser_id INT NOT NULL REFERENCES dispenser_devices(id) ON DELETE CASCADE,  -- 属于哪个分药机
    quantity_remaining FLOAT NOT NULL CHECK (quantity_remaining >= 0),     -- 剩余剂量
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    other JSONB
);
--4. 分药机
CREATE TABLE dispenser_devices (
    id SERIAL PRIMARY KEY,                                -- 分药机 ID
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,  -- 属于哪个用
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    other JSONB
);

-- 5. medication_schedules
CREATE TABLE medication_schedules (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    interval_days INT NOT NULL CHECK (interval_days > 0),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL
);

-- 6. medication_periods
CREATE TABLE medication_periods (
    id SERIAL PRIMARY KEY,
    schedule_id INT NOT NULL REFERENCES medication_schedules(id) ON DELETE CASCADE,
    period SMALLINT NOT NULL CHECK (period BETWEEN 0 AND 3),
    period_time TIME NOT NULL,
    UNIQUE (schedule_id, period)
);

-- 7. medication_dosages
CREATE TABLE medication_dosages (
    id SERIAL PRIMARY KEY,
    medicine_id INT NOT NULL REFERENCES medicines(id) ON DELETE CASCADE,
    period_id INT NOT NULL REFERENCES medication_periods(id) ON DELETE CASCADE,
    dose_per_period_medicine FLOAT NOT NULL CHECK (dose_per_period_medicine >= 0),
    other TEXT,
    UNIQUE (medicine_id, period_id)
);

-- 8. period_logs
CREATE TABLE period_logs (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    period_id INT REFERENCES medication_periods(id) ON DELETE SET NULL,
    log_date DATE NOT NULL,
    actual_time TIME,
    status INT NOT NULL CHECK (status BETWEEN 0 AND 3),
    note TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_period_log_per_day UNIQUE (period_id, log_date)
);

-- 9. dosage_logs
CREATE TABLE dosage_logs (
    id SERIAL PRIMARY KEY,
    period_logs_id INT NOT NULL REFERENCES period_logs(id) ON DELETE CASCADE,
    dosage_id INT REFERENCES medication_dosages(id) ON DELETE SET NULL,
    dose_per_period_actual FLOAT CHECK (dose_per_period_actual >= 0),
    note TEXT,
    CONSTRAINT unique_dosage_log UNIQUE (period_logs_id, dosage_id)
);
