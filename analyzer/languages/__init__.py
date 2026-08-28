from typing import Dict, Any, Optional

from .detect import detect_language, LANGUAGE_LABELS
from .imperative_shared import analyze_imperative
from . import html_lang, css_lang

from analyzer.feature_extractor import extract_features as extract_python
from . import javascript_lang, c_lang, cpp_lang

SUPPORTED_LANGUAGES = ['python', 'javascript', 'c', 'cpp', 'html', 'css']

_IMPERATIVE_EXTRACTORS = {
    'python': extract_python,
    'javascript': javascript_lang.extract_features,
    'c': c_lang.extract_features,
    'cpp': cpp_lang.extract_features,
}


def analyze_code(code: str, language: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Single entry point app.py calls. `language` may be an explicit
    SUPPORTED_LANGUAGES value, 'auto' (or None) to auto-detect, or an
    unrecognized string — any of which fall back to auto-detection."""
    lang = language if language in SUPPORTED_LANGUAGES else detect_language(code)

    if lang == 'html':
        profile = html_lang.analyze(code)
    elif lang == 'css':
        profile = css_lang.analyze(code)
    else:
        extract_fn = _IMPERATIVE_EXTRACTORS.get(lang, extract_python)
        profile = analyze_imperative(code, lang, extract_fn)

    if profile:
        profile['detected_language'] = lang
        profile['detected_language_label'] = LANGUAGE_LABELS.get(lang, lang.title())
    return profile
