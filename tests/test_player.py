import pytest
from src.player import Player
from src.role import Role, Alignment

def test_player_creation():
    player = Player(id=1, name="Alice", role=Role.WEREWOLF, is_user=True)
    assert player.id == 1
    assert player.name == "Alice"
    assert player.role == Role.WEREWOLF
    assert player.is_alive is True
    assert player.is_user is True
    assert player.alignment == Alignment.WOLF

def test_villager_alignment():
    player = Player(id=1, name="Bob", role=Role.VILLAGER)
    assert player.alignment == Alignment.GOOD
    assert player.is_good is True
    assert player.is_werewolf is False