# Versão em inglês do site (/en)

As páginas em `huntly-site-v44/huntly-site/huntlysitev58/en/` são geradas a partir das páginas em português.
O visual, o CSS e os scripts são os mesmos; só os textos mudam.

## Como atualizar depois de mudar uma página em português

1. Na pasta do site (`huntly-site-v44/huntly-site/huntlysitev58`), rode `python3 ../../../i18n/extract.py`.
   Ele lista todos os textos traduzíveis em `i18n/segments.json`.
2. Textos novos ou alterados precisam de tradução nos arquivos `i18n/tr_*.txt`
   (formato: uma linha `### N` com o número do trecho, seguida do texto em inglês).
3. Restaure as páginas PT sem o seletor de idioma (`git checkout` dos .html PT) e apague a pasta `en/`,
   depois rode `python3 ../../../i18n/nav_v2.py` (menu novo) e em seguida `python3 ../../../i18n/build.py`. O script avisa quais textos ficaram sem tradução.

Atenção: os números dos trechos mudam se o extrator for rodado de novo depois de editar páginas;
confira as traduções antes de gerar.
