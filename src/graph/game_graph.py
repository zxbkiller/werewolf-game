from typing import Dict, Any, TypedDict
from langgraph.graph import StateGraph, END
from langgraph.graph.state import CompiledStateGraph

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

def create_game_graph() -> CompiledStateGraph[Any, Any, Any, Any]:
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

    # 猎人在夜间是否射击（条件触发）
    def should_hunter_shoot_night(state: GameGraphState) -> str:
        """判断猎人夜间是否需要射击"""
        if state["game_state"].hunter_should_shoot_at_night():
            return "hunter_night_action"
        return "night_settlement"

    workflow.add_conditional_edges("witch_action", should_hunter_shoot_night, {
        "hunter_night_action": "hunter_night_action",
        "night_settlement": "night_settlement"
    })

    # 猎人夜间射击后继续夜间结算
    workflow.add_edge("hunter_night_action", "night_settlement")

    workflow.add_edge("night_settlement", "day_phase_start")

    # 白天流程
    workflow.add_edge("day_phase_start", "death_announcement")
    workflow.add_edge("death_announcement", "speech_phase")
    workflow.add_edge("speech_phase", "voting_phase")
    workflow.add_edge("voting_phase", "elimination")

    # 猎人在白天是否射击（条件触发）
    def should_hunter_shoot_day(state: GameGraphState) -> str:
        """判断猎人白天是否需要射击"""
        if state["game_state"].hunter_should_shoot_at_day():
            return "hunter_day_action"
        return "check_win"

    workflow.add_conditional_edges("elimination", should_hunter_shoot_day, {
        "hunter_day_action": "hunter_day_action",
        "check_win": "check_win"
    })

    # 猎人白天射击后检查胜负
    workflow.add_edge("hunter_day_action", "check_win")

    # 胜利检查
    def should_continue(state: GameGraphState) -> str:
        """判断是否继续游戏"""
        if state["game_state"].game_over:
            return "end"
        return "werewolf_action"

    workflow.add_conditional_edges(
        "check_win",
        should_continue,
        {
            "werewolf_action": "werewolf_action",
            "end": END
        }
    )

    return workflow.compile()

# 全局图实例
_game_graph = None

def get_game_graph() -> CompiledStateGraph:
    """获取游戏图实例"""
    global _game_graph
    if _game_graph is None:
        _game_graph = create_game_graph()
    return _game_graph
# # 可选：可视化游戏图（需要 graphviz）
# mermaid_code = create_game_graph().get_graph().draw_mermaid()
#
#
# print(mermaid_code)