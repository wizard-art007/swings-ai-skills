import sys
sys.path.insert(0, 'src')
from app.analyzer import generate_schema

def test_schema_generation():
    prompt = 'Table users { id int }'
    res = generate_schema(prompt)
    assert isinstance(res, str)