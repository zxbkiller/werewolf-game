from typing import Dict, Any
from src.game_state import GameState
from src.player import Player
from src.role import Phase, NightActionPhase, DayActionPhase

# 定义游戏状态字典类型
GameContext = Dict[str, Any]

def init_game(state: GameContext) -> GameContext:
    """初始化游戏"""
    game_state = state["game_state"]
    game_state.day_number = 1
    game_state.phase = Phase.NIGHT
    game_state.night_phase = NightActionPhase.WEREWOLF
    print(f"\n=== 第 {game_state.day_number} 天晚上 ===")
    return state

def werewolf_action(state: GameContext) -> GameContext:
    """狼人行动阶段"""
    game_state = state["game_state"]
    print("\n--- 狼人行动阶段 ---")
    # TODO: 调用 AI 狼人决策
    # 设置击杀目标
    return state

def seer_action(state: GameContext) -> GameContext:
    """预言家行动阶段"""
    game_state = state["game_state"]
    game_state.night_phase = NightActionPhase.SEER
    print("\n--- 预言家查验阶段 ---")
    # TODO: 调用 AI 预言家决策
    return state

def witch_action(state: GameContext) -> GameContext:
    """女巫行动阶段"""
    game_state = state["game_state"]
    game_state.night_phase = NightActionPhase.WITCH
    print("\n--- 女巫行动阶段 ---")
    # TODO: 调用 AI 女巫决策
    return state

def hunter_night_action(state: GameContext) -> GameContext:
    """猎人夜间射击阶段（条件触发）"""
    game_state = state["game_state"]
    # 检查猎人是否被杀且可以射击
    # TODO: 实现猎人射击逻辑
    return state

def night_settlement(state: GameContext) -> GameContext:
    """夜间结算"""
    game_state = state["game_state"]
    print("\n--- 夜间结算 ---")
    # 计算死亡玩家
    # 检查胜利条件
    return state

def day_phase_start(state: GameContext) -> GameContext:
    """白天阶段开始"""
    game_state = state["game_state"]
    game_state.phase = Phase.DAY
    game_state.day_phase = DayActionPhase.DEATH_ANNOUNCEMENT
    print(f"\n=== 第 {game_state.day_number} 天白天 ===")
    return state

def death_announcement(state: GameContext) -> GameContext:
    """死亡宣布"""
    game_state = state["game_state"]
    game_state.day_phase = DayActionPhase.DEATH_ANNOUNCEMENT
    print("\n--- 死亡宣布 ---")
    # TODO: 显示死亡信息
    return state

def speech_phase(state: GameContext) -> GameContext:
    """发言阶段"""
    game_state = state["game_state"]
    game_state.day_phase = DayActionPhase.SPEECH
    print("\n--- 发言阶段 ---")
    # TODO: 依次调用玩家发言
    return state

def voting_phase(state: GameContext) -> GameContext:
    """投票阶段"""
    game_state = state["game_state"]
    game_state.day_phase = DayActionPhase.VOTING
    print("\n--- 投票阶段 ---")
    # TODO: 收集投票
    return state

def elimination(state: GameContext) -> GameContext:
    """放逐结算"""
    game_state = state["game_state"]
    game_state.day_phase = DayActionPhase.ELIMINATION
    print("\n--- 放逐结算 ---")
    # TODO: 计算票数，放逐玩家
    return state

def hunter_day_action(state: GameContext) -> GameContext:
    """猎人白天射击（条件触发）"""
    game_state = state["game_state"]
    # TODO: 检查猎人是否被投出，执行射击
    return state

def check_win(state: GameContext) -> GameContext:
    """检查胜利条件"""
    game_state = state["game_state"]
    winner = game_state.check_win_condition()
    if winner:
        game_state.winner = winner
        game_state.game_over = True
        print(f"\n游戏结束！{winner.value}阵营获胜！")
    else:
        # 进入下一夜
        game_state.day_number += 1
        game_state.phase = Phase.NIGHT
        game_state.night_phase = NightActionPhase.WEREWOLF
    return state