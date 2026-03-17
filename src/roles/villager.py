from typing import Optional, Dict, Any
from src.roles.base import RoleHandler
from src.game_state import GameState
from src.player import Player

class VillagerHandler(RoleHandler):
    """平民处理器 - 没有特殊能力"""

    def get_night_action_prompt(self, game_state: GameState) -> str:
        """平民夜间没有行动"""
        return "你是平民，夜间没有特殊能力。请等待天亮。"

    def process_night_action(self, game_state: GameState, target_id: Optional[int]) -> Dict[str, Any]:
        """平民夜间无行动"""
        return {"action": "none"}

    def get_speech_prompt(self, game_state: GameState) -> str:
        """平民发言"""
        return f"""你是 {self.player.name}，平民。
你没有特殊能力，只能通过发言和投票帮助好人阵营驱逐狼人。

发言历史:
{self._format_speech_history(game_state)}

请发表你的发言:"""

    def _format_speech_history(self, game_state: GameState) -> str:
        if not game_state.all_speeches:
            return "暂无发言历史"
        return "\n".join([f"{s['player_name']}: {s['speech']}" for s in game_state.all_speeches[-10:]])