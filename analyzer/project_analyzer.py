import os
import zipfile
import io
from collections import defaultdict, Counter
from typing import Dict, Any, List, Optional, Tuple

from analyzer.feature_extractor import extract_features as extract_python
from analyzer.languages import javascript_lang, c_lang, cpp_lang, html_lang, css_lang
from analyzer.languages.imperative_shared import analyze_imperative
from analyzer.languages.detect import LANGUAGE_LABELS

EXT_TO_LANG = {
    '.py': 'python',
    '.js': 'javascript', '.jsx': 'javascript', '.mjs': 'javascript', '.cjs': 'javascript',
    '.ts': 'javascript', '.tsx': 'javascript',  # approximated — no dedicated TypeScript extractor yet
    '.c': 'c', '.h': 'c',
    '.cpp': 'cpp', '.cc': 'cpp', '.cxx': 'cpp', '.hpp': 'cpp', '.hh': 'cpp', '.hxx': 'cpp',
    '.html': 'html', '.htm': 'html',
    '.css': 'css',
}

_IGNORE_DIR_PARTS = {
    'node_modules', '__pycache__', '.git', '.svn', '.hg', 'dist', 'build',
    'vendor', '.venv', 'venv', 'env', '.idea', '.vscode', 'target', 'out',
    '.next', '.nuxt', 'coverage', '.pytest_cache', 'site-packages',
}

MAX_TOTAL_UNCOMPRESSED_BYTES = 8 * 1024 * 1024   # 8 MB across the whole project
MAX_FILES = 300
MAX_SINGLE_FILE_BYTES = 600 * 1024               # 600 KB per file inside a zip
MAX_UPLOAD_FILE_BYTES = 2 * 1024 * 1024          # 2 MB for a single (non-zip) upload

_IMPERATIVE_EXTRACTORS = {
    'python': extract_python,
    'javascript': javascript_lang.extract_features,
    'c': c_lang.extract_features,
    'cpp': cpp_lang.extract_features,
}

_IMPERATIVE_SUM_KEYS = [
    'total_lines', 'comment_count', 'func_count', 'class_count', 'try_except',
    'global_count', 'print_count', 'list_comps', 'conditionals', 'loops',
]

_HTML_SUM_KEYS = [
    'total_lines', 'comment_count', 'div_count', 'span_count', 'semantic_count',
    'deprecated_count', 'total_tags', 'inline_style_count', 'id_count',
    'class_attr_count', 'img_count', 'img_alt_count', 'aria_count',
    'event_handler_count', 'script_count', 'table_layout_count', 'form_count',
    'input_count', 'label_count', 'meta_count', 'og_meta_count', 'iframe_count',
    'list_item_count', 'list_container_count',
]

_CSS_SUM_KEYS = [
    'total_lines', 'comment_count', 'selector_count', 'id_selector_count',
    'class_selector_count', 'important_count', 'custom_property_count',
    'var_usage_count', 'flex_grid_count', 'media_query_count', 'animation_count',
    'transition_count', 'vendor_prefix_count', 'declaration_count', 'grid_count',
    'flex_count', 'pseudo_class_count', 'pseudo_element_count', 'reset_signal_count',
    'font_face_count', 'font_family_count',
]

_PRINT_LABELS = {'python': 'print()', 'javascript': 'console.log()', 'c': 'printf()', 'cpp': 'printf()/cout'}


class ProjectTooLargeError(Exception):
    pass


def _lang_for_path(path: str) -> Optional[str]:
    ext = os.path.splitext(path)[1].lower()
    return EXT_TO_LANG.get(ext)


def _should_skip(path: str) -> bool:
    parts = path.replace('\\', '/').split('/')
    if any(p in _IGNORE_DIR_PARTS for p in parts[:-1]):
        return True
    name = parts[-1]
    if not name or name.startswith('.'):
        return True
    return False


