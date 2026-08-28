import re
from collections import Counter
from typing import Dict, Any, Optional

_SEMANTIC_TAGS = {'header', 'nav', 'main', 'footer', 'article', 'section', 'aside', 'figure', 'figcaption', 'time', 'mark'}
_DEPRECATED_TAGS = {'center', 'font', 'marquee', 'blink', 'big', 'strike', 'tt'}
_VOID_OR_SELF_CLOSING = {'br', 'hr', 'img', 'input', 'meta', 'link', 'source', 'area', 'col', 'embed', 'wbr'}


def extract_features(code: str) -> Dict[str, Any]:
    lines = [l for l in code.split('\n') if l.strip()]
    if not lines:
        return {}

    comment_count = len(re.findall(r'<!--.*?-->', code, re.DOTALL))
    total_lines = len(lines)
    comment_ratio = comment_count / total_lines if total_lines else 0.0

    tags = re.findall(r'<\s*([a-zA-Z][\w-]*)', code)
    tag_lower = [t.lower() for t in tags]
    tag_counts = Counter(tag_lower)

    div_count = tag_counts.get('div', 0)
    span_count = tag_counts.get('span', 0)
    semantic_count = sum(tag_counts.get(t, 0) for t in _SEMANTIC_TAGS)
    deprecated_count = sum(tag_counts.get(t, 0) for t in _DEPRECATED_TAGS)
    total_tags = len(tags) or 1

    inline_style_count = len(re.findall(r'\sstyle\s*=\s*["\']', code))
    id_count = len(re.findall(r'\sid\s*=\s*["\']', code))
    class_attr_count = len(re.findall(r'\sclass\s*=\s*["\']', code))
    img_count = tag_counts.get('img', 0)
    img_alt_count = len(re.findall(r'<img\b[^>]*\salt\s*=\s*["\'][^"\']*["\']', code))
    aria_count = len(re.findall(r'\saria-[\w-]+\s*=', code))
    event_handler_count = len(re.findall(r'\son[a-z]+\s*=\s*["\']', code))
    script_count = len(re.findall(r'<script\b', code))
    table_layout_count = tag_counts.get('table', 0)
    has_doctype = bool(re.search(r'<!DOCTYPE\s+html', code, re.IGNORECASE))
    has_viewport = bool(re.search(r'<meta[^>]+name=["\']viewport["\']', code, re.IGNORECASE))

    form_count = tag_counts.get('form', 0)
    input_count = tag_counts.get('input', 0) + tag_counts.get('textarea', 0) + tag_counts.get('select', 0)
    label_count = tag_counts.get('label', 0)
    meta_count = tag_counts.get('meta', 0)
    og_meta_count = len(re.findall(r'<meta[^>]+(?:property|name)\s*=\s*["\']og:', code, re.IGNORECASE))
    iframe_count = tag_counts.get('iframe', 0) + tag_counts.get('embed', 0) + tag_counts.get('object', 0)
    list_item_count = tag_counts.get('li', 0)
    list_container_count = tag_counts.get('ul', 0) + tag_counts.get('ol', 0)

    # Tag-stack based nesting depth, skipping void/self-closing elements.
    depth = 0
    max_depth = 0
    for m in re.finditer(r'<(/)?\s*([a-zA-Z][\w-]*)[^>]*?(/?)>', code):
        closing, name, self_closed = m.group(1), m.group(2).lower(), m.group(3)
        if name in _VOID_OR_SELF_CLOSING or self_closed:
            continue
        if closing:
            depth = max(0, depth - 1)
        else:
            depth += 1
            max_depth = max(max_depth, depth)

    return {
        "total_lines": total_lines, "comment_count": comment_count, "comment_ratio": comment_ratio,
        "div_count": div_count, "span_count": span_count, "semantic_count": semantic_count,
        "deprecated_count": deprecated_count, "total_tags": total_tags,
        "inline_style_count": inline_style_count, "id_count": id_count, "class_attr_count": class_attr_count,
        "img_count": img_count, "img_alt_count": img_alt_count, "aria_count": aria_count,
        "event_handler_count": event_handler_count, "script_count": script_count,
        "table_layout_count": table_layout_count, "has_doctype": has_doctype, "has_viewport": has_viewport,
        "max_depth": max_depth, "form_count": form_count, "input_count": input_count,
        "label_count": label_count, "meta_count": meta_count, "og_meta_count": og_meta_count,
        "iframe_count": iframe_count, "list_item_count": list_item_count,
        "list_container_count": list_container_count, "raw_text": code,
    }


