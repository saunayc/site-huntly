import re, json
TOKEN = re.compile(r'(<!--.*?-->|<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<[^>]+>)', re.S)
META_TRANSLATE = {'description','og:title','og:description','og:image:alt','twitter:title','twitter:description'}
ATTRS = ['alt','aria-label','title','placeholder','data-label']
def has_words(s):
    return bool(re.search(r'[A-Za-zÀ-ÿ]{2,}', s))
def is_skip_text(s):
    t=s.strip()
    if not has_words(t): return True
    return False
def jsonld_strings(obj, out):
    if isinstance(obj, dict):
        for k,v in obj.items():
            if k in ('@context','@type','@id','url','logo','image','email','telephone','sameAs','foundingDate','addressCountry','addressRegion','availableLanguage','inLanguage','datePublished','dateModified','item','mainEntityOfPage','contentUrl','thumbnailUrl'):
                continue
            jsonld_strings(v,out)
    elif isinstance(obj, list):
        for v in obj: jsonld_strings(v,out)
    elif isinstance(obj,str):
        if has_words(obj) and not obj.startswith('http'): out.append(obj)
JS_STR = re.compile(r"""(['"])((?:(?!\1)[^\\\n]|\\.)*)\1""")
def js_strings(code):
    out=[]
    for m in JS_STR.finditer(code):
        v=m.group(2)
        if re.search(r'[A-Za-zÀ-ÿ]{2,}\s+[A-Za-zÀ-ÿ]', v) or re.search(r'[À-ÿ]', v) or v.endswith('...'):
            if '{' in v or v.startswith('.') or 'querySelector' in v: continue
            out.append(v)
    return out
def attr_iter(tag):
    for a in ATTRS:
        for m in re.finditer(r'\s'+a+r'="([^"]*)"', tag):
            yield a, m
