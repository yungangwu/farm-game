# 🌾 快乐农场 (FarmJoy)

一款仿QQ农场的 Web H5 社交模拟经营游戏。

## 🎮 游戏特色

- **25种作物** — 从白菜到金苹果，4大等级段
- **实时成长** — 4阶段可视化（播种→发芽→成长→成熟）
- **社交互动** — 好友互访、偷菜（30%产量）、看门狗防偷
- **经济系统** — 金币/经验/钻石、土地解锁升级
- **装饰系统** — 14种装饰物自定义农场
- **成就系统** — 28个成就分6大类
- **排行榜** — 金币榜/等级榜/好友榜

## 🏗️ 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vite + TypeScript + HTML5 Canvas (等距视角) |
| 后端 | FastAPI + SQLAlchemy 2.0 (async) |
| 数据库 | PostgreSQL + Redis |
| 实时 | WebSocket + APScheduler |
| 部署 | Docker + Nginx |

## 🚀 快速开始

### 一键部署（推荐）

```bash
cd farm-game
chmod +x deploy.sh
./deploy.sh
```

### 手动开发

```bash
# 后端
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload

# 前端
cd frontend
npm install
npm run dev
```

## 📁 项目结构

```
farm-game/
├── frontend/               # Vite + TS + Canvas
│   └── src/engine/
│       ├── renderer/       # 等距视角渲染引擎
│       ├── world/          # 农场世界+作物数据
│       └── ui/             # UI面板系统
├── backend/                # FastAPI
│   └── app/
│       ├── api/v1/         # RESTful API
│       ├── models/         # SQLAlchemy模型
│       ├── services/       # 业务逻辑
│       ├── data/           # 游戏数据(作物/经济)
│       └── tasks/          # APScheduler成长调度
├── docs/
│   ├── GDD.md              # 游戏设计文档
│   └── RESEARCH.md         # 竞品研究报告
├── docker-compose.yml      # Docker编排
└── deploy.sh               # 一键部署脚本
```

## 📋 API 文档

启动后端后访问: http://localhost:8000/docs

### 主要 API

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | `/api/v1/farm/plot/{i}/plant` | 种植作物 |
| POST | `/api/v1/farm/plot/{i}/action` | 维护/收获 |
| GET | `/api/v1/farm/` | 获取农场信息 |
| POST | `/api/v1/farm/sell` | 出售仓库作物 |
| GET | `/api/v1/shop/seeds` | 种子商店 |
| GET | `/api/v1/economy/status` | 玩家状态 |
| POST | `/api/v1/economy/signin` | 每日签到 |
| POST | `/api/v1/social/friends/add` | 添加好友 |
| POST | `/api/v1/social/steal/{id}/plot/{i}` | 偷菜 |
| GET | `/api/v1/leaderboard/coins` | 金币排行 |

## 🎯 看板进度

全部10个任务已完成 ✅

- ✅ T1: 游戏设计文档(GDD)
- ✅ T2: 前端Canvas渲染引擎
- ✅ T3: 后端API服务
- ✅ T4: 核心种植系统
- ✅ T5: 等级+货币+经济系统
- ✅ T6: 社交系统(好友/偷菜/狗)
- ✅ T7: 装饰美化系统
- ✅ T8: 排行榜和成就系统
- ✅ T9: 集成测试
- ✅ T10: 部署配置
