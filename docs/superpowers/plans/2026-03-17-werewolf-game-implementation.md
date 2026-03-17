# AI 狼人杀游戏实现计划

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 使用 LangChain + LangGraph 实现 AI 狼人杀游戏控制台版本，用户与 5 个 AI 角色进行社交推理游戏

**Architecture:** 状态机模式 + LangGraph 编排游戏流程 + LLM 驱动 AI 角色决策

**Tech Stack:** Python, LangChain, LangGraph, DashScope (deepseek-v3.2), Python 内置 control tables

---

## 文件结构

```
werewolf-game/
├── src/
│   ├── __init__.py
│   ├── main.py                    # 游戏入口
│   ├── game_state.py              # 游戏状态管理
│   ├── player.py                  # 玩家类定义
│   ├── role.py                    # 角色枚举和常量
│   ├── roles/
│   │   ├── __init__.py
│   │   ├── base.py                # 角色基类
│   │   ├── werewolf.py            # 狼人处理器
│   │   ├── seer.py                # 预言家处理器
│   │   ├── witch.py               # 女巫处理器
│   │   ├── hunter.py              # 猎人处理器
│   │   └── villager.py            # 平民处理器
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── personality.py         # AI 性格系统
│   │   └── llm_client.py          # LLM 客户端封装
│   ├── graph/
│   │   ├── __init__.py
│   │   ├── nodes.py               # LangGraph 节点定义
│   │   └── game_graph.py          # 游戏状态图定义
│   └── ui/
│       ├── __init__.py
│       └── console.py             # 控制台交互
├── tests/
│   ├── __init__.py
│   ├── test_game_state.py
│   ├── test_player.py
│   ├── test_roles/
│   │   ├── __init__.py
│   │   ├── test_werewolf.py
│   │   ├── test_seer.py
│   │   ├── test_witch.py
│   │   └── test_hunter.py
│   ├── test_ai/
│   │   ├── __init__.py
│   │   └── test_personality.py
│   └── test_graph/
│       ├── __init__.py
│       └── test_game_graph.py
├── pyproject.toml
└── .env.example
```

---

## Chunk 1: 基础数据结构和状态管理

### Task 1: 角色枚举和常量定义

**Files:**
- Create: `src/role.py`
- Test: `tests/test_role.py`

- [ ] **Step 1: 创建角色枚举和常量**

```python
from enum import Enum
from dataclasses import dataclass
from typing import Optional

class Role(Enum):
    """游戏角色枚举"""
    WEREWOLF = "werewolf"
    SEER = "seer"
    WITCH = "witch"
    HUNTER = "hunter"
    VILLAGER = "villager"

class Alignment(Enum):
    """阵营枚举"""
    WOLF = "wolf"
    GOOD = "good"

class Phase(Enum):
    """游戏阶段枚举"""
    NIGHT = "night"
    DAY = "day"
    END = "end"

class NightActionPhase(Enum):
    """夜间行动阶段"""
    WEREWOLF = "werewolf"
    SEER = "seer"
    WITCH = "witch"
    HUNTER = "hunter"

class DayActionPhase(Enum):
    """白天行动阶段"""
    DEATH_ANNOUNCEMENT = "death_announcement"
    SPEECH = "speech"
    VOTING = "voting"
    ELIMINATION = "elimination"

# 玩家配置常量
TOTAL_PLAYERS = 6
WOLF_COUNT = 2
GOOD_COUNT = 4
```

- [ ] **Step 2: 创建测试文件**

```python
# tests/test_role.py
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
```

- [ ] **Step 3: 运行测试验证**

Run: `pytest tests/test_role.py -v`
Expected: PASS

- [ ] **Step 4: 提交**

```bash
git add src/role.py tests/test_role.py
git commit -m "feat: add role enums and constants"
```

---

### Task 2: 玩家类定义

**Files:**
- Create: `src/player.py`
- Test: `tests/test_player.py`

- [ ] **Step 1: 创建玩家数据类**

```python
from dataclasses import dataclass, field
from typing import Optional, List
from src.role import Role, Alignment

@dataclass
class Player:
    """玩家数据类"""
    id: int
    name: str
    role: Role
    is_alive: bool = True
    is_user: bool = False
    alignment: Alignment = None  # 由 role 决定
    night_action_result: Optional[dict] = None  # 夜间行动结果
    speech_history: List[str] = field(default_factory=list)  # 发言历史
    vote_history: List[int] = field(default_factory=list)  # 投票历史

    def __post_init__(self):
        # 根据角色自动确定阵营
        if self.alignment is None:
            self.alignment = Alignment.WOLF if self.role == Role.WEREWOLF else Alignment.GOOD

    @property
    def is_werewolf(self) -> bool:
        return self.role == Role.WEREWOLF

    @property
    def is_good(self) -> bool:
        return self.alignment == Alignment.GOOD
```

