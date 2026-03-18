import os
import sys
import logging

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.logging_config import setup_logging
from src.game_state import GameState
from src.role import Role, Phase
from src.graph.game_graph import get_game_graph
from src.ui.console import ConsoleInterface
from src.ai.llm_client import LLMClient

# 初始化日志系统
setup_logging(logging.DEBUG)
logger = logging.getLogger(__name__)


def select_user_role() -> Role:
    """让用户选择角色"""
    ConsoleInterface.print_header("欢迎来到 AI 狼人杀")

    roles = [
        ("1", "狼人", Role.WEREWOLF),
        ("2", "预言家", Role.SEER),
        ("3", "女巫", Role.WITCH),
        ("4", "猎人", Role.HUNTER),
        ("5", "平民", Role.VILLAGER),
    ]

    ConsoleInterface.print_sub_header("请选择你的角色")
    for key, name, _ in roles:
        print(f"  {key}. {name}")

    while True:
        choice = input("\n请输入选项编号: ")
        for key, name, role in roles:
            if choice == key:
                return role
        print("无效选择，请重试")


def init_llm_client() -> LLMClient:
    """初始化 LLM 客户端"""
    api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        print("警告: 未设置 DASHSCOPE_API_KEY 环境变量")
        print("AI 角色将使用模拟响应")
        return None
    return LLMClient(api_key=api_key)


def main():
    """主函数"""
    logger.info("===== 游戏启动 =====")

    # 初始化
    user_role = select_user_role()
    logger.info(f"用户选择角色: {user_role.value}")

    llm_client = init_llm_client()
    if llm_client:
        logger.info("LLM 客户端初始化成功")
        # 设置全局 LLM 客户端供节点使用
        from src.graph.nodes import set_llm_client
        set_llm_client(llm_client)
    else:
        logger.info("使用 Mock 模式运行")

    # 创建游戏状态
    game_state = GameState()
    game_state.assign_roles(user_role=user_role)

    # 记录玩家分配
    for p in game_state.players:
        logger.debug(f"玩家分配: {p.name} - {p.role.value} (is_user={p.is_user}, is_werewolf={p.is_werewolf})")

    # 显示用户信息
    user = [p for p in game_state.players if p.is_user][0]
    ConsoleInterface.show_role_info(user)

    if user.is_werewolf:
        ConsoleInterface.show_werewolf_team(game_state.werewolves, user)

    ConsoleInterface.print_header("游戏开始")
    ConsoleInterface.show_players(game_state.players)

    # 运行游戏
    from src.graph.game_graph import GameGraphState

    graph = get_game_graph()
    initial_state = GameGraphState(game_state=game_state)

    # 执行游戏图
    try:
        result = graph.invoke(initial_state, {"recursion_limit": 1000})
    except Exception as e:
        print(f"游戏执行出错: {e}")
        return

    # 显示结果
    if game_state.winner:
        ConsoleInterface.show_winner(
            "狼人" if game_state.winner.value == "wolf" else "好人"
        )

    # 显示各阵营最终状态
    ConsoleInterface.print_header("游戏总结")
    print("\n存活玩家:")
    for p in game_state.get_alive_players():
        print(f"  {p.name} - {p.role.value}")

    print("\n死亡玩家:")
    for p in game_state.dead_players:
        print(f"  {p.name} - {p.role.value}")


if __name__ == "__main__":
    main()