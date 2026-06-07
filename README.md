# 车辆轻量化材料管理系统

## 系统概述

本系统用于管理各车型的轻量化材料应用台账，跟踪高强度钢、铝合金、复合材料等轻量化材料在车身各部位的应用情况，计算轻量化应用率和减重量，分析材料应用趋势，评估减重潜力。

## 核心功能

### 1. 材料应用台账管理
- 登记每个车型车身各部位使用的材料、用量和占比
- 标识哪些部位已更换为轻量化材料，记录减重量
- 材料应用状态分为：规划、试制、量产（只有量产状态计入正式统计）

### 2. 轻量化统计分析
- **按车型计算**：轻量化材料综合应用率、整车减重量、减重百分比
- **按车企横向对比**：各车企轻量化应用率排名、平均减重量对比
- **按材料类型统计**：铝合金、复合材料等材料历年应用趋势分析

### 3. 减重潜力评估
- 智能分析仍在使用传统材料的部位
- 提供材料替换建议和预计减重效果
- 评估替换难度和成本增加预估

## 技术栈

- **后端框架**: FastAPI 0.109.0
- **ORM**: SQLAlchemy 2.0.25
- **数据验证**: Pydantic 2.5.3
- **数据库**: SQLite（可切换PostgreSQL）
- **数据结构**: 75+车型，1500+材料应用记录

## 项目结构

```
zj-00204-lightmat/
├── app/
│   ├── __init__.py
│   ├── config.py              # 配置文件
│   ├── database.py            # 数据库连接
│   ├── models.py              # 数据模型
│   ├── schemas.py             # Pydantic Schema
│   ├── utils.py               # 统计分析工具函数
│   ├── init_data.py           # 初始化数据脚本
│   └── routers/
│       ├── __init__.py
│       ├── manufacturers.py   # 车企管理API
│       ├── vehicle_models.py  # 车型管理API
│       ├── body_parts.py      # 车身部位API
│       ├── materials.py       # 材料管理API
│       ├── material_applications.py  # 材料应用台账API
│       └── analytics.py       # 统计分析API
├── main.py                    # 主入口文件
├── requirements.txt
└── README.md
```

## 数据模型

### 核心实体关系
- **Manufacturer (车企)**: 1:N **VehicleModel (车型)**
- **VehicleModel (车型)**: 1:N **MaterialApplication (材料应用记录)**
- **BodyPart (车身部位)**: 1:N **MaterialApplication**
- **Material (材料)**: 1:N **MaterialApplication**

### 材料分类
- 传统钢材 (traditional_steel) - 非轻量化
- 高强度钢 (high_strength_steel) - 轻量化
- 铝合金 (aluminum_alloy) - 轻量化
- 镁合金 (magnesium_alloy) - 轻量化
- 碳纤维 (carbon_fiber) - 轻量化
- 玻璃纤维 (glass_fiber) - 轻量化
- 工程塑料 (engineering_plastic) - 轻量化
- 钛合金 (titanium_alloy) - 轻量化

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动服务

```bash
python main.py
```

或使用 uvicorn:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

服务启动后会自动创建数据库并初始化测试数据（75个车型，1500+条材料应用记录）。

### 3. 访问API文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API接口说明

### 基础数据管理

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/v1/manufacturers` | GET/POST | 车企列表/新增 |
| `/api/v1/manufacturers/{id}` | GET/PUT/DELETE | 车企详情/更新/删除 |
| `/api/v1/vehicle-models` | GET/POST | 车型列表/新增 |
| `/api/v1/vehicle-models/{id}` | GET/PUT/DELETE | 车型详情/更新/删除 |
| `/api/v1/body-parts` | GET/POST | 车身部位列表/新增 |
| `/api/v1/body-parts/{id}` | GET/PUT/DELETE | 部位详情/更新/删除 |
| `/api/v1/materials` | GET/POST | 材料列表/新增 |
| `/api/v1/materials/lightweight` | GET | 获取所有轻量化材料 |
| `/api/v1/materials/{id}` | GET/PUT/DELETE | 材料详情/更新/删除 |

### 材料应用台账

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/v1/material-applications` | GET/POST | 材料应用记录列表/新增 |
| `/api/v1/material-applications/vehicle/{model_id}` | GET | 指定车型的材料应用记录 |
| `/api/v1/material-applications/{id}` | GET/PUT/DELETE | 记录详情/更新/删除 |

**查询参数**:
- `vehicle_model_id`: 按车型筛选
- `body_part_id`: 按部位筛选
- `material_id`: 按材料筛选
- `status`: 按状态筛选 (planning/trial/mass_production)

### 统计分析接口

#### 1. 车型轻量化统计
```
GET /api/v1/analytics/lightweight-stats
```
返回每个车型的：
- 轻量化材料总用量
- 轻量化材料应用率 (%)
- 总减重量 (kg)
- 减重百分比 (%)
- 轻量化部位数量

#### 2. 车企横向对比
```
GET /api/v1/analytics/manufacturer-comparison
```
返回各车企的：
- 车型数量
- 平均轻量化应用率
- 总减重量
- 平均单车减重量
- 排名

#### 3. 材料应用趋势
```
GET /api/v1/analytics/material-trends?start_year=2019&end_year=2025
```
返回各材料类型历年的：
- 总用量 (kg)
- 应用部位数量
- 应用车型数量
- 汇总统计

#### 4. 减重潜力评估
```
GET /api/v1/analytics/weight-reduction-potential
```
返回每个车型的：
- 当前已实现减重量
- 潜在可实现减重量
- 仍使用传统材料的部位列表
- 各部位的替换建议：
  - 推荐材料
  - 预计减重 (kg/%)
  - 实施难度
  - 预计成本增加

## 初始化数据说明

系统首次启动会自动创建以下测试数据：

| 数据类型 | 数量 | 说明 |
|---------|------|------|
| 车企 | 10家 | 比亚迪、特斯拉、丰田、大众、吉利、宝马、奔驰、长城、广汽、蔚来 |
| 车型 | 75+款 | 各车企主流车型，覆盖2019-2024年 |
| 车身部位 | 20个 | 覆盖覆盖件、结构件、内饰件、底盘件、新能源部件 |
| 材料 | 15种 | 传统钢材、各类高强度钢、铝合金、镁合金、复合材料等 |
| 材料应用记录 | 1500+条 | 各车型各部位的材料应用，包含不同状态 |

## 统计计算规则

### 轻量化应用率
```
轻量化应用率 = 量产状态的轻量化材料用量 / 量产状态的所有材料总用量 × 100%
```

### 减重计算
- 只有**量产状态**的材料应用记录计入正式减重统计
- 试制和规划状态的记录仅作为参考，不计入统计

### 减重潜力评估算法
1. 识别仍在使用传统钢材或普通高强度钢的部位
2. 根据部位类型推荐合适的轻量化材料
3. 根据材料密度差异计算潜在减重量
4. 评估实施难度和成本增加

## 示例数据查询

### 查询某车型的轻量化统计
```bash
curl "http://localhost:8000/api/v1/analytics/lightweight-stats?vehicle_model_id=1"
```

### 查询车企轻量化排名
```bash
curl "http://localhost:8000/api/v1/analytics/manufacturer-comparison"
```

### 查询铝合金应用趋势
```bash
curl "http://localhost:8000/api/v1/analytics/material-trends?start_year=2019&end_year=2025"
```

### 查询某车型减重潜力
```bash
curl "http://localhost:8000/api/v1/analytics/weight-reduction-potential?vehicle_model_id=1"
```

## 许可证

MIT License
