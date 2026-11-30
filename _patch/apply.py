import json, os, sys, re, html as H

TPL = {
 'A': ('<h2>Sources and Evidence</h2>', '</ol>', '<h2>Research Notes and Open Questions</h2>', '</ul>'),
 'B': ('<h2>Sources &amp; Records</h2>', '</ol>', '<h2>Research Notes and Open Questions</h2>', '</ul>'),
 'C': ('<h2>Sources &amp; Evidence</h2>', '</ol>', '<h2>Research Status</h2>', '</div>'),
}

def md_section(md, title):
    m = re.search(r'^##\s*'+re.escape(title)+r'\s*$(.*?)(?=^##\s|\Z)', md, re.S|re.M)
    if not m: return []
    return [l.strip()[2:].strip() for l in m.group(1).splitlines() if l.strip().startswith('- ')]

def linkify(t):
    t = H.escape(t, quote=False)
    t = re.sub(r'(https?://[^\s<)]+)', r'<a href="\1">\1</a>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    return t

def apply_queue(qpath='_patch/queue.json'):
    q = json.load(open(qpath, encoding='utf-8'))
    changed=[]
    for item in q.get('items', []):
        slug=item['slug']; md=item['md']
        np=f'{slug}/research-notes/2026-11-30-{slug}-research.md'
        os.makedirs(os.path.dirname(np), exist_ok=True)
        open(np,'w',encoding='utf-8').write(md)
        print('NOTES',np)

        p=f'{slug}/index.html'
        if item.get('restore_from'):
            import subprocess
            src=item['restore_from']
            out=subprocess.run(['git','show',f'{src}:{p}'],capture_output=True,text=True)
            if out.returncode==0 and out.stdout:
                open(p,'w',encoding='utf-8').write(out.stdout)
                print('RESTORED',p,'from',src)
            else:
                print('NORESTORE',p,out.stderr[:100])
        if not os.path.exists(p):
            print('MISSING',p); continue
        h=open(p,encoding='utf-8').read(); orig=h
        t=item.get('tpl','A'); sa,sc,na,nc=TPL[t]

        srcs=['<li>'+linkify(s)+'</li>' for s in md_section(md,'Sources')]
        notes=['<li>'+linkify(s)+'</li>' for s in md_section(md,'Findings')+md_section(md,'Still unresolved')]

        for r in item.get('replace', []):
            if r['old'] in h:
                h = h.replace(r['old'], r['new'], 1)
                print('REPLACED', p)
            else:
                print('NOREPLACE', p, r['old'][:50])

        for anchor,close,payload in [(sa,sc,''.join(srcs)),(na,nc,''.join(notes))]:
            if not payload: continue
            i=h.find(anchor)
            if i<0: print('NOANCHOR',p,anchor[:40]); continue
            j=h.find(close,i)
            if j<0: print('NOCLOSE',p); continue
            h=h[:j]+payload+h[j:]

        if h!=orig:
            open(p,'w',encoding='utf-8').write(h); changed.append(p); print('PATCHED',p)
    print('TOTAL CHANGED',len(changed))
    return changed

if __name__=='__main__':
    apply_queue(sys.argv[1] if len(sys.argv)>1 else '_patch/queue.json')
