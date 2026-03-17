import pytest
from src.ai.personality import Personality, PersonalityType

def test_personality_creation():
    p = Personality(PersonalityType.AGGRESSIVE)
    assert p.type == PersonalityType.AGGRESSIVE
    assert "激进派" in p.info["name"]

def test_personality_random():
    personalities = [Personality.random() for _ in range(10)]
    types = [p.type for p in personalities]
    assert len(set(types)) > 1  # 应该有多种性格

def test_modify_prompt():
    p = Personality(PersonalityType.RATIONAL)
    base = "请发表你的发言"
    modified = p.modify_prompt(base)
    assert "理性派" in modified
    assert base in modified