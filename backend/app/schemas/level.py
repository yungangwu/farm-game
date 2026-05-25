     1|"""Level-related schemas."""
     2|from pydantic import BaseModel
     3|
     4|
     5|class LevelConfigResponse(BaseModel):
     6|    level: int
     7|    xp_required: int
     8|    coins_reward: int
     9|    diamonds_reward: int
    10|    plots_unlocked: int
    11|    crop_unlocks: list[str]
    12|    title: str
    13|
    14|    model_config = {"from_attributes": True}
    15|
    16|    @classmethod
    17|    def from_model(cls, model) -> "LevelConfigResponse":
    18|        return cls(
    19|            level=model.level,
    20|            xp_required=model.xp_required,
    21|            coins_reward=model.coins_reward,
    22|            diamonds_reward=model.diamonds_reward,
    23|            plots_unlocked=model.plots_unlocked,
    24|            crop_unlocks=[c.strip() for c in model.crop_unlocks.split(",") if c.strip()],
    25|            title=model.title,
    26|        )
    27|
    28|
    29|class LevelUpEvent(BaseModel):
    30|    level: int
    31|    coins_reward: int
    32|    diamonds_reward: int
    33|    plots_unlocked: int
    34|    crop_unlocks: list[str]
    35|    title: str
    36|
    37|
    38|class LevelInfoResponse(BaseModel):
    39|    level: int
    40|    title: str
    41|    experience: int
    42|    current_level_xp: int  # XP accumulated in current level
    43|    next_level_xp: int     # XP needed to reach next level (0 if max)
    44|    max_level: bool
    45|