- [ ] **Step 2: 创建测试文件**

```python
# tests/test_player.py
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
```

- [ ] **Step 3: 运行测试验证**

Run: `pytest tests/test_player.py -v`
Expected: PASS

- [ ] **Step 4: 提交**

```bash
git add src/player.py tests/test_player.py
git commit -m "feat: add Player class"
```

---

### Task 3: 游戏状态管理

**Files:**
- Create: `src/game_state.py`
- Test: `tests/test_game_state.py`

- [ ] **Step 1: 创建游戏状态类**

```python
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from src.player import Player
from src.role import Role, Phase, NightActionPhase, DayActionPhase, Alignment
import random

@dataclass
class GameState:
    """游戏状态管理类"""
    players: List[Player] = field(default_factory=list)
    phase: Phase = Phase.DAY  # 当前阶段
    night_phase: NightActionPhase = NightActionPhase.WEREWOLF  # 夜间子阶段
    day_phase: DayActionPhase = DayActionPhase.DEATH_ANNOUNCEMENT  # 白天子阶段
    day_number: int = 0  # 第几天
    dead_players: List[Player] = field(default_factory=list)

    # 夜间行动记录
    wolf_kill_target: Optional[int] = None  # 狼人击杀目标
    seer_check_result: Optional[Dict[str, Any]] = None  # 预言家查验结果
    witch_save_used: bool = False  # 女巫解药是否已使用
    witch_poison_used: bool = False  # 女巫毒药是否已使用
    witch_poison_target: Optional[int] = None  # 女巫毒杀目标
    hunter_shoot_target: Optional[int] = None  # 猎人射击目标

    # 发言记录
    all_speeches: List[Dict[str, str]] = field(default_factory=list)

    # 投票记录
    votes: Dict[int, int] = field(default_factory=dict)  # {target_id: vote_count}

    # 狼人信息
    werewolves: List[Player] = field(default_factory=list)

    # 游戏结果
    winner: Optional[Alignment] = None
    game_over: bool = False

    def get_player(self, player_id: int) -> Optional[Player]:
        """根据 ID 获取玩家"""
        for p in self.players:
            if p.id == player_id:
                return p
        return None

    def get_alive_players(self) -> List[Player]:
        """获取存活玩家列表"""
        return [p for p in self.players if p.is_alive]

    def get_werewolves(self) -> List[Player]:
        """获取狼人列表"""
        return [p for p in self.players if p.role == Role.WEREWOLF]

    def get_good_players(self) -> List[Player]:
        """获取好人列表"""
        return [p for p in self.players if p.is_good]

    def assign_roles(self, user_role: Optional[Role] = None) -> None:
        """分配角色"""
        roles = [Role.WEREWOLF] * 2 + [Role.SEER, Role.WITCH, Role.HUNTER, Role.VILLAGER]
        random.shuffle(roles)

        names = ["Alice", "Bob", "Charlie", "David", "Eve", "Frank"]
        random.shuffle(names)

        for i in range(6):
            role = roles[i]
            is_user = (user_role is not None and role == user_role)
            player = Player(id=i+1, name=names[i], role=role, is_user=is_user)
            self.players.append(player)

        # 设置狼人列表
        self.werewolves = self.get_werewolves()

    def check_win_condition(self) -> Optional[Alignment]:
        """检查胜利条件"""
        alive = self.get_alive_players()
        wolves = [p for p in alive if p.is_werewolf]
        goods = [p for p in alive if p.is_good]

        if len(wolves) == 0:
            return Alignment.GOOD
        if len(wolves) >= len(goods):
            return Alignment.WOLF
        return None

    def kill_player(self, player_id: int) -> None:
        """杀死玩家"""
        player = self.get_player(player_id)
        if player:
            player.is_alive = False
            self.dead_players.append(player)
```

- [ ] **Step 2: 创建测试文件**

