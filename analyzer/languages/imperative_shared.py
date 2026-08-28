from typing import Dict, Any, Optional
from analyzer.rule_engine import calculate_distribution, select_traits
from analyzer.archetype_mapper import map_profile
from analyzer.dimensions import calculate_dimensions

# The "Pythonic Wizard" archetype's name/flavor text is Python-specific by
# name. JS/C/C++ can still legitimately earn this archetype (functional
# idioms, STL algorithms, pointer work), so rather than hide the archetype
# for other languages we relabel it to something true to that language,
# post-processing the shared engine's output rather than forking the
# scoring logic itself.
_WIZARD_ALIAS = {
    'javascript': {
        'name': 'JS Sorcerer',
        'sig_name': 'The Prototype Bender',
        'sig_text': "You bend the language's dynamic quirks into terse, clever incantations most devs wouldn't dare attempt.",
        'summary': "You lean on JavaScript's functional idioms and dynamic flexibility to compress complex logic into dense, expressive one-liners.",
    },
    'c': {
        'name': 'Pointer Sorcerer',
        'sig_name': 'The Memory Whisperer',
        'sig_text': 'You bend raw memory to your will with a precision most developers are too afraid to attempt.',
        'summary': 'You work close to the metal, using pointers and manual memory control most developers steer well clear of.',
    },
    'cpp': {
        'name': 'Template Sorcerer',
        'sig_name': 'The Metaprogrammer',
        'sig_text': 'You bend the compiler itself to your will, turning templates and STL algorithms into a second language.',
        'summary': "You lean on templates, STL algorithms, and modern C++ idioms to compress complex logic into dense, powerful abstractions.",
    },
}

_PRINT_LABELS = {
    'python': 'print()', 'javascript': 'console.log()', 'c': 'printf()', 'cpp': 'printf()/cout',
}


def _relabel_wizard(profile: Dict[str, Any], lang: str) -> Dict[str, Any]:
    alias = _WIZARD_ALIAS.get(lang)
    if not alias:
        return profile
    if profile.get('primary_key') == 'Pythonic Wizard':
        pct = profile['primary_formatted'].split('—')[-1].strip()
        profile['primary_formatted'] = f"{alias['name']} — {pct}"
        profile['composite_signature'] = {'name': alias['sig_name'], 'text': alias['sig_text']}
        profile['summary'] = profile['summary'].split(': ', 1)[0] + ': ' + alias['summary']
    if profile.get('secondary_formatted') and profile['secondary_formatted'].startswith('Pythonic Wizard'):
        pct = profile['secondary_formatted'].split('—')[-1].strip()
        profile['secondary_formatted'] = f"{alias['name']} — {pct}"
    return profile


def analyze_imperative(code: str, lang: str, extract_fn) -> Optional[Dict[str, Any]]:
    """Shared pipeline for any language whose feature dict matches the
    contract rule_engine.py expects (Python, JavaScript, C, C++)."""
    feat = extract_fn(code)
    if not feat:
        return None

    dist = calculate_distribution(feat)
    traits = select_traits(feat, print_fn_label=_PRINT_LABELS.get(lang, 'print()'))
    profile = map_profile(dist, traits, feat)
    if not profile:
        return None

    profile = _relabel_wizard(profile, lang)
    profile['radar'] = calculate_dimensions(feat)
    profile['language'] = lang
    return profile
