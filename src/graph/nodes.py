from typing import Dict, Any, Optional
import logging

from src.game_state import GameState
from src.player import Player
from src.role import Phase, NightActionPhase, DayActionPhase, Role
from src.logging_config import get_logger

# 创建模块日志器
logger = get_logger(__name__)

# 定义游戏状态字典类型
GameContext = Dict[str, Any]

def init_game(state: GameContext) -> GameContext:
    """初始化游戏"""
    logger.info("=" * 50)
    logger.info("开始初始化游戏")
    logger.info("=" * 50)

    game_state = state["game_state"]
    game_state.day_number = 1
    game_state.phase = Phase.NIGHT
    game_state.night_phase = NightActionPhase.WEREWOLF

    logger.info(f"游戏初始化完成: 第 {game_state.day_number} 天, {game_state.phase.value} 阶段")
    logger.debug(f"玩家列表: {[p.name for p in game_state.players]}")

    print(f"\n=== 第 {game_state.day_number} 天晚上 ===")
    return state

def werewolf_action(state: GameContext) -> GameContext:
    """狼人行动阶段"""
    logger.info(">>> 进入狼人行动阶段")
    from src.ui.console import ConsoleInterface

    game_state = state["game_state"]
    # 如果是新一轮夜间，显示天数
    if game_state.phase == Phase.NIGHT and game_state.night_phase == NightActionPhase.WEREWOLF:
        logger.debug(f"第 {game_state.day_number} 天晚上 - 狼人阶段")
        print(f"\n=== 第 {game_state.day_number} 天晚上 ===")
    print("\n--- 狼人行动阶段 ---")

    # 获取所有狼人玩家
    werewolves = game_state.get_werewolves()
    alive_werewolves = [w for w in werewolves if w.is_alive]

    if not alive_werewolves:
        return state

    # 获取可选的击杀目标（排除狼人自己）
    alive_non_werewolves = [p for p in game_state.get_alive_players() if not p.is_werewolf]

    if not alive_non_werewolves:
        return state

    # 让每只狼人选择击杀目标（狼人团队协商，选第一个）
    killer = alive_werewolves[0]
    target_id = None

    if killer.is_user:
        # 用户选择击杀目标
        print(f"你是狼人，请选择击杀目标:")
        target_id = ConsoleInterface.get_player_choice(
            alive_non_werewolves,
            "请选择击杀目标:"
        )
    else:
        # AI 选择击杀目标
        print(f"狼人 [{killer.name}] 正在思考击杀目标...")
        # 构建选项
        options = [str(p.id) for p in alive_non_werewolves]
        handler = get_role_handler(killer)
        decision_context = handler.get_night_action_prompt(game_state)

        if _llm_client:
            try:
                decision = _llm_client.generate_decision(
                    decision_context=decision_context,
                    options=options,
                    decision_type="wolf_kill"
                )
                # 解析决策
                for p in alive_non_werewolves:
                    if str(p.id) in decision:
                        target_id = p.id
                        break
            except Exception as e:
                print(f"AI 决策失败，使用随机选择")
        if target_id is None:
            target_id = random.choice(alive_non_werewolves).id

    if target_id:
        game_state.wolf_kill_target = target_id
        target = game_state.get_player(target_id)
        print(f"狼人选择击杀 [{target.name}]")
        logger.info(f"狼人行动结束: 击杀目标 = {target.name} (id={target_id})")
    else:
        logger.info("狼人行动结束: 无击杀目标")

    return state

def seer_action(state: GameContext) -> GameContext:
    """预言家行动阶段"""
    logger.info(">>> 进入预言家查验阶段")
    from src.ui.console import ConsoleInterface

    game_state = state["game_state"]
    game_state.night_phase = NightActionPhase.SEER
    print("\n--- 预言家查验阶段 ---")

    # 获取预言家
    seer = game_state.get_player_by_role(Role.SEER)
    if not seer or not seer.is_alive:
        logger.info("预言家行动结束: 预言家已死亡")
        return state

    # 获取可选的查验目标（排除自己）
    alive_others = [p for p in game_state.get_alive_players() if p.id != seer.id]
    if not alive_others:
        return state

    target_id = None

    if seer.is_user:
        # 用户选择查验目标
        print(f"你是预言家，请选择查验目标:")
        target_id = ConsoleInterface.get_player_choice(
            alive_others,
            "请选择要查验的玩家:"
        )
    else:
        # AI 选择查验目标
        print(f"预言家 [{seer.name}] 正在思考查验对象...")
        options = [str(p.id) for p in alive_others]
        handler = get_role_handler(seer)
        decision_context = handler.get_night_action_prompt(game_state)

        if _llm_client:
            try:
                decision = _llm_client.generate_decision(
                    decision_context=decision_context,
                    options=options,
                    decision_type="seer_check"
                )
                for p in alive_others:
                    if str(p.id) in decision:
                        target_id = p.id
                        break
            except Exception as e:
                print(f"AI 决策失败，使用随机选择")
        if target_id is None:
            target_id = random.choice(alive_others).id

    if target_id:
        target = game_state.get_player(target_id)
        is_werewolf = target.is_werewolf
        result = "狼人" if is_werewolf else "好人"
        print(f"查验结果：[{target.name}] 是 {result}")
        logger.info(f"预言家行动结束: 查验 {target.name}, 结果={result}")
        game_state.seer_check_result = {
            "target_id": target_id,
            "target_name": target.name,
            "is_werewolf": is_werewolf
        }

    return state