```python
# tests/test_game_state.py
import pytest
from src.game_state import GameState
from src.role import Role, Alignment, Phase

def test_game_state_creation():
    state = GameState()
    assert len(state.players) == 0
    assert state.phase == Phase.DAY
    assert state.day_number == 0

def test_assign_roles():
    state = GameState()
    state.assign_roles(user_role=Role.VILLAGER)
    assert len(state.players) == 6
    # 检查角色分配
    roles = [p.role for p in state.players]
    assert roles.count(Role.WEREWOLF) == 2
    assert roles.count(Role.SEER) == 1
    assert roles.count(Role.WITCH) == 1
    assert roles.count(Role.HUNTER) == 1
    assert roles.count(Role.VILLAGER) == 1

def test_get_alive_players():
    state = GameState()
    state.assign_roles()
    alive = state.get_alive_players()
    assert len(alive) == 6
    # 杀死一个玩家
    state.kill_player(1)
    assert len(state.get_alive_players()) == 5

def test_check_win_condition_good_wins():
    state = GameState()
    state.assign_roles()
    # 杀死所有狼人
    for p in state.get_werewolves():
        state.kill_player(p.id)
    winner = state.check_win_condition()
    assert winner == Alignment.GOOD

def test_check_win_condition_wolf_wins():
    state = GameState()
    state.assign_roles()
    # 杀死足够多的好人 (2 狼人 vs 1 好人)
    goods = state.get_good_players()
    for p in goods[:3]:  # 杀死3个好人
        state.kill_player(p.id)
    winner = state.check_win_condition()
    assert winner == Alignment.WOLF
```

- [ ] **Step 3: 运行测试验证**

Run: `pytest tests/test_game_state.py -v`
Expected: PASS

- [ ] **Step 4: 提交**

```bash
git add src/game_state.py tests/test_game_state.py
git commit -m "feat: add GameState class"
```

---

## Chunk 2: 角色处理器实现

### Task 4: 角色基类和各角色处理器

**Files:**
- Create: `src/roles/base.py`
- Create: `src/roles/werewolf.py`
- Create: `src/roles/seer.py`
- Create: `src/roles/witch.py`
- Create: `src/roles/hunter.py`
- Create: `src/roles/villager.py`  # 新增平民处理器
- Create: `src/roles/__init__.py`
- Test: `tests/test_roles/test_werewolf.py`, etc.

- [ ] **Step 1: 创建角色基类**

```python
# src/roles/base.py
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from src.game_state import GameState
from src.player import Player

class RoleHandler(ABC):
    """角色处理器基类"""

    def __init__(self, player: Player):
        self.player = player

    @abstractmethod
    def get_night_action_prompt(self, game_state: GameState) -> str:
        """获取夜间行动提示"""
        pass

    @abstractmethod
    def process_night_action(self, game_state: GameState, target_id: Optional[int]) -> Dict[str, Any]:
        """处理夜间行动"""
        pass

    @abstractmethod
    def get_speech_prompt(self, game_state: GameState) -> str:
        """获取发言提示"""
        pass

    def can_use_ability(self, game_state: GameState) -> bool:
        """检查是否可以使用能力"""
        return self.player.is_alive

    def get_team_info(self, game_state: GameState) -> Optional[str]:
        """获取团队信息（如狼人知道队友）"""
        return None
```

- [ ] **Step 2: 创建狼人处理器**

```python
# src/roles/werewolf.py
from typing import Optional, Dict, Any
from src.roles.base import RoleHandler
from src.game_state import GameState
from src.player import Player

class WerewolfHandler(RoleHandler):
    """狼人处理器"""

    def get_night_action_prompt(self, game_state: GameState) -> str:
        """狼人选择击杀目标"""
        alive = game_state.get_alive_players()
        # 排除自己
        targets = [p for p in alive if p.id != self.player.id]
        target_list = "\n".join([f"{p.id}. {p.name}" for p in targets])
        # 获取队友名称列表
        teammates = [p.name for p in game_state.werewolves if p.id != self.player.id]
        teammate_str = ", ".join(teammates) if teammates else "无"
        return f"""你是狼人，今晚需要选择击杀一名玩家。
你的队友是: {teammate_str}
存活玩家:
{target_list}

请选择要击杀的玩家编号:"""

    def process_night_action(self, game_state: GameState, target_id: Optional[int]) -> Dict[str, Any]:
        """处理狼人夜间击杀"""
        # 如果有多个狼人，需要协商
        if target_id:
            game_state.wolf_kill_target = target_id
        return {"action": "kill", "target": target_id}

    def get_selection_prompt(self, game_state: GameState) -> str:
        """狼人协商击杀目标时的提示"""
        return self.get_night_action_prompt(game_state)

    def get_speech_prompt(self, game_state: GameState) -> str:
        """狼人发言（需要伪装成好人）"""
        return f"""你是 {self.player.name}，扮演一个好人角色。
你的真实身份是狼人，但你需要伪装成好人。
你必须让你的发言听起来像好人，不要暴露自己的身份。

发言历史:
{self._format_speech_history(game_state)}

请发表你的发言:"""

    def _format_speech_history(self, game_state: GameState) -> str:
        """格式化发言历史"""
        if not game_state.all_speeches:
            return "暂无发言历史"
        return "\n".join([f"{s['player_name']}: {s['speech']}" for s in game_state.all_speeches[-10:]])
```

