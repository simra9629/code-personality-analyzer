import re
from typing import Dict, Any
from . import _curly_lang_common as common

_DECL_KEYWORDS = ['let', 'const', 'var', 'function']


def extract_features(code: str) -> Dict[str, Any]:
    lines = code.split('\n')
    code_lines = [l for l in lines if l.strip()]
    if not code_lines:
        return {}

    comment_count, total = common.comment_metrics(code)
    comment_ratio = comment_count / total if total else 0.0
    clean_lines = common.strip_line_and_block_comments(code)
    clean_text = '\n'.join(clean_lines)

    # Functions: `function foo(...)`, arrow functions, and method shorthand
    func_count = len(re.findall(r'\bfunction\s*\*?\s*\w*\s*\(', clean_text))
    func_count += len(re.findall(r'\([^()]*\)\s*=>', clean_text))          # (a, b) => ...
    func_count += len(re.findall(r'\b\w+\s*=>', clean_text))               # a => ...
    func_count += common.count_function_defs(clean_lines)                  # class method shorthand

    class_count = len(re.findall(r'\bclass\s+\w+', clean_text))

    conditionals = len(re.findall(r'\bif\s*\(', clean_text))
    conditionals += len(re.findall(r'\bswitch\s*\(', clean_text))
    conditionals += len(re.findall(r'[^:?]\?[^.].*?:', clean_text))  # rough ternary heuristic

    loops = len(re.findall(r'\b(?:for|while)\s*\(', clean_text))
    # Functional-style iteration (.map/.filter/.reduce/.forEach) is JS's
    # idiomatic analog of Python's list comprehensions — terse, functional,
    # so it feeds the `list_comps` slot rather than `loops`.
    list_comps = len(re.findall(r'\.(?:map|filter|reduce|forEach|find|some|every|flatMap)\s*\(', clean_text))

    try_except = len(re.findall(r'\btry\s*{', clean_text))
    # `var` is JS's old function/global-scoped declaration — the closest
    # cultural analog to Python's `global` statement smell.
    global_count = len(re.findall(r'\bvar\s+\w', clean_text))
    print_count = len(re.findall(r'\bconsole\.(?:log|debug|info|warn|error)\s*\(', clean_text))

    max_indent = max(common.brace_nesting_depth(clean_lines), common.indent_based_depth(code_lines))

    names = common.extract_identifier_lengths(clean_text, _DECL_KEYWORDS)
    avg_var_length = (sum(len(n) for n in names) / len(names)) if names else 5.0

    return {
        "total_lines": len(code_lines),
        "comment_count": comment_count,
        "comment_ratio": comment_ratio,
        "raw_text": code,
        "func_count": func_count,
        "class_count": class_count,
        "try_except": try_except,
        "global_count": global_count,
        "print_count": print_count,
        "list_comps": list_comps,
        "conditionals": conditionals,
        "loops": loops,
        "max_indent": max_indent,
        "avg_var_length": avg_var_length,
        "parse_mode": "heuristic",
    }