def calculate_distribution(f: Dict[str, Any]) -> Dict[str, int]:
    scores = Counter()
    div_ratio = (f['div_count'] + f['span_count']) / f['total_tags']
    semantic_ratio = f['semantic_count'] / f['total_tags']

    if div_ratio > 0.35: scores["Div Soup Architect"] += 30
    if div_ratio > 0.5: scores["Div Soup Architect"] += 20
    if semantic_count := f['semantic_count']:
        if semantic_count >= 2: scores["Semantic Purist"] += 25
        if semantic_ratio > 0.15: scores["Semantic Purist"] += 20

    if f['inline_style_count'] >= 3: scores["Inline Style Renegade"] += 30
    if f['inline_style_count'] >= 6: scores["Inline Style Renegade"] += 20

    alt_coverage = (f['img_alt_count'] / f['img_count']) if f['img_count'] else 1.0
    if f['img_count'] > 0 and alt_coverage >= 0.8: scores["Accessibility Champion"] += 25
    if f['aria_count'] >= 2: scores["Accessibility Champion"] += 25
    if f['img_count'] > 0 and alt_coverage < 0.4: scores["Accessibility Afterthought"] += 30
    if f['img_count'] > 0 and f['img_alt_count'] == 0: scores["Accessibility Afterthought"] += 20

    if f['deprecated_count'] > 0: scores["Time Traveler"] += 35
    if not f['has_doctype']: scores["Time Traveler"] += 15
    if f['table_layout_count'] > 0 and f['semantic_count'] == 0: scores["Time Traveler"] += 20

    if f['event_handler_count'] >= 3: scores["Script Hoarder"] += 25
    if f['script_count'] >= 2: scores["Script Hoarder"] += 15

    if f['max_depth'] >= 7: scores["Nesting Maze Architect"] += 30
    if f['max_depth'] >= 10: scores["Nesting Maze Architect"] += 20

    if f['has_viewport'] and f['has_doctype'] and f['semantic_count'] > 0: scores["Modern Craftsman"] += 20
    if f['id_count'] == 0 and f['inline_style_count'] == 0 and f['total_tags'] < 25: scores["Minimalist Marker"] += 25
    if f['comment_ratio'] > 0.15: scores["Documentarian"] += 20

    if f['form_count'] >= 1 and f['input_count'] >= 2: scores["Form Wrangler"] += 25
    if f['form_count'] >= 1 and f['label_count'] >= f['input_count'] * 0.6: scores["Form Wrangler"] += 15

    if f['og_meta_count'] >= 2: scores["Metadata Fanatic"] += 25
    if f['meta_count'] >= 5: scores["Metadata Fanatic"] += 15

    if f['img_count'] >= 5 and f['img_count'] / f['total_tags'] > 0.15: scores["Image Hoarder"] += 30

    if f['iframe_count'] >= 1: scores["Iframe Embedder"] += 25
    if f['iframe_count'] >= 3: scores["Iframe Embedder"] += 15

    if f['list_item_count'] >= 6 and f['list_container_count'] >= 2: scores["List Lover"] += 25

    # Minimalist Marker Shield — same idea as CSS's Utility Minimalist Shield:
    # a small tag count shouldn't outrank a genuine, more specific signature.
    if (f['iframe_count'] >= 1 or f['list_item_count'] >= 6 or f['form_count'] >= 1
            or f['og_meta_count'] >= 2 or (f['img_count'] >= 5 and f['img_count'] / f['total_tags'] > 0.15)):
        scores["Minimalist Marker"] = 0

    if not scores or max(scores.values(), default=0) < 15:
        return {"Balanced Builder": 60, "Minimalist Marker": 40}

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
    if f['div_count'] + f['span_count'] > f['semantic_count'] * 3:
        traits.append("Reaches for <div> before considering whether a real tag exists for the job.")
    if f['semantic_count'] >= 3:
        traits.append("Actually uses <header>, <nav>, <main> the way they were intended.")
    if f['inline_style_count'] >= 3:
        traits.append("Writes style=\"\" directly on elements instead of reaching for a stylesheet.")
    if f['img_count'] > 0 and f['img_alt_count'] < f['img_count']:
        traits.append("Ships <img> tags without alt text and hopes nobody notices.")
    if f['aria_count'] >= 2:
        traits.append("Adds ARIA attributes without being asked to.")
    if f['deprecated_count'] > 0:
        traits.append("Still reaches for tags the spec deprecated years ago.")
    if f['event_handler_count'] >= 2:
        traits.append("Wires up onclick=\"\" directly in markup instead of in a script file.")
    if f['max_depth'] >= 6:
        traits.append("Nests containers inside containers inside containers.")
    if f['comment_count'] > 0:
        traits.append("Leaves HTML comments as breadcrumbs through the markup.")
    if not f['has_doctype']:
        traits.append("Skips the doctype and lets the browser guess.")
    if f['form_count'] >= 1 and f['input_count'] >= 2:
        traits.append("Builds real forms with real inputs, not text pretending to be one.")
    if f['og_meta_count'] >= 2:
        traits.append("Cares how the page looks when it's shared, not just when it's opened.")
    if f['img_count'] >= 5:
        traits.append("Leans heavily on images to carry the page.")
    if f['iframe_count'] >= 1:
        traits.append("Embeds someone else's content rather than building it from scratch.")
    if f['list_item_count'] >= 6:
        traits.append("Structures content as lists whenever there's an excuse to.")

    if len(traits) < 2:
        traits.append("Writes clean, unremarkable markup that does exactly what it needs to.")
        traits.append("Doesn't reach for anything fancy.")
    return traits


