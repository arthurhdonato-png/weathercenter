#!/usr/bin/env python3
"""Sonda temporária: descobre a lista paginada de avisos da Defesa Civil RS."""
import gzip, os, re, urllib.request, urllib.parse
UA = 'WeatherCenter-coletor/1.0 (app de alertas sem fins comerciais)'
B = 'https://www.defesacivil.rs.gov.br'
def get(u, data=None, hdr=None):
    h = {'User-Agent': UA, 'Accept-Encoding': 'gzip', **(hdr or {})}
    req = urllib.request.Request(u, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=40) as r:
        d = r.read()
        return gzip.decompress(d) if r.headers.get('Content-Encoding') == 'gzip' else d
os.makedirs('sonda', exist_ok=True)
js = ''
for u in ['/matriz_common/versions/2.1.5/js/procergs/matriz.global.ui.js', '/matriz_common/versions/2.1.5/js/procergs/jquery.matrizPagedList.js', '/matriz_common/versions/2.1.5/js/procergs/matriz.ui.js']:
    try:
        t = get(B + u).decode('utf-8', 'replace'); js += t
        for m in re.finditer(r'(?i)pagedlist|source-uri|currentpage|pagesize|pagina', t):
            pass
        open('sonda/' + u.rsplit('/', 1)[1], 'w').write(t)
    except Exception as e: print('ERRO', u, e)
base = B + '/_service/conteudo/pagedlistfilho?id=107&templatename=pagina.listapagina.padrao'
for i, (q, data) in enumerate([('', None), ('&currentPage=1&pageSize=10&ordem=RECENTES', None), ('&pagina=1&tamanho=10&ordem=RECENTES', None),
                               ('&page=1&pagesize=10&ordem=RECENTES', None), ('', b'currentPage=1&pageSize=10&ordem=RECENTES'), ('', b'page=1&pageSize=10&ordem=RECENTES')]):
    try:
        d = get(base + q, data, {'X-Requested-With': 'XMLHttpRequest', 'Content-Type': 'application/x-www-form-urlencoded'} if data else {'X-Requested-With': 'XMLHttpRequest'})
        open(f'sonda/paged{i}.txt', 'wb').write(d); print(i, len(d), d[:200])
    except Exception as e: print('ERRO', i, e)
