#!/usr/bin/env python3
"""Register authorized interview sources in an explicit client-owned ledger."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import tempfile


def fingerprint(recordings):
    return hashlib.sha256(json.dumps(recordings, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def register(ledger, person, source, duration=None, recording_id=None, mark_updated=False):
    ledger, source = Path(ledger), Path(source).resolve()
    if duration is not None and (not math.isfinite(duration) or duration <= 0):
        raise ValueError('duration must be verified positive finite speaking seconds')
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    data = json.loads(ledger.read_text(encoding='utf-8')) if ledger.exists() else {
        'version': 1, 'person': person, 'recordings': {}, 'voice_fingerprint': None}
    if data['person'] != person:
        raise ValueError('ledger belongs to another speaker; use a separate ledger')
    recordings = data['recordings']
    ident = recording_id or str(source)
    # Identical exports/copies cannot increase cumulative duration, even when renamed.
    duplicate = next((key for key, rec in recordings.items()
                      if any(s['sha256'] == digest for s in rec['sources'])), None)
    if duplicate is not None:
        ident = duplicate
    rec = recordings.setdefault(ident, {'sources': [], 'verified_speaking_seconds': None})
    # Replace revision of this path; retain other segments/exports as source references.
    rec['sources'] = [s for s in rec['sources'] if s['path'] != str(source)]
    if not any(s['sha256'] == digest for s in rec['sources']):
        rec['sources'].append({'path': str(source), 'sha256': digest})
    if duration is not None:
        # Duration is the deduplicated total for this recording, not an increment.
        rec['verified_speaking_seconds'] = duration
    total = sum(rec['verified_speaking_seconds'] or 0 for rec in recordings.values())
    current = fingerprint(recordings)
    if mark_updated:
        if total < 600:
            raise ValueError('600 verified speaking seconds required')
        if not (ledger.parent / 'voice-card.md').is_file():
            raise ValueError('write voice-card.md before marking generation complete')
        data['voice_fingerprint'] = current
    needs = total >= 600 and data.get('voice_fingerprint') != current
    ledger.parent.mkdir(parents=True, exist_ok=True)
    # Atomic replacement avoids a partly written JSON ledger.
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=ledger.parent,
                                     prefix='.interview-', suffix='.json', delete=False) as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
        pending = Path(handle.name)
    pending.replace(ledger)
    return {'person': person, 'recording_id': ident, 'verified_speaking_seconds': total,
            'unknown_duration_recordings': sum(r['verified_speaking_seconds'] is None for r in recordings.values()),
            'needs_voice_update': needs, 'voice_generation': 'model must read sources and write voice-card.md',
            'ledger': str(ledger)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ledger', required=True, type=Path)
    parser.add_argument('--person', required=True)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--duration-seconds', type=float)
    parser.add_argument('--recording-id')
    parser.add_argument('--mark-voice-updated', action='store_true')
    args = parser.parse_args()
    try:
        result = register(args.ledger, args.person, args.source, args.duration_seconds,
                          args.recording_id, args.mark_voice_updated)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, str(error) + '\n')


if __name__ == '__main__':
    main()
