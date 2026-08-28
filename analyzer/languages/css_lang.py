import re
from collections import Counter
from typing import Dict, Any, Optional

_COLOR_FORMATS = {
    'hex': r'#[0-9a-fA-F]{3,8}\b',
    'rgb': r'\brgba?\s*\(',
    'hsl': r'\bhsla?\s*\(',
    'named': r':\s*(?:red|blue|green|black|white|gray|grey|orange|purple|yellow|pink|cyan|magenta)\b',
}


def extract_features(code: str) -> Dict[str, Any]:
    lines = [l for l in code.split('\n') if l.strip()]
    if not lines:
        return {}

    comment_count = len(re.findall(r'/\*.*?\*/', code, re.DOTALL))
    total_lines = len(lines)
    comment_ratio = comment_count / total_lines if total_lines else 0.0

    # Strip comments before structural analysis so commented-out rules don't skew counts
    clean = re.sub(r'/\*.*?\*/', '', code, flags=re.DOTALL)

    selector_count = len(re.findall(r'[^{}]+{', clean))
    id_selector_count = len(re.findall(r'#[\w-]+', clean))
    class_selector_count = len(re.findall(r'\.[\w-]+', clean))
    important_count = len(re.findall(r'!important', clean))
    custom_property_count = len(re.findall(r'--[\w-]+\s*:', clean))
    var_usage_count = len(re.findall(r'\bvar\s*\(--', clean))
    flex_grid_count = len(re.findall(r':\s*(?:flex|grid|inline-flex|inline-grid)\b', clean))
    media_query_count = len(re.findall(r'@media\b', clean))
    keyframes_count = len(re.findall(r'@keyframes\b', clean))
    animation_count = len(re.findall(r'\banimation(?:-\w+)?\s*:', clean)) + keyframes_count
    transition_count = len(re.findall(r'\btransition(?:-\w+)?\s*:', clean))
    vendor_prefix_count = len(re.findall(r'-(?:webkit|moz|ms|o)-[\w-]+\s*:', clean))

    grid_count = len(re.findall(r':\s*(?:grid|inline-grid)\b', clean))
    flex_count = len(re.findall(r':\s*(?:flex|inline-flex)\b', clean))
    pseudo_class_count = len(re.findall(r':(?:hover|focus|active|nth-child|nth-of-type|first-child|last-child|checked|disabled)\b', clean))
    pseudo_element_count = len(re.findall(r'::?(?:before|after)\b', clean))
    reset_signal_count = len(re.findall(r'\*\s*{|box-sizing\s*:\s*border-box|margin\s*:\s*0\s*;', clean))
    font_face_count = len(re.findall(r'@font-face\b', clean))
    font_family_count = len(re.findall(r'font-family\s*:', clean))
    unit_counts = {u: len(re.findall(rf'\d(?:{u})\b', clean)) for u in ('px', 'em', 'rem', '%', 'vh', 'vw')}
    distinct_units = sum(1 for v in unit_counts.values() if v > 0)

    # Selector complexity: descendant/child/sibling combinators per selector
    selectors = re.findall(r'([^{}]+){', clean)
    combinator_total = sum(len(re.findall(r'[ >~+]', s.strip())) for s in selectors) if selectors else 0
    avg_combinators = (combinator_total / len(selectors)) if selectors else 0.0

    color_format_counts = {name: len(re.findall(pat, clean)) for name, pat in _COLOR_FORMATS.items()}
    distinct_color_formats = sum(1 for v in color_format_counts.values() if v > 0)

    declaration_count = len(re.findall(r'[\w-]+\s*:\s*[^;{}]+;', clean))

    return {
        "total_lines": total_lines, "comment_count": comment_count, "comment_ratio": comment_ratio,
        "selector_count": selector_count or 1, "id_selector_count": id_selector_count,
        "class_selector_count": class_selector_count, "important_count": important_count,
        "custom_property_count": custom_property_count, "var_usage_count": var_usage_count,
        "flex_grid_count": flex_grid_count, "media_query_count": media_query_count,
        "animation_count": animation_count, "transition_count": transition_count,
        "vendor_prefix_count": vendor_prefix_count, "avg_combinators": avg_combinators,
        "distinct_color_formats": distinct_color_formats, "declaration_count": declaration_count,
        "grid_count": grid_count, "flex_count": flex_count, "pseudo_class_count": pseudo_class_count,
        "pseudo_element_count": pseudo_element_count, "reset_signal_count": reset_signal_count,
        "font_face_count": font_face_count, "font_family_count": font_family_count,
        "distinct_units": distinct_units, "raw_text": code,
        # Raw per-format/per-unit counts, exposed so cross-file aggregation
        # (project_analyzer.py) can correctly recompute "distinct" counts
        # project-wide rather than incorrectly summing already-derived
        # per-file distinct counts (which double-counts overlapping formats
        # and undercounts non-overlapping ones).
        "color_format_counts": color_format_counts, "unit_counts": unit_counts,
    }