def witch_action(state: GameContext) -> GameContext:
    """女巫行动阶段"""
    logger.info(">>> 进入女巫行动阶段")
    from src.ui.console import ConsoleInterface

    game_state = state["game_state"]
    game_state.night_phase = NightActionPhase.WITCH
    print("\n--- 女巫行动阶段 ---")

    # 获取女巫
    witch = game_state.get_player_by_role(Role.WITCH)
    if not witch or not witch.is_alive:
        logger.info("女巫行动结束: 女巫已死亡")
        return state

    # 显示被杀信息
    if game_state.wolf_kill_target:
        killed_player = game_state.get_player(game_state.wolf_kill_target)
        if killed_player:
            print(f"今晚被杀的是 [{killed_player.name}]")
    else:
        print("今晚无玩家被杀")

    # 女巫决定是否使用解药
    # 注意：女巫每晚只能使用一种药，不能同时使用两种药
    use_save = False
    if not game_state.witch_save_used and game_state.wolf_kill_target:
        # 有玩家被杀且解药未使用
        if witch.is_user:
            print(f" [{killed_player.name}] 被杀，是否使用解药救活?")
            choice = ConsoleInterface.get_menu_choice(["使用解药", "不使用解药"], "请选择:")
            use_save = (choice == 1)
        else:
            # AI 决策：通常救队友或高价值角色
            print(f"女巫 [{witch.name}] 正在思考是否使用解药...")
            use_save = True  # 默认使用解药

        if use_save:
            game_state.witch_save_used = True
            # 解药救活被杀玩家
            killed = game_state.get_player(game_state.wolf_kill_target)
            print(f"女巫使用了解药，[{killed.name}] 被救活")
            # 取消击杀目标
            game_state.wolf_kill_target = None
            logger.info(f"女巫使用解药救活 {killed.name}")

    # 女巫决定是否使用毒药（前提：没有使用解药）
    # 女巫每晚只能使用一种药
    use_poison = False
    if not game_state.witch_poison_used and not use_save:
        # 可以使用毒药
        alive_others = [p for p in game_state.get_alive_players() if p.id != witch.id]
        if alive_others:
            if witch.is_user:
                print("是否使用毒药?")
                choice = ConsoleInterface.get_menu_choice(["使用毒药", "不使用毒药"], "请选择:")
                use_poison = (choice == 1)
            else:
                # AI 决策：随机决定是否使用毒药，60%概率使用
                print(f"女巫 [{witch.name}] 正在思考是否使用毒药...")
                use_poison = random.random() < 0.6

            if use_poison:
                if witch.is_user:
                    target_id = ConsoleInterface.get_player_choice(
                        alive_others,
                        "请选择要毒杀的目标:"
                    )
                else:
                    # AI 选择毒杀目标
                    target = random.choice(alive_others)
                    target_id = target.id
                    print(f"女巫使用毒药毒杀了 [{target.name}]")

                game_state.witch_poison_used = True
                game_state.witch_poison_target = target_id
    else:
        print("女巫的毒药已经使用过了")

    return state

