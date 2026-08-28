import re
from typing import Optional

# Each language gets a list of (regex, weight) signature patterns. Detection
# is just "sum the weights of what matched, highest total wins" — simple on
# purpose; this only needs to disambiguate a handful of common languages,
# not be a general-purpose language classifier.
_SIGNATURES = {
    'python': [
        (r'^\s*def\s+\w+\s*\(.*\)\s*:', 4), (r'^\s*class\s+\w+.*:\s*$', 3),
        (r'\bself\b', 3), (r'^\s*elif\b', 4), (r':\s*$', 1),
        (r'^\s*import\s+\w+', 2), (r'^\s*from\s+\w+\s+import\b', 3),
        (r'\bprint\s*\(', 1), (r'^\s*#(?!include|define|ifdef)', 2),
        (r'\blambda\b', 2), (r'\bNone\b|\bTrue\b|\bFalse\b', 1),
    ],
    'javascript': [
        (r'\bconsole\.(?:log|error|warn)\s*\(', 4), (r'\bfunction\s*\*?\s*\w*\s*\(', 2),
        (r'=>', 3), (r'\b(?:const|let|var)\s+\w+\s*=', 3), (r'\bdocument\.', 3),
        (r'\brequire\s*\(|\bimport\s+.*\bfrom\s+[\'"]', 2), (r'===|!==', 3),
        (r'\bexport\s+(?:default\s+)?(?:function|class|const)', 3),
    ],
    'cpp': [
        (r'#include\s*<iostream>', 5), (r'\bstd::', 4), (r'\bcout\b|\bcin\b', 3),
        (r'\btemplate\s*<', 4), (r'\bnullptr\b', 3), (r'::\s*\w+\s*\(', 2),
        (r'\bnamespace\s+\w+', 3), (r'\bnew\s+\w+(?:\[|\()', 1), (r'\bpublic:|private:|protected:', 3),
    ],
    'c': [
        (r'#include\s*<stdio\.h>', 5), (r'#include\s*<stdlib\.h>', 4), (r'\bprintf\s*\(', 3),
        (r'\bmalloc\s*\(|\bfree\s*\(', 3), (r'\bstruct\s+\w+\s*{', 2),
        (r'^\s*int\s+main\s*\(', 4), (r'#define\s+\w', 2),
    ],
    'html': [
        (r'<!DOCTYPE\s+html', 6), (r'</?html[\s>]', 5), (r'</?div[\s>]', 2),
        (r'</?body[\s>]|</?head[\s>]', 3), (r'</?span[\s>]', 1), (r'<[a-z][\w-]*(?:\s[^>]*)?>', 1),
    ],
    'css': [
        (r'^\s*[.#]?[\w-]+\s*{', 2), (r'@media\s*\(', 4), (r'@keyframes\s+\w', 4),
        (r'[\w-]+\s*:\s*[^;{}]+;', 2), (r'!important', 3), (r'^\s*--[\w-]+\s*:', 3),
    ],
}

LANGUAGE_LABELS = {
    'python': 'Python', 'javascript': 'JavaScript', 'c': 'C', 'cpp': 'C++',
    'html': 'HTML', 'css': 'CSS',
}


def detect_language(code: str) -> str:
    """Best-effort auto-detect; defaults to python (the app's original,
    most-expected language) when nothing scores meaningfully."""
    if not code or not code.strip():
        return 'python'

    scores = {}
    for lang, patterns in _SIGNATURES.items():
        score = 0
        for pattern, weight in patterns:
            flags = re.MULTILINE
            matches = len(re.findall(pattern, code, flags))
            if matches:
                score += weight * min(matches, 4)  # cap so one repeated token can't dominate
        scores[lang] = score

    # C++ and C share most signatures; only crown C++ if it earned C++-specific points.
    if scores.get('cpp', 0) > 0 and scores.get('cpp', 0) >= scores.get('c', 0):
        scores['c'] = 0

    best_lang = max(scores, key=scores.get)
    if scores[best_lang] <= 0:
        return 'python'
    return best_lang


def detect_language_label(code: str) -> str:
    return LANGUAGE_LABELS.get(detect_language(code), 'Python')