def _read_zip_sources(file_bytes: bytes) -> Tuple[Dict[str, List[str]], Dict[str, int]]:
    """Returns ({lang: [file_contents...]}, {lang: total_lines}) for every
    recognized source file in the zip, applying skip rules and size limits."""
    sources: Dict[str, List[str]] = defaultdict(list)
    lines_by_lang: Dict[str, int] = defaultdict(int)
    total_bytes = 0
    file_count = 0

    with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            if _should_skip(info.filename):
                continue
            lang = _lang_for_path(info.filename)
            if not lang:
                continue
            if info.file_size > MAX_SINGLE_FILE_BYTES:
                continue  # silently skip oversized individual files rather than failing the whole upload

            file_count += 1
            if file_count > MAX_FILES:
                raise ProjectTooLargeError(f"Project has more than {MAX_FILES} recognized source files.")
            total_bytes += info.file_size
            if total_bytes > MAX_TOTAL_UNCOMPRESSED_BYTES:
                raise ProjectTooLargeError("Project exceeds the 8MB analysis limit.")

            try:
                content = zf.read(info.filename).decode('utf-8', errors='ignore')
            except Exception:
                continue
            sources[lang].append(content)
            lines_by_lang[lang] += content.count('\n') + 1

    return sources, lines_by_lang


def _pick_dominant_language(lines_by_lang: Dict[str, int]) -> Optional[str]:
    if not lines_by_lang:
        return None
    return max(lines_by_lang, key=lines_by_lang.get)


def _aggregate_imperative(feature_dicts: List[Dict[str, Any]]) -> Dict[str, Any]:
    agg = {k: sum(f.get(k, 0) for f in feature_dicts) for k in _IMPERATIVE_SUM_KEYS}
    total_lines = agg['total_lines'] or 1
    agg['comment_ratio'] = agg['comment_count'] / total_lines

    weighted_var_len = sum(f.get('avg_var_length', 5.0) * f.get('total_lines', 0) for f in feature_dicts)
    agg['avg_var_length'] = (weighted_var_len / total_lines) if total_lines else 5.0
    agg['max_indent'] = max((f.get('max_indent', 0) for f in feature_dicts), default=0)
    agg['raw_text'] = '\n'.join(f.get('raw_text', '') for f in feature_dicts)[:200_000]
    agg['parse_mode'] = 'aggregate'
    return agg


def _aggregate_html(feature_dicts: List[Dict[str, Any]]) -> Dict[str, Any]:
    agg = {k: sum(f.get(k, 0) for f in feature_dicts) for k in _HTML_SUM_KEYS}
    agg['total_tags'] = agg['total_tags'] or 1
    agg['comment_ratio'] = agg['comment_count'] / (agg['total_lines'] or 1)
    agg['has_doctype'] = any(f.get('has_doctype') for f in feature_dicts)
    agg['has_viewport'] = any(f.get('has_viewport') for f in feature_dicts)
    agg['max_depth'] = max((f.get('max_depth', 0) for f in feature_dicts), default=0)
    agg['raw_text'] = '\n'.join(f.get('raw_text', '') for f in feature_dicts)[:200_000]
    return agg


def _aggregate_css(feature_dicts: List[Dict[str, Any]]) -> Dict[str, Any]:
    agg = {k: sum(f.get(k, 0) for f in feature_dicts) for k in _CSS_SUM_KEYS}
    agg['selector_count'] = agg['selector_count'] or 1
    agg['comment_ratio'] = agg['comment_count'] / (agg['total_lines'] or 1)

    weighted_combinators = sum(f.get('avg_combinators', 0) * f.get('selector_count', 1) for f in feature_dicts)
    agg['avg_combinators'] = weighted_combinators / agg['selector_count']

    # Recombine the RAW per-format/per-unit counts (not each file's already-
    # derived "distinct" count, which can't be correctly summed — two files
    # that each use only hex would wrongly sum to "2 distinct formats").
    color_totals = Counter()
    unit_totals = Counter()
    for f in feature_dicts:
        color_totals.update(f.get('color_format_counts', {}))
        unit_totals.update(f.get('unit_counts', {}))
    agg['distinct_color_formats'] = sum(1 for v in color_totals.values() if v > 0)
    agg['distinct_units'] = sum(1 for v in unit_totals.values() if v > 0)

    agg['raw_text'] = '\n'.join(f.get('raw_text', '') for f in feature_dicts)[:200_000]
    return agg


