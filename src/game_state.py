from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from src.player import Player
from src.role import Role, Phase, NightActionPhase, DayActionPhase, Alignment
import random

@dataclass
class GameState:
    """游戏状态管理类"""
    players: List[Player] = field(default_factory=list)
    phase: Phase = Phase.DAY  # 当前阶段
    night_phase: NightActionPhase = NightActionPhase.WEREWOLF  # 夜间子阶段
    day_phase: DayActionPhase = DayActionPhase.DEATH_ANNOUNCEMENT  # 白天子阶段
    day_number: int = 0  # 第几天
    dead_players: List[Player] = field(default_factory=list)

    # 夜间行动记录
    wolf_kill_target: Optional[int] = None  # 狼人击杀目标
    seer_check_result: Optional[Dict[str, Any]] = None  # 预言家查验结果
    witch_save_used: bool = False  # 女巫解药是否已使用
    witch_poison_used: bool = False  # 女巫毒药是否已使用
    witch_poison_target: Optional[int] = None  # 女巫毒杀目标
    hunter_shoot_target: Optional[int] = None  # 猎人射击目标

    # 猎人状态追踪
    hunter_killed_by_wolf: bool = False  # 猎人是否被狼人击杀（夜间）
    hunter_killed_by_poison: bool = False  # 猎人是否被毒杀
    hunter_voted_out: bool = False  # 猎人是否被投出（白天）
    hunter_can_shoot: bool = True  # 猎人是否可以射击（被毒杀时不能射击）

    # 发言记录
    all_speeches: List[Dict[str, str]] = field(default_factory=list)

    # 投票记录
    votes: Dict[int, int] = field(default_factory=dict)  # {target_id: vote_count}

    # 狼人信息
    werewolves: List[Player] = field(default_factory=list)

    # 游戏结果
    winner: Optional[Alignment] = None
    game_over: bool = False

    def get_player(self, player_id: int) -> Optional[Player]:
        """根据 ID 获取玩家"""
        for p in self.players:
            if p.id == player_id:
                return p
        return None

    def get_player_by_role(self, role: Role) -> Optional[Player]:
        """根据角色获取玩家"""
        for p in self.players:
            if p.role == role:
                return p
        return None

    def hunter_should_shoot_at_night(self) -> bool:
        """检查猎人在夜间是否应该射击（被狼人击杀且非毒杀）"""
        return self.hunter_killed_by_wolf and not self.hunter_killed_by_poison

    def hunter_should_shoot_at_day(self) -> bool:
        """检查猎人在白天是否应该射击（被投出）"""
        return self.hunter_voted_out

    def get_alive_players(self) -> List[Player]:
        """获取存活玩家列表"""
        return [p for p in self.players if p.is_alive]

    def get_werewolves(self) -> List[Player]:
        """获取狼人列表"""
        return [p for p in self.players if p.role == Role.WEREWOLF]

    def get_good_players(self) -> List[Player]:
        """获取好人列表"""
        return [p for p in self.players if p.is_good]

    def assign_roles(self, user_role: Optional[Role] = None) -> None:
        """分配角色"""
        roles = [Role.WEREWOLF] * 2 + [Role.SEER, Role.WITCH, Role.HUNTER, Role.VILLAGER]
        random.shuffle(roles)

        names = ["Alice", "Bob", "Charlie", "David", "Eve", "Frank"]
        random.shuffle(names)

        for i in range(6):
            role = roles[i]
            # 只将第一个匹配用户角色的玩家设为用户，避免多个相同角色都被设为用户
            is_user = (user_role is not None and role == user_role)
            if is_user:
                user_role = None  # 重置，防止后续相同角色也被设为用户
            player = Player(id=i+1, name=names[i], role=role, is_user=is_user)
            self.players.append(player)

        # 设置狼人列表
        self.werewolves = self.get_werewolves()

    def check_win_condition(self) -> Optional[Alignment]:
        """检查胜利条件"""
        alive = self.get_alive_players()
        wolves = [p for p in alive if p.is_werewolf]
        goods = [p for p in alive if p.is_good]

        if len(wolves) == 0:
            return Alignment.GOOD
        if len(wolves) >= len(goods):
            return Alignment.WOLF
        return None

    def kill_player(self, player_id: int) -> None:
        """杀死玩家"""
        player = self.get_player(player_id)
        if player:
            player.is_alive = False
            self.dead_players.append(player)