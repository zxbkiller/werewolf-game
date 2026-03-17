from typing import List, Optional
from src.player import Player
from src.game_state import GameState

class ConsoleInterface:
    """控制台交互界面"""

    @staticmethod
    def print_header(text: str) -> None:
        """打印标题"""
        print(f"\n{'='*50}")
        print(f"  {text}")
        print(f"{'='*50}")

    @staticmethod
    def print_sub_header(text: str) -> None:
        """打印子标题"""
        print(f"\n--- {text} ---")

    @staticmethod
    def show_players(players: List[Player], show_status: bool = True) -> None:
        """显示玩家列表"""
        print("\n玩家列表:")
        for p in players:
            status = "存活" if p.is_alive else "死亡"
            user_tag = " (你)" if p.is_user else ""
            if show_status:
                print(f"  {p.id}. {p.name} - {p.role.value} [{status}]{user_tag}")
            else:
                print(f"  {p.id}. {p.name}{user_tag}")

    @staticmethod
    def show_alive_players(game_state: GameState) -> None:
        """显示存活玩家"""
        alive = game_state.get_alive_players()
        print("\n存活玩家:")
        for p in alive:
            user_tag = " (你)" if p.is_user else ""
            print(f"  {p.id}. {p.name}{user_tag}")

    @staticmethod
    def show_death_info(game_state: GameState) -> None:
        """显示死亡信息"""
        if not game_state.dead_players:
            print("\n昨晚无玩家死亡")
            return

        print("\n昨晚死亡的是:")
        for p in game_state.dead_players[-1:]:  # 只显示昨晚的
            print(f"  - {p.name} ({p.role.value})")

    @staticmethod
    def get_menu_choice(options: List[str], prompt: str = "请选择:") -> int:
        """获取菜单选择"""
        print(f"\n{prompt}")
        for i, opt in enumerate(options, 1):
            print(f"  {i}. {opt}")

        while True:
            try:
                choice = int(input("\n请输入选项编号: "))
                if 1 <= choice <= len(options):
                    return choice
                print("无效选择，请重试")
            except ValueError:
                print("请输入有效的数字")

    @staticmethod
    def get_player_choice(
        players: List[Player],
        prompt: str = "请选择玩家:"
    ) -> Optional[int]:
        """获取玩家选择"""
        print(f"\n{prompt}")
        for p in players:
            print(f"  {p.id}. {p.name}")

        while True:
            try:
                choice = int(input("\n请输入玩家编号: "))
                if any(p.id == choice for p in players):
                    return choice
                print("无效选择，请重试")
            except ValueError:
                print("请输入有效的数字")

    @staticmethod
    def get_text_input(prompt: str) -> str:
        """获取文本输入"""
        print(f"\n{prompt}")
        return input("请输入: ")

    @staticmethod
    def show_speech(player: Player, speech: str) -> None:
        """显示发言"""
        user_tag = " (你)" if player.is_user else ""
        print(f"\n[{player.name}]{user_tag}: {speech}")

    @staticmethod
    def show_votes(game_state: GameState) -> None:
        """显示投票结果"""
        print("\n投票结果:")
        alive = game_state.get_alive_players()
        for p in alive:
            votes = game_state.votes.get(p.id, 0)
            print(f"  {p.name}: {votes} 票")

    @staticmethod
    def show_winner(winner: str) -> None:
        """显示获胜者"""
        print(f"\n{'*'*50}")
        print(f"  游戏结束！{winner} 阵营获胜！")
        print(f"{'*'*50}")

    @staticmethod
    def show_role_info(player: Player) -> None:
        """显示角色信息"""
        print(f"\n你的角色是: {player.role.value}")
        print(f"你的阵营是: {'狼人' if player.is_werewolf else '好人'}")

    @staticmethod
    def show_werewolf_team(werewolves: List[Player], current: Player) -> None:
        """显示狼人队友信息"""
        print("\n你的狼人队友是:")
        for w in werewolves:
            if w.id != current.id:
                print(f"  - {w.name} ({w.role.value})")