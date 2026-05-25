# Farm Game Backend API - Implementation Spec

Build a complete FastAPI backend for a 2D farm game (QQ农场 style) in the `backend/` directory.
The directory structure is already created:
```
backend/{app/{api/{v1/endpoints},core,models,schemas,services,crud,tasks,ws},alembic/versions,tests}
```

## Files to Create

### 1. backend/pyproject.toml
Dependencies: fastapi, uvicorn[standard], sqlalchemy[asyncio], asyncpg, alembic, redis[hiredis], pydantic-settings, python-jose[cryptography], passlib[bcrypt], python-multipart, apscheduler, websockets, pytest, pytest-asyncio, httpx, bcrypt
Python >= 3.11

### 2. backend/.env
```
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/farm_game
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=change-me-to-a-random-secret-key-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

### 3-9. backend/app/core/ modules

**config.py** - Pydantic BaseSettings: DATABASE_URL, REDIS_URL, SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES

**database.py** - Async SQLAlchemy engine + async_sessionmaker + Base = declarative_base() + get_db async dependency

**redis.py** - async redis connection pool, get_redis dependency

**security.py** - create_access_token(data: dict), verify_password(plain, hashed), get_password_hash(password). Use python-jose for JWT, passlib[bcrypt] for hashing.

**auth_deps.py** - get_current_user dependency: extract Bearer token from Authorization header, decode JWT, fetch user from DB, raise HTTPException 401 if invalid.

### 10-15. backend/app/models/ (SQLAlchemy 2.0 async models)

Use `Mapped[]` + `mapped_column()` syntax. All UUID PKs use `server_default=text("gen_random_uuid()")`.

**user.py**: User model
- id: UUID PK
- username: str, unique, indexed
- hashed_password: str
- nickname: str, nullable
- avatar_url: str, nullable
- level: int, default=1
- experience: int, default=0
- coins: int, default=1000
- diamonds: int, default=0
- created_at, updated_at: datetime with server_default=now()
- relationship: farms -> list[Farm]

**farm.py**: Farm model
- id: UUID PK
- owner_id: FK -> user.id
- name: str, default="我的农场"
- max_plots: int, default=12
- created_at, updated_at
- relationship: owner -> User, plots -> list[Plot]

**plot.py**: Plot model
- id: UUID PK
- farm_id: FK -> farm.id
- plot_index: int
- crop_type: str, nullable (null = empty)
- planted_at: datetime, nullable
- growth_stage: int, default=0
- health: int, default=100
- watered_at: datetime, nullable
- status: str, default="empty" (empty/planting/growing/mature/withered)
- relationship: farm -> Farm

**crop.py**: Crop model (crop definitions, NOT user-specific)
- id: int PK, autoincrement
- name: str (e.g. "白菜")
- type: str
- growth_time_seconds: int (total time to mature)
- sell_price: int
- seed_price: int
- xp_reward: int
- stages: int, default=4
- water_need_interval: int (seconds between waterings)

Seed data (add as CROP_SEED_DATA list):
- 白菜: growth=120s, seed_price=10, sell_price=25, xp=5
- 萝卜: growth=180s, seed_price=15, sell_price=40, xp=8
- 番茄: growth=300s, seed_price=25, sell_price=70, xp=15
- 玉米: growth=480s, seed_price=40, sell_price=100, xp=25
- 草莓: growth=600s, seed_price=60, sell_price=160, xp=40
- 南瓜: growth=900s, seed_price=80, sell_price=220, xp=55

**inventory.py**: Inventory model
- id: UUID PK
- owner_id: FK -> user.id
- item_type: str (e.g. "seed", "crop", "tool")
- item_id: str (e.g. crop type name)
- quantity: int, default=0

**__init__.py** - import all models

### 16-19. backend/app/schemas/ (Pydantic v2)

**user.py**: UserCreate(username, password), UserLogin(username, password), UserResponse(id, username, nickname, level, experience, coins, diamonds, created_at), Token(access_token, token_type="bearer")

**farm.py**: FarmResponse(id, name, max_plots, plots: list[PlotResponse]), FarmCreate(name optional), PlotResponse(id, plot_index, crop_type, planted_at, growth_stage, health, status), PlotPlant(crop_type: str), PlotAction(action: Literal["water","harvest","remove"])

**shop.py**: CropResponse(id, name, type, growth_time_seconds, sell_price, seed_price, xp_reward, stages), BuyRequest(crop_type: str, quantity: int = 1), InventoryResponse(item_type, item_id, quantity)

### 20-26. backend/app/api/v1/endpoints/

**auth.py** - Router prefix="/auth":
- POST /register: create user (check username unique), auto-create default farm, return Token
- POST /login: verify credentials, return Token
- GET /me: require auth, return UserResponse

**farm.py** - Router prefix="/farm":
- GET /: require auth, return FarmResponse with plots
- POST /plot/{plot_index}/plant: require auth, plant crop (check: plot empty, have seeds in inventory, deduct seed)
- POST /plot/{plot_index}/action: require auth, perform action (water: update watered_at, harvest: check mature -> add crop to inventory + give coins/xp, remove: clear withered plot)

**shop.py** - Router prefix="/shop":
- GET /seeds: list all crops (seed catalog)
- POST /buy: buy seeds (check coins, deduct coins, add to inventory)

**router.py** - Aggregate: v1_router = APIRouter() including auth, farm, shop with their prefixes.

### 27-31. backend/app/crud/ (async DB operations)

**user.py**: get_user_by_username(db, username), get_user_by_id(db, user_id), create_user(db, user_data)

**farm.py**: get_farm_by_owner(db, owner_id), create_farm(db, owner_id, name), get_plot_by_index(db, farm_id, plot_index), update_plot(db, plot)

**crop.py**: get_all_crops(db), get_crop_by_type(db, crop_type)

### 32. backend/app/services/farm_service.py

Business logic functions:
- plant_crop(db, user_id, plot_index, crop_type): check plot exists & empty, check inventory has seed, create plot entry, deduct from inventory
- water_plot(db, plot): update watered_at, reset if needed
- harvest_plot(db, plot, user): check status="mature", add to inventory (item_type="crop"), add coins (sell_price), add XP, reset plot to empty
- buy_seeds(db, user, crop_type, quantity): check coins >= total, deduct coins, add to inventory (item_type="seed")

### 33-34. backend/app/tasks/growth.py

APScheduler AsyncIOScheduler background job:
- Job runs every 30 seconds
- Query all plots with status="growing"
- For each plot: calculate elapsed time since planted_at, expected stage = floor(elapsed / (crop.growth_time_seconds / crop.stages))
- If expected_stage > current growth_stage, update growth_stage
- If growth_stage >= crop.stages, set status="mature"
- Publish event to Redis channel "farm:growth_events" as JSON: {"user_id": ..., "farm_id": ..., "plot_index": ..., "new_stage": ..., "status": ...}

### 35-37. backend/app/ws/

**manager.py**: ConnectionManager class
- active_connections: dict[str, list[WebSocket]] (user_id -> connections)
- connect(user_id, ws), disconnect(user_id, ws)
- send_to_user(user_id, message: dict)
- Redis subscriber that listens to "farm:growth_events" and forwards to relevant user connections

**endpoints.py**: WebSocket endpoint /ws/farm that accepts user_id as query param

### 38. backend/app/main.py

FastAPI app:
- Lifespan: init DB (create tables if not exist), start APScheduler, seed crop data if empty
- Include v1_router at prefix="/api/v1"
- CORS middleware (allow all origins for dev)
- GET /health -> {"status": "ok"}
- Startup: init Redis subscriber for WS in background task

### 39-40. Alembic setup

**alembic.ini**: sqlalchemy.url = postgresql+asyncpg://...
**alembic/env.py**: async migration env, target_metadata = Base.metadata, import all models

### 41-43. Tests

**conftest.py**: async fixtures - override get_db with sqlite async, test client (httpx.AsyncClient), create_test_user helper
**test_auth.py**: test register, test login, test register duplicate, test get_me
**test_farm.py**: test get farm, test plant, test water, test harvest (skip time-dependent tests)

## Critical Requirements
- ALL database operations MUST be async (AsyncSession)
- Use SQLAlchemy 2.0 Mapped[] style throughout
- Proper error handling with HTTPException (400/401/404/409)
- Password hashing with bcrypt
- JWT tokens with proper expiry
- No look-ahead bias in growth calculation
- Redis pub/sub for real-time growth event distribution
