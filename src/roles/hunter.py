from typing import Optional, Dict, Any
from src.roles.base import RoleHandler
from src.game_state import GameState
from src.player import Player

class HunterHandler(RoleHandler):
    """猎人处理器"""

    def __init__(self, player: Player):
        super().__init__(player)
        self.can_shoot = True  # 猎人是否还能射击

    def get_shoot_prompt(self, game_state: GameState, is_poisoned: bool = False) -> str:
        """猎人选择射击目标"""
        if is_poisoned:
            return "你被女巫毒杀，无法发动技能。请输入任意键继续。"

        alive = game_state.get_alive_players()
        targets = [p for p in alive if p.id != self.player.id]
        target_list = "\n".join([f"{p.id}. {p.name}" for p in targets])

        return f"""你是猎人，被杀后可以选择射击一名玩家。
存活玩家:
{target_list}

请选择要射击的玩家编号（输入0选择不射击）:"""

    def process_shoot_action(self, game_state: GameState, target_id: Optional[int], is_poisoned: bool = False) -> Dict[str, Any]:
        """处理猎人射击"""
        if is_poisoned:
            self.can_shoot = False
            return {"action": "shoot", "target": None, "success": False, "reason": "poisoned"}

        if target_id and target_id != 0:
            game_state.hunter_shoot_target = target_id
            self.can_shoot = False
            return {"action": "shoot", "target": target_id, "success": True}

        return {"action": "shoot", "target": None, "success": True, "reason": "no_shoot"}

    def get_night_action_prompt(self, game_state: GameState) -> str:
        """猎人夜间行动（猎人晚上不主动行动，被杀后才射击）"""
        return "你是猎人，今晚你没有被杀，请安心休息。等待白天发言。"

    def process_night_action(self, game_state: GameState, target_id: Optional[int]) -> Dict[str, Any]:
        """处理猎人夜间行动（猎人晚上不行动）"""
        return {"action": "none", "target": None}

    def get_speech_prompt(self, game_state: GameState) -> str:
        """猎人发言"""
        return f"""你是 {self.player.name}，猎人。
你被杀后可以选择射击一名玩家。

发言历史:
{self._format_speech_history(game_state)}

请发表你的发言:"""

    def _format_speech_history(self, game_state: GameState) -> str:
        if not game_state.all_speeches:
            return "暂无发言历史"
        return "\n".join([f"{s['player_name']}: {s['speech']}" for s in game_state.all_speeches[-10:]])