def get_signature(primary: str, f: Dict[str, Any]) -> Dict[str, str]:
    vault = {
        "Div Soup Architect": {"name": "The Div Soup Architect", "text": "Every element is a <div>. Semantics are for other people's codebases."},
        "Semantic Purist": {"name": "The Semantic Purist", "text": "You reach for <article> and <nav> like the spec authors intended. A rare and beautiful thing."},
        "Inline Style Renegade": {"name": "The Inline Style Renegade", "text": "Stylesheets are a social construct. style=\"\" is faster."},
        "Accessibility Champion": {"name": "The Accessibility Champion", "text": "You build for the screen reader as much as the screen."},
        "Accessibility Afterthought": {"name": "The Accessibility Afterthought", "text": "It renders. Whether everyone can use it is a problem for later."},
        "Time Traveler": {"name": "The Time Traveler", "text": "Your markup has one foot planted firmly in 2003."},
        "Script Hoarder": {"name": "The Script Hoarder", "text": "Your HTML and your JavaScript refuse to live in separate files."},
        "Nesting Maze Architect": {"name": "The Nesting Maze Architect", "text": "Somewhere past div #7 is the meaning of life. Nobody has found it."},
        "Modern Craftsman": {"name": "The Modern Craftsman", "text": "Doctype, viewport, semantic structure — you actually read the checklist."},
        "Minimalist Marker": {"name": "The Minimalist Marker", "text": "Lean, unadorned markup. No id soup, no inline styles, no drama."},
        "Documentarian": {"name": "The Documentarian", "text": "Your markup narrates itself in comments most people skip writing."},
        "Balanced Builder": {"name": "The Balanced Builder", "text": "Competent, unremarkable markup that just works."},
        "Form Wrangler": {"name": "The Form Wrangler", "text": "Real <form>, real <label>, real <input>. You build for the person filling it out."},
        "Metadata Fanatic": {"name": "The Metadata Fanatic", "text": "Every share preview, every crawler, every social card — accounted for before anyone asks."},
        "Image Hoarder": {"name": "The Image Hoarder", "text": "If it can be a picture instead of text, it will be."},
        "Iframe Embedder": {"name": "The Iframe Embedder", "text": "Why build it yourself when you can embed someone else's?"},
        "List Lover": {"name": "The List Lover", "text": "Everything that can be a <ul> is a <ul>."},
    }
    return vault.get(primary, {"name": "The Enigma", "text": "Your markup defies standard classification."})


def _dimensions(f: Dict[str, Any]) -> Dict[str, int]:
    total_tags = f['total_tags']
    semantics = min(100, round((f['semantic_count'] / total_tags) * 400))
    accessibility_num = f['aria_count'] * 15 + (f['img_alt_count'] * 10 if f['img_count'] else 20)
    accessibility = min(100, accessibility_num)
    structure = min(100, max(0, 100 - f['max_depth'] * 8))
    cleanliness = min(100, max(0, 100 - f['inline_style_count'] * 12 - f['div_count'] * 2))
    modernity = min(100, (30 if f['has_doctype'] else 0) + (30 if f['has_viewport'] else 0) + (40 if f['semantic_count'] > 0 else 0))
    scripting = min(100, f['script_count'] * 20 + f['event_handler_count'] * 15)
    return {"Semantics": semantics, "Accessibility": accessibility, "Structure": structure,
            "Cleanliness": cleanliness, "Modernity": modernity, "Scripting": scripting}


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
        "language": "html",
    }
    return profile
