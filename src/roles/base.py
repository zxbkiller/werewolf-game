from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from src.game_state import GameState
from src.player import Player

class RoleHandler(ABC):
    """角色处理器基类"""

    def __init__(self, player: Player):
        self.player = player

    @abstractmethod
    def get_night_action_prompt(self, game_state: GameState) -> str:
        """获取夜间行动提示"""
        pass

    @abstractmethod
    def process_night_action(self, game_state: GameState, target_id: Optional[int]) -> Dict[str, Any]:
        """处理夜间行动"""
        pass

    @abstractmethod
    def get_speech_prompt(self, game_state: GameState) -> str:
        """获取发言提示"""
        pass

    def can_use_ability(self, game_state: GameState) -> bool:
        """检查是否可以使用能力"""
        return self.player.is_alive

    def get_team_info(self, game_state: GameState) -> Optional[str]:
        """获取团队信息（如狼人知道队友）"""
        return None