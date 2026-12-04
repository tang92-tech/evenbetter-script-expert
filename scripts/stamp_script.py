#!/usr/bin/env python3
"""Run checks against actual script sections and attach a traceable skill stamp."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from check_scripts import check

ROOT = Path(__file__).resolve().parents[1]
MARK = re.compile(r'<!-- script-expert-stamp -->\n.*?<!-- /script-expert-stamp -->\n?', re.S)


def canonical(text):
    return MARK.sub('', text)


def sections(text):
    matches = list(re.finditer(r'^##\s+(.+?)\s*$', text, re.M))
    return {m.group(1): text[m.end(): matches[i+1].start() if i+1 < len(matches) else len(text)].strip()
            for i, m in enumerate(matches)}


def units(text, mode, seconds):
    parts = sections(text)
    if mode == 'new':
        fields = ['口播稿']
    elif mode == 'interview':
        fields = ['中文口播稿', '英文念稿']
    else:
        hooks = re.findall(r'^- H([1-5])[：:]\s*(.+)$', parts.get('开头3秒候选', ''), re.M)
        if sorted(h for h, _ in hooks) != list('12345'):
            raise ValueError('old-video needs five H1-H5 hooks')
        selected = parts.get('选用开头', '')
        if not any('H'+h in selected and phrase in selected for h, phrase in hooks):
            raise ValueError('selected hook must include one candidate ID and its exact text')
        result = [{'id': 'H'+h, 'text': phrase, 'target_seconds': 3, 'check_scope': 'microcopy'} for h, phrase in hooks]
        for name in ['屏幕大字', '结尾一句', '标题', '发布文案', '标签', '越南语版本', '西班牙语版本']:
            if not parts.get(name):
                raise ValueError('missing section: '+name)
            # Full translated packages are lexical checks; not English speech timing.
            result.append({'id': name, 'text': parts[name], 'target_seconds': 10000, 'check_scope': 'microcopy'})
        return result
    if any(not parts.get(name) for name in fields):
        raise ValueError('missing spoken section: '+', '.join(fields))
    result = [{'id': name, 'text': parts[name], 'target_seconds': seconds} for name in fields]
    if mode == 'interview':
        # Each language needs matching excerpts; Chinese candidates cannot validate English.
        for item, suffix in zip(result, ['', '（英文）']):
            item.update(mode='interview',
                hooks=re.findall(r'^- H[1-3][：:]\s*(.+)$', parts.get('三种开头'+suffix, ''), re.M),
                hook=parts.get('选用开头'+suffix, ''),
                closing_action=parts.get('下一个动作'+suffix, ''),
                evidence=re.findall(r'^-\s+(.+)$', parts.get('具体实力或例子'+suffix, ''), re.M))
    return result


def stamp(path, mode, seconds=45):
    path = Path(path)
    clean = canonical(path.read_text(encoding='utf-8'))
    if not re.search(r'^生成工具：Codex（实际使用技能）\s*$', clean, re.M):
        raise ValueError('only declared Codex skill output can receive a skill stamp; portable drafts remain unchecked standard edition')
    actual = units(clean, mode, seconds)
    result = check(actual, seconds)
    issues = sum(len(row['issues']) for row in result['scripts']) + len(result['batch_issues'])
    errors = sum(issue.get('severity') == 'error' for row in result['scripts'] for issue in row['issues'])
    version = (ROOT / 'VERSION').read_text().strip()
    report = {'version': version, 'mode': mode, 'target_seconds': seconds,
              'script_sha256': hashlib.sha256(clean.encode()).hexdigest(),
              'checked_units': [{'id': row['id'], 'sha256': hashlib.sha256(row['text'].encode()).hexdigest(),
                                 'scope': row.get('check_scope', 'spoken')} for row in actual],
              'issue_count': issues, 'error_count': errors, 'result': result,
              'limitations': 'Not a signature or factual review; translations and source video need human review.'}
    report_path = path.with_suffix('.check.json')
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    status = '通过' if not issues else f'有{issues}条提示（其中{errors}条错误）'
    block = (f'<!-- script-expert-stamp -->\n技能印章：evenbetter-script-expert v{version}\n'
             f'检查程序结果：{status}\n检查范围：{mode}；报告：{report_path.name}\n'
             '<!-- /script-expert-stamp -->\n')
    # This is inside the initial metadata area, ahead of any spoken sections.
    first_newline = clean.find('\n')
    output = clean[:first_newline+1]+block+clean[first_newline+1:] if first_newline >= 0 else clean+'\n'+block
    path.write_text(output, encoding='utf-8')
    return report


def verify(path):
    path = Path(path)
    text = path.read_text(encoding='utf-8')
    report = json.loads(path.with_suffix('.check.json').read_text(encoding='utf-8'))
    if not MARK.search(text) or hashlib.sha256(canonical(text).encode()).hexdigest() != report['script_sha256']:
        raise ValueError('stamp report does not match current script')
    rerun = check(units(canonical(text), report['mode'], report['target_seconds']), report['target_seconds'])
    if rerun != report['result']:
        raise ValueError('current checker result differs; rerun stamping')
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('script', type=Path)
    p.add_argument('--mode', choices=['new', 'interview', 'old-video'])
    p.add_argument('--target-seconds', type=float, default=45)
    p.add_argument('--verify', action='store_true')
    args = p.parse_args()
    try:
        if args.verify:
            result = verify(args.script)
        else:
            if args.mode is None:
                raise ValueError('--mode required for stamping')
            result = stamp(args.script, args.mode, args.target_seconds)
        print(json.dumps({'version': result['version'], 'issues': result['issue_count'],
                          'errors': result['error_count'], 'verified': args.verify}, ensure_ascii=False))
        if result['error_count']:
            raise SystemExit(1)
    except (OSError, ValueError, KeyError, TypeError) as error:
        p.exit(2, str(error)+'\n')


if __name__ == '__main__':
    main()
