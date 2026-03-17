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