- [ ] **Step 3: 创建预言家处理器**

```python
# src/roles/seer.py
from typing import Optional, Dict, Any
from src.roles.base import RoleHandler
from src.game_state import GameState
from src.player import Player
from src.role import Alignment

class SeerHandler(RoleHandler):
    """预言家处理器"""

    def get_night_action_prompt(self, game_state: GameState) -> str:
        """预言家选择查验目标"""
        alive = game_state.get_alive_players()
        # 排除自己
        targets = [p for p in alive if p.id != self.player.id]
        target_list = "\n".join([f"{p.id}. {p.name}" for p in targets])
        return f"""你是预言家，每晚可以查验一名玩家的身份（好人或狼人）。
存活玩家:
{target_list}

请选择要查验的玩家编号:"""

    def process_night_action(self, game_state: GameState, target_id: Optional[int]) -> Dict[str, Any]:
        """处理预言家查验"""
        if target_id:
            target = game_state.get_player(target_id)
            if target:
                result = "好人" if target.alignment == Alignment.GOOD else "狼人"
                game_state.seer_check_result = {
                    "player_id": target_id,
                    "player_name": target.name,
                    "result": result,
                    "is_wolf": target.is_werewolf
                }
                return {"action": "check", "target": target_id, "result": result}
        return {"action": "check", "target": None, "result": None}

    def get_speech_prompt(self, game_state: GameState) -> str:
        """预言家发言"""
        check_info = ""
        if game_state.seer_check_result:
            result = game_state.seer_check_result
            check_info = f"\n\n你昨晚查验了 {result['player_name']}，他是【{result['result']}】"

        return f"""你是 {self.player.name}，预言家。
你的能力是每晚可以查验一名玩家的身份。
{check_info}

发言历史:
{self._format_speech_history(game_state)}

请发表你的发言:"""

    def _format_speech_history(self, game_state: GameState) -> str:
        if not game_state.all_speeches:
            return "暂无发言历史"
        return "\n".join([f"{s['player_name']}: {s['speech']}" for s in game_state.all_speeches[-10:]])
```

- [ ] **Step 4: 创建女巫处理器**

```python
# src/roles/witch.py
from typing import Optional, Dict, Any
from src.roles.base import RoleHandler
from src.game_state import GameState
from src.player import Player

class WitchHandler(RoleHandler):
    """女巫处理器"""

    def get_night_action_prompt(self, game_state: GameState) -> str:
        """女巫选择行动"""
        # 获取被杀玩家信息
        killed_info = "无"
        if game_state.wolf_kill_target:
            killed_player = game_state.get_player(game_state.wolf_kill_target)
            if killed_player:
                killed_info = f"{killed_player.name} (玩家 {killed_player.id})"

        alive = game_state.get_alive_players()
        targets = [p for p in alive if p.id != self.player.id]
        target_list = "\n".join([f"{p.id}. {p.name}" for p in targets])

        save_option = "1. 使用解药救活被杀玩家" if not game_state.witch_save_used else "1. 使用解药（已使用）"
        poison_option = "2. 使用毒药毒杀一名玩家" if not game_state.witch_poison_used else "2. 使用毒药（已使用）"
        skip_option = "3. 不使用任何药物"

        return f"""你是女巫，你有一瓶解药和一瓶毒药。
今晚被杀的是: {killed_info}

解药状态: {"未使用" if not game_state.witch_save_used else "已使用"}
毒药状态: {"未使用" if not game_state.witch_poison_used else "已使用"}

请选择你的行动:
{save_option}
{poison_option}
{skip_option}

{'可毒杀玩家列表:' if not game_state.witch_poison_used else ''}
{target_list if not game_state.witch_poison_used else ''}

请输入行动编号（1/2/3）:
如果选择毒杀，请同时输入毒杀目标编号:"""

    def process_night_action(self, game_state: GameState, action: str, target_id: Optional[int] = None) -> Dict[str, Any]:
        """处理女巫行动"""
        result = {"action": None}

        if action == "1" and not game_state.witch_save_used:
            # 使用解药
            game_state.witch_save_used = True
            result = {"action": "save", "target": game_state.wolf_kill_target}
        elif action == "2" and not game_state.witch_poison_used and target_id:
            # 使用毒药
            game_state.witch_poison_used = True
            game_state.witch_poison_target = target_id
            result = {"action": "poison", "target": target_id}

        return result

    def can_use_ability(self, game_state: GameState) -> bool:
        """检查女巫是否还有药可用"""
        return (not game_state.witch_save_used or not game_state.witch_poison_used) and self.player.is_alive

    def get_speech_prompt(self, game_state: GameState) -> str:
        """女巫发言"""
        ability_info = ""
        if not game_state.witch_save_used:
            ability_info += "你还有解药；"
        if not game_state.witch_poison_used:
            ability_info += "你还有毒药；"

        return f"""你是 {self.player.name}，女巫。
你的能力是可以使用解药和毒药。
{ability_info if ability_info else "你已经用完了所有药"}

发言历史:
{self._format_speech_history(game_state)}

请发表你的发言:"""

    def _format_speech_history(self, game_state: GameState) -> str:
        if not game_state.all_speeches:
            return "暂无发言历史"
        return "\n".join([f"{s['player_name']}: {s['speech']}" for s in game_state.all_speeches[-10:]])
```

