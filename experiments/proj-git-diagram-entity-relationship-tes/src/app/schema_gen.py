from vendor.drawdb_io_drawdb.erd_generator import generate_erd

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
