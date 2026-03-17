import pytest
from src.game_state import GameState
from src.role import Role, Alignment, Phase

def test_game_state_creation():
    state = GameState()
    assert len(state.players) == 0
    assert state.phase == Phase.DAY
    assert state.day_number == 0

def test_assign_roles():
    state = GameState()
    state.assign_roles(user_role=Role.VILLAGER)
    assert len(state.players) == 6
    # 检查角色分配
    roles = [p.role for p in state.players]
    assert roles.count(Role.WEREWOLF) == 2
    assert roles.count(Role.SEER) == 1
    assert roles.count(Role.WITCH) == 1
    assert roles.count(Role.HUNTER) == 1
    assert roles.count(Role.VILLAGER) == 1

def test_get_alive_players():
    state = GameState()
    state.assign_roles()
    alive = state.get_alive_players()
    assert len(alive) == 6
    # 杀死一个玩家
    state.kill_player(1)
    assert len(state.get_alive_players()) == 5

def test_check_win_condition_good_wins():
    state = GameState()
    state.assign_roles()
    # 杀死所有狼人
    for p in state.get_werewolves():
        state.kill_player(p.id)
    winner = state.check_win_condition()
    assert winner == Alignment.GOOD

def test_check_win_condition_wolf_wins():
    state = GameState()
    state.assign_roles()
    # 杀死足够多的好人 (2 狼人 vs 1 好人)
    goods = state.get_good_players()
    for p in goods[:3]:  # 杀死3个好人
        state.kill_player(p.id)
    winner = state.check_win_condition()
    assert winner == Alignment.WOLF