from dataclasses import dataclass, field
from typing import Optional, List
from src.role import Role, Alignment

@dataclass
class Player:
    """玩家数据类"""
    id: int
    name: str
    role: Role
    is_alive: bool = True
    is_user: bool = False
    alignment: Alignment = None  # 由 role 决定
    night_action_result: Optional[dict] = None  # 夜间行动结果
    speech_history: List[str] = field(default_factory=list)  # 发言历史
    vote_history: List[int] = field(default_factory=list)  # 投票历史

    def __post_init__(self):
        # 根据角色自动确定阵营
        if self.alignment is None:
            self.alignment = Alignment.WOLF if self.role == Role.WEREWOLF else Alignment.GOOD

    @property
    def is_werewolf(self) -> bool:
        return self.role == Role.WEREWOLF

    @property
    def is_good(self) -> bool:
        return self.alignment == Alignment.GOOD