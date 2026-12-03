#!/usr/bin/env python3
"""Validate an explicit evidence graph and execute bounded deterministic queries."""
import argparse
import hashlib
import json
from pathlib import Path
import sys


def norm(text):
    return ' '.join(text.split())


def run(graph, queries, digest):
    errors = []
    if not isinstance(graph, dict) or not all(isinstance(graph.get(k), list) for k in ('sources', 'nodes', 'edges')):
        raise ValueError('graph needs sources, nodes and edges arrays')
    if not isinstance(queries, list):
        raise ValueError('queries must be an array')
    indexes = {}
    for kind in ('sources', 'nodes', 'edges'):
        index = {}
        for row in graph[kind]:
            if not isinstance(row, dict) or not isinstance(row.get('id'), str) or not row['id'].strip():
                raise ValueError(kind + ' rows need nonempty string IDs')
            if row['id'] in index:
                errors.append({'code': 'duplicate_id', 'kind': kind, 'id': row['id']})
            index[row['id']] = row
        indexes[kind] = index
    for source in graph['sources']:
        paras = source.get('paragraphs')
        if not isinstance(paras, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in paras.items()):
            raise ValueError('sources require a paragraph-ID to text mapping')
    for kind in ('nodes', 'edges'):
        for row in graph[kind]:
            ev = row.get('evidence')
            if not isinstance(ev, list) or not ev:
                errors.append({'code': 'missing_evidence', 'id': row['id']})
                continue
            for item in ev:
                if not isinstance(item, dict):
                    raise ValueError('evidence item must be an object')
                sid, pid, quote = (item.get(k) for k in ('source_id', 'paragraph_id', 'quote'))
                source = indexes['sources'].get(sid) if isinstance(sid, str) else None
                if not source or pid not in source['paragraphs'] or not isinstance(quote, str) or not quote.strip():
                    errors.append({'code': 'invalid_evidence', 'id': row['id']})
                elif norm(quote) not in norm(source['paragraphs'][pid]):
                    errors.append({'code': 'quote_not_found', 'id': row['id'], 'source_id': sid, 'paragraph_id': pid})
    for node in graph['nodes']:
        if not all(isinstance(node.get(k), str) and node[k].strip() for k in ('label', 'type')):
            errors.append({'code': 'missing_node_metadata', 'id': node['id']})
        if not isinstance(node.get('aliases', []), list) or not all(isinstance(a, str) for a in node.get('aliases', [])):
            raise ValueError('aliases must be strings')
    for edge in graph['edges']:
        if edge.get('subject') not in indexes['nodes'] or edge.get('object') not in indexes['nodes']:
            errors.append({'code': 'dangling_edge', 'id': edge['id']})
        if not isinstance(edge.get('predicate'), str) or not edge['predicate'].strip():
            errors.append({'code': 'missing_predicate', 'id': edge['id']})
    results, qids = [], set()
    for q in queries:
        if not isinstance(q, dict) or not isinstance(q.get('id'), str) or not q['id'] or q['id'] in qids:
            errors.append({'code': 'invalid_query_id'})
            continue
        qids.add(q['id'])
        kind = q.get('kind')
        if kind == 'entity' and isinstance(q.get('text'), str):
            text = q['text'].casefold()
            nodes = [n for n in graph['nodes'] if any(text == str(v).casefold() for v in [n.get('label', '')] + n.get('aliases', []))]
            edges = []
        elif kind == 'neighbors' and q.get('node_id') in indexes['nodes'] and q.get('direction', 'out') in ('out', 'in', 'both'):
            direction, nid = q.get('direction', 'out'), q['node_id']
            edges = [e for e in graph['edges'] if ((direction in ('out', 'both') and e.get('subject') == nid) or (direction in ('in', 'both') and e.get('object') == nid)) and (not q.get('predicate') or e.get('predicate') == q['predicate'])]
            wanted = {v for e in edges for v in (e.get('subject'), e.get('object'))}
            nodes = [n for n in graph['nodes'] if n['id'] in wanted]
        elif kind == 'source' and q.get('source_id') in indexes['sources']:
            sid = q['source_id']
            nodes = [n for n in graph['nodes'] if any(e.get('source_id') == sid for e in n.get('evidence', []) if isinstance(e, dict))]
            edges = [n for n in graph['edges'] if any(e.get('source_id') == sid for e in n.get('evidence', []) if isinstance(e, dict))]
        else:
            errors.append({'code': 'unsupported_or_invalid_query', 'id': q['id']})
            continue
        results.append({'query': q, 'nodes': nodes, 'edges': edges})
    return {'status': 'invalid' if errors else 'validated_and_queried', 'graph_sha256': digest,
            'errors': errors, 'queries': [] if errors else results,
            'limits': 'Literal provenance and graph queries only; semantic relation and identity decisions require source review.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--graph', required=True)
    p.add_argument('--queries', required=True)
    p.add_argument('--out', required=True)
    args = p.parse_args()
    try:
        data = Path(args.graph).read_bytes()
        result = run(json.loads(data.decode('utf-8-sig')), json.loads(Path(args.queries).read_text('utf-8-sig')), hashlib.sha256(data).hexdigest())
        dest = Path(args.out)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(json.dumps({'status': result['status'], 'errors': len(result['errors']), 'queries': len(result['queries'])}))
        return 1 if result['errors'] else 0
    except (OSError, ValueError, TypeError) as exc:
        print('graph check failed: ' + str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
