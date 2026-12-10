import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from transcribe_client import TranscribeClient

def test_transcribe_basic():
    client = TranscribeClient()
    result = client.transcribe(b"audio containing diagram keyword")
    assert "Generate" in result["text"]

def test_transcribe_and_route_diagram():
    client = TranscribeClient()
    result = client.process_and_route(b"audio containing diagram keyword")
    
    assert result["transcription"]["text"] == "Generate a class diagram for the UML module."
    # Fixed: Assert against the dictionary value, not the dict itself
    assert isinstance(result["routed_target"], str)
    assert result["routed_target"] == "coding"

def test_empty_audio():
    client = TranscribeClient()
    result = client.transcribe(b"")
    assert result["text"] == "unknown intent"