- [ ] **Step 5: 创建猎人处理器**

```python
# src/roles/hunter.py
from typing import Optional, Dict, Any
from src.roles.base import RoleHandler
from src.game_state import GameState
from src.player import Player

class HunterHandler(RoleHandler):
    """猎人处理器"""

    def __init__(self, player: Player):
        super().__init__(player)
        self.can_shoot = True  # 猎人是否还能射击

    def get_shoot_prompt(self, game_state: GameState, is_poisoned: bool = False) -> str:
        """猎人选择射击目标"""
        if is_poisoned:
            return "你被女巫毒杀，无法发动技能。请输入任意键继续。"

        alive = game_state.get_alive_players()
        targets = [p for p in alive if p.id != self.player.id]
        target_list = "\n".join([f"{p.id}. {p.name}" for p in targets])

        return f"""你是猎人，被杀后可以选择射击一名玩家。
存活玩家:
{target_list}

请选择要射击的玩家编号（输入0选择不射击）:"""

    def process_shoot_action(self, game_state: GameState, target_id: Optional[int], is_poisoned: bool = False) -> Dict[str, Any]:
        """处理猎人射击"""
        if is_poisoned:
            self.can_shoot = False
            return {"action": "shoot", "target": None, "success": False, "reason": "poisoned"}

        if target_id and target_id != 0:
            game_state.hunter_shoot_target = target_id
            self.can_shoot = False
            return {"action": "shoot", "target": target_id, "success": True}

        return {"action": "shoot", "target": None, "success": True, "reason": "no_shoot"}

    def get_speech_prompt(self, game_state: GameState) -> str:
        """猎人发言"""
        return f"""你是 {self.player.name}，猎人。
你被杀后可以选择射击一名玩家。

发言历史:
{self._format_speech_history(game_state)}

请发表你的发言:"""

    def _format_speech_history(self, game_state: GameState) -> str:
        if not game_state.all_speeches:
            return "暂无发言历史"
        return "\n".join([f"{s['player_name']}: {s['speech']}" for s in game_state.all_speeches[-10:]])

- [ ] **Step 6: 创建平民处理器**

```python
# src/roles/villager.py
from typing import Optional, Dict, Any
from src.roles.base import RoleHandler
from src.game_state import GameState
from src.player import Player

class VillagerHandler(RoleHandler):
    """平民处理器 - 没有特殊能力"""

    def get_night_action_prompt(self, game_state: GameState) -> str:
        """平民夜间没有行动"""
        return "你是平民，夜间没有特殊能力。请等待天亮。"

    def process_night_action(self, game_state: GameState, target_id: Optional[int]) -> Dict[str, Any]:
        """平民夜间无行动"""
        return {"action": "none"}

    def get_speech_prompt(self, game_state: GameState) -> str:
        """平民发言"""
        return f"""你是 {self.player.name}，平民。
你没有特殊能力，只能通过发言和投票帮助好人阵营驱逐狼人。

发言历史:
{self._format_speech_history(game_state)}

请发表你的发言:"""

    def _format_speech_history(self, game_state: GameState) -> str:
        if not game_state.all_speeches:
            return "暂无发言历史"
        return "\n".join([f"{s['player_name']}: {s['speech']}" for s in game_state.all_speeches[-10:]])
```

- [ ] **Step 7: 创建 __init__.py**

```python
# src/roles/__init__.py
from src.roles.base import RoleHandler
from src.roles.werewolf import WerewolfHandler
from src.roles.seer import SeerHandler
from src.roles.witch import WitchHandler
from src.roles.hunter import HunterHandler
from src.roles.villager import VillagerHandler
from src.player import Player
from src.game_state import GameState
from src.role import Role