def calculate_distribution(f: Dict[str, Any]) -> Dict[str, int]:
    scores = Counter()

    if f['important_count'] >= 2: scores["Specificity Warlord"] += 25
    if f['important_count'] >= 5: scores["Specificity Warlord"] += 20
    if f['id_selector_count'] >= 3: scores["Specificity Warlord"] += 15

    if f['custom_property_count'] >= 2: scores["Systems Thinker"] += 20
    if f['flex_grid_count'] >= 2: scores["Systems Thinker"] += 15
    if f['media_query_count'] >= 1: scores["Systems Thinker"] += 15

    if f['vendor_prefix_count'] >= 3: scores["Vendor Prefix Veteran"] += 30
    if f['vendor_prefix_count'] >= 6: scores["Vendor Prefix Veteran"] += 15

    if f['animation_count'] >= 2: scores["Animation Enthusiast"] += 25
    if f['transition_count'] >= 2: scores["Animation Enthusiast"] += 15

    if f['avg_combinators'] >= 2.5: scores["Cascade Wrangler"] += 30
    if f['avg_combinators'] >= 4: scores["Cascade Wrangler"] += 15

    if f['distinct_color_formats'] >= 3: scores["Color Chaos"] += 30
    elif f['distinct_color_formats'] == 1 and f['declaration_count'] >= 5: scores["Color Disciplinarian"] += 20

    if f['media_query_count'] >= 3: scores["Responsive Architect"] += 30
    if f['media_query_count'] >= 5: scores["Responsive Architect"] += 15

    if f['selector_count'] <= 6 and f['important_count'] == 0 and f['id_selector_count'] == 0:
        scores["Utility Minimalist"] += 25

    if f['grid_count'] >= 2 and f['grid_count'] > f['flex_count']: scores["Grid Purist"] += 30

    if f['pseudo_class_count'] >= 3 or f['pseudo_element_count'] >= 2: scores["Pseudo-Class Tactician"] += 25
    if f['pseudo_class_count'] >= 6: scores["Pseudo-Class Tactician"] += 15

    if f['reset_signal_count'] >= 2: scores["Reset Ritualist"] += 25

    if f['distinct_units'] >= 4: scores["Unit Eclectic"] += 30
    elif f['distinct_units'] <= 2 and f['declaration_count'] >= 5: scores["Unit Disciplinarian"] += 20

    if f['font_face_count'] >= 1 or f['font_family_count'] >= 3: scores["Font Curator"] += 25

    # Utility Minimalist Shield — "few selectors" shouldn't outrank a genuine,
    # more specific signature the file actually has.
    if (f['pseudo_class_count'] >= 3 or f['pseudo_element_count'] >= 2 or f['reset_signal_count'] >= 2
            or f['grid_count'] >= 2 or f['font_face_count'] >= 1 or f['distinct_units'] >= 4):
        scores["Utility Minimalist"] = 0

    if not scores or max(scores.values(), default=0) < 15:
        return {"Balanced Stylist": 60, "Utility Minimalist": 40}

    top = max(scores.values())
    for k in list(scores.keys()):
        if scores[k] == top: scores[k] += 10

    sorted_scores = dict(sorted(scores.items(), key=lambda x: x[1], reverse=True)[:3])
    total = sum(sorted_scores.values())
    pct = {k: round((v / total) * 100) for k, v in sorted_scores.items()}
    if pct:
        top_trait = max(pct, key=pct.get)
        if pct[top_trait] > 75:
            overflow = pct[top_trait] - 75
            pct[top_trait] = 75
            others = [k for k in pct if k != top_trait]
            if others:
                second = max(others, key=pct.get)
                pct[second] += overflow
    return dict(sorted(pct.items(), key=lambda x: x[1], reverse=True))


def select_traits(f: Dict[str, Any]) -> list:
    traits = []
    if f['important_count'] >= 2:
        traits.append("Reaches for !important instead of untangling the specificity that's actually fighting back.")
    if f['custom_property_count'] >= 2:
        traits.append("Sets up custom properties like a small design system.")
    if f['vendor_prefix_count'] >= 3:
        traits.append("Still writes -webkit- and -moz- prefixes out of old habit.")
    if f['animation_count'] >= 2:
        traits.append("Reaches for @keyframes and transitions whenever possible.")
    if f['avg_combinators'] >= 2.5:
        traits.append("Writes deeply nested descendant selectors instead of flat classes.")
    if f['distinct_color_formats'] >= 3:
        traits.append("Mixes hex, rgb(), and hsl() in the same file without a second thought.")
    if f['media_query_count'] >= 3:
        traits.append("Builds responsive behavior in from the start, not as an afterthought.")
    if f['id_selector_count'] >= 3:
        traits.append("Styles by #id, specificity wars be damned.")
    if f['comment_count'] > 0:
        traits.append("Leaves comments explaining why a rule exists.")
    if f['grid_count'] >= 2 and f['grid_count'] > f['flex_count']:
        traits.append("Reaches for grid before flexbox, even when flex would do.")
    if f['pseudo_class_count'] >= 3:
        traits.append("Handles interaction states — hover, focus, nth-child — as a first-class concern.")
    if f['reset_signal_count'] >= 2:
        traits.append("Starts every project by resetting the browser's defaults.")
    if f['distinct_units'] >= 4:
        traits.append("Mixes px, em, rem, and viewport units in the same file without a system.")
    if f['font_face_count'] >= 1:
        traits.append("Loads and defines its own custom fonts rather than trusting system defaults.")

    if len(traits) < 2:
        traits.append("Writes flat, low-specificity rules that don't fight each other.")
        traits.append("Doesn't reach for anything exotic.")
    return traits


