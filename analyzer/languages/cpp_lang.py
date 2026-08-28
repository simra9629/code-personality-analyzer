import re
from typing import Dict, Any
from . import _curly_lang_common as common
from . import c_lang

_TYPE_KEYWORDS = ['int', 'char', 'float', 'double', 'long', 'short', 'unsigned', 'signed', 'void',
                   'auto', 'bool', 'size_t', 'string']


def extract_features(code: str) -> Dict[str, Any]:
    lines = code.split('\n')
    code_lines = [l for l in lines if l.strip()]
    if not code_lines:
        return {}

    comment_count, total = common.comment_metrics(code)
    comment_ratio = comment_count / total if total else 0.0
    clean_lines = common.strip_line_and_block_comments(code)
    clean_text = '\n'.join(clean_lines)

    func_count = common.count_function_defs(clean_lines)
    class_count = len(re.findall(r'\b(?:class|struct)\s+\w+', clean_text))

    conditionals = len(re.findall(r'\bif\s*\(', clean_text))
    conditionals += len(re.findall(r'\bswitch\s*\(', clean_text))
    conditionals += len(re.findall(r'[^:?]\?[^.].*?:', clean_text))

    loops = len(re.findall(r'\b(?:for|while)\s*\(', clean_text))
    # STL algorithms + lambdas are C++'s terse/functional idiom, analogous
    # to Python's list comprehensions.
    list_comps = len(re.findall(r'\bstd::(?:for_each|transform|sort|find|count_if|accumulate|copy_if)\s*\(', clean_text))
    list_comps += len(re.findall(r'\[\s*[&=]?\s*\]\s*\(', clean_text))  # lambda expressions

    try_except = len(re.findall(r'\btry\s*{', clean_text))
    global_count = len(re.findall(
        r'^(?!\s)(?:static\s+)?(?:int|char|float|double|long|short|unsigned|signed|bool|auto|std::string|string)\b[^();]*;',
        clean_text, re.MULTILINE
    ))
    print_count = len(re.findall(r'\bprintf\s*\(', clean_text))
    print_count += len(re.findall(r'(?:std::)?cout\s*<<', clean_text))

    max_indent = max(common.brace_nesting_depth(clean_lines), common.indent_based_depth(code_lines))

    names = common.extract_identifier_lengths(clean_text, _TYPE_KEYWORDS)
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
