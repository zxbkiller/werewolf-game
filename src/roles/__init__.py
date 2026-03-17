from src.roles.base import RoleHandler
from src.roles.werewolf import WerewolfHandler
from src.roles.seer import SeerHandler
from src.roles.witch import WitchHandler
from src.roles.hunter import HunterHandler
from src.roles.villager import VillagerHandler
from src.player import Player
from src.game_state import GameState
from src.role import Role

def get_role_handler(player: Player) -> RoleHandler:
    """根据玩家角色获取对应的处理器"""
    handlers = {
        Role.WEREWOLF: WerewolfHandler,
        Role.SEER: SeerHandler,
        Role.WITCH: WitchHandler,
        Role.HUNTER: HunterHandler,
        Role.VILLAGER: VillagerHandler,
    }
    handler_class = handlers.get(player.role)
    if handler_class:
        return handler_class(player)
    return None

__all__ = [
    "RoleHandler",
    "WerewolfHandler",
    "SeerHandler",
    "WitchHandler",
    "HunterHandler",
    "VillagerHandler",
    "get_role_handler",
]