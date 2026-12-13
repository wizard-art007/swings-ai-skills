from vendor.deepset_ai_haystack.agent_prompt_router import route_prompt
from vendor.plantuml_plantuml.class_diagram_generator import parse_source

class TranscribeClient:
    """
    Client for offline speech-to-text processing and intent routing.
    Uses Haystack Agent Router to determine model intent and PlantUML tool for structural analysis.
    """
    def __init__(self):
        self.mock_model_responses = {
            b"audio containing diagram keyword": "Generate a class diagram for the UML module."
        }

    def transcribe(self, audio_data: bytes) -> dict:
        # Simulated local speech model logic
        text = self.mock_model_responses.get(audio_data, "unknown intent")
        return {"text": text}

    def process_and_route(self, audio_data: bytes) -> dict:
        transcription = self.transcribe(audio_data)
        text = transcription["text"]
        
        # Skill Tool: Route prompt to identify agent intent
        # Returns a dict which we extract the agent_type from
        routing_result = route_prompt(text)
        
        return {
            "transcription": transcription,
            "routed_target": routing_result["agent_type"]
        }

    def generate_structure(self, file_path: str) -> str:
        # Skill Tool: Generate UML from source code
        return parse_file(file_path, include_private=False)
