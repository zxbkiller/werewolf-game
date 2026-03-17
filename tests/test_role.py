import pytest
from src.role import Role, Alignment, Phase

def test_role_enum_values():
    assert Role.WEREWOLF.value == "werewolf"
    assert Role.SEER.value == "seer"
    assert Role.WITCH.value == "witch"
    assert Role.HUNTER.value == "hunter"
    assert Role.VILLAGER.value == "villager"

def test_alignment_enum_values():
    assert Alignment.WOLF.value == "wolf"
    assert Alignment.GOOD.value == "good"

def test_phase_enum_values():
    assert Phase.NIGHT.value == "night"
    assert Phase.DAY.value == "day"
    assert Phase.END.value == "end"