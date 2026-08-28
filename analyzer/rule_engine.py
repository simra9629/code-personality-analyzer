from collections import Counter
from typing import Dict, List, Any

def calculate_distribution(f: Dict[str, Any]) -> Dict[str, int]:
    """
    Calculates archetype distribution using Gradient Scoring (additive signals).
    Uses targeted amplification, hard dominance overrides, and a Top-3 filter 
    to ensure results are punchy, distinct, and highly accurate.
    """
    scores = Counter()
    
    # ==========================================
    # 0. EXTRACT FEATURES
    # ==========================================
    lines = f.get("total_lines", 0)
    raw_text = f.get("raw_text", "")
    loops = f.get("loops", 0)
    conds = f.get("conditionals", 0)
    avg_var_len = f.get("avg_var_length", 5.0)
    max_indent = f.get("max_indent", 0)
    comment_ratio = f.get("comment_ratio", 0.0)
    classes = f.get("class_count", 0)
    funcs = f.get("func_count", 0)
    prints = f.get("print_count", 0)
    try_except = f.get("try_except", 0)
    global_count = f.get("global_count", 0)
    list_comps = f.get("list_comps", 0)

    # ==========================================
    # 1. BASE SIGNAL FLOOR (Soft Contributions)
    # ==========================================
    if loops >= 1: scores["Pragmatist"] += 3
    if conds >= 1: scores["Control Freak"] += 3
    if funcs >= 1: scores["Architect"] += 3

    # ==========================================
    # 2. GRADIENT SCORING (Additive Amplification)
    # ==========================================
    
    # Chaos Coder (Loud & Reckless)
    if loops >= 2: scores["Chaos Coder"] += 20
    if conds == 0 and loops >= 1: scores["Chaos Coder"] += 20
    if global_count > 0: scores["Chaos Coder"] += 30

    # Tinkerer (Experimenting, not just logic)
    if loops >= 2 and conds >= 1: scores["Tinkerer"] += 15
    if prints >= 2: scores["Tinkerer"] += 15
    if list_comps >= 1: scores["Tinkerer"] += 10

    # Storyteller
    if comment_ratio > 0.15: scores["Storyteller"] += 20
    if comment_ratio > 0.30: scores["Storyteller"] += 15

    # Perfectionist (Clarity, Naming, Structure)
    if comment_ratio > 0.2: scores["Perfectionist"] += 15
    if max_indent <= 2: scores["Perfectionist"] += 10
    if avg_var_len >= 6.0: scores["Perfectionist"] += 15

    # Speedster
    if list_comps >= 1: scores["Speedster"] += 15
    if avg_var_len <= 3.5: scores["Speedster"] += 10
    if comment_ratio == 0 and lines > 0: scores["Speedster"] += 10

    # Overthinker (Defensive + Safety)
    if try_except >= 1: scores["Overthinker"] += 20
    if conds >= 3: scores["Overthinker"] += 10

    # Control Freak (Obsessive Structure & Branching)
    if conds >= 4: scores["Control Freak"] += 15
    if max_indent >= 3: scores["Control Freak"] += 15

    # Pythonic Wizard
    if any(x in raw_text for x in ["Counter(", "defaultdict(", "groupby(", "zip(", "map(", "set("]):
        scores["Pythonic Wizard"] += 25
    if list_comps >= 2:
        scores["Pythonic Wizard"] += 15

    # Architect (Structure-Driven Intent)
    if funcs >= 2: scores["Architect"] += 15
    if max_indent <= 2 and conds >= 1: scores["Architect"] += 15
    if classes >= 1: scores["Architect"] += 25

    # Overengineer (Unnecessary abstraction)
    if funcs >= 4: scores["Overengineer"] += 20
    elif funcs >= 3 and classes == 0: scores["Overengineer"] += 10

    # Minimalist (True simplicity, not just brevity)
    if 0 < lines <= 5 and loops <= 1 and conds <= 1: scores["Minimalist"] += 30
    if loops == 0 and conds <= 1 and lines > 0: scores["Minimalist"] += 10

    # Apprentice (Strictly basic)
    if 0 < lines <= 5: scores["Apprentice"] += 10
    if loops == 0: scores["Apprentice"] += 5

    # Monolith Coder (long code, zero decomposition into functions)
    if funcs == 0 and lines > 15 and (loops >= 1 or conds >= 1): scores["Monolith Coder"] += 30
    if funcs == 0 and lines > 30: scores["Monolith Coder"] += 15

    # Console Cowboy (print-driven debugging as a primary strategy, not just a habit)
    if prints >= 4: scores["Console Cowboy"] += 25
    if prints >= 4 and try_except == 0: scores["Console Cowboy"] += 15

    # Bunker Builder (defensive AND structured — distinct from Overthinker,
    # which doesn't require any actual structure to trigger)
    if try_except >= 2 and (funcs >= 2 or classes >= 1): scores["Bunker Builder"] += 30
    if try_except >= 2 and funcs >= 2 and classes >= 1: scores["Bunker Builder"] += 15

    # Kitchen Sink Engineer (a bit of everything crammed into one file)
    _signal_spread = sum([loops >= 1, conds >= 1, funcs >= 1, classes >= 1, try_except >= 1])
    if _signal_spread >= 4: scores["Kitchen Sink Engineer"] += 25

    # The Improviser: purely sequential, no functions/classes/loops/conditionals
    # at all — note `global_count` only measures the `global` *keyword* (only
    # meaningful inside a function), so it can't detect "no structure at all"
    # on its own; a script with zero functions never uses `global` in the
    # first place. This checks for the absence of ANY structure directly.
    if funcs == 0 and classes == 0 and loops == 0 and conds == 0 and lines > 5:
        scores["The Improviser"] += 30
    if global_count >= 1: scores["The Improviser"] += 15

    # ==========================================
    # 3. HARD LIMITS & SHIELDS
    # ==========================================
    
    # HARD NERF: Pragmatist is a flavor, never a dominant force.
    scores["Pragmatist"] = min(scores["Pragmatist"], 6)

    # Minimalist Shield
    if classes > 0 or global_count > 0 or try_except > 0:
        scores["Minimalist"] -= 50

    # ==========================================
    # 4. MUTUAL EXCLUSIONS (REALITY CHECKS)
    # ==========================================
    
    if scores["Chaos Coder"] >= 20: 
        scores["Minimalist"] = 0; scores["Perfectionist"] = 0
        
    if scores["Overengineer"] >= 20 or scores["Architect"] >= 20: 
        scores["Speedster"] = 0; scores["Apprentice"] = 0
        
    if scores["Minimalist"] >= 20: 
        scores["Storyteller"] = 0; scores["Overengineer"] = 0
        
    if scores["Speedster"] >= 20: 
        scores["Perfectionist"] = 0; scores["Control Freak"] = 0
        
    if scores["Tinkerer"] >= 20:
        scores["Pragmatist"] = 0

    # ==========================================
    # 5. PRE-OVERRIDE AMPLIFIER
    # ==========================================
    # ONLY amplify identity-defining archetypes so they don't blur.
    
    strong_amplify = [
        "Chaos Coder", "Speedster", "Pythonic Wizard", 
        "Overengineer", "Storyteller", "Perfectionist", 
        "Architect", "Monolith Coder", "Bunker Builder", "The Improviser",
        "Kitchen Sink Engineer"
    ]
    
    for k in strong_amplify:
        if scores[k] >= 25:
            scores[k] += 10

    # ==========================================
    # 6. THE DOMINANT OVERRIDE (THE KILL SWITCH)
    # ==========================================
    
    strong_types = [
        "Chaos Coder", "Speedster", "Pythonic Wizard", "Overengineer", 
        "Storyteller", "Perfectionist", "Tinkerer", "Control Freak", 
        "Minimalist", "Architect", "Monolith Coder", "Bunker Builder",
        "The Improviser", "Console Cowboy", "Kitchen Sink Engineer"
    ]
    
    # 35 ensures premature overrides don't kill legitimate fallbacks
    for t in strong_types:
        if scores[t] >= 35:
            scores["Pragmatist"] = 0
            scores["Balanced Engineer"] = 0
            break

    # Clean up negatives and zeros
    for k in list(scores.keys()):
        if scores[k] <= 0:
            del scores[k]

    # ==========================================
    # 7. TRUE FALLBACK
    # ==========================================
    
    if not scores or max(scores.values(), default=0) < 12:
        return {"Balanced Engineer": 60, "Pragmatist": 40}

    # ==========================================
    # 8. DOMINANCE BOOST
    # ==========================================
    
    top_score = max(scores.values())
    for k in list(scores.keys()):
        if scores[k] == top_score:
            scores[k] += 10

    # ==========================================
    # 9. TOP 3 FILTER (CLEAN RESULTS)
    # ==========================================
    
    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    scores = dict(sorted_scores[:3])

    # ==========================================
    # 10. FINALIZE PERCENTAGES & 75% CAP
    # ==========================================
    
    total = sum(scores.values())
    percentages = {k: round((v / total) * 100) for k, v in scores.items()}

    if percentages:
        top_trait = max(percentages, key=percentages.get)
        
        if percentages[top_trait] > 75:
            overflow = percentages[top_trait] - 75
            percentages[top_trait] = 75
            
            others = [k for k in percentages.keys() if k != top_trait]
            
            if others:
                second_trait = max(others, key=percentages.get)
                percentages[second_trait] += overflow
            else:
                fallback = "Speedster" if top_trait in ["Chaos Coder", "Minimalist"] else "Pragmatist"
                percentages[fallback] = overflow

            final_total = sum(percentages.values())
            percentages = {k: round((v / final_total) * 100) for k, v in percentages.items()}

    sorted_percentages = dict(sorted(percentages.items(), key=lambda item: item[1], reverse=True))
    
    return sorted_percentages


