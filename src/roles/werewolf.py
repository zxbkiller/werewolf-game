from typing import Optional, Dict, Any
from src.roles.base import RoleHandler
from src.game_state import GameState
from src.player import Player

class WerewolfHandler(RoleHandler):
    """狼人处理器"""

    def get_night_action_prompt(self, game_state: GameState) -> str:
        """狼人选择击杀目标"""
        alive = game_state.get_alive_players()
        # 排除自己
        targets = [p for p in alive if p.id != self.player.id]
        target_list = "\n".join([f"{p.id}. {p.name}" for p in targets])
        # 获取队友名称列表
        teammates = [p.name for p in game_state.werewolves if p.id != self.player.id]
        teammate_str = ", ".join(teammates) if teammates else "无"
        return f"""你是狼人，今晚需要选择击杀一名玩家。
你的队友是: {teammate_str}
存活玩家:
{target_list}

请选择要击杀的玩家编号:"""

    def process_night_action(self, game_state: GameState, target_id: Optional[int]) -> Dict[str, Any]:
        """处理狼人夜间击杀"""
        if target_id:
            game_state.wolf_kill_target = target_id
        return {"action": "kill", "target": target_id}

    def get_selection_prompt(self, game_state: GameState) -> str:
        """狼人协商击杀目标时的提示"""
        return self.get_night_action_prompt(game_state)

    def get_speech_prompt(self, game_state: GameState) -> str:
        """狼人发言（需要伪装成好人）"""
        return f"""你是 {self.player.name}，扮演一个好人角色。
你的真实身份是狼人，但你需要伪装成好人。
你必须让你的发言听起来像好人，不要暴露自己的身份。

发言历史:
{self._format_speech_history(game_state)}

请发表你的发言:"""

    def _format_speech_history(self, game_state: GameState) -> str:
        """格式化发言历史"""
        if not game_state.all_speeches:
            return "暂无发言历史"
        return "\n".join([f"{s['player_name']}: {s['speech']}" for s in game_state.all_speeches[-10:]])