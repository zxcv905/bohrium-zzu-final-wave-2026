#!/usr/bin/env python3
"""Check an explicitly supplied translation ledger, not translation semantics."""
import argparse
import collections
import json
import pathlib
import re
import sys


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def link_inventory(text):
    """Conservative literal links; punctuation cleanup never changes the input."""
    found = {}
    patterns = {
        'url': r'\bhttps?://[^\s<>"\x27`，。；！？、（）【】《》“”‘’]+',
        'doi': r'\b10\.\d{4,9}/[^\s<>"\x27`，。；！？、（）【】《》“”‘’]+',
    }
    for kind, pattern in patterns.items():
        tokens = []
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            token = match.group().rstrip('.,;:!?')
            for left, right in (('(', ')'), ('[', ']'), ('{', '}')):
                while token.endswith(right) and token.count(right) > token.count(left):
                    token = token[:-1].rstrip('.,;:!?')
            if token:
                tokens.append(token)
        found[kind] = collections.Counter(tokens)
    return found


def audit(data):
    if not isinstance(data, dict):
        raise ValueError('input must be a JSON object')
    for key in ('units', 'translations'):
        if not isinstance(data.get(key), list) or not data[key]:
            raise ValueError(key + ' must be a nonempty array')
    units, translations = data['units'], data['translations']
    terms = data.get('terms', [])
    if not isinstance(terms, list):
        raise ValueError('terms must be an array')
    for group, rows, fields in (
        ('units', units, ('id', 'source', 'locator')),
        ('translations', translations, ('id', 'target', 'status')),
    ):
        for index, row in enumerate(rows):
            if not isinstance(row, dict):
                raise ValueError(f'{group}[{index}] must be an object')
            for field in fields:
                # An empty translation is a coverage error, not a schema crash.
                if field == 'target' and isinstance(row.get(field), str):
                    continue
                if not nonempty(row.get(field)):
                    raise ValueError(f'{group}[{index}].{field} must be a nonempty string')
    for row in units:
        tokens = row.get('protected', [])
        if not isinstance(tokens, list) or not all(nonempty(t) for t in tokens):
            raise ValueError(f'unit {row["id"]}: protected must be an array of nonempty strings')
    for index, term in enumerate(terms):
        if not isinstance(term, dict) or not all(nonempty(term.get(k)) for k in ('source', 'target')):
            raise ValueError(f'terms[{index}] needs nonempty source and target')
        for key in ('unit_ids', 'allowed_variants'):
            if key in term and (not isinstance(term[key], list) or not all(nonempty(v) for v in term[key])):
                raise ValueError(f'terms[{index}].{key} must be an array of nonempty strings')
    errors, flags = [], []
    source_ids = [row['id'] for row in units]
    target_ids = [row['id'] for row in translations]
    for label, ids in (('source', source_ids), ('translation', target_ids)):
        duplicates = sorted(k for k, v in collections.Counter(ids).items() if v > 1)
        if duplicates:
            errors.append({'code': 'duplicate_ids', 'side': label, 'ids': duplicates})
    missing = [key for key in source_ids if key not in set(target_ids)]
    extra = [key for key in target_ids if key not in set(source_ids)]
    if missing:
        errors.append({'code': 'missing_translations', 'ids': missing})
    if extra:
        errors.append({'code': 'unknown_translations', 'ids': extra})
    if not missing and not extra and source_ids != target_ids:
        errors.append({'code': 'order_mismatch'})
    by_id = {row['id']: row for row in translations}
    source_by_id = {row['id']: row for row in units}
    for row in translations:
        if not row['target'].strip():
            errors.append({'code': 'empty_translation', 'id': row['id']})
        if row['status'] not in ('complete', 'partial', 'unreadable', 'retained'):
            errors.append({'code': 'unknown_status', 'id': row['id'], 'status': row['status']})
        elif row['status'] in ('partial', 'unreadable'):
            flags.append({'code': 'incomplete_unit', 'id': row['id'], 'status': row['status']})
        elif row['status'] == 'retained' and row['id'] in source_by_id and row['target'] != source_by_id[row['id']]['source']:
            errors.append({'code': 'retained_text_changed', 'id': row['id']})
    for row in units:
        target = by_id.get(row['id'])
        if target is not None:
            source_links = link_inventory(row['source'])
            target_links = link_inventory(target['target'])
            for kind in ('url', 'doi'):
                before, after = source_links[kind], target_links[kind]
                if before != after:
                    flags.append({'code': 'link_inventory_difference', 'id': row['id'],
                                  'kind': kind,
                                  'missing': list((before - after).elements()),
                                  'added': list((after - before).elements())})
        for token in row.get('protected', []):
            if token not in row['source']:
                errors.append({'code': 'protected_not_in_source', 'id': row['id'], 'token': token})
            elif target is not None and row['source'].count(token) != target['target'].count(token):
                flags.append({'code': 'protected_count_difference', 'id': row['id'], 'token': token,
                              'source_count': row['source'].count(token), 'target_count': target['target'].count(token)})
    for term in terms:
        selected = term.get('unit_ids')
        if selected is None:
            selected = [row['id'] for row in units if term['source'] in row['source']]
        for unit_id in selected:
            if unit_id not in source_by_id:
                errors.append({'code': 'term_unknown_unit', 'id': unit_id, 'term': term['source']})
                continue
            if term['source'] not in source_by_id[unit_id]['source']:
                flags.append({'code': 'term_source_not_found', 'id': unit_id, 'term': term['source']})
                continue
            target = by_id.get(unit_id)
            if target is not None and not any(value in target['target'] for value in [term['target']] + term.get('allowed_variants', [])):
                flags.append({'code': 'term_target_not_found', 'id': unit_id, 'term': term['source'], 'expected': term['target']})
    return {'status': 'review_required' if errors or flags else 'ledger_checks_passed',
            'source_units': len(units), 'translation_units': len(translations),
            'errors': errors, 'review_flags': flags,
            'scope': 'Explicit ledger only; no PDF coverage or semantic certification.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    try:
        data = json.loads(pathlib.Path(args.input).read_text(encoding='utf-8-sig'))
        result = audit(data)
        output = pathlib.Path(args.out)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(json.dumps({'status': result['status'], 'errors': len(result['errors']),
                          'review_flags': len(result['review_flags']), 'report': str(output)}, ensure_ascii=False))
        return 1 if result['errors'] or result['review_flags'] else 0
    except (OSError, ValueError, TypeError) as exc:
        print(f'alignment audit failed: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