def hunter_night_action(state: GameContext) -> GameContext:
    """猎人夜间射击阶段（条件触发）"""
    from src.ui.console import ConsoleInterface

    game_state = state["game_state"]
    print("\n--- 猎人夜间射击阶段 ---")

    # 检查猎人是否被杀且可以射击
    hunter = game_state.get_player_by_role(Role.HUNTER)
    if not hunter:
        return state

    if not hunter.is_alive and game_state.hunter_can_shoot:
        print(f"猎人 [{hunter.name}] 被杀，选择射击目标...")
        alive = game_state.get_alive_players()
        targets = [p for p in alive if p.id != hunter.id]

        if targets:
            if hunter.is_user:
                target_id = ConsoleInterface.get_player_choice(
                    targets,
                    "你是猎人，请选择射击目标:"
                )
            else:
                # AI 猎人选择目标
                print(f"猎人 [{hunter.name}] 正在选择射击目标...")
                target = random.choice(targets)
                target_id = target.id

            if target_id:
                target = game_state.get_player(target_id)
                game_state.hunter_shoot_target = target_id
                print(f"猎人射击了 [{target.name}]")
                game_state.kill_player(target_id)  # 标记目标玩家死亡
    elif not hunter.is_alive and not game_state.hunter_can_shoot:
        print(f"猎人 [{hunter.name}] 被毒杀，无法射击")

    # 重置猎人状态
    game_state.hunter_killed_by_wolf = False
    game_state.hunter_killed_by_poison = False
    return state

def night_settlement(state: GameContext) -> GameContext:
    """夜间结算"""
    logger.info(">>> 进入夜间结算阶段")
    game_state = state["game_state"]
    print("\n--- 夜间结算 ---")

    # 收集夜间死亡信息
    killed_players = []

    # 狼人击杀
    if game_state.wolf_kill_target:
        killed_player = game_state.get_player(game_state.wolf_kill_target)
        if killed_player:
            killed_players.append(killed_player)
            logger.debug(f"狼人击杀目标: {killed_player.name}")
            # 检查是否是猎人
            if killed_player.role == Role.HUNTER:
                game_state.hunter_killed_by_wolf = True

    # 女巫毒杀
    if game_state.witch_poison_target:
        poisoned_player = game_state.get_player(game_state.witch_poison_target)
        if poisoned_player:
            killed_players.append(poisoned_player)
            logger.debug(f"女巫毒杀目标: {poisoned_player.name}")
            # 检查是否是猎人被毒杀
            if poisoned_player.role == Role.HUNTER:
                game_state.hunter_killed_by_poison = True
                game_state.hunter_can_shoot = False  # 猎人被毒杀无法射击

    # 执行死亡
    for player in killed_players:
        print(f"[{player.name}] 死亡")
        logger.info(f"夜间死亡: {player.name} ({player.role.value})")
        game_state.kill_player(player.id)

    logger.info(f"夜间结算完成: 共 {len(killed_players)} 人死亡")
    return state

def day_phase_start(state: GameContext) -> GameContext:
    """白天阶段开始"""
    logger.info(f">>> 进入第 {state['game_state'].day_number} 天白天阶段")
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

    # 显示昨夜死亡信息
    if game_state.dead_players:
        # 获取本轮新死亡的玩家
        recent_deaths = game_state.dead_players[-3:]  # 显示最近3个
        for player in recent_deaths:
            if player.is_alive is False:  # 已死亡的玩家
                print(f"[{player.name}] ({player.role.value}) 死亡")

    return state

def voting_phase(state: GameContext) -> GameContext:
    """投票阶段"""
    logger.info(">>> 进入投票阶段")
    from src.ui.console import ConsoleInterface

    game_state = state["game_state"]
    game_state.day_phase = DayActionPhase.VOTING
    print("\n--- 投票阶段 ---")

    # 清空上一轮投票
    game_state.votes = {}

    # 获取存活玩家
    alive_players = game_state.get_alive_players()
    logger.debug(f"存活玩家: {[p.name for p in alive_players]}")

    if len(alive_players) <= 1:
        print("存活玩家不足，无法投票")
        return state

    # 让每个存活玩家投票
    for player in alive_players:
        # 排除自己不能投自己
        voting_targets = [p for p in alive_players if p.id != player.id]

        if not voting_targets:
            continue

        if player.is_user:
            print(f"\n请选择你要投票的玩家:")
            target_id = ConsoleInterface.get_player_choice(
                voting_targets,
                "请选择要投的玩家:"
            )
        else:
            # AI 玩家投票
            print(f"\n[{player.name}] 正在思考投票...")
            # 构建投票选项
            options = [str(p.id) for p in voting_targets]
            handler = get_role_handler(player)
            decision_context = f"你是 {player.name}，{player.role.value}。请投票放逐一名玩家。"

            target_id = None
            if _llm_client:
                try:
                    decision = _llm_client.generate_decision(
                        decision_context=decision_context,
                        options=options,
                        decision_type="vote"
                    )
                    for p in voting_targets:
                        if str(p.id) in decision:
                            target_id = p.id
                            break
                except Exception as e:
                    print(f"AI 投票失败，使用随机选择")
            if target_id is None:
                target_id = random.choice(voting_targets).id

        # 记录投票
        if target_id:
            game_state.votes[target_id] = game_state.votes.get(target_id, 0) + 1
            target = game_state.get_player(target_id)
            print(f"[{player.name}] 投了 [{target.name}]")

    # 显示投票结果
    ConsoleInterface.show_votes(game_state)

    return state

