-- 思若宁用药管理系统数据库结构
-- 创建数据库
CREATE DATABASE IF NOT EXISTS siruoning;

-- 使用数据库
\c siruoning;

-- 1. users 用户表
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    user_name TEXT NOT NULL,
    avatar_url TEXT DEFAULT '/static/default_avatar.png',
    created_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notification_mute BOOLEAN DEFAULT FALSE,
    notification_mode VARCHAR(20) NOT NULL CHECK (notification_mode IN ('auto', 'manual', 'custom')) DEFAULT 'auto',
    notification_delay_minutes INT DEFAULT 10 CHECK (notification_delay_minutes >= 0) 
);

-- 2. medicines 药品表
CREATE TABLE IF NOT EXISTS medicines (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    manufacturer TEXT,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    dose_usually INT CHECK (dose_usually >= 0),
    other JSONB
);

-- 3. dispenser_devices 分药机表
CREATE TABLE IF NOT EXISTS dispenser_devices (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    other JSONB
);

-- 4. medicine_slots 药仓表
CREATE TABLE IF NOT EXISTS medicine_slots (
    id SERIAL PRIMARY KEY,
    medicine_id INT NOT NULL REFERENCES medicines(id) ON DELETE RESTRICT,
    dispenser_id INT NOT NULL REFERENCES dispenser_devices(id) ON DELETE CASCADE,
    quantity_remaining FLOAT NOT NULL CHECK (quantity_remaining >= 0),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    other JSONB
);

-- 5. medication_schedules 用药计划表
CREATE TABLE IF NOT EXISTS medication_schedules (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    interval_days INT NOT NULL CHECK (interval_days > 0),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL
);

-- 6. medication_periods 用药时段表
CREATE TABLE IF NOT EXISTS medication_periods (
    id SERIAL PRIMARY KEY,
    schedule_id INT NOT NULL REFERENCES medication_schedules(id) ON DELETE CASCADE,
    period SMALLINT NOT NULL CHECK (period BETWEEN 0 AND 3),
    period_time TIME NOT NULL,
    UNIQUE (schedule_id, period)
);

-- 7. medication_dosages 用药剂量表
CREATE TABLE IF NOT EXISTS medication_dosages (
    id SERIAL PRIMARY KEY,
    medicine_id INT NOT NULL REFERENCES medicines(id) ON DELETE CASCADE,
    period_id INT NOT NULL REFERENCES medication_periods(id) ON DELETE CASCADE,
    dose_per_period_medicine FLOAT NOT NULL CHECK (dose_per_period_medicine >= 0),
    other TEXT,
    UNIQUE (medicine_id, period_id)
);

-- 8. period_logs 用药时段日志表
CREATE TABLE IF NOT EXISTS period_logs (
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

-- 9. dosage_logs 剂量日志表
CREATE TABLE IF NOT EXISTS dosage_logs (
    id SERIAL PRIMARY KEY,
    period_logs_id INT NOT NULL REFERENCES period_logs(id) ON DELETE CASCADE,
    dosage_id INT REFERENCES medication_dosages(id) ON DELETE SET NULL,
    dose_per_period_actual FLOAT CHECK (dose_per_period_actual >= 0),
    note TEXT,
    CONSTRAINT unique_dosage_log UNIQUE (period_logs_id, dosage_id)
);

-- 创建更新时间触发器函数
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 为需要的表添加更新时间触发器
CREATE TRIGGER update_users_updated_at 
    BEFORE UPDATE ON users 
    FOR EACH ROW EXECUTE PROCEDURE update_updated_at_column();

CREATE TRIGGER update_dispenser_devices_updated_at 
    BEFORE UPDATE ON dispenser_devices 
    FOR EACH ROW EXECUTE PROCEDURE update_updated_at_column();

CREATE TRIGGER update_medicine_slots_updated_at 
    BEFORE UPDATE ON medicine_slots 
    FOR EACH ROW EXECUTE PROCEDURE update_updated_at_column();

-- 创建索引以提高查询性能
CREATE INDEX IF NOT EXISTS idx_medicines_user_id ON medicines(user_id);
CREATE INDEX IF NOT EXISTS idx_dispenser_devices_user_id ON dispenser_devices(user_id);
CREATE INDEX IF NOT EXISTS idx_medicine_slots_medicine_id ON medicine_slots(medicine_id);
CREATE INDEX IF NOT EXISTS idx_medicine_slots_dispenser_id ON medicine_slots(dispenser_id);
CREATE INDEX IF NOT EXISTS idx_medication_schedules_user_id ON medication_schedules(user_id);
CREATE INDEX IF NOT EXISTS idx_medication_periods_schedule_id ON medication_periods(schedule_id);
CREATE INDEX IF NOT EXISTS idx_medication_dosages_medicine_id ON medication_dosages(medicine_id);
CREATE INDEX IF NOT EXISTS idx_medication_dosages_period_id ON medication_dosages(period_id);
CREATE INDEX IF NOT EXISTS idx_period_logs_user_id ON period_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_period_logs_period_id ON period_logs(period_id);
CREATE INDEX IF NOT EXISTS idx_period_logs_log_date ON period_logs(log_date);
CREATE INDEX IF NOT EXISTS idx_dosage_logs_period_logs_id ON dosage_logs(period_logs_id);
CREATE INDEX IF NOT EXISTS idx_dosage_logs_dosage_id ON dosage_logs(dosage_id);

-- 10. mood_entries 心情记录表
CREATE TABLE IF NOT EXISTS mood_entries (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    submitted_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    mood SMALLINT NOT NULL CHECK (mood BETWEEN 1 AND 5),
    note TEXT
);
CREATE INDEX IF NOT EXISTS idx_mood_user_time ON mood_entries (user_id, submitted_at);

-- 11. side_effect_entries 副作用记录表
CREATE TABLE IF NOT EXISTS side_effect_entries (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    submitted_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    side_effect_text TEXT NOT NULL CHECK (length(btrim(side_effect_text)) > 0),
    note TEXT
);
CREATE INDEX IF NOT EXISTS idx_se_user_time ON side_effect_entries (user_id, submitted_at);