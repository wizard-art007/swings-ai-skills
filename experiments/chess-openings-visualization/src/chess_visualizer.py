"""Chess Openings Visualization and Analysis Tool.
Combines offline chess line parsing with vendor archify diagram generation.
"""

from typing import List, Dict, Any, Optional
from vendor.tt_a1i_archify.archify_helper import parse_text_lines, text_to_mermaid


class ChessBoardSimulator:
    """Simple offline move tracker and opening line visualizer."""

    def __init__(self, opening_name: str = "Custom Opening"):
        self.opening_name = opening_name
        self.moves: List[str] = []
        self.fen_history: List[str] = ["rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"]

    def add_move(self, move: str) -> None:
        """Record a move in the sequence."""
        cleaned = move.strip()
        if cleaned:
            self.moves.append(cleaned)
            # Simulated state evolution
            dummy_fen = f"position_{len(self.moves)}_{cleaned}"
            self.fen_history.append(dummy_fen)

    def load_pgn_moves(self, pgn_text: str) -> int:
        """Parse text lines using vendor parser and load moves."""
        lines = parse_text_lines(pgn_text)
        count = 0
        for line in lines:
            tokens = line.split()
            for token in tokens:
                # Filter out move numbers like "1."
                if not token.endswith('.'):
                    self.add_move(token)
                    count += 1
        return count

    def get_summary(self) -> Dict[str, Any]:
        """Return summary statistics of the opening line."""
        return {
            "opening_name": self.opening_name,
            "total_plies": len(self.moves),
            "moves": self.moves,
            "final_state": self.fen_history[-1] if self.fen_history else None
        }

    def generate_opening_diagram(self, kind: str = "state") -> str:
        """Generate a Mermaid diagram representing the opening move progression
        using the vendor tt_a1i_archify skill.
        """
        description_lines = [f"Opening: {self.opening_name}"]
        for i, move in enumerate(self.moves):
            ply_num = i + 1
            description_lines.append(f"Ply {ply_num}: {move}")
        
        full_description = "\n".join(description_lines)
        return text_to_mermaid(full_description, kind=kind)
