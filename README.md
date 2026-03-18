# AI Werewolf Game (狼人杀)

一个基于 LangChain + LangGraph 的 AI 狼人杀游戏，1 名人类玩家与 5 名 AI 玩家进行社交推理对决。

## 功能特性

- 6 人游戏：2 狼人、1 预言家、1 女巫、1 猎人、1 平民
- AI 角色使用大语言模型驱动，具有个性化行为
- 完整的日夜循环机制
- 夜间行动阶段（狼人杀人、预言家验人、女巫用药）
- 白天发言与投票环节
- 胜利条件判定
## 
## 技术栈

- Python 3.12
- LangChain + LangGraph
- DashScope DeepSeek 模型（如配置）
- 
## LangGraph的图设计
![](img.png)
## 快速开始

### 安装依赖

```bash
pip install -e .
```

### 配置 API 密钥（可选）

复制 `.env.example` 为 `.env` 并设置：

```
DASHSCOPE_API_KEY=your_api_key_here
```

如未设置 API 密钥，游戏将使用模拟响应运行。

### 运行游戏

```bash
python -m src.main
```

### 运行测试

```bash
pytest
```

## 项目结构

```
src/
├── main.py          # 游戏入口
├── game_state.py    # 游戏状态管理
├── player.py        # 玩家类
├── role.py          # 角色定义
├── ai/              # AI 相关
│   ├── llm_client.py
│   └── personality.py
├── roles/           # 角色行为
│   ├── werewolf.py
│   ├── seer.py
│   ├── witch.py
│   ├── hunter.py
│   └── villager.py
├── graph/           # LangGraph 游戏流程
│   └── game_graph.py
│   └── nodes.py
└── ui/              # 用户界面
tests/               # 测试文件
```

## 胜利条件

- **好人胜利**：所有狼人被淘汰
- **狼人胜利**：狼人数量 >= 好人人数量