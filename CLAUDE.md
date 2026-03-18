# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI Werewolf Game - a social deduction game where 1 human player joins 5 AI players. Built with LangChain + LangGraph for AI-driven role behavior, using DashScope's deepseek-v3.2 model.

## Commands

- **Run tests**: `pytest`
- **Run game**: `python -m src.main`

Set `DASHSCOPE_API_KEY` environment variable to enable AI players (will use mock responses if not set).

## Architecture

The game uses LangGraph to orchestrate the game flow through state nodes:

```
init_game → werewolf_action → seer_action → witch_action →
[conditional: hunter_night_action?] → night_settlement → day_phase_start →
death_announcement → speech_phase → voting_phase → elimination →
[conditional: hunter_day_action?] → check_win → [loop or END]
```

### Key Components

- **`src/game_state.py`**: Central state management (players, phase tracking, night/day actions)
- **`src/graph/game_graph.py`**: LangGraph StateGraph defining the game flow
- **`src/graph/nodes.py`**: Individual node implementations for each game phase
- **`src/roles/`**: Role-specific behavior (werewolf, seer, witch, hunter, villager)
- **`src/ai/`**: LLM client and personality system for AI characters

### Player Setup

6 players: 2 wolves, 1 seer, 1 witch, 1 hunter, 1 villager

### Win Conditions

- **Good wins**: All wolves eliminated
- **Wolf wins**: Wolves >= Good players (remaining)