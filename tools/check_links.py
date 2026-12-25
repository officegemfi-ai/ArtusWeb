"""Every link, picture, script and anchor on every page must exist."""
import re, glob, os, html
S=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'site',''); pages={os.path.basename(f):open(f,encoding='utf-8').read() for f in glob.glob(S+'*.html')}
ids={k:set(re.findall(r'\bid="([^"]+)"',v)) for k,v in pages.items()}; bad=[]; n=0; used=set()
for k,v in pages.items():
    body=re.sub(r'<script(?![^>]*src)[^>]*>.*?</script>','',v,flags=re.S)
    for a,u in re.findall(r'\b(href|src|poster|data-bg)="([^"]+)"',body):
        u=html.unescape(u); n+=1
        if u.startswith(('data:','mailto:','http','//')): continue
        path,_,frag=u.partition('#'); path=path.split('?')[0]
        if path: used.add(path)
        tgt=path or k
        if path and not os.path.exists(S+path): bad.append((k,u,'missing file')); continue
        if frag and tgt in ids and frag not in ids[tgt]: bad.append((k,u,'missing anchor'))
    for ss in re.findall(r'srcset="([^"]+)"',body):
        for p in ss.split(','):
            q=p.split()[0]; used.add(q); n+=1
            if not os.path.exists(S+q): bad.append((k,q,'missing srcset'))
    dup=[i for i in ids[k] if len(re.findall(r'\bid="%s"'%re.escape(i),body))>1]
    if dup: bad.append((k,'duplicate ids',dup))
    h1=len(re.findall(r'<h1\b',body)); hs=[int(x) for x in re.findall(r'<h([1-6])\b',body)]
    skip=[(a,b) for a,b in zip(hs,hs[1:]) if b-a>1]
    t=re.search(r'<title>(.*?)</title>',v,re.S); d=re.search(r'name="description" content="([^"]*)"',v)
    print(f'{k:22s} h1={h1} skips={skip} title={len(html.unescape(t.group(1))) if t else 0} desc={len(html.unescape(d.group(1))) if d else 0}')
for f in glob.glob(S+'assets/css/*.css'):
    for u in re.findall(r'url\(([^)]+)\)',open(f,encoding='utf-8').read()):
        u=u.strip('"\''); n+=1
        if u.startswith('data:'): continue
        p=os.path.normpath(os.path.join('assets/css',u)); used.add(p)
        if not os.path.exists(S+p): bad.append((f,u,'missing css url'))
print(n,'links checked; problems:',bad)
js=''.join(open(f,encoding='utf-8').read() for f in glob.glob(S+'assets/js/*.js') if 'tcycled-app' not in f and 'tcycled-website' not in f)
for f in sorted(glob.glob(S+'assets/img/*')+glob.glob(S+'assets/video/*')+glob.glob(S+'assets/js/*')):
    r=os.path.relpath(f,S)
    if r not in used and os.path.basename(r) not in js and os.path.basename(r) not in ''.join(pages.values()): print('unused',r,os.path.getsize(f)//1024,'KB')
