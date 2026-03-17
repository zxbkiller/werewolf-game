from typing import Dict, Any, TypedDict
from langgraph.graph import StateGraph, END
from src.graph.nodes import (
    init_game,
    werewolf_action,
    seer_action,
    witch_action,
    hunter_night_action,
    night_settlement,
    day_phase_start,
    death_announcement,
    speech_phase,
    voting_phase,
    elimination,
    hunter_day_action,
    check_win,
)
from src.game_state import GameState
from src.role import Phase

# 定义图状态类型
class GameGraphState(TypedDict):
    """游戏图状态"""
    game_state: GameState

def create_game_graph() -> StateGraph:
    """创建游戏状态图"""

    workflow = StateGraph(GameGraphState)

    # 添加节点
    workflow.add_node("init_game", init_game)
    workflow.add_node("werewolf_action", werewolf_action)
    workflow.add_node("seer_action", seer_action)
    workflow.add_node("witch_action", witch_action)
    workflow.add_node("hunter_night_action", hunter_night_action)
    workflow.add_node("night_settlement", night_settlement)
    workflow.add_node("day_phase_start", day_phase_start)
    workflow.add_node("death_announcement", death_announcement)
    workflow.add_node("speech_phase", speech_phase)
    workflow.add_node("voting_phase", voting_phase)
    workflow.add_node("elimination", elimination)
    workflow.add_node("hunter_day_action", hunter_day_action)
    workflow.add_node("check_win", check_win)

    # 设置边
    workflow.set_entry_point("init_game")

    # 夜间流程
    workflow.add_edge("init_game", "werewolf_action")
    workflow.add_edge("werewolf_action", "seer_action")
    workflow.add_edge("seer_action", "witch_action")
    workflow.add_edge("witch_action", "hunter_night_action")
    workflow.add_edge("hunter_night_action", "night_settlement")
    workflow.add_edge("night_settlement", "day_phase_start")

    # 白天流程
    workflow.add_edge("day_phase_start", "death_announcement")
    workflow.add_edge("death_announcement", "speech_phase")
    workflow.add_edge("speech_phase", "voting_phase")
    workflow.add_edge("voting_phase", "elimination")
    workflow.add_edge("elimination", "hunter_day_action")
    workflow.add_edge("hunter_day_action", "check_win")

    # 胜利检查
    def should_continue(state: GameGraphState) -> str:
        """判断是否继续游戏"""
        if state["game_state"].game_over:
            return "end"
        return "init_game"

    workflow.add_conditional_edges(
        "check_win",
        should_continue,
        {
            "init_game": "init_game",
            "end": END
        }
    )

    return workflow.compile()

# 全局图实例
_game_graph = None

def get_game_graph() -> StateGraph:
    """获取游戏图实例"""
    global _game_graph
    if _game_graph is None:
        _game_graph = create_game_graph()
    return _game_graph