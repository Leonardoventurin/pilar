#!/usr/bin/env python3
"""Baixa microdados oficiais de mpox (e-SUS Sinan) e gera series por data/UF.

Saida: micro.json
Fonte: https://apidadosabertos.saude.gov.br/vigilancia-e-meio-ambiente/mpox
Classificacao final (ficha e-SUS Sinan): 1=confirmado, 3=provavel, 4=suspeito.
"""
import json, urllib.request, time, os, collections

BASE = "https://apidadosabertos.saude.gov.br/vigilancia-e-meio-ambiente/mpox?limit=1000&offset="
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "micro.json")

def get(url, tries=5):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.load(r)
        except Exception as e:
            print("retry", i, e)
            time.sleep(2 + i)
    raise RuntimeError(url)

rows = []
for p in range(84):
    j = get(BASE + str(p * 1000))
    batch = j.get("mpox") or []
    if not batch:
        break
    rows.extend(batch)
    print("pagina", p, "registros", len(rows))

agg = collections.defaultdict(lambda: [0, 0, 0])  # confirmados, provaveis, suspeitos
for r in rows:
    d = (r.get("dt_notific") or "")[:10]
    uf = (r.get("sg_uf_not") or "").strip()
    if not d or not uf:
        continue
    c = str(r.get("classi_fin") or "").strip()
    idx = {"1": 0, "3": 1, "4": 2}.get(c)
    if idx is None:
        continue
    agg[(d, uf)][idx] += 1

linhas = [[d, uf, v[0], v[1], v[2]] for (d, uf), v in sorted(agg.items()) if any(v)]
totais = {
    "confirmados": sum(x[2] for x in linhas),
    "provaveis": sum(x[3] for x in linhas),
    "suspeitos": sum(x[4] for x in linhas),
    "registros_api": len(rows),
    "linhas": len(linhas),
}
obj = {
    "fonte": "Ministério da Saúde — e-SUS Sinan, API de Dados Abertos",
    "url": "https://apidadosabertos.saude.gov.br/vigilancia-e-meio-ambiente/mpox",
    "nota": "Microdados de notificação com data exata. Classificação final: 1 confirmado, 3 provável, 4 suspeito. UF da unidade notificadora. Pode haver pequena diferença em relação aos cards do Painel Mpox por data de atualização.",
    "totais": totais,
    "linhas": linhas,
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
print("ok", OUT, os.path.getsize(OUT), "bytes", totais)
