import sys
sys.path.insert(0, 'src')
from app.c4_builder import generate_c4_diagram

def test_generate_c4_diagram():
    desc = "System: API Service. Components: User API, Auth Service. Dependencies: User API -> Auth Service."
    puml = generate_c4_diagram(desc)
    assert "@startuml" in puml
    assert "User API" in puml
    assert "Auth Service" in puml
