import ast
import re
from typing import Dict, Any

_BUILTIN_IDIOMS = (
    "Counter(", "defaultdict(", "groupby(", "zip(", "map(", "filter(",
    "set(", "enumerate(", "lambda", "sorted(", "reduce(",
)


class _StructuralVisitor(ast.NodeVisitor):
    """Single-pass AST walk that collects every structural signal the rule
    engine needs. Depth is tracked explicitly so nesting reflects real
    code structure rather than literal whitespace."""

    def __init__(self):
        self.func_count = 0
        self.class_count = 0
        self.try_except = 0
        self.global_count = 0
        self.print_count = 0
        self.comprehensions = 0
        self.conditionals = 0
        self.loops = 0
        self.max_depth = 0
        self.var_names = []
        self._depth = 0

    def _visit_nested(self, node):
        self._depth += 1
        self.max_depth = max(self.max_depth, self._depth)
        self.generic_visit(node)
        self._depth -= 1

    def visit_FunctionDef(self, node):
        self.func_count += 1
        self._visit_nested(node)

    def visit_AsyncFunctionDef(self, node):
        self.func_count += 1
        self._visit_nested(node)

    def visit_ClassDef(self, node):
        self.class_count += 1
        self._visit_nested(node)

    def visit_If(self, node):
        # Python parses `elif` as a nested If in orelse, so a chain of
        # if/elif/elif naturally counts each branch — matching how the
        # old regex counted every `if`/`elif` keyword occurrence.
        self.conditionals += 1
        self._visit_nested(node)

    def visit_IfExp(self, node):
        # Ternary `a if cond else b` — still conditional thinking.
        self.conditionals += 1
        self.generic_visit(node)

    def visit_For(self, node):
        self.loops += 1
        self._visit_nested(node)

    def visit_AsyncFor(self, node):
        self.loops += 1
        self._visit_nested(node)

    def visit_While(self, node):
        self.loops += 1
        self._visit_nested(node)

    def visit_Try(self, node):
        self.try_except += 1
        self._visit_nested(node)

    def visit_With(self, node):
        self._visit_nested(node)

    def visit_AsyncWith(self, node):
        self._visit_nested(node)

    def visit_Global(self, node):
        self.global_count += 1
        self.generic_visit(node)

    def visit_Call(self, node):
        if isinstance(node.func, ast.Name) and node.func.id == "print":
            self.print_count += 1
        self.generic_visit(node)

    def visit_ListComp(self, node):
        self.comprehensions += 1
        self.generic_visit(node)

    def visit_SetComp(self, node):
        self.comprehensions += 1
        self.generic_visit(node)

    def visit_DictComp(self, node):
        self.comprehensions += 1
        self.generic_visit(node)

    def visit_GeneratorExp(self, node):
        self.comprehensions += 1
        self.generic_visit(node)

    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Store):
            self.var_names.append(node.id)
        self.generic_visit(node)


def _extract_via_ast(code: str) -> Dict[str, Any]:
    tree = ast.parse(code)
    visitor = _StructuralVisitor()
    visitor.visit(tree)

    avg_var_length = (
        sum(len(n) for n in visitor.var_names) / len(visitor.var_names)
        if visitor.var_names else 5.0
    )

    return {
        "func_count": visitor.func_count,
        "class_count": visitor.class_count,
        "try_except": visitor.try_except,
        "global_count": visitor.global_count,
        "print_count": visitor.print_count,
        "list_comps": visitor.comprehensions,
        "conditionals": visitor.conditionals,
        "loops": visitor.loops,
        "max_indent": visitor.max_depth,
        "avg_var_length": avg_var_length,
        "parse_mode": "ast",
    }


def _extract_via_regex(code: str, code_lines: list) -> Dict[str, Any]:
    """Degraded-accuracy fallback for code that doesn't parse (incomplete
    snippets, syntax errors). Keeps the analyzer usable even on broken
    paste-ins, at the cost of the false-positive risk regex carries
    (matching keywords inside strings/comments, missing multi-line
    comprehensions, etc.) — acceptable only because AST already failed.
    """
    max_indent = 0
    for line in code_lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            spaces = len(line) - len(line.lstrip(" "))
            level = spaces // 4
            max_indent = max(max_indent, level)

    func_count = len(re.findall(r"\bdef\s+\w+", code))
    class_count = len(re.findall(r"\bclass\s+\w+", code))
    try_except = len(re.findall(r"\btry\s*:", code))
    global_count = len(re.findall(r"\bglobal\s+\w", code))
    print_count = len(re.findall(r"\bprint\s*\(", code))
    list_comps = len(re.findall(r"[\[\{](?:[^\[\]\{\}]|\n)*?\bfor\b(?:[^\[\]\{\}]|\n)*?[\]\}]", code))
    conditionals = len(re.findall(r"\b(?:if|elif)\b", code))
    loops = len(re.findall(r"\b(?:for|while)\b", code))

    words = re.findall(r"\b[a-z_][a-z0-9_]*\b", code.lower())
    keywords = {
        'def', 'class', 'import', 'from', 'if', 'else', 'elif', 'try', 'except',
        'for', 'in', 'while', 'return', 'global', 'print', 'and', 'or', 'not',
        'true', 'false', 'none', 'pass', 'break', 'continue', 'with', 'as',
        'lambda', 'yield', 'raise', 'finally', 'is', 'del', 'assert',
    }
    vars_only = [w for w in words if w not in keywords]
    avg_var_length = (sum(len(w) for w in vars_only) / len(vars_only)) if vars_only else 5.0

    return {
        "func_count": func_count,
        "class_count": class_count,
        "try_except": try_except,
        "global_count": global_count,
        "print_count": print_count,
        "list_comps": list_comps,
        "conditionals": conditionals,
        "loops": loops,
        "max_indent": int(max_indent),
        "avg_var_length": avg_var_length,
        "parse_mode": "regex_fallback",
    }


def extract_features(code: str) -> Dict[str, Any]:
    """
    Parses raw source code into a mathematical feature dictionary.
    Structural signals (functions, classes, branches, loops, nesting depth,
    comprehensions, etc.) are derived from Python's actual AST whenever the
    snippet parses cleanly, which sidesteps the classic regex pitfalls:
    matching keywords inside strings/comments/docstrings, missing multi-line
    comprehensions, and mis-measuring nesting depth on non-4-space indent
    styles. If the snippet doesn't parse (incomplete paste, syntax error),
    we fall back to the old regex heuristics so the tool stays usable.
    """
    lines = code.split('\n')
    code_lines = [line for line in lines if line.strip()]

    if not code_lines:
        return {}  # Failsafe for empty payload

    # Comment metrics stay text-based: Python's ast module discards
    # comments entirely, so there's no AST node to count here.
    comment_count = sum(1 for line in code_lines if line.strip().startswith('#'))
    comment_ratio = comment_count / len(code_lines) if code_lines else 0.0

    try:
        structural = _extract_via_ast(code)
    except SyntaxError:
        structural = _extract_via_regex(code, code_lines)

    return {
        "total_lines": len(code_lines),
        "comment_count": comment_count,
        "comment_ratio": comment_ratio,
        "raw_text": code,  # Passed through for keyword checks
        **structural,
    }