def analyze_project(file_bytes: bytes, is_zip: bool, filename: str = '') -> Dict[str, Any]:
    """Entry point for both zip uploads and single-file uploads.
    Returns a normal profile dict (same shape as analyze_code) plus a
    `project_meta` block describing what was actually analyzed."""
    if is_zip:
        sources, lines_by_lang = _read_zip_sources(file_bytes)
        dominant_lang = _pick_dominant_language(lines_by_lang)
        if not dominant_lang:
            return {'error': "No recognized source files found in the archive (supported: .py, .js, .c, .cpp, .html, .css and related extensions)."}
        file_texts = sources[dominant_lang]
        file_count = len(file_texts)
        skipped_languages = {LANGUAGE_LABELS.get(l, l): sum(1 for _ in sources[l]) for l in sources if l != dominant_lang}
    else:
        if len(file_bytes) > MAX_UPLOAD_FILE_BYTES:
            return {'error': 'File exceeds the 2MB single-file upload limit.'}
        lang = _lang_for_path(filename)
        if not lang:
            return {'error': f"Unrecognized file type for '{filename}'. Supported: .py, .js, .c, .cpp, .html, .css and related extensions."}
        dominant_lang = lang
        file_texts = [file_bytes.decode('utf-8', errors='ignore')]
        file_count = 1
        skipped_languages = {}

    if not file_texts:
        return {'error': 'No readable content found.'}

    if dominant_lang in ('html', 'css'):
        module = html_lang if dominant_lang == 'html' else css_lang
        feature_dicts = [module.extract_features(t) for t in file_texts]
        feature_dicts = [f for f in feature_dicts if f]
        if not feature_dicts:
            return {'error': 'No analyzable content found in the uploaded file(s).'}
        agg = _aggregate_html(feature_dicts) if dominant_lang == 'html' else _aggregate_css(feature_dicts)

        dist = module.calculate_distribution(agg)
        traits = module.select_traits(agg)
        sorted_dist = sorted(dist.items(), key=lambda x: x[1], reverse=True)
        primary_key, primary_pct = sorted_dist[0]
        sec_key, sec_pct = (sorted_dist[1] if len(sorted_dist) > 1 else (None, 0))
        signature = module.get_signature(primary_key, agg)
        if sec_key and (primary_pct - sec_pct) <= 12:
            signature = {"name": f"Dual-Core: {primary_key.split()[0]} & {sec_key.split()[0]}",
                         "text": f"A rare equilibrium between {primary_key} instincts and {sec_key} habits."}
        tone = "Dominant Trait Detected: " if primary_pct > 65 else ("Strong Leaning: " if primary_pct > 50 else "Complex Profile: ")
        profile = {
            "primary_key": primary_key,
            "primary_formatted": f"{primary_key} — {primary_pct}%",
            "composite_signature": signature,
            "base_traits": traits[:4],
            "summary": f"{tone}{module.get_signature(primary_key, agg)['text']}",
            "secondary_formatted": f"{sec_key} — {sec_pct}%" if sec_key and sec_pct > 10 else None,
            "radar": module._dimensions(agg),
            "language": dominant_lang,
        }
    else:
        extract_fn = _IMPERATIVE_EXTRACTORS.get(dominant_lang, extract_python)
        feature_dicts = [extract_fn(t) for t in file_texts]
        feature_dicts = [f for f in feature_dicts if f]
        if not feature_dicts:
            return {'error': 'No analyzable content found in the uploaded file(s).'}
        agg = _aggregate_imperative(feature_dicts)

        from analyzer.rule_engine import calculate_distribution, select_traits
        from analyzer.archetype_mapper import map_profile
        from analyzer.dimensions import calculate_dimensions
        from analyzer.languages.imperative_shared import _relabel_wizard

        dist = calculate_distribution(agg)
        traits = select_traits(agg, print_fn_label=_PRINT_LABELS.get(dominant_lang, 'print()'))
        profile = map_profile(dist, traits, agg)
        if not profile:
            return {'error': 'Engine returned an empty profile.'}
        profile = _relabel_wizard(profile, dominant_lang)
        profile['radar'] = calculate_dimensions(agg)
        profile['language'] = dominant_lang

    profile['detected_language'] = dominant_lang
    profile['detected_language_label'] = LANGUAGE_LABELS.get(dominant_lang, dominant_lang.title())
    profile['project_meta'] = {
        'file_count': file_count,
        'total_lines': sum(t.count('\n') + 1 for t in file_texts),
        'is_project': is_zip and file_count > 1,
        'skipped_languages': skipped_languages,
    }
    return profile
