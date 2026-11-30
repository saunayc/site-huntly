"""Gera a versão em inglês do site (pasta en/) e adiciona hreflang + seletor de idioma nas páginas em português.

Uso: python3 build.py  (rodar na pasta do site: huntly-site-v44/huntly-site/huntlysitev58)
Idempotente: pode rodar de novo; as páginas PT só recebem as marcações uma vez.
"""
import re, json, glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import TOKEN, META_TRANSLATE, ATTRS, has_words, jsonld_strings, JS_STR

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = 'https://www.huntly.com.br'

# slug PT (sem .html) -> caminho EN
SLUGS = {
    'index': '/en',
    'huntly-executive-search': '/en/executive-search',
    'huntly-recrutamento-especializado': '/en/specialized-recruitment',
    'huntly-rpo': '/en/rpo',
    'huntly-recrutamento-varejo-atacado': '/en/retail-wholesale-recruitment',
    'huntly-quem-somos': '/en/about',
    'huntly-recrutadores': '/en/partner-recruiters',
    'huntly-legal': '/en/legal',
    'huntly-artigo-colapso-na-contratacao': '/en/why-companies-live-in-a-hiring-collapse',
    'huntly-artigo-custo-da-contratacao-errada': '/en/the-real-cost-of-a-wrong-executive-hire',
    'huntly-artigo-valor-do-talento': '/en/the-market-sets-the-value-of-talent',
}
def pt_path(slug):
    return '/' if slug == 'index' else '/' + slug

# ---------- traduções ----------
segs = json.load(open(os.path.join(HERE, 'segments.json')))
idx2en = {}
for f in sorted(glob.glob(os.path.join(HERE, 'tr_*.txt'))):
    cur = None; buf = []
    for line in open(f).read().split('\n'):
        m = re.match(r'^### (\d+)$', line)
        if m:
            if cur is not None: idx2en[cur] = '\n'.join(buf).strip()
            cur = int(m.group(1)); buf = []
        else:
            buf.append(line)
    if cur is not None: idx2en[cur] = '\n'.join(buf).strip()
T = {}
for i, (page, pt) in enumerate(segs):
    if i in idx2en: T[pt] = idx2en[i]
EXTRA = {  # textos que não passam pelo extrator (campos ocultos do formulário)
    'Site Huntly — Cadastro de Recrutador': 'Site Huntly (EN) — Partner Recruiter Sign-up',
    'Site Huntly — Executive Search': 'Site Huntly (EN) — Executive Search',
    'Site Huntly — Home': 'Site Huntly (EN) — Home',
    'Site Huntly — RPO': 'Site Huntly (EN) — RPO',
    'Site Huntly — Recrutamento Especializado': 'Site Huntly (EN) — Specialized Recruitment',
    'Site Huntly — Varejo &amp; Atacado': 'Site Huntly (EN) — Retail &amp; Wholesale',
    'Site Huntly — Varejo & Atacado': 'Site Huntly (EN) — Retail & Wholesale',
}
missing = set()
def tr(s):
    if s in T: return T[s]
    if s in EXTRA: return EXTRA[s]
    if re.search(r'[À-ÿ]', s) or re.search(r'\b(de|da|do|para|com|que|e)\b', s):
        missing.add(s)
    return s

# ---------- links ----------
def map_href(h):
    """Converte um link interno PT para o equivalente EN. Retorna None se não for interno."""
    if h.startswith(BASE):
        rest = h[len(BASE):]
        m = map_href(rest or '/')
        return BASE + m if m else h
    if h in ('/', ''): return '/en'
    if h.startswith('/#'): return '/en' + h[1:]
    m = re.match(r'^/?(huntly-[a-z-]+)(#.*)?$', h)
    if m and m.group(1) in SLUGS:
        return SLUGS[m.group(1)] + (m.group(2) or '')
    return None
ASSET = re.compile(r'^(logos/|fotos/|[a-z0-9-]+\.(woff2|js|png|jpg|ico|svg))')
def map_asset(v):
    return '/' + v if ASSET.match(v) else v

