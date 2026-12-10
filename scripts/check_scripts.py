#!/usr/bin/env python3
"""Non-mutating bilingual script checks; standard library only."""
import argparse
import collections
import json
from pathlib import Path
import re
import statistics
import sys

REF = Path(__file__).resolve().parents[1] / 'references'
TABLES = [json.loads((REF / ('patterns-' + lang + '.json')).read_text(encoding='utf-8')) for lang in ('zh', 'en')]

def words(text):
    return re.findall(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*|[\u4e00-\u9fff]", text.lower())

def count(text, phrase):
    text = text.replace('’', "'")
    phrase = phrase.replace('’', "'")
    if re.search('[a-z]', phrase):
        return len(re.findall(r'(?<!\w)' + re.escape(phrase) + r'(?!\w)', text, re.I))
    return text.count(phrase)

def body(text):
    match = re.search(r'^##\s+口播稿\s*\n(.*?)(?=^##\s|\Z)', text, re.M | re.S)
    return match.group(1).strip() if match else text.strip()

def packaging_issues(item, text):
    """Validate declared exact excerpts; never infer truth from a keyword."""
    if item.get('mode') != 'interview':
        return []
    issues = []
    hooks = item.get('hooks', [])
    hook = item.get('hook', '')
    if (not isinstance(hooks, list) or len(hooks) != 3
            or any(not isinstance(h, str) or not h.strip() for h in hooks)
            or len(set(hooks)) != 3 or not isinstance(hook, str)
            or hook not in hooks or not text.startswith(hook)):
        issues.append({'code': 'missing_hook', 'severity': 'error'})
    else:
        # Only the selected hook is timed; candidate quality still needs review.
        zh = len(re.findall(r'[\u4e00-\u9fff]', hook))
        en = len(re.findall(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*", hook))
        if zh / 4 + en * 60 / 140 > 3:
            issues.append({'code': 'hook_over_three_seconds', 'severity': 'error'})
    closing = item.get('closing_action', '')
    if (not isinstance(closing, str) or not closing.strip()
            or not text.endswith(closing) or not re.search(
                r'发|私信|评论|留言|收藏|存下|置顶|问我|告诉我|对照|核对|send|message|comment|save|check|ask|share|tell|profile', closing, re.I)):
        issues.append({'code': 'missing_closing_action', 'severity': 'error'})
    evidence = item.get('evidence', [])
    if (not isinstance(evidence, list) or not any(
            isinstance(e, str) and len(e.strip()) >= 6 and e in text
            and e != hook and e != closing for e in evidence)):
        issues.append({'code': 'missing_concrete_evidence', 'severity': 'error'})
    return issues

def check(items, target=30):
    results = []
    starts = collections.defaultdict(list)
    endings = collections.defaultdict(list)
    for index, item in enumerate(items):
        text = body(item['text'])
        ident = str(item.get('id', index + 1))
        issues = []
        tokens = words(text)
        if len(tokens) >= 5:
            starts[' '.join(tokens[:5])].append(ident)
        hits = {}
        for table in TABLES:
            for phrase in table['banned'] + table['ai']:
                n = count(text, phrase)
                if n:
                    hits[phrase] = n
        if hits:
            issues.append({'code': 'phrase_hit', 'hits': hits})
        meta = {p: count(text, p) for t in TABLES for p in t.get('meta_narration', []) if count(text, p)}
        if meta:
            issues.append({'code': 'spoken_meta_narration', 'severity': 'error', 'hits': meta})
        disclaimers = {p: count(text, p) for t in TABLES for p in t['disclaimers'] if count(text, p)}
        if disclaimers:
            issues.append({'code': 'spoken_disclaimer', 'severity': 'error', 'hits': disclaimers})
        # Decimal numbers must stay inside a sentence. Slash marks are pauses, not sentences.
        sentences = [s.strip() for s in re.split(r'(?<!\d)[.!?。！？]+|[!?。！？]+|\.(?!\d)', text) if words(s)]
        lengths = [len(words(s)) for s in sentences]
        if len(lengths) >= 4 and item.get('check_scope') != 'microcopy':
            mean = statistics.mean(lengths)
            sd = statistics.pstdev(lengths)
            if mean and sd / mean < 0.15:
                issues.append({'code': 'uniform_sentence_length', 'mean': round(mean, 2), 'sd': round(sd, 2)})
        zh = len(re.findall(r'[\u4e00-\u9fff]', text))
        en = len(re.findall(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*", text))
        seconds = zh / 4 + en * 60 / 140
        limit = item.get('target_seconds', target)
        if not isinstance(limit, (int, float)) or isinstance(limit, bool) or limit <= 0:
            raise ValueError('target_seconds must be positive')
        microcopy = item.get('check_scope') == 'microcopy'
        if not microcopy and seconds < limit * 0.85:
            issues.append({'code': 'under_duration', 'severity': 'error', 'estimated_seconds': round(seconds, 1), 'minimum_seconds': round(limit * 0.85, 1)})
        if seconds > limit:
            issues.append({'code': 'over_duration', 'severity': 'error', 'estimated_seconds': round(seconds, 1), 'target_seconds': limit})
        # Chinese has no whitespace word boundary: use an explicit character proxy.
        sentence_units = [len(re.findall(r'[\u4e00-\u9fff]', s)) if zh > en else len(words(s)) for s in sentences]
        long_threshold = 25 if zh > en else 15
        short_threshold = 10 if zh > en else 7
        long_count = sum(n >= long_threshold for n in sentence_units)
        short_ratio = sum(n <= short_threshold for n in sentence_units) / len(sentence_units) if sentence_units else 0
        if not microcopy and zh <= en and long_count < 2:
            issues.append({'code': 'insufficient_long_sentences', 'severity': 'error', 'actual': long_count, 'required': 2, 'threshold': long_threshold})
        if not microcopy and zh <= en and short_ratio > 0.5:
            issues.append({'code': 'too_many_short_sentences', 'severity': 'warning', 'ratio': round(short_ratio, 3)})
        # Count Chinese characters, excluding punctuation, in every spoken sentence.
        # Commas, semicolons and newlines intentionally do not reset the count.
        for sentence_index, sentence in enumerate(sentences, 1):
            chars = len(re.findall(r'[\u4e00-\u9fff]', sentence))
            if chars > 30:
                issues.append({'code': 'chinese_sentence_too_long', 'severity': 'warning',
                               'sentence': sentence_index, 'chinese_characters': chars,
                               'maximum': 30, 'text': sentence})
        # Marketing checks (v1.2): a run of choppy Chinese sentences, a missing
        # "who we are" line, and too many peer-level terms are warnings only.
        if not microcopy and zh > en:
            run = 0
            for sentence in sentences:
                chars = len(re.findall(r'[\u4e00-\u9fff]', sentence))
                run = run + 1 if chars < 12 else 0
                if run >= 4:
                    issues.append({'code': 'choppy_chinese_sentences', 'severity': 'warning', 'consecutive_short': run})
                    break
        if not microcopy:
            if not any(count(text, p) for t in TABLES for p in t.get('identity', [])):
                issues.append({'code': 'missing_identity_line', 'severity': 'warning'})
            jargon = sorted({p for t in TABLES for p in t.get('jargon', []) if count(text, p)})
            if len(jargon) > 2:
                issues.append({'code': 'too_much_jargon_may_attract_peers', 'severity': 'warning', 'terms': jargon})
        # Only the last sentence is considered a closing action. Canonicalize variants.
        last = sentences[-1].lower() if sentences else ''
        actions = set()
        for table in TABLES:
            for key, phrases in table['actions'].items():
                if any(count(last, p) for p in phrases):
                    actions.add(key)
        for key in actions:
            endings[key].append(ident)
        if not microcopy and not actions:
            issues.append({'code': 'missing_contact_action', 'severity': 'warning'})
        if not microcopy:
            issues.extend(packaging_issues(item, text))
        results.append({'id': ident, 'estimated_seconds': round(seconds, 1), 'check_scope': 'microcopy' if microcopy else 'spoken', 'word_count': en, 'chinese_characters': zh, 'target_words': round(limit * 140 / 60, 1), 'long_sentences': long_count, 'short_sentence_ratio': round(short_ratio, 3), 'issues': issues})
    batch = []
    for opening, ids in starts.items():
        if len(ids) > 1:
            batch.append({'code': 'repeated_opening', 'first_five_words': opening, 'ids': ids})
    for action, ids in endings.items():
        if len(ids) > 1:
            batch.append({'code': 'repeated_ending_action', 'action': action, 'ids': ids, 'exceeds_twice': len(ids) > 2})
    identity_openers = [r['id'] for r, item in zip(results, items)
                        if re.search(r'我是|I\'m |I am ', body(item['text']))]
    if len(results) >= 3 and len(identity_openers) > len(results) / 3:
        batch.append({'code': 'too_many_self_intros', 'severity': 'warning', 'ids': identity_openers,
                      'note': '一批里最多三分之一用“我是……”自我介绍，其余用“我们……”的做法带出'})
    return {'note': 'Heuristic checks only; no edits or factual verification. Errors and warnings are listed separately.', 'scripts': results, 'batch_issues': batch}

def load(path, target=30):
    raw = sys.stdin.read() if path == '-' else Path(path).read_text(encoding='utf-8')
    if path.endswith('.json') or (path == '-' and raw.lstrip().startswith('[')):
        data = json.loads(raw)
        if not isinstance(data, list) or not data:
            raise ValueError('JSON must be a nonempty array')
        return [{'id': str(i+1), 'text': x} if isinstance(x, str) else x for i, x in enumerate(data)]
    item = {'id': Path(path).stem, 'text': raw}
    if re.search(r'^用法：采访改稿\s*$', raw, re.M):
        from stamp_script import units
        return units(raw, 'interview', target)
    return [item]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths', nargs='+')
    parser.add_argument('--target-seconds', type=float, default=30)
    args = parser.parse_args()
    try:
        items = [item for path in args.paths for item in load(path, args.target_seconds)]
        if any(not isinstance(x, dict) or not isinstance(x.get('text'), str) or not x['text'].strip() for x in items):
            raise ValueError('Each item needs nonempty text')
        result = check(items, args.target_seconds)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if any(issue.get('severity') == 'error' for row in result['scripts'] for issue in row['issues']):
            raise SystemExit(1)
    except (OSError, ValueError, TypeError) as error:
        parser.exit(2, str(error) + '\n')

if __name__ == '__main__':
    main()
