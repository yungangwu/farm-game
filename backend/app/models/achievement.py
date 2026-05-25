     1|"""Achievement model — tracks achievement definitions and per-user progress."""
     2|from __future__ import annotations
     3|
     4|from datetime import datetime
     5|
     6|from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
     7|from sqlalchemy.orm import Mapped, mapped_column
     8|
     9|from app.core.database import Base
    10|
    11|
    12|class AchievementDef(Base):
    13|    """Static achievement definitions (seeded on startup)."""
    14|    __tablename__ = "achievement_defs"
    15|
    16|    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    17|    name: Mapped[str] = mapped_column(String(100), nullable=False)
    18|    description: Mapped[str] = mapped_column(String(500), nullable=False)
    19|    category: Mapped[str] = mapped_column(String(30), nullable=False, default="general")
    20|    # Target value the user must reach (e.g. harvest 100 crops → target=100)
    21|    target_value: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    22|    # Currency rewards
    23|    coins_reward: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    24|    diamonds_reward: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    25|    xp_reward: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    26|    # Display order
    27|    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    28|    # Icon identifier for the frontend
    29|    icon: Mapped[str] = mapped_column(String(50), nullable=False, default="trophy")
    30|
    31|
    32|class UserAchievement(Base):
    33|    """Per-user achievement progress tracking."""
    34|    __tablename__ = "user_achievements"
    35|    __table_args__ = (
    36|        UniqueConstraint("user_id", "achievement_id", name="uq_user_achievement"),
    37|    )
    38|
    39|    user_id: Mapped[str] = mapped_column(
    40|        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True, nullable=False
    41|    )
    42|    achievement_id: Mapped[str] = mapped_column(
    43|        ForeignKey("achievement_defs.id", ondelete="CASCADE"), primary_key=True, nullable=False
    44|    )
    45|    current_value: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    46|    completed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    47|    reward_claimed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    48|    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    49|    updated_at: Mapped[datetime] = mapped_column(
    50|        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    51|    )
    52|
    53|
    54|# Achievement definitions data
    55|ACHIEVEMENT_DEFS_DATA: list[dict] = [
    56|    # === Planting achievements ===
    57|    {"id": "plant_1", "name": "初学者", "description": "种植第1株作物", "category": "plant",
    58|     "target_value": 1, "coins_reward": 50, "diamonds_reward": 0, "xp_reward": 10, "sort_order": 1, "icon": "seedling"},
    59|    {"id": "plant_10", "name": "园艺新手", "description": "累计种植10株作物", "category": "plant",
    60|     "target_value": 10, "coins_reward": 200, "diamonds_reward": 1, "xp_reward": 50, "sort_order": 2, "icon": "seedling"},
    61|    {"id": "plant_50", "name": "勤劳农夫", "description": "累计种植50株作物", "category": "plant",
    62|     "target_value": 50, "coins_reward": 500, "diamonds_reward": 3, "xp_reward": 150, "sort_order": 3, "icon": "sprout"},
    63|    {"id": "plant_100", "name": "种植达人", "description": "累计种植100株作物", "category": "plant",
    64|     "target_value": 100, "coins_reward": 1500, "diamonds_reward": 5, "xp_reward": 300, "sort_order": 4, "icon": "tree"},
    65|    {"id": "plant_500", "name": "种植大师", "description": "累计种植500株作物", "category": "plant",
    66|     "target_value": 500, "coins_reward": 5000, "diamonds_reward": 15, "xp_reward": 800, "sort_order": 5, "icon": "palm_tree"},
    67|    {"id": "plant_1000", "name": "种植之神", "description": "累计种植1000株作物", "category": "plant",
    68|     "target_value": 1000, "coins_reward": 15000, "diamonds_reward": 30, "xp_reward": 2000, "sort_order": 6, "icon": "evergreen_tree"},
    69|
    70|    # === Harvesting achievements ===
    71|    {"id": "harvest_1", "name": "第一次收获", "description": "第1次收获作物", "category": "harvest",
    72|     "target_value": 1, "coins_reward": 100, "diamonds_reward": 0, "xp_reward": 15, "sort_order": 10, "icon": "wheat"},
    73|    {"id": "harvest_10", "name": "丰收新手", "description": "累计收获10次", "category": "harvest",
    74|     "target_value": 10, "coins_reward": 300, "diamonds_reward": 2, "xp_reward": 80, "sort_order": 11, "icon": "wheat"},
    75|    {"id": "harvest_50", "name": "丰收达人", "description": "累计收获50次", "category": "harvest",
    76|     "target_value": 50, "coins_reward": 1000, "diamonds_reward": 5, "xp_reward": 250, "sort_order": 12, "icon": "ear_of_rice"},
    77|    {"id": "harvest_100", "name": "丰收大师", "description": "累计收获100次", "category": "harvest",
    78|     "target_value": 100, "coins_reward": 3000, "diamonds_reward": 10, "xp_reward": 500, "sort_order": 13, "icon": "rice_crisp"},
    79|    {"id": "harvest_500", "name": "丰收之神", "description": "累计收获500次", "category": "harvest",
    80|     "target_value": 500, "coins_reward": 10000, "diamonds_reward": 25, "xp_reward": 1500, "sort_order": 14, "icon": "sheaf_of_rice"},
    81|
    82|    # === Stealing achievements ===
    83|    {"id": "steal_1", "name": "顺手牵羊", "description": "第1次偷菜", "category": "steal",
    84|     "target_value": 1, "coins_reward": 50, "diamonds_reward": 0, "xp_reward": 20, "sort_order": 20, "icon": "hand"},
    85|    {"id": "steal_10", "name": "偷菜新手", "description": "累计偷菜10次", "category": "steal",
    86|     "target_value": 10, "coins_reward": 300, "diamonds_reward": 2, "xp_reward": 100, "sort_order": 21, "icon": "hand"},
    87|    {"id": "steal_50", "name": "偷菜达人", "description": "累计偷菜50次", "category": "steal",
    88|     "target_value": 50, "coins_reward": 1500, "diamonds_reward": 8, "xp_reward": 400, "sort_order": 22, "icon": "sneaky"},
    89|    {"id": "steal_100", "name": "偷菜大师", "description": "累计偷菜100次", "category": "steal",
    90|     "target_value": 100, "coins_reward": 5000, "diamonds_reward": 15, "xp_reward": 800, "sort_order": 23, "icon": "ninja"},
    91|
    92|    # === Economy achievements ===
    93|    {"id": "earn_1000", "name": "小有积蓄", "description": "累计获得1000金币(收获)", "category": "economy",
    94|     "target_value": 1000, "coins_reward": 200, "diamonds_reward": 1, "xp_reward": 50, "sort_order": 30, "icon": "money_bag"},
    95|    {"id": "earn_10000", "name": "小富翁", "description": "累计获得10000金币(收获)", "category": "economy",
    96|     "target_value": 10000, "coins_reward": 1000, "diamonds_reward": 5, "xp_reward": 200, "sort_order": 31, "icon": "money_bag"},
    97|    {"id": "earn_100000", "name": "大富翁", "description": "累计获得100000金币(收获)", "category": "economy",
    98|     "target_value": 100000, "coins_reward": 5000, "diamonds_reward": 20, "xp_reward": 1000, "sort_order": 32, "icon": "money_wings"},
    99|    {"id": "earn_1000000", "name": "农场大亨", "description": "累计获得1000000金币(收获)", "category": "economy",
   100|     "target_value": 1000000, "coins_reward": 20000, "diamonds_reward": 50, "xp_reward": 3000, "sort_order": 33, "icon": "crown"},
   101|
   102|    # === Social achievements ===
   103|    {"id": "friend_1", "name": "第一个朋友", "description": "添加第1位好友", "category": "social",
   104|     "target_value": 1, "coins_reward": 100, "diamonds_reward": 0, "xp_reward": 20, "sort_order": 40, "icon": "wave"},
   105|    {"id": "friend_5", "name": "人气新手", "description": "拥有5位好友", "category": "social",
   106|     "target_value": 5, "coins_reward": 300, "diamonds_reward": 2, "xp_reward": 80, "sort_order": 41, "icon": "users"},
   107|    {"id": "friend_20", "name": "交友达人", "description": "拥有20位好友", "category": "social",
   108|     "target_value": 20, "coins_reward": 1000, "diamonds_reward": 5, "xp_reward": 300, "sort_order": 42, "icon": "people_group"},
   109|    {"id": "friend_50", "name": "社交达人", "description": "拥有50位好友", "category": "social",
   110|     "target_value": 50, "coins_reward": 3000, "diamonds_reward": 10, "xp_reward": 600, "sort_order": 43, "icon": "globe"},
   111|
   112|    # === Level achievements ===
   113|    {"id": "level_5", "name": "初出茅庐", "description": "达到5级", "category": "level",
   114|     "target_value": 5, "coins_reward": 500, "diamonds_reward": 2, "xp_reward": 0, "sort_order": 50, "icon": "star"},
   115|    {"id": "level_10", "name": "崭露头角", "description": "达到10级", "category": "level",
   116|     "target_value": 10, "coins_reward": 1500, "diamonds_reward": 5, "xp_reward": 0, "sort_order": 51, "icon": "star"},
   117|    {"id": "level_20", "name": "炉火纯青", "description": "达到20级", "category": "level",
   118|     "target_value": 20, "coins_reward": 5000, "diamonds_reward": 15, "xp_reward": 0, "sort_order": 52, "icon": "star_struck"},
   119|    {"id": "level_30", "name": "登峰造极", "description": "达到30级(满级)", "category": "level",
   120|     "target_value": 30, "coins_reward": 20000, "diamonds_reward": 50, "xp_reward": 0, "sort_order": 53, "icon": "trophy"},
   121|
   122|    # === Sign-in achievements ===
   123|    {"id": "signin_3", "name": "连续签到3天", "description": "连续签到3天", "category": "signin",
   124|     "target_value": 3, "coins_reward": 100, "diamonds_reward": 1, "xp_reward": 30, "sort_order": 60, "icon": "calendar"},
   125|    {"id": "signin_7", "name": "坚持一周", "description": "连续签到7天", "category": "signin",
   126|     "target_value": 7, "coins_reward": 500, "diamonds_reward": 3, "xp_reward": 100, "sort_order": 61, "icon": "calendar"},
   127|    {"id": "signin_30", "name": "月度坚持", "description": "连续签到30天", "category": "signin",
   128|     "target_value": 30, "coins_reward": 3000, "diamonds_reward": 10, "xp_reward": 500, "sort_order": 62, "icon": "fire"},
   129|]
   130|