def fix_tag(tag):
    # atributos traduzíveis
    for a in ATTRS:
        tag = re.sub(r'(\s' + a + r'=")([^"]*)(")', lambda m: m.group(1) + (tr(m.group(2)) if has_words(m.group(2)) else m.group(2)) + m.group(3), tag)
    if tag.startswith('<meta'):
        m = re.search(r'(?:name|property)="([^"]+)"', tag)
        if m and m.group(1) in META_TRANSLATE:
            tag = re.sub(r'content="([^"]*)"', lambda mm: 'content="' + tr(mm.group(1)) + '"', tag)
        if m and m.group(1) == 'og:locale':
            tag = tag.replace('pt_BR', 'en_US') + '\n<meta property="og:locale:alternate" content="pt_BR">'
        if m and m.group(1) == 'og:url':
            tag = re.sub(r'content="([^"]*)"', lambda mm: 'content="' + (map_href(mm.group(1)) or mm.group(1)) + '"', tag)
    if re.match(r'<input[^>]*type="(submit|hidden)"', tag):
        name = re.search(r'name="([^"]*)"', tag)
        if name and name.group(1) == 'origem':
            tag = re.sub(r'value="([^"]*)"', lambda mm: 'value="' + mm.group(1) + ' (EN)"', tag)
        else:
            tag = re.sub(r'value="([^"]*)"', lambda mm: 'value="' + tr(mm.group(1)) + '"', tag)
    # links internos e caminhos de arquivos
    def href(m):
        v = m.group(2)
        if m.group(1) == 'href':
            mapped = map_href(v)
            if mapped is not None: return 'href="' + mapped + '"'
        return m.group(1) + '="' + map_asset(v) + '"'
    tag = re.sub(r'\b(href|src)="([^"]*)"', href, tag)
    tag = re.sub(r'\bsrcset="([^"]*)"', lambda m: 'srcset="' + ', '.join(map_asset(p.strip()) for p in m.group(1).split(',')) + '"', tag)
    if tag.startswith('<html'):
        tag = tag.replace('lang="pt-BR"', 'lang="en"')
    return tag

def fix_jsonld(body):
    data = json.loads(body)
    def walk(o, key=None):
        if isinstance(o, dict):
            return {k: walk(v, k) for k, v in o.items()}
        if isinstance(o, list):
            return [walk(v, key) for v in o]
        if isinstance(o, str):
            if key == '@id': return o if o.endswith('#organization') else (map_href(o) or o)
            if key in ('inLanguage',): return 'en'
            if o.startswith(BASE):
                return map_href(o) or o
            if key in ('@context', '@type', 'url', 'logo', 'image', 'email', 'telephone', 'sameAs', 'foundingDate',
                       'addressCountry', 'addressRegion', 'availableLanguage', 'datePublished', 'dateModified'):
                return o
            return tr(o) if has_words(o) else o
        return o
    out = json.dumps(walk(data), ensure_ascii=False, indent=2 if '\n' in body.strip() else None)
    return out

def fix_js(code):
    def rep(m):
        q, v = m.group(1), m.group(2)
        n = tr(v)
        if n != v and q in n: n = n.replace(q, '\\' + q)
        return q + n + q
    code = JS_STR.sub(rep, code)
    return code

def hreflang_block(slug):
    return ('<link rel="alternate" hreflang="pt-BR" href="' + BASE + pt_path(slug) + '">\n'
            '<link rel="alternate" hreflang="en" href="' + BASE + SLUGS[slug] + '">\n'
            '<link rel="alternate" hreflang="x-default" href="' + BASE + pt_path(slug) + '">')

LANG_CSS = '.nav-links li.nav-lang a{font-size:12px;font-weight:600;letter-spacing:.12em;}@media(min-width:1101px) and (max-width:1180px){.nav .nav-links{gap:16px;}}@media(min-width:1181px) and (max-width:1280px){.nav .nav-links{gap:26px;}}'

def lang_li(label, href, hreflang, title):
    return ('<li class="nav-lang"><a href="' + href + '" hreflang="' + hreflang + '" lang="' + hreflang +
            '" title="' + title + '">' + label + '</a></li>\n      ')

def add_switcher(html, li):
    # insere o seletor antes do item "Contato"/"Contact" do menu
    m = re.search(r'(<ul class="nav-links">.*?)(<li><a href="[^"]*" class="nav-cta">)', html, re.S)
    assert m, 'menu não encontrado'
    html = html[:m.start(2)] + li + html[m.start(2):]
    if LANG_CSS not in html:
        head_end = html.index('</head>')
        k = html.rindex('</style>', 0, head_end)
        html = html[:k] + LANG_CSS + html[k:]
    return html

