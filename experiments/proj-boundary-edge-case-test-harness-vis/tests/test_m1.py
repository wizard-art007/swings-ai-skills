import sys
sys.path.insert(0, 'src')
from app.payload_generator import generate_boundary_matrix

def test_generate_boundary_matrix():
    fields = {"age": "number", "username": "string"}
    matrix = generate_boundary_matrix(fields)
    assert len(matrix) > 0
    assert "age" in matrix[0]
    assert "username" in matrix[0]