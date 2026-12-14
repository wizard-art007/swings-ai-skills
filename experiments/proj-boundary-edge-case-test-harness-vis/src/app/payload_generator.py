import itertools
from vendor.deadinternetstudios_100x_engineer_skill.hundredx_sim import (
    generate_edge_cases_numbers,
    generate_edge_cases_strings,
)


def generate_boundary_matrix(fields: dict) -> list:
    """Generate structured test payload matrices using number and string boundary

    edge-cases for given field specifications.

    :param fields: Dict mapping field names to data type strings (e.g., 'number', 'string').
    :return: List of dict payloads covering combinations of boundary edge cases.
    """
    if not isinstance(fields, dict) or not fields:
        return []

    field_cases = {}
    for field_name, field_type in fields.items():
        if not isinstance(field_type, str):
            field_type = str(field_type) if field_type is not None else ""

        ft_lower = field_type.lower()
        if "num" in ft_lower or "int" in ft_lower or "float" in ft_lower:
            cases = generate_edge_cases_numbers()
            if not cases:
                cases = [0, -1, 1]
        elif "str" in ft_lower or "text" in ft_lower or "char" in ft_lower:
            cases = generate_edge_cases_strings()
            if not cases:
                cases = ["", "a" * 256]
        elif "bool" in ft_lower:
            cases = [True, False]
        else:
            cases = [None, "", 0]

        field_cases[field_name] = cases

    keys = list(field_cases.keys())
    value_lists = [field_cases[k] for k in keys]

    matrix = []
    for combo in itertools.product(*value_lists):
        payload = dict(zip(keys, combo))
        matrix.append(payload)

    return matrix
