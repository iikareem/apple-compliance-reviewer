"""Collect bounded lexical signals from explicitly selected React Native source files."""
import argparse
import json
from pathlib import Path
import re


PATTERNS = {
    'accessibility': {
        'PRESS_TARGET': r'<(?:Pressable|TouchableOpacity|TouchableHighlight|Button)\b',
        'LABEL': r'\b(?:accessibilityLabel|aria-label)\s*=',
        'ROLE': r'\b(?:accessibilityRole|role)\s*=',
        'SUBTREE_HIDDEN': r'\b(?:accessibilityElementsHidden|aria-hidden)\s*=\s*\{\s*true\s*\}',
    },
    'typography': {
        'TEXT': r'<(?:Text|TextInput)\b',
        'SCALING_OFF': r'\ballowFontScaling\s*=\s*\{\s*false\s*\}',
        'SCALE_LIMIT_PROP': r'\bmaxFontSizeMultiplier\s*=',
        'LINE_LIMIT_PROP': r'\bnumberOfLines\s*=',
    },
    'navigation': {
        'MODAL': r'<Modal\b',
        'SWIPE_PROP': r'\ballowSwipeDismissal\s*=',
        'CLOSE_PROP': r'\bonRequestClose\s*=',
        'NAV_ACTION': r'\.(?:goBack|navigate|pop|push|replace)\s*\(',
        'BACK_HIDDEN': r'\b(?:headerBackVisible|headerShown)\s*:\s*false\b',
    },
}
MAX_BYTES = 2 * 1024 * 1024
MAX_HITS = 40


def inspect(topic, paths):
    """Return locations only. Do not infer effective properties from a regex."""
    hits = []
    issues = []
    for path in paths:
        if path.suffix not in {'.tsx', '.jsx', '.ts', '.js'} or '.android.' in path.name:
            issues.append(dict(location=str(path), issue='OUT_OF_SCOPE'))
            continue
        try:
            if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
                raise ValueError()
            text = path.read_text(encoding='utf-8')
        except (ValueError, OSError):
            issues.append(dict(location=str(path), issue='UNREADABLE_OR_OVERSIZED'))
            continue
        for name, pattern in PATTERNS[topic].items():
            for match in re.finditer(pattern, text):
                if len(hits) == MAX_HITS:
                    issues.append(dict(issue='RESULT_LIMIT'))
                    return dict(kind='STATIC', topic=topic, signals=hits, issues=issues)
                hits.append(dict(location=str(path), line=1 + text.count('\n', 0, match.start()),
                                 signal=name))
    return dict(kind='STATIC', topic=topic, signals=hits, issues=issues)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--topic', choices=sorted(PATTERNS), required=True)
    parser.add_argument('paths', nargs='+', type=Path)
    args = parser.parse_args()
    print(json.dumps(inspect(args.topic, args.paths), separators=(',', ':')))
