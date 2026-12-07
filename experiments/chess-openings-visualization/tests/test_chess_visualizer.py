import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from chess_visualizer import ChessBoardSimulator


def test_simulator_initialization():
    sim = ChessBoardSimulator("Queen's Gambit")
    summary = sim.get_summary()
    assert summary["opening_name"] == "Queen's Gambit"
    assert summary["total_plies"] == 0


def test_load_moves_and_parsing():
    sim = ChessBoardSimulator("Sicilian Defense")
    pgn_sample = """
    1. e4 c5
    2. Nf3 d6
    3. d4 cxd4
    """
    count = sim.load_pgn_moves(pgn_sample)
    assert count == 6
    summary = sim.get_summary()
    assert summary["moves"] == ["e4", "c5", "Nf3", "d6", "d4", "cxd4"]
    assert len(summary["final_state"]) > 0


def test_diagram_generation():
    sim = ChessBoardSimulator("Italian Game")
    sim.add_move("e4")
    sim.add_move("e5")
    sim.add_move("Nf3")
    sim.add_move("Nc6")

    diagram = sim.generate_opening_diagram(kind="state")
    assert isinstance(diagram, str)
    assert len(diagram) > 0
    # Verify vendor integration produced diagram output
    assert "diagram" in diagram.lower() or "state" in diagram.lower() or "graph" in diagram.lower()
