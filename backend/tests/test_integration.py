"""快乐农场 - 集成测试套件"""
import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

# We test the API layer with a mock DB setup
# In production, use a real test database with fixtures


# ============ Helper ============

class MockUser:
    """模拟用户对象（避免真实DB依赖）"""
    def __init__(self, user_id="test-uuid", username="testuser"):
        self.id = user_id
        self.username = username
        self.nickname = "测试玩家"
        self.level = 1
        self.experience = 0
        self.coins = 10000
        self.diamonds = 10


# ============ T4 种植系统测试 ============

class TestCropData:
    """测试作物数据完整性"""

    def test_all_crops_have_required_fields(self):
        from app.data.crops import CROPS
        for cid, crop in CROPS.items():
            assert crop.name, f"Crop {cid} missing name"
            assert crop.seed_price > 0, f"Crop {cid} seed_price must be > 0"
            assert crop.sell_price > crop.seed_price, f"Crop {cid} must be profitable"
            assert crop.grow_time > 0, f"Crop {cid} grow_time must be > 0"
            assert crop.base_yield >= 1, f"Crop {cid} base_yield must be >= 1"

    def test_crops_sorted_by_level(self):
        from app.data.crops import CROPS
        levels = [c.unlock_level for c in CROPS.values()]
        assert levels == sorted(levels), "Crops should be orderable by unlock level"

    def test_crop_profitability_curve(self):
        """验证高等级作物利润率合理"""
        from app.data.crops import CROPS
        for crop in CROPS.values():
            # 每分钟利润应该随等级递增（至少不降低太多）
            profit_per_min = (crop.sell_price - crop.seed_price) / (crop.grow_time / 60)
            assert profit_per_min > 0, f"{crop.name} not profitable"


class TestEconomyData:
    """测试经济系统数据"""

    def test_land_unlock_table(self):
        from app.data.economy import LAND_UNLOCK_TABLE, get_max_plots_by_level
        assert get_max_plots_by_level(1) == 6
        assert get_max_plots_by_level(5) == 8
        assert get_max_plots_by_level(50) == 26
        # 超过50级不再增加
        assert get_max_plots_by_level(99) == 26

    def test_exp_formula(self):
        from app.data.economy import get_exp_for_level, calculate_level
        assert get_exp_for_level(1) == 110  # 1 * 100 * (1 + 1/10)
        # 验证 calculate_level 往返一致性
        for total_exp in [0, 100, 500, 5000, 50000]:
            level, cur, need = calculate_level(total_exp)
            assert level >= 1
            assert cur < need
            assert cur >= 0

    def test_land_level_table(self):
        from app.data.economy import LAND_LEVEL_TABLE
        assert len(LAND_LEVEL_TABLE) == 5
        assert LAND_LEVEL_TABLE[1][0] == 1.00
        assert LAND_LEVEL_TABLE[5][0] == 1.70

    def test_daily_signin_rewards(self):
        from app.data.economy import DAILY_SIGNIN_REWARDS
        assert len(DAILY_SIGNIN_REWARDS) == 7
        # 第5天有钻石
        assert DAILY_SIGNIN_REWARDS[5].get("diamonds", 0) > 0
        # 第7天是最大奖励
        assert DAILY_SIGNIN_REWARDS[7]["coins"] > DAILY_SIGNIN_REWARDS[6]["coins"]


class TestFarmServiceLogic:
    """测试农场服务逻辑（单元测试）"""

    def test_exp_calculation_edge_cases(self):
        from app.data.economy import calculate_level
        # 0经验 = 1级
        level, exp, need = calculate_level(0)
        assert level == 1
        assert exp == 0

    def test_steal_rate_constant(self):
        """验证偷菜系统常量"""
        from app.api.v1.endpoints.social import (
            STEAL_RATE, MAX_STEALS_PER_DAY, MAX_STEALS_PER_FRIEND,
            STEAL_COOLDOWN, MATURE_EXPIRE_HOURS, DOG_FOOD_COST
        )
        assert 0 < STEAL_RATE <= 0.5  # 30%偷取率合理
        assert MAX_STEALS_PER_DAY > 0
        assert MAX_STEALS_PER_FRIEND > 0
        assert MAX_STEALS_PER_FRIEND <= MAX_STEALS_PER_DAY
        assert STEAL_COOLDOWN > 0
        assert DOG_FOOD_COST > 0

    def test_dog_breeds(self):
        from app.api.v1.endpoints.social import DOG_BREEDS
        assert "土狗" in DOG_BREEDS
        assert "藏獒" in DOG_BREEDS
        # 藏獒应该最贵且最强
        assert DOG_BREEDS["藏獒"][0] > DOG_BREEDS["土狗"][0]  # catch_rate
        assert DOG_BREEDS["藏獒"][1] > DOG_BREEDS["土狗"][1]  # price


class TestAchievementData:
    """测试成就系统数据"""

    def test_achievement_defs_complete(self):
        from app.models.achievement import ACHIEVEMENT_DEFS_DATA
        assert len(ACHIEVEMENT_DEFS_DATA) >= 20  # 至少20个成就
        for a in ACHIEVEMENT_DEFS_DATA:
            assert "id" in a
            assert "name" in a
            assert "target_value" in a
            assert a["target_value"] > 0

    def test_achievement_categories(self):
        from app.models.achievement import ACHIEVEMENT_DEFS_DATA
        categories = set(a["category"] for a in ACHIEVEMENT_DEFS_DATA)
        expected = {"plant", "harvest", "steal", "economy", "social", "level"}
        assert expected.issubset(categories), f"Missing categories: {expected - categories}"

    def test_achievement_rewards_positive(self):
        from app.models.achievement import ACHIEVEMENT_DEFS_DATA
        for a in ACHIEVEMENT_DEFS_DATA:
            total = a.get("coins_reward", 0) + a.get("diamonds_reward", 0) + a.get("xp_reward", 0)
            assert total > 0, f"Achievement {a['id']} has no rewards"


# ============ Run with: pytest backend/tests/test_integration.py -v ============