def get_role_handler(player: Player) -> RoleHandler:
    """根据玩家角色获取对应的处理器"""
    handlers = {
        Role.WEREWOLF: WerewolfHandler,
        Role.SEER: SeerHandler,
        Role.WITCH: WitchHandler,
        Role.HUNTER: HunterHandler,
        Role.VILLAGER: VillagerHandler,
    }
    handler_class = handlers.get(player.role)
    if handler_class:
        return handler_class(player)
    return None

__all__ = [
    "RoleHandler",
    "WerewolfHandler",
    "SeerHandler",
    "WitchHandler",
    "HunterHandler",
    "VillagerHandler",
    "get_role_handler",
]
```

- [ ] **Step 7: 创建测试文件并运行**

```python
# tests/test_roles/test_werewolf.py
import pytest
from src.player import Player
from src.role import Role, Alignment
from src.game_state import GameState
from src.roles.werewolf import WerewolfHandler

def test_werewolf_handler_creation():
    player = Player(id=1, name="Alice", role=Role.WEREWOLF)
    handler = WerewolfHandler(player)
    assert handler.player == player
    assert handler.player.is_werewolf

def test_werewolf_get_night_action_prompt():
    state = GameState()
    state.assign_roles()
    wolf = state.get_werewolves()[0]
    handler = WerewolfHandler(wolf)
    prompt = handler.get_night_action_prompt(state)
    assert "击杀" in prompt
    assert str(wolf.id) not in prompt  # 排除自己
```

Run: `pytest tests/test_roles/ -v`
Expected: PASS

- [ ] **Step 8: 提交**

```bash
git add src/roles/ tests/test_roles/
git commit -m "feat: add role handlers"
```

---

## Chunk 3: AI 性格系统和 LLM 客户端

### Task 5: AI 性格系统

**Files:**
- Create: `src/ai/personality.py`
- Test: `tests/test_ai/test_personality.py`

- [ ] **Step 1: 创建性格系统**

```python
# src/ai/personality.py
from enum import Enum
from typing import Dict, List
import random

class PersonalityType(Enum):
    """AI 性格类型"""
    AGGRESSIVE = "aggressive"      # 激进派
    CONSERVATIVE = "conservative"  # 保守派
    ACTOR = "actor"                # 戏精
    IMPULSIVE = "impulsive"        # 冲动型
    RATIONAL = "rational"          # 理性派

PERSONALITY_PROMPTS: Dict[PersonalityType, Dict[str, str]] = {
    PersonalityType.AGGRESSIVE: {
        "name": "激进派",
        "description": "主动出击，发言强势，经常指控他人",
        "speech_style": "语气强势，直接质疑他人",
        "decision_tendency": "倾向于主动攻击可疑玩家",
    },
    PersonalityType.CONSERVATIVE: {
        "name": "保守派",
        "description": "谨慎观察，分析仔细，不轻易下结论",
        "speech_style": "语气谨慎，逻辑性强",
        "decision_tendency": "倾向于收集更多证据后再行动",
    },
    PersonalityType.ACTOR: {
        "name": "戏精",
        "description": "善于伪装，演戏成分多，表现夸张",
        "speech_style": "表演痕迹明显，情绪化",
        "decision_tendency": "倾向于通过表演混淆视听",
    },
    PersonalityType.IMPULSIVE: {
        "description": "易被误导，决策快速，不经深思熟虑",
        "speech_style": "直接快速，有时冲动",
        "decision_tendency": "快速做出决策，容易被引导",
    },
    PersonalityType.RATIONAL: {
        "name": "理性派",
        "description": "逻辑清晰，证据导向，分析冷静",
        "speech_style": "冷静客观，有理有据",
        "decision_tendency": "基于事实和逻辑做出判断",
    },
}

class Personality:
    """AI 性格类"""

    def __init__(self, personality_type: PersonalityType):
        self.type = personality_type
        self.info = PERSONALITY_PROMPTS[personality_type]

    @classmethod
    def random(cls) -> "Personality":
        """随机选择一个性格"""
        return cls(random.choice(list(PersonalityType)))

    def get_speech_prompt_base(self) -> str:
        """获取性格基础提示"""
        return f"""你的性格是【{self.info.get('name', self.type.value)}】：
{self.info['description']}
发言风格：{self.info['speech_style']}
决策倾向：{self.info['decision_tendency']}"""

    def modify_prompt(self, base_prompt: str) -> str:
        """根据性格修改提示"""
        return f"{self.get_speech_prompt_base()}\n\n{base_prompt}"
