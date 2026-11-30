import json, os, sys

def apply_queue(qpath='_patch/queue.json'):
    q = json.load(open(qpath, encoding='utf-8'))
    changed = []
    for item in q.get('items', []):
        p = item['path']
        if not os.path.exists(p):
            print('MISSING', p); continue
        h = open(p, encoding='utf-8').read()
        orig = h
        for ins in item.get('inserts', []):
            anchor, close, payload = ins['anchor'], ins['close'], ins['html']
            i = h.find(anchor)
            if i < 0:
                print('NOANCHOR', p, anchor[:50]); continue
            j = h.find(close, i)
            if j < 0:
                print('NOCLOSE', p); continue
            h = h[:j] + payload + h[j:]
        if h != orig:
            open(p, 'w', encoding='utf-8').write(h)
            changed.append(p)
            print('PATCHED', p)
    print('TOTAL CHANGED', len(changed))
    return changed

if __name__ == '__main__':
    apply_queue(sys.argv[1] if len(sys.argv) > 1 else '_patch/queue.json')
