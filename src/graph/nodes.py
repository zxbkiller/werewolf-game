from typing import Dict, Any, Optional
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


# AI 集成相关函数
from src.ai.llm_client import LLMClient
from src.ai.personality import Personality
from src.roles import get_role_handler
from src.ui.console import ConsoleInterface
import random

# 全局 LLM 客户端
_llm_client = None
_personality_cache = {}

def set_llm_client(client: LLMClient):
    """设置全局 LLM 客户端"""
    global _llm_client
    _llm_client = client

def get_or_create_personality(player_id: int) -> Personality:
    """获取或创建玩家性格（使用 player_id 作为种子）"""
    if player_id not in _personality_cache:
        random.seed(player_id)
        _personality_cache[player_id] = Personality.random()
    return _personality_cache[player_id]

def generate_ai_speech(player, game_state) -> str:
    """生成 AI 玩家发言"""
    if _llm_client is None:
        return "（AI 模拟发言）"

    handler = get_role_handler(player)
    personality = get_or_create_personality(player.id)

    player_context = handler.get_speech_prompt(game_state)
    modified_prompt = personality.modify_prompt(player_context)

    # 添加游戏历史
    game_context = ""
    if game_state.all_speeches:
        game_context = "之前的发言:\n" + "\n".join([
            f"{s['player_name']}: {s['speech']}"
            for s in game_state.all_speeches[-10:]
        ])

    try:
        speech = _llm_client.generate_speech(
            player_context=modified_prompt,
            game_context=game_context,
            personality_context=personality.get_speech_prompt_base()
        )
        return speech
    except Exception as e:
        print(f"AI 生成发言失败: {e}")
        return "（AI 发言生成失败）"

def generate_ai_decision(player, game_state, action_type: str) -> Optional[int]:
    """生成 AI 决策"""
    if _llm_client is None:
        # 模拟决策：随机选择
        alive = game_state.get_alive_players()
        targets = [p for p in alive if p.id != player.id]
        if targets:
            return random.choice(targets).id
        return None

    handler = get_role_handler(player)
    decision_context = handler.get_night_action_prompt(game_state)

    try:
        decision = _llm_client.generate_decision(
            decision_context=decision_context,
            options=[str(p.id) for p in game_state.get_alive_players() if p.id != player.id],
            decision_type=action_type
        )
        # 尝试解析决策
        for p in game_state.get_alive_players():
            if p.id != player.id and str(p.id) in decision:
                return p.id
        return None
    except Exception as e:
        print(f"AI 生成决策失败: {e}")
        return None

# 修改发言阶段节点
def speech_phase(state: GameContext) -> GameContext:
    """发言阶段"""
    game_state = state["game_state"]
    game_state.day_phase = DayActionPhase.SPEECH
    print("\n--- 发言阶段 ---")

    # 按顺序让每个存活玩家发言
    for player in game_state.get_alive_players():
        if player.is_user:
            # 用户发言
            speech = ConsoleInterface.get_text_input(f"[{player.name}] 请输入你的发言:")
        else:
            # AI 发言
            speech = generate_ai_speech(player, game_state)
            ConsoleInterface.show_speech(player, speech)

        # 记录发言
        game_state.all_speeches.append({
            "player_id": player.id,
            "player_name": player.name,
            "speech": speech,
            "day": game_state.day_number
        })

    return state