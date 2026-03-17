from typing import Optional, Dict, Any
from src.roles.base import RoleHandler
from src.game_state import GameState
from src.player import Player

class WitchHandler(RoleHandler):
    """女巫处理器"""

    def get_night_action_prompt(self, game_state: GameState) -> str:
        """女巫选择行动"""
        # 获取被杀玩家信息
        killed_info = "无"
        if game_state.wolf_kill_target:
            killed_player = game_state.get_player(game_state.wolf_kill_target)
            if killed_player:
                killed_info = f"{killed_player.name} (玩家 {killed_player.id})"

        alive = game_state.get_alive_players()
        targets = [p for p in alive if p.id != self.player.id]
        target_list = "\n".join([f"{p.id}. {p.name}" for p in targets])

        save_option = "1. 使用解药救活被杀玩家" if not game_state.witch_save_used else "1. 使用解药（已使用）"
        poison_option = "2. 使用毒药毒杀一名玩家" if not game_state.witch_poison_used else "2. 使用毒药（已使用）"
        skip_option = "3. 不使用任何药物"

        return f"""你是女巫，你有一瓶解药和一瓶毒药。
今晚被杀的是: {killed_info}

解药状态: {"未使用" if not game_state.witch_save_used else "已使用"}
毒药状态: {"未使用" if not game_state.witch_poison_used else "已使用"}

请选择你的行动:
{save_option}
{poison_option}
{skip_option}

{'可毒杀玩家列表:' if not game_state.witch_poison_used else ''}
{target_list if not game_state.witch_poison_used else ''}

请输入行动编号（1/2/3）:
如果选择毒杀，请同时输入毒杀目标编号:"""

    def process_night_action(self, game_state: GameState, action: str, target_id: Optional[int] = None) -> Dict[str, Any]:
        """处理女巫行动"""
        result = {"action": None}

        if action == "1" and not game_state.witch_save_used:
            # 使用解药
            game_state.witch_save_used = True
            result = {"action": "save", "target": game_state.wolf_kill_target}
        elif action == "2" and not game_state.witch_poison_used and target_id:
            # 使用毒药
            game_state.witch_poison_used = True
            game_state.witch_poison_target = target_id
            result = {"action": "poison", "target": target_id}

        return result

    def can_use_ability(self, game_state: GameState) -> bool:
        """检查女巫是否还有药可用"""
        return (not game_state.witch_save_used or not game_state.witch_poison_used) and self.player.is_alive

    def get_speech_prompt(self, game_state: GameState) -> str:
        """女巫发言"""
        ability_info = ""
        if not game_state.witch_save_used:
            ability_info += "你还有解药；"
        if not game_state.witch_poison_used:
            ability_info += "你还有毒药；"

        return f"""你是 {self.player.name}，女巫。
你的能力是可以使用解药和毒药。
{ability_info if ability_info else "你已经用完了所有药"}

发言历史:
{self._format_speech_history(game_state)}

请发表你的发言:"""

    def _format_speech_history(self, game_state: GameState) -> str:
        if not game_state.all_speeches:
            return "暂无发言历史"
        return "\n".join([f"{s['player_name']}: {s['speech']}" for s in game_state.all_speeches[-10:]])