from typing import Optional, Dict, Any
from src.roles.base import RoleHandler
from src.game_state import GameState
from src.player import Player
from src.role import Alignment

class SeerHandler(RoleHandler):
    """预言家处理器"""

    def get_night_action_prompt(self, game_state: GameState) -> str:
        """预言家选择查验目标"""
        alive = game_state.get_alive_players()
        # 排除自己
        targets = [p for p in alive if p.id != self.player.id]
        target_list = "\n".join([f"{p.id}. {p.name}" for p in targets])
        return f"""你是预言家，每晚可以查验一名玩家的身份（好人或狼人）。
存活玩家:
{target_list}

请选择要查验的玩家编号:"""

    def process_night_action(self, game_state: GameState, target_id: Optional[int]) -> Dict[str, Any]:
        """处理预言家查验"""
        if target_id:
            target = game_state.get_player(target_id)
            if target:
                result = "好人" if target.alignment == Alignment.GOOD else "狼人"
                game_state.seer_check_result = {
                    "player_id": target_id,
                    "player_name": target.name,
                    "result": result,
                    "is_wolf": target.is_werewolf
                }
                return {"action": "check", "target": target_id, "result": result}
        return {"action": "check", "target": None, "result": None}

    def get_speech_prompt(self, game_state: GameState) -> str:
        """预言家发言"""
        check_info = ""
        if game_state.seer_check_result:
            result = game_state.seer_check_result
            check_info = f"\n\n你昨晚查验了 {result['player_name']}，他是【{result['result']}】"

        return f"""你是 {self.player.name}，预言家。
你的能力是每晚可以查验一名玩家的身份。
{check_info}

发言历史:
{self._format_speech_history(game_state)}

请发表你的发言:"""

    def _format_speech_history(self, game_state: GameState) -> str:
        if not game_state.all_speeches:
            return "暂无发言历史"
        return "\n".join([f"{s['player_name']}: {s['speech']}" for s in game_state.all_speeches[-10:]])