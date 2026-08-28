from typing import Dict, Any

_WIZARD_IDIOMS = (
    "Counter(", "defaultdict(", "groupby(", "zip(", "map(", "filter(",
    "set(", "enumerate(", "lambda", "sorted(", "reduce(",
)


def calculate_dimensions(f: Dict[str, Any]) -> Dict[str, int]:
    """
    Derives six independent 0-100 axes ("Code DNA") from the raw feature
    set for the radar chart. These are deliberately separate from the
    archetype scoring in rule_engine.py — archetypes are about narrative
    labeling (punchy, mutually-exclusive, top-3 filtered), while these
    dimensions are meant to render a fuller, always-six-axis shape
    regardless of which archetype ultimately wins.
    """
    if not f:
        return {k: 0 for k in ("Structure", "Caution", "Velocity", "Expression", "Complexity", "Elegance")}

    funcs = f.get("func_count", 0)
    classes = f.get("class_count", 0)
    loops = f.get("loops", 0)
    conds = f.get("conditionals", 0)
    try_except = f.get("try_except", 0)
    comment_ratio = f.get("comment_ratio", 0.0)
    comment_count = f.get("comment_count", 0)
    avg_var_len = f.get("avg_var_length", 5.0)
    max_indent = f.get("max_indent", 0)
    list_comps = f.get("list_comps", 0)
    raw_text = f.get("raw_text", "")

    # Structure — organized via functions/classes, kept shallow.
    structure = funcs * 14 + classes * 22 + (15 if max_indent <= 2 else 0)

    # Caution — defensive branching and error handling.
    caution = try_except * 30 + conds * 6 + (10 if conds >= 3 else 0)

    # Velocity — short names, terse comprehensions, no comment overhead.
    velocity = (
        (40 if comment_ratio == 0 else max(0, 40 - comment_ratio * 100))
        + max(0, (6 - avg_var_len)) * 10
        + list_comps * 8
    )

    # Expression — how much the author narrates their own code.
    expression = comment_ratio * 260 + (15 if comment_count > 0 else 0)

    # Complexity — nesting depth and branching/looping density.
    complexity = max_indent * 22 + conds * 5 + loops * 6

    # Elegance — idiomatic, "pythonic" constructs.
    wizard_hits = sum(1 for kw in _WIZARD_IDIOMS if kw in raw_text)
    elegance = list_comps * 18 + wizard_hits * 12

    raw = {
        "Structure": structure,
        "Caution": caution,
        "Velocity": velocity,
        "Expression": expression,
        "Complexity": complexity,
        "Elegance": elegance,
    }

    return {k: int(round(min(100, max(0, v)))) for k, v in raw.items()}
