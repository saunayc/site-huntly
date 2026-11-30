import re, json, sys, glob, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
ORDER=['index.html','huntly-executive-search.html','huntly-recrutamento-especializado.html','huntly-rpo.html','huntly-recrutamento-varejo-atacado.html','huntly-quem-somos.html','huntly-recrutadores.html','huntly-legal.html','huntly-artigo-colapso-na-contratacao.html','huntly-artigo-custo-da-contratacao-errada.html','huntly-artigo-valor-do-talento.html']
seen=set(); segs=[]
def add(s,page):
    if s not in seen:
        seen.add(s); segs.append((page,s))
for f in ORDER:
    raw=open(f).read()
    for part in TOKEN.split(raw):
        if not part: continue
        if part.startswith('<!--'): continue
        if part.startswith('<script'):
            body=re.sub(r'^<script\b[^>]*>|</script>$','',part)
            if 'ld+json' in part[:60]:
                out=[]; jsonld_strings(json.loads(body),out)
                for s in out: add(s,f)
            else:
                for s in js_strings(body): add(s,f)
            continue
        if part.startswith('<style'): continue
        if part.startswith('<'):
            if part.startswith('<meta'):
                m=re.search(r'(?:name|property)="([^"]+)"',part)
                if m and m.group(1) in META_TRANSLATE:
                    add(re.search(r'content="([^"]*)"',part).group(1),f)
                continue
            for a,m in attr_iter(part):
                if has_words(m.group(1)): add(m.group(1),f)
            if re.match(r'<input[^>]*type="submit"',part):
                m=re.search(r'value="([^"]*)"',part)
                if m: add(m.group(1),f)
            continue
        if not is_skip_text(part):
            add(part.strip(),f)
json.dump(segs,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'segments.json'),'w'),ensure_ascii=False,indent=0)
from collections import Counter
c=Counter(p for p,_ in segs); print(c, len(segs), sum(len(s) for _,s in segs))
