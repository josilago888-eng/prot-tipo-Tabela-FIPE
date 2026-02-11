from typing import Dict, List, Optional


def filter_options(options: List[Dict[str, str]], query: str) -> List[Dict[str, str]]:
    if not query:
        return options
    needle = query.strip().lower()
    if not needle:
        return options
    return [opt for opt in options if needle in opt["label"].lower()]


def format_summary(selections: Dict[str, Optional[str]]) -> str:
    lines = [
        f"Mes/ano: {selections.get('table') or '-'}",
        f"Marca: {selections.get('brand') or '-'}",
        f"Modelo: {selections.get('model') or '-'}",
        f"Ano modelo: {selections.get('year') or '-'}",
    ]
    return "\n".join(lines)
