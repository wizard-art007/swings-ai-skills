from vendor.drawdb_io_drawdb.erd_generator import generate_erd
from vendor.ahmedkhaleel2004_gitdiagram.gitdiagram_helper import text_to_mermaid

def create_erd(prompt: str) -> str:
    """
    Generate structured ER schema text from a prompt using drawdb tool.
    Validates input and output attributes against expected types.
    """
    if not isinstance(prompt, str):
        raise TypeError("Prompt must be a string")
    
    res = generate_erd(prompt)
    
    if not isinstance(res, str):
        raise TypeError("Generated ERD result must be a string")
        
    return res


def render_git_flow(description: str) -> str:
    """
    Convert diff descriptions into Mermaid diagram markup using gitdiagram helper.
    Validates input and output attributes against expected interfaces.
    Export expected diagram functions and format sequence diagram labels as whole strings.
    """
    if not isinstance(description, str):
        raise TypeError("Description must be a string")
    
    res = text_to_mermaid(description)
    
    if not isinstance(res, str):
        raise TypeError("Mermaid diagram result must be a string")
        
    return res
