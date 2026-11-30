"""Reorganiza o menu das páginas em português: Home · Serviços (submenu) · Quem somos · Recrutadores · Contato.

Rodar na pasta do site, ANTES do build.py. Idempotente (não mexe em página que já tem o menu novo).
"""
import re, glob

SERVICES = [
    ('huntly-executive-search', 'Executive Search'),
    ('huntly-recrutamento-especializado', 'Recrutamento Especializado'),
    ('huntly-rpo', 'RPO Estratégico'),
]
CHEVRON = ('<svg viewBox="0 0 12 12" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6">'
           '<path d="M2.5 4.5 6 8l3.5-3.5"/></svg>')

NAV_CSS = (
    # submenu Serviços
    '.nav-dd{position:relative;}'
    '.nav-dd-btn{background:none;border:0;padding:0;cursor:pointer;font:inherit;font-size:14.5px;font-weight:500;'
    'letter-spacing:.005em;color:#fff;display:inline-flex;align-items:center;gap:7px;position:relative;transition:color .2s ease;}'
    '.nav-dd-btn svg{width:11px;height:11px;transition:transform .2s ease;}'
    '.nav-dd-btn:hover,.nav-dd.open .nav-dd-btn{color:var(--gold-bright);}'
    '.nav-dd:hover .nav-dd-btn svg,.nav-dd.open .nav-dd-btn svg{transform:rotate(180deg);}'
    '.nav-dd-btn.active::after{content:"";position:absolute;left:0;right:18px;bottom:-7px;height:2px;background:var(--gold-bright);}'
    '.nav-dd-menu{list-style:none;position:absolute;top:calc(100% + 20px);left:-22px;min-width:270px;padding:10px 0;'
    'background:var(--ink-deep,#0E1B2E);border:1px solid rgba(201,167,102,.28);box-shadow:0 18px 40px rgba(0,0,0,.35);'
    'opacity:0;visibility:hidden;transform:translateY(6px);transition:opacity .18s ease,transform .18s ease,visibility .18s;z-index:80;}'
    '.nav-dd-menu::before{content:"";position:absolute;left:0;right:0;top:-22px;height:22px;}'
    '.nav-dd:hover .nav-dd-menu,.nav-dd:focus-within .nav-dd-menu,.nav-dd.open .nav-dd-menu{opacity:1;visibility:visible;transform:none;}'
    '.nav-links .nav-dd-menu a{display:block;padding:11px 22px;font-size:14px;white-space:nowrap;}'
    '.nav-links .nav-dd-menu a.active{color:var(--gold-bright);}'
    '.nav-links .nav-dd-menu a.active::after{display:none;}'
    # Contato: botão dourado sólido (ação principal)
    '.nav .nav-links a.nav-cta{background:var(--gold,#B0883F);border-color:var(--gold,#B0883F);color:var(--ink-deep,#0E1B2E);}'
    '.nav .nav-links a.nav-cta:hover{background:var(--gold-bright,#C9A766);border-color:var(--gold-bright,#C9A766);color:var(--ink-deep,#0E1B2E);}'
    # celular (menu aberto)
    '.nav.menu-open .nav-dd-btn{display:flex;width:100%;justify-content:space-between;padding:18px 0;font-size:17px;}'
    '.nav.menu-open .nav-dd-btn svg{display:none;}'
    '.nav.menu-open .nav-dd-btn.active::after{display:none;}'
    '.nav.menu-open .nav-dd-menu{position:static;opacity:1;visibility:visible;transform:none;min-width:0;padding:0 0 12px 14px;'
    'background:none;border:0;box-shadow:none;}'
    '.nav.menu-open .nav-dd-menu::before{display:none;}'
    '.nav.menu-open .nav-links .nav-dd-menu li{border-bottom:none!important;}'
    '.nav.menu-open .nav-links .nav-dd-menu a{padding:10px 0;font-size:15.5px;color:rgba(255,255,255,.78)!important;}'
    '.nav.menu-open .nav-links .nav-dd-menu a.active{color:var(--gold-bright,#C9A766)!important;}'
    '.nav.menu-open .nav-links a.nav-cta{background:var(--gold,#B0883F);border-color:var(--gold,#B0883F);color:var(--ink-deep,#0E1B2E)!important;}'
)

# Ajustes de layout no celular: números dos cases não estouram o cartão (PT e EN)
LAYOUT_CSS = ('.case-metric-value .accent{margin-left:.22em;}'
              '@media(max-width:600px){.case-metrics{gap:20px 26px;flex-wrap:wrap;}.case-metric-value{font-size:28px;}'
              '.case-card-body{padding:26px 22px 30px;}.case-stats>div{min-width:0;flex:1 1 40%;}.cs-num{font-size:22px;}'
              '.cs-label{overflow-wrap:anywhere;}}'
              '@media(max-width:380px){.case-stats>div{flex-basis:100%;}.case-card-header{flex-wrap:wrap;}}')

NAV_JS = ('<script>\n(function(){\n'
          '  document.querySelectorAll(".nav-dd").forEach(function(dd){\n'
          '    var b=dd.querySelector(".nav-dd-btn");\n'
          '    b.addEventListener("click",function(e){e.stopPropagation();var o=dd.classList.toggle("open");b.setAttribute("aria-expanded",o);});\n'
          '    document.addEventListener("click",function(e){if(!dd.contains(e.target)){dd.classList.remove("open");b.setAttribute("aria-expanded","false");}});\n'
          '    document.addEventListener("keydown",function(e){if(e.key==="Escape"){dd.classList.remove("open");b.setAttribute("aria-expanded","false");}});\n'
          '  });\n})();\n</script>\n')

def new_nav(page_slug, contact_href):
    def a(href, label, active):
        return '<a href="%s"%s>%s</a>' % (href, ' class="active"' if active else '', label)
    in_services = page_slug in [s for s, _ in SERVICES]
    items = ['<li>' + a('/', 'Home', page_slug == 'index') + '</li>']
    sub = ''.join('\n          <li>' + a(s, label, page_slug == s) + '</li>' for s, label in SERVICES)
    items.append('<li class="nav-dd"><button type="button" class="nav-dd-btn%s" aria-expanded="false" aria-haspopup="true">'
                 'Serviços%s</button>\n        <ul class="nav-dd-menu">%s\n        </ul></li>'
                 % (' active' if in_services else '', CHEVRON, sub))
    items.append('<li>' + a('huntly-quem-somos', 'Quem somos', page_slug == 'huntly-quem-somos') + '</li>')
    items.append('<li>' + a('huntly-recrutadores', 'Recrutadores', page_slug == 'huntly-recrutadores') + '</li>')
    items.append('<li><a href="%s" class="nav-cta">Contato</a></li>' % contact_href)
    return '<ul class="nav-links">\n      ' + '\n      '.join(items) + '\n    </ul>'

for f in sorted(glob.glob('*.html')):
    html = open(f).read()
    if 'nav-dd' in html:
        continue
    slug = f[:-5]
    m = re.search(r'<ul class="nav-links">.*?</ul>', html, re.S)
    contact = re.search(r'<a href="([^"]*)" class="nav-cta">', m.group(0)).group(1)
    html = html[:m.start()] + new_nav(slug, contact) + html[m.end():]
    head_end = html.index('</head>')
    k = html.rindex('</style>', 0, head_end)
    html = html[:k] + NAV_CSS + LAYOUT_CSS + html[k:]
    html = html.replace('não é sorte.<em>', 'não é sorte. <em>')  # espaço entre as frases do título
    html = html.replace('</body>', NAV_JS + '</body>', 1)
    open(f, 'w').write(html)
    print('menu novo:', f)
