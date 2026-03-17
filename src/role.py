from enum import Enum
from dataclasses import dataclass
from typing import Optional

class Role(Enum):
    """游戏角色枚举"""
    WEREWOLF = "werewolf"
    SEER = "seer"
    WITCH = "witch"
    HUNTER = "hunter"
    VILLAGER = "villager"

class Alignment(Enum):
    """阵营枚举"""
    WOLF = "wolf"
    GOOD = "good"

class Phase(Enum):
    """游戏阶段枚举"""
    NIGHT = "night"
    DAY = "day"
    END = "end"

class NightActionPhase(Enum):
    """夜间行动阶段"""
    WEREWOLF = "werewolf"
    SEER = "seer"
    WITCH = "witch"
    HUNTER = "hunter"

class DayActionPhase(Enum):
    """白天行动阶段"""
    DEATH_ANNOUNCEMENT = "death_announcement"
    SPEECH = "speech"
    VOTING = "voting"
    ELIMINATION = "elimination"

# 玩家配置常量
TOTAL_PLAYERS = 6
WOLF_COUNT = 2
GOOD_COUNT = 4