```

- [ ] **Step 2: 创建测试文件**

```python
# tests/test_ai/test_personality.py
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
```

- [ ] **Step 3: 运行测试**

Run: `pytest tests/test_ai/test_personality.py -v`
Expected: PASS

- [ ] **Step 4: 提交**

```bash
git add src/ai/personality.py tests/test_ai/test_personality.py
git commit -m "feat: add AI personality system"
```

---

### Task 6: LLM 客户端封装

**Files:**
- Create: `src/ai/llm_client.py`

- [ ] **Step 1: 创建 LLM 客户端**

```python
# src/ai/llm_client.py
import os
from typing import Optional, Dict, Any
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

class LLMClient:
    """LLM 客户端封装"""

    def __init__(self, api_key: Optional[str] = None, model: str = "deepseek-chat"):
        """
        初始化 LLM 客户端

        Args:
            api_key: DashScope API Key，默认从环境变量获取
            model: 模型名称，默认 deepseek-chat
        """
        self.api_key = api_key or os.getenv("DASHSCOPE_API_KEY")
        if not self.api_key:
            raise ValueError("需要设置 DASHSCOPE_API_KEY 环境变量")

        # 使用 DashScope 的 OpenAI 兼容 API
        self.llm = ChatOpenAI(
            model=model,
            api_key=self.api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
            temperature=0.7,
        )

    def generate_response(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 500
    ) -> str:
        """
        生成回复

        Args:
            system_prompt: 系统提示
            user_prompt: 用户提示
            max_tokens: 最大 token 数

        Returns:
            模型生成的回复
        """
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]

        response = self.llm.invoke(messages)
        return response.content

    def generate_speech(
        self,
        player_context: str,
        game_context: str,
        personality_context: str
    ) -> str:
        """
        生成玩家发言

        Args:
            player_context: 玩家背景（角色、能力等）
            game_context: 游戏上下文（发言历史等）
            personality_context: 性格背景

        Returns:
            生成的发言
        """
        system_prompt = f"""你是一个狼人杀游戏的玩家。你的发言必须符合你的角色和性格。
不要暴露自己的真实身份（除非你是狼人且需要与队友协调）。
{personality_context}"""

        user_prompt = f"""{player_context}

游戏上下文:
{game_context}

请根据你的角色和性格，发表一轮发言:"""

        return self.generate_response(system_prompt, user_prompt)

    def generate_decision(
        self,
        decision_context: str,
        options: list,
        decision_type: str = "select"
    ) -> str:
        """
        生成决策

        Args:
            decision_context: 决策上下文
            options: 可选选项列表
            decision_type: 决策类型

        Returns:
            生成的决策
        """
        system_prompt = f"""你正在进行狼人杀游戏的{decision_type}决策。
请根据你的角色、游戏局势和性格做出最优决策。
直接输出你的选择，不要输出其他内容。"""

        options_text = "\n".join([f"- {opt}" for opt in options])
        user_prompt = f"""{decision_context}

可选选项:
{options_text}

请做出选择:"""

        return self.generate_response(system_prompt, user_prompt)
```

- [ ] **Step 2: 提交**

```bash
git add src/ai/llm_client.py
git commit -m "feat: add LLM client wrapper"
```

---

## Chunk 4: LangGraph 游戏状态图

### Task 7: LangGraph 节点和边定义

**Files:**
- Create: `src/graph/nodes.py`
- Create: `src/graph/game_graph.py`
- Test: `tests/test_graph/test_game_graph.py`

- [ ] **Step 1: 创建图节点定义**

```python
# src/graph/nodes.py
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
```

- [ ] **Step 2: 创建游戏图定义**

```python
# src/graph/game_graph.py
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
```

- [ ] **Step 3: 创建测试文件**

```python
# tests/test_graph/test_game_graph.py
import pytest
from src.graph.game_graph import create_game_graph, get_game_graph
from src.game_state import GameState
from src.role import Phase

def test_create_game_graph():
    graph = create_game_graph()
    assert graph is not None

def test_get_game_graph_singleton():
    graph1 = get_game_graph()
    graph2 = get_game_graph()
    assert graph1 is graph2

def test_graph_execution():
    """测试图执行"""
    from src.graph.game_graph import GameGraphState

    graph = create_game_graph()
    game_state = GameState()
    game_state.assign_roles()

    initial_state = GameGraphState(game_state=game_state)

    # 执行一步
    result = graph.invoke(initial_state, {"recursion_limit": 100})
    assert result["game_state"].phase == Phase.NIGHT
