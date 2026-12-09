#!/usr/bin/env python3
import json, os, re, sys
P = json.load(open('project.json'))
OUT = 'analysis'
os.makedirs(OUT, exist_ok=True)

def prim(v):
    if isinstance(v, list):
        t = v[0]
        if t in (12,): return '$' + str(v[1])
        if t == 13: return '@list:' + str(v[1])
        if t == 11: return 'broadcast:' + str(v[1])
        return str(v[1])
    return str(v)

def inp(blocks, i):
    if not isinstance(i, list): return str(i)
    ref = i[1]
    if isinstance(ref, str) and ref in blocks:
        return expr(blocks, ref)
    if isinstance(ref, list):
        return prim(ref)
    if len(i) > 2 and isinstance(i[2], list):
        return prim(i[2])
    return ''

def expr(blocks, bid):
    b = blocks.get(bid)
    if not isinstance(b, dict): return '?'
    parts = []
    for k, v in b.get('fields', {}).items():
        parts.append('%s=%s' % (k, v[0] if isinstance(v, list) else v))
    for k, v in b.get('inputs', {}).items():
        if k.startswith('SUBSTACK'): continue
        parts.append('%s=%s' % (k, inp(blocks, v)))
    return '%s(%s)' % (b['opcode'], ', '.join(parts))

def stack(blocks, bid, ind, lines):
    while bid:
        b = blocks.get(bid)
        if not isinstance(b, dict): break
        lines.append('  ' * ind + expr(blocks, bid))
        for k in ('SUBSTACK', 'SUBSTACK2'):
            s = b.get('inputs', {}).get(k)
            if s and isinstance(s[1], str):
                lines.append('  ' * (ind + 1) + '[' + k + ']')
                stack(blocks, s[1], ind + 2, lines)
        bid = b.get('next')

summary = []
for t in P['targets']:
    name = t['name']
    safe = re.sub(r'[^A-Za-z0-9_-]+', '_', name)
    lines = []
    lines.append('# %s (%s)' % (name, 'Stage' if t['isStage'] else 'Sprite'))
    if not t['isStage']:
        lines.append('x=%s y=%s size=%s direction=%s visible=%s draggable=%s rotation=%s layer=%s' % (
            t.get('x'), t.get('y'), t.get('size'), t.get('direction'), t.get('visible'),
            t.get('draggable'), t.get('rotationStyle'), t.get('layerOrder')))
    lines.append('currentCostume=%s' % t.get('currentCostume'))
    lines.append('costumes:')
    for i, c in enumerate(t['costumes']):
        lines.append('  %d %s -> %s (center %s,%s res %s)' % (i, c['name'], c['md5ext'], c.get('rotationCenterX'), c.get('rotationCenterY'), c.get('bitmapResolution')))
    lines.append('sounds:')
    for s in t['sounds']:
        lines.append('  %s -> %s' % (s['name'], s['md5ext']))
    lines.append('variables: ' + json.dumps({v[0]: v[1] for v in t.get('variables', {}).values()}))
    lines.append('')
    blocks = t['blocks']
    tops = [k for k, b in blocks.items() if isinstance(b, dict) and b.get('topLevel')]
    lines.append('## %d scripts' % len(tops))
    for k in tops:
        lines.append('')
        stack(blocks, k, 0, lines)
    text = '\n'.join(lines)
    open(os.path.join(OUT, safe + '.txt'), 'w').write(text)
    summary.append('%s: %d blocks, %d scripts, %d costumes, %d sounds, %d chars' % (name, len(blocks), len(tops), len(t['costumes']), len(t['sounds']), len(text)))
open(os.path.join(OUT, '_summary.txt'), 'w').write('\n'.join(summary))
print('\n'.join(summary))