def build_en(slug):
    src = 'index.html' if slug == 'index' else slug + '.html'
    raw = open(src).read()
    out = []
    for part in TOKEN.split(raw):
        if not part: continue
        if part.startswith('<!--'):
            out.append(part); continue
        if part.startswith('<script'):
            m = re.match(r'(<script\b[^>]*>)(.*?)(</script>)$', part, re.S)
            open_tag, body, close = m.groups()
            if 'ld+json' in open_tag:
                body = fix_jsonld(body)
            elif body.strip():
                body = fix_js(body)
            out.append(fix_tag(open_tag) + body + close); continue
        if part.startswith('<style'):
            out.append(re.sub(r'url\(([a-z0-9-]+\.woff2)\)', r'url(/\1)', part)); continue
        if part.startswith('<'):
            out.append(fix_tag(part)); continue
        s = part.strip()
        if s and has_words(s):
            lead = part[:len(part) - len(part.lstrip())]
            trail = part[len(part.rstrip()):]
            out.append(lead + tr(s) + trail)
        else:
            out.append(part)
    html = ''.join(out)
    # canonical + hreflang
    html = re.sub(r'<link rel="canonical" href="[^"]*">',
                  '<link rel="canonical" href="' + BASE + SLUGS[slug] + '">\n' + hreflang_block(slug), html, count=1)
    html = add_switcher(html, lang_li('PT', pt_path(slug), 'pt-BR', 'Versão em português'))
    html = html.replace('placeholder="(11) 99999-9999"', 'placeholder="+55 11 99999-9999"')
    dest = SLUGS[slug].lstrip('/') + ('/index.html' if slug == 'index' else '.html')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w').write(html)
    return dest

def patch_pt(slug):
    src = 'index.html' if slug == 'index' else slug + '.html'
    html = open(src).read()
    if 'hreflang="en"' in html: return
    html = re.sub(r'(<link rel="canonical" href="[^"]*">)', lambda m: m.group(1) + '\n' + hreflang_block(slug), html, count=1)
    html = add_switcher(html, lang_li('EN', SLUGS[slug], 'en', 'English version'))
    open(src, 'w').write(html)

def build_sitemap():
    pt = open('sitemap.xml').read()
    entries = re.findall(r'<url>.*?</url>', pt, re.S)
    rev = {pt_path(k): k for k in SLUGS}
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for e in entries:
        loc = re.search(r'<loc>([^<]+)</loc>', e).group(1)
        path = loc[len(BASE):] or '/'
        slug = rev.get(path)
        e = re.sub(r'\s*<xhtml:link[^>]*/>', '', e)
        if not slug:
            out.append('  ' + e.strip()); continue
        alts = ('\n    <xhtml:link rel="alternate" hreflang="pt-BR" href="' + BASE + pt_path(slug) + '"/>'
                '\n    <xhtml:link rel="alternate" hreflang="en" href="' + BASE + SLUGS[slug] + '"/>'
                '\n    <xhtml:link rel="alternate" hreflang="x-default" href="' + BASE + pt_path(slug) + '"/>')
        pt_e = re.sub(r'\s*</url>$', alts + '\n  </url>', e.strip())
        en_e = pt_e.replace('<loc>' + loc + '</loc>', '<loc>' + BASE + SLUGS[slug] + '</loc>')
        en_e = re.sub(r'<lastmod>[^<]*</lastmod>', '<lastmod>2026-11-30</lastmod>', en_e)
        out.append('  ' + pt_e)
        out.append('  ' + en_e)
    out.append('</urlset>')
    open('sitemap.xml', 'w').write('\n'.join(out) + '\n')

if __name__ == '__main__':
    built = [build_en(s) for s in SLUGS]
    for s in SLUGS: patch_pt(s)
    if 'xmlns:xhtml' not in open('sitemap.xml').read() or True:
        # reconstrói a partir das entradas PT (ignora entradas EN já existentes)
        sm = open('sitemap.xml').read()
        sm = re.sub(r'\s*<url>\s*<loc>' + re.escape(BASE) + r'/en[^<]*</loc>.*?</url>', '', sm, flags=re.S)
        open('sitemap.xml', 'w').write(sm)
        build_sitemap()
    print('gerado:', built)
    if missing:
        print('SEM TRADUÇÃO (%d):' % len(missing))
        for m in sorted(missing): print('  -', m[:120])