```

- [ ] **Step 4: 运行测试**

Run: `pytest tests/test_graph/test_game_graph.py -v`
Expected: PASS

- [ ] **Step 5: 提交**

```bash
git add src/graph/ tests/test_graph/
git commit -m "feat: add LangGraph game state machine"
```

---

## Chunk 5: 控制台交互界面

### Task 8: 控制台交互界面

**Files:**
- Create: `src/ui/console.py`

- [ ] **Step 1: 创建控制台界面**

```python
# src/ui/console.py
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
```

- [ ] **Step 2: 提交**

```bash
git add src/ui/console.py
git commit -m "feat: add console interface"
```

---

## Chunk 6: 主入口和集成

### Task 9: 主入口程序

**Files:**
- Create: `src/main.py`

- [ ] **Step 1: 创建主入口**

```python
# src/main.py
import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.game_state import GameState
from src.role import Role, Phase
from src.graph.game_graph import get_game_graph
from src.ui.console import ConsoleInterface
from src.ai.llm_client import LLMClient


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
    # 初始化
    user_role = select_user_role()
    llm_client = init_llm_client()

    # 创建游戏状态
    game_state = GameState()
    game_state.assign_roles(user_role=user_role)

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
```

- [ ] **Step 2: 创建 .env.example**

```
# .env.example
DASHSCOPE_API_KEY=your_api_key_here
```

- [ ] **Step 3: 创建 pyproject.toml**

```toml
[project]
name = "werewolf-game"
version = "0.1.0"
description = "AI 狼人杀游戏"
requires-python = ">=3.10"
dependencies = [
    "langchain>=0.3.0",
    "langgraph>=0.2.0",
    "langchain-openai>=0.2.0",
    "python-dotenv>=1.0.0",
]

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
```

- [ ] **Step 4: 提交**

```bash
git add src/main.py .env.example pyproject.toml
git commit -m "feat: add main entry point"
```

---

## Chunk 7: AI 集成（实现核心 AI 对话逻辑）

### Task 10: AI 对话集成

**Files:**
- Modify: `src/graph/nodes.py` - 添加 AI 调用逻辑

- [ ] **Step 1: 更新节点添加 AI 逻辑**

```python
# 在 nodes.py 中添加 AI 处理函数
from src.ai.llm_client import LLMClient
from src.ai.personality import Personality
from src.roles import get_role_handler

# 全局 LLM 客户端
_llm_client = None

def set_llm_client(client: LLMClient):
    """设置全局 LLM 客户端"""
    global _llm_client
    _llm_client = client

def get_or_create_personality(player_id: int) -> Personality:
    """获取或创建玩家性格（使用 player_id 作为种子）"""
    import random
    random.seed(player_id)
    return Personality.random()

def generate_ai_speech(player: Player, game_state: GameState) -> str:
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

    speech = _llm_client.generate_speech(
        player_context=modified_prompt,
        game_context=game_context,
        personality_context=personality.get_speech_prompt_base()
    )

    return speech

def generate_ai_decision(player: Player, game_state: GameState, options: list) -> str:
    """生成 AI 决策"""
    if _llm_client is None:
        # 模拟决策：随机选择
        import random
        return random.choice(options)

    handler = get_role_handler(player)
    decision_context = handler.get_night_action_prompt(game_state)

    decision = _llm_client.generate_decision(
        decision_context=decision_context,
        options=options,
        decision_type="夜间行动"
    )

    return decision
```

- [ ] **Step 2: 更新发言阶段节点**

```python
# 修改 speech_phase 节点
def speech_phase(state: GameContext) -> GameContext:
    """发言阶段"""
    from src.ui.console import ConsoleInterface

    game_state = state["game_state"]
    game_state.day_phase = DayActionPhase.SPEECH
    print("\n--- 发言阶段 ---")

    # 按顺序让每个存活玩家发言
    for player in game_state.get_alive_players():
        if player.is_user:
            # 用户发言
            speech = ConsoleInterface.get_text_input("请输入你的发言:")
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
```

- [ ] **Step 3: 提交**

```bash
git add src/graph/nodes.py
git commit -m "feat: integrate AI speech and decision generation"
```

---

## 总结

完成以上 7 个 Chunk 后，你将拥有一个完整的 AI 狼人杀游戏控制系统，包含：

1. 基础数据结构（角色、玩家、游戏状态）
2. 角色处理器（狼人、预言家、女巫、猎人）
3. AI 性格系统（5 种差异化性格）
4. LLM 客户端封装（DashScope deepseek-v3.2）
5. LangGraph 状态机（完整的夜/白天流程）
6. 控制台交互界面
7. AI 对话集成

**下一步：** 使用 superpowers:subagent-driven-development 执行此计划。