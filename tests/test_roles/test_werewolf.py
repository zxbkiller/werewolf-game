import pytest
from src.player import Player
from src.role import Role, Alignment
from src.game_state import GameState
from src.roles.werewolf import WerewolfHandler

def test_werewolf_handler_creation():
    player = Player(id=1, name="Alice", role=Role.WEREWOLF)
    handler = WerewolfHandler(player)
    assert handler.player == player
    assert handler.player.is_werewolf

def test_werewolf_get_night_action_prompt():
    state = GameState()
    state.assign_roles()
    wolf = state.get_werewolves()[0]
    handler = WerewolfHandler(wolf)
    prompt = handler.get_night_action_prompt(state)
    assert "击杀" in prompt
    assert str(wolf.id) not in prompt  # 排除自己