def elimination(state: GameContext) -> GameContext:
    """放逐结算"""
    logger.info(">>> 进入放逐结算阶段")
    game_state = state["game_state"]
    game_state.day_phase = DayActionPhase.ELIMINATION
    print("\n--- 放逐结算 ---")

    # 统计票数
    vote_counts = game_state.votes.copy() if game_state.votes else {}

    logger.debug(f"投票统计: {vote_counts}")

    if not vote_counts:
        print("本轮无投票")
        return state

    # 找出最高票数
    max_votes = max(vote_counts.values()) if vote_counts else 0

    # 找出所有获得最高票数的玩家
    tied_players = [pid for pid, votes in vote_counts.items() if votes == max_votes]

    # 处理平票情况
    eliminated_id = None
    if len(tied_players) > 1:
        print(f"平票！最高票数: {max_votes}，平票玩家: {len(tied_players)}人")
        logger.info(f"平票: {len(tied_players)} 人各 {max_votes} 票，随机选择")
        # 随机选择
        import random
        eliminated_id = random.choice(tied_players)
        print(f"随机选择: [{game_state.get_player(eliminated_id).name}] 被放逐")
    elif len(tied_players) == 1:
        eliminated_id = tied_players[0]
        eliminated_player = game_state.get_player(eliminated_id)
        print(f"[{eliminated_player.name}] 获得 {max_votes} 票，被放逐")

    # 执行放逐
    if eliminated_id:
        eliminated = game_state.get_player(eliminated_id)
        logger.info(f"放逐结算: {eliminated.name} ({eliminated.role.value}) 被放逐")
        game_state.kill_player(eliminated_id)

        # 检查是否是猎人被投出
        if eliminated.role == Role.HUNTER:
            game_state.hunter_voted_out = True

    # 清空投票记录
    game_state.votes = {}

    return state

def hunter_day_action(state: GameContext) -> GameContext:
    """猎人白天射击（条件触发）"""
    from src.ui.console import ConsoleInterface

    game_state = state["game_state"]
    print("\n--- 猎人白天射击阶段 ---")

    # 检查猎人是否被投出
    hunter = game_state.get_player_by_role(Role.HUNTER)
    if not hunter:
        return state

    if not hunter.is_alive and game_state.hunter_voted_out:
        print(f"猎人 [{hunter.name}] 被投出，选择射击目标...")
        alive = game_state.get_alive_players()
        targets = [p for p in alive if p.id != hunter.id]

        if targets:
            if hunter.is_user:
                target_id = ConsoleInterface.get_player_choice(
                    targets,
                    "你是猎人，请选择射击目标:"
                )
            else:
                # AI 猎人选择目标
                print(f"猎人 [{hunter.name}] 正在选择射击目标...")
                target = random.choice(targets)
                target_id = target.id

            if target_id:
                target = game_state.get_player(target_id)
                game_state.hunter_shoot_target = target_id
                print(f"猎人射击了 [{target.name}]")
                game_state.kill_player(target_id)  # 标记目标玩家死亡

    # 重置猎人状态
    game_state.hunter_voted_out = False
    return state

def check_win(state: GameContext) -> GameContext:
    """检查胜利条件"""
    logger.info(">>> 检查胜利条件")
    game_state = state["game_state"]
    winner = game_state.check_win_condition()

    # 记录当前存活状态
    alive_players = game_state.get_alive_players()
    werewolves = [p for p in alive_players if p.is_werewolf]
    goods = [p for p in alive_players if not p.is_werewolf]
    logger.debug(f"存活: 狼人={len(werewolves)}, 好人={len(goods)}")

    if winner:
        game_state.winner = winner
        game_state.game_over = True
        print(f"\n游戏结束！{winner.value}阵营获胜！")
        logger.info(f"===== 游戏结束: {winner.value} 阵营获胜 =====")
    else:
        # 进入下一夜
        logger.info(f"第 {game_state.day_number} 天结束，进入第 {game_state.day_number + 1} 天")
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