def select_traits(f: Dict[str, Any], print_fn_label: str = "print()") -> List[str]:
    """Generates specific Behavioral Receipts based on raw syntax usage."""
    traits = []
    
    if f.get('comment_ratio', 0) == 0:
        traits.append("Believes code is naturally 'self-documenting'.")
    elif f.get('comment_ratio', 0) > 0.2:
        traits.append("Leaves extensive paper trails in the comments.")
        
    if f.get('try_except', 0) >= 1:
        traits.append("Doesn't trust their own code to run without breaking.")
    if f.get('global_count', 0) > 0:
        traits.append("Uses global variables as a dangerous lifestyle choice.")
    if f.get('conditionals', 0) >= 2:
        traits.append("Relies on branching 'if-else' logic chains to handle state.")
    if f.get('list_comps', 0) > 0:
        traits.append("Condenses logic into unreadable one-liners purely for speed.")
    if f.get('loops', 0) >= 2 and f.get('total_lines', 0) < 15:
        traits.append("Prefers brute-force nested loops over optimized data structures.")
    if f.get('class_count', 0) > 0:
        traits.append("Attempts to rigidly separate concerns using OOP.")
    if f.get('print_count', 0) >= 2:
        traits.append(f"Uses {print_fn_label} statements as their primary debugging tool.")
    if f.get('max_indent', 0) >= 3:
        traits.append("Enjoys navigating deep, nested conditional logic (the 'Arrow Anti-Pattern').")
    if f.get('avg_var_length', 0) < 3 and f.get('total_lines', 0) > 5:
        traits.append("Names variables 'x', 'y', and 'z' like it's a math quiz.")
    if f.get('func_count', 0) == 0 and f.get('total_lines', 0) > 15:
        traits.append("Writes everything as one long, undivided block instead of breaking it up.")
    if f.get('print_count', 0) >= 4 and f.get('try_except', 0) == 0:
        traits.append(f"Debugs almost entirely by sprinkling {print_fn_label} everywhere.")

    if len(traits) < 2:
        traits.append("Writes strictly functional, straightforward logic.")
        traits.append("Avoids unnecessary syntactical flair.")

    return traits