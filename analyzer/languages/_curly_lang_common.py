import re
from typing import List, Tuple

# Control-flow / declaration keywords that look like `word(...)  {` but are
# NOT function definitions — needed so the brace-based function heuristic
# below doesn't miscount every if/for/while/switch as a "function".
_CONTROL_KEYWORDS = {
    'if', 'for', 'while', 'switch', 'catch', 'return', 'else', 'do',
    'sizeof', 'typeof', 'new', 'delete', 'throw', 'yield', 'await',
}


def strip_line_and_block_comments(code: str) -> List[str]:
    """Returns (code_with_comment_bodies_blanked, is_comment_line[]) — used
    so structural regexes below don't accidentally match keywords that only
    appear inside a comment or string literal. This is a heuristic, not a
    real tokenizer/lexer, so it can still be fooled by things like a `//`
    inside a string — an accepted tradeoff for a dependency-free approach."""
    out_lines = []
    in_block_comment = False
    for raw_line in code.split('\n'):
        line = raw_line
        if in_block_comment:
            end = line.find('*/')
            if end == -1:
                out_lines.append('')
                continue
            else:
                line = line[end + 2:]
                in_block_comment = False

        # Blank out string literals first so // or /* inside a string don't
        # get misread as the start of a real comment.
        line = re.sub(r'"(?:[^"\\]|\\.)*"', '""', line)
        line = re.sub(r"'(?:[^'\\]|\\.)*'", "''", line)

        # Block comment starting (and possibly ending) on this line
        block_start = line.find('/*')
        line_start = line.find('//')
        if block_start != -1 and (line_start == -1 or block_start < line_start):
            end = line.find('*/', block_start + 2)
            if end == -1:
                line = line[:block_start]
                in_block_comment = True
            else:
                line = line[:block_start] + line[end + 2:]
        elif line_start != -1:
            line = line[:line_start]

        out_lines.append(line)
    return out_lines


def comment_metrics(code: str) -> Tuple[int, int]:
    """Returns (comment_line_count, total_nonblank_lines) using both // and
    /* */ styles, plus doc-comment continuation lines (` * ...`)."""
    total = 0
    comments = 0
    in_block = False
    for raw in code.split('\n'):
        stripped = raw.strip()
        if not stripped:
            continue
        total += 1
        if in_block:
            comments += 1
            if '*/' in stripped:
                in_block = False
            continue
        if stripped.startswith('//'):
            comments += 1
        elif stripped.startswith('/*'):
            comments += 1
            if '*/' not in stripped:
                in_block = True
        elif stripped.startswith('*'):  # JSDoc/Doxygen continuation line
            comments += 1
    return comments, total


def brace_nesting_depth(clean_lines: List[str]) -> int:
    """Max nesting depth by brace-counting across comment-stripped lines —
    language-agnostic and immune to indentation style (spaces/tabs)."""
    depth = 0
    max_depth = 0
    for line in clean_lines:
        for ch in line:
            if ch == '{':
                depth += 1
                max_depth = max(max_depth, depth)
            elif ch == '}':
                depth = max(0, depth - 1)
    return max_depth


def count_function_defs(clean_lines: List[str], extra_keywords_to_exclude=()) -> int:
    """Heuristic function-definition counter: a name+parens+brace pattern
    not preceded by a control-flow keyword and not ending in a semicolon
    (a prototype). Joins lines first since a signature and its opening
    brace are often on separate lines in C-family formatting styles. Also
    tolerates the qualifiers and member-initializer-lists that commonly
    sit between the closing paren and the brace in C++ (override,
    noexcept, final, `: base(x), field(y)`), which a bare match would
    otherwise miss on most real class hierarchies."""
    joined = '\n'.join(clean_lines)
    # Collapse "...)\n{" (opening brace on its own line) onto one logical line
    joined = re.sub(r'\)\s*\n\s*{', ') {', joined)
    excluded = _CONTROL_KEYWORDS | set(extra_keywords_to_exclude)
    count = 0
    qualifier_gap = r'(?:\s*(?:const|override|noexcept|final))*(?:\s*:\s*[^{};]+)?\s*'
    for m in re.finditer(
        r'([A-Za-z_~][A-Za-z0-9_<>:,\s\*&]*?)\b([A-Za-z_]\w*)\s*\(([^;{}()]*)\)' + qualifier_gap + r'{',
        joined
    ):
        name = m.group(2)
        if name in excluded:
            continue
        count += 1
    return count


def extract_identifier_lengths(code: str, decl_keywords: List[str]) -> List[int]:
    """Pulls identifier lengths following declaration keywords (let/const/var,
    int/char/float, etc.) as a proxy for Python's Store-context Name nodes."""
    names = []
    kw_pattern = '|'.join(re.escape(k) for k in decl_keywords)
    for m in re.finditer(rf'\b(?:{kw_pattern})\s+\**\s*([A-Za-z_]\w*)', code):
        names.append(m.group(1))
    return names


def indent_based_depth(code_lines: List[str]) -> int:
    """Fallback structural-depth proxy via literal leading whitespace,
    used only as a secondary signal alongside brace_nesting_depth."""
    max_indent = 0
    for line in code_lines:
        stripped = line.strip()
        if stripped:
            spaces = len(line) - len(line.lstrip(' '))
            max_indent = max(max_indent, spaces // 4)
    return max_indent
