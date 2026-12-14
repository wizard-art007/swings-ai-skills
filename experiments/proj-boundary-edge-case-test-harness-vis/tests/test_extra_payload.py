import sys
sys.path.insert(0, 'src')
from app.payload_generator import generate_boundary_matrix


def test_empty_and_invalid_fields():
    assert generate_boundary_matrix({}) == []
    assert generate_boundary_matrix(None) == []
    assert generate_boundary_matrix("not_a_dict") == []


def test_boolean_and_unknown_fields():
    fields = {"is_active": "boolean", "data": "unknown_type"}
    matrix = generate_boundary_matrix(fields)
    assert len(matrix) > 0
    assert "is_active" in matrix[0]
    assert "data" in matrix[0]