def get_signature(primary: str, f: Dict[str, Any]) -> Dict[str, str]:
    vault = {
        "Specificity Warlord": {"name": "The Specificity Warlord", "text": "!important is not a last resort. It's your opening move."},
        "Systems Thinker": {"name": "The Systems Thinker", "text": "Custom properties, flexbox, media queries — you build a system, not a pile of rules."},
        "Vendor Prefix Veteran": {"name": "The Vendor Prefix Veteran", "text": "You've been burned by browser inconsistency before, and you never forgot."},
        "Animation Enthusiast": {"name": "The Animation Enthusiast", "text": "If it can transition, it will transition."},
        "Cascade Wrangler": {"name": "The Cascade Wrangler", "text": "Your selectors read like driving directions: three lefts and a descendant combinator."},
        "Color Chaos": {"name": "Color Chaos Incarnate", "text": "Hex here, rgb() there, hsl() somewhere else. Consistency is for other files."},
        "Color Disciplinarian": {"name": "The Color Disciplinarian", "text": "One color format, applied with total consistency."},
        "Responsive Architect": {"name": "The Responsive Architect", "text": "Every breakpoint accounted for. Nothing breaks below 400px."},
        "Utility Minimalist": {"name": "The Utility Minimalist", "text": "Flat, low-specificity, no drama. Just rules doing their job."},
        "Balanced Stylist": {"name": "The Balanced Stylist", "text": "Competent, unremarkable CSS that just works."},
        "Grid Purist": {"name": "The Grid Purist", "text": "Two dimensions, one layout system. Flexbox can sit this one out."},
        "Pseudo-Class Tactician": {"name": "The Pseudo-Class Tactician", "text": "Every hover, every focus ring, every nth-child — handled deliberately, not left to chance."},
        "Reset Ritualist": {"name": "The Reset Ritualist", "text": "Before a single pixel of real design happens, the browser's opinions get zeroed out."},
        "Unit Eclectic": {"name": "Unit Chaos Incarnate", "text": "px here, rem there, vh somewhere else. A unit system this is not."},
        "Unit Disciplinarian": {"name": "The Unit Disciplinarian", "text": "One unit, applied consistently, on principle."},
        "Font Curator": {"name": "The Font Curator", "text": "Typography is not an afterthought. It's the first decision you make."},
    }
    return vault.get(primary, {"name": "The Enigma", "text": "Your stylesheet defies standard classification."})


def _dimensions(f: Dict[str, Any]) -> Dict[str, int]:
    specificity = min(100, f['important_count'] * 15 + f['id_selector_count'] * 10)
    modernity = min(100, f['custom_property_count'] * 15 + f['flex_grid_count'] * 15 + f['media_query_count'] * 10)
    responsiveness = min(100, f['media_query_count'] * 20)
    consistency = 100 if f['distinct_color_formats'] <= 1 else max(0, 100 - f['distinct_color_formats'] * 25)
    complexity = min(100, round(f['avg_combinators'] * 25))
    motion = min(100, f['animation_count'] * 20 + f['transition_count'] * 12)
    return {"Specificity": specificity, "Modernity": modernity, "Responsiveness": responsiveness,
            "Consistency": consistency, "Complexity": complexity, "Motion": motion}


def analyze(code: str) -> Optional[Dict[str, Any]]:
    f = extract_features(code)
    if not f:
        return None
    dist = calculate_distribution(f)
    traits = select_traits(f)

    sorted_dist = sorted(dist.items(), key=lambda x: x[1], reverse=True)
    primary_key, primary_pct = sorted_dist[0]
    sec_key, sec_pct = (sorted_dist[1] if len(sorted_dist) > 1 else (None, 0))

    signature = get_signature(primary_key, f)
    if sec_key and (primary_pct - sec_pct) <= 12:
        signature = {
            "name": f"Dual-Core: {primary_key.split()[0]} & {sec_key.split()[0]}",
            "text": f"A rare equilibrium between {primary_key} instincts and {sec_key} habits.",
        }

    tone = "Dominant Trait Detected: " if primary_pct > 65 else ("Strong Leaning: " if primary_pct > 50 else "Complex Profile: ")
    summary_text = get_signature(primary_key, f)['text']

    profile = {
        "primary_key": primary_key,
        "primary_formatted": f"{primary_key} — {primary_pct}%",
        "composite_signature": signature,
        "base_traits": traits[:4],
        "summary": f"{tone}{summary_text}",
        "secondary_formatted": f"{sec_key} — {sec_pct}%" if sec_key and sec_pct > 10 else None,
        "radar": _dimensions(f),
        "language": "css",
    }
    return profile
