"""Additional tests for the Source Code Class Model Extractor milestone."""

import sys
sys.path.insert(0, 'src')
from app.code_model import extract_code_model


def test_extract_code_model_extra():
    code = """
class UserService:
    def get_user(self, user_id: str) -> dict:
        return {}

class AuthManager:
    def authenticate(self, token: str) -> bool:
        return True
"""
    res = extract_code_model(code)
    assert isinstance(res, dict)
    assert 'plantuml' in res
    assert '@startuml' in res['plantuml']
    assert '@enduml' in res['plantuml']
    assert 'UserService' in res['classes']
    assert 'AuthManager' in res['classes']
