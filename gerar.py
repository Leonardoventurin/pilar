#!/usr/bin/env python3
"""Gera index.html do dashboard Mpox a partir de dados.json.

Uso: python3 gerar.py
Lê dados.json (mesma pasta) e escreve index.html.
Pensado para rodar diariamente: basta atualizar dados.json e rodar de novo.
"""
import json, os, sys

BASE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE, "dados.json"), encoding="utf-8") as f:
    D = json.load(f)
with open(os.path.join(BASE, "micro.json"), encoding="utf-8") as f:
    MICRO = json.load(f)

# Validações básicas
assert len(D["ufs"]) == 27
for ano, vals in D["anos"].items():
    assert len(vals) == 27, ano
assert len(D["acumulado"]) == 27

# Soma total por ano e acumulado
year_totals = {ano: sum(vals) for ano, vals in D["anos"].items()}
acum_total = sum(D["acumulado"])

payload = json.dumps({
    "titulo": D["titulo"], "fonte": D["fonte"], "fonteUrl": D["fonteUrl"],
    "atualizado": D["atualizado"], "gerado": D["gerado"],
    "notaSeparacao": D["notaSeparacao"], "cards": D["cards"],
    "splits": D["splaces2026"], "ufs": D["ufs"], "nomes": D["nomes"],
    "regioes": D["regioes"], "anos": D["anos"], "yearTotals": year_totals,
    "acumulado": D["acumulado"], "acumTotal": acum_total,
    "micro": {"fonte": MICRO["fonte"], "url": MICRO["url"], "nota": MICRO["nota"],
              "totais": MICRO["totais"], "linhas": MICRO["linhas"]},
}, ensure_ascii=False, separators=(",", ":"))

HTML = r"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITULO__</title>
<meta name="description" content="Painel interativo e responsivo com os casos de mpox no Brasil por região e por estado, separando casos confirmados e prováveis, com dados oficiais do Ministério da Saúde.">
<meta property="og:type" content="website">
<meta property="og:title" content="__TITULO__">
<meta property="og:description" content="Casos de mpox no Brasil por região e estado, separando confirmados e prováveis — Ministério da Saúde.">
<meta name="twitter:card" content="summary">
<style>
:root{
 --bg:#f3f6f4; --paper:#ffffff; --ink:#1c2a23; --muted:#66766d; --line:#e0e8e3;
 --green:#2f7d5b; --green-d:#1d5c41; --green-l:#e8f3ed; --blue:#3d6ea8;
 --amber:#d98a34; --amber-l:#fdf1e3; --red:#b85050; --red-l:#f9eaea;
 --radius:16px; --shadow:0 6px 20px rgba(28,42,35,.06);
 font-family:"Segoe UI",system-ui,Arial,sans-serif; color:var(--ink); background:var(--bg);
}
*{box-sizing:border-box} html,body{margin:0;padding:0}
body{line-height:1.45;-webkit-font-smoothing:antialiased}
.wrap{max-width:1180px;margin:0 auto;padding:20px 16px 44px}
header{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:14px;margin-bottom:16px}
h1{margin:0;font-size:clamp(22px,4vw,30px);letter-spacing:-.02em}
.sub{margin:6px 0 0;color:var(--muted);font-size:14px}
.source{font-size:13px;color:var(--muted);background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:10px 14px;box-shadow:var(--shadow)}
.source a{color:var(--green-d);font-weight:600}
.controls{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}
.controls label{font-size:12px;color:var(--muted);display:flex;flex-direction:column;gap:5px}
select{border:1px solid var(--line);background:var(--paper);border-radius:10px;padding:9px 12px;color:var(--ink);font:inherit;font-size:14px;min-width:180px}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.kpi{background:var(--paper);border:1px solid var(--line);border-radius:var(--radius);padding:15px;box-shadow:var(--shadow)}
.kpi .label{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.kpi .value{font-size:clamp(22px,3.4vw,28px);font-weight:700;margin-top:5px;font-variant-numeric:tabular-nums}
.kpi .foot{font-size:12px;color:var(--muted);margin-top:3px}
.kpi.g{border-top:4px solid var(--green)} .kpi.a{border-top:4px solid var(--amber)}
.kpi.b{border-top:4px solid var(--blue)} .kpi.r{border-top:4px solid var(--red)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px}
.card{background:var(--paper);border:1px solid var(--line);border-radius:var(--radius);padding:17px;box-shadow:var(--shadow);min-width:0}
.card.wide{grid-column:1/-1}
.card h2{margin:0 0 3px;font-size:17px}
.card .hint{margin:0 0 13px;font-size:12px;color:var(--muted)}
.bars{display:flex;flex-direction:column;gap:9px}
.bar-row{display:grid;grid-template-columns:104px 1fr 58px;gap:9px;align-items:center;font-size:13px;cursor:default}
.bar-row.click{cursor:pointer}
.bar-row .name{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bar-row .num{text-align:right;font-variant-numeric:tabular-nums;font-weight:600}
.track{background:#eef2ef;height:13px;border-radius:999px;overflow:hidden}
.fill{height:100%;border-radius:999px;min-width:2px;transition:width .35s ease}
.f-green{background:linear-gradient(90deg,var(--green),#5aa882)}
.f-blue{background:linear-gradient(90deg,var(--blue),#7ba3d0)}
.f-amber{background:linear-gradient(90deg,var(--amber),#eab070)}
.f-red{background:linear-gradient(90deg,var(--red),#d68080)}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:12px;color:var(--muted);margin-top:11px}
.sw{width:10px;height:10px;border-radius:3px;display:inline-block;margin-right:5px}
.stack{display:flex;height:26px;border-radius:8px;overflow:hidden;margin:10px 0}
.stack div{display:flex;align-items:center;justify-content:center;color:#fff;font-size:11px;font-weight:600;min-width:0}
.split-list{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin-top:6px}
.split{border:1px solid var(--line);border-radius:12px;padding:12px}
.split h3{margin:0 0 8px;font-size:14px}
.split .ln{display:flex;justify-content:space-between;font-size:13px;padding:3px 0;border-bottom:1px dashed var(--line)}
.split .ln:last-child{border-bottom:0}
.split small{color:var(--muted);font-size:11px;display:block;margin-top:7px}
.trend svg{width:100%;height:auto;display:block}
.endemic svg{width:100%;height:auto;display:block}
.badge{display:inline-block;padding:4px 10px;border-radius:999px;font-size:12px;font-weight:700;margin-right:8px}
.badge.ok{background:var(--green-l);color:var(--green-d)} .badge.alert{background:var(--amber-l);color:#7a5633} .badge.epid{background:var(--red-l);color:var(--red)}
.donut-wrap{display:flex;align-items:center;gap:18px;flex-wrap:wrap}
.donut{width:150px;height:150px;flex:0 0 auto}
.legend-list{display:flex;flex-direction:column;gap:6px;font-size:13px;flex:1;min-width:150px}
.legend-list div{display:flex;justify-content:space-between;gap:10px;border-bottom:1px dashed var(--line);padding-bottom:5px}
.table-wrap{overflow:auto;max-height:440px}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{padding:9px 11px;text-align:left;border-bottom:1px solid #edf1ee;white-space:nowrap}
th{position:sticky;top:0;background:#f2f6f3;font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);z-index:1;cursor:pointer;user-select:none}
th:hover{color:var(--green-d)}
td.n{text-align:right;font-variant-numeric:tabular-nums}
tbody tr:hover{background:#f7faf8}
.pill{display:inline-block;padding:3px 8px;border-radius:999px;font-size:11px;background:var(--green-l);color:var(--green-d);font-weight:600}
.note{background:var(--amber-l);border:1px solid #f0dcbf;color:#7a5633;border-radius:12px;padding:12px 14px;font-size:13px;margin-top:14px}
footer{color:var(--muted);font-size:12px;text-align:center;margin-top:22px}
@media(max-width:860px){.kpis{grid-template-columns:1fr 1fr}.grid{grid-template-columns:1fr}}
@media(max-width:520px){.kpis{grid-template-columns:1fr}.bar-row{grid-template-columns:88px 1fr 48px}.controls label{width:100%}select{width:100%}}
</style>
</head>
<body>
<div class="wrap">
<header>
 <div><h1>__TITULO__</h1><p class="sub">Painel interativo — gráficos por região e por estado</p></div>
 <div class="source">Fonte: <a id="sourceLink" href="#" target="_blank" rel="noopener">Painel Mpox — Ministério da Saúde</a><br>Dados até <strong id="updated"></strong> · gerado em <span id="generated"></span></div>
</header>

<div class="controls">
 <label>Período<select id="yearSel"></select></label>
 <label>Região<select id="regionSel"></select></label>
 <label>Estado (UF)<select id="ufSel"></select></label>
 <label>Granularidade do gráfico<select id="granSel"></select></label>
</div>

<section class="kpis">
 <div class="kpi g"><div class="label">Casos no período</div><div class="value" id="kpiTotal">—</div><div class="foot" id="kpiTotalFoot"></div></div>
 <div class="kpi b"><div class="label">Estado com mais casos</div><div class="value" id="kpiTopState">—</div><div class="foot" id="kpiTopStateFoot"></div></div>
 <div class="kpi a"><div class="label">Região com mais casos</div><div class="value" id="kpiTopRegion">—</div><div class="foot" id="kpiTopRegionFoot"></div></div>
 <div class="kpi r"><div class="label">Em confirmação (Brasil)</div><div class="value" id="kpiPending">—</div><div class="foot">prováveis + suspeitos, acumulado</div></div>
</section>

<div class="grid">
 <section class="card">
  <h2>Casos por região</h2><p class="hint">Confirmados + prováveis · clique para filtrar</p>
  <div class="bars" id="regionBars"></div>
 </section>
 <section class="card">
  <h2>Casos por estado</h2><p class="hint">Top 12 · respeita o filtro de região</p>
  <div class="bars" id="stateBars"></div>
 </section>
</div>

<div class="grid">
 <section class="card trend">
  <h2 id="trendTitle">Evolução por ano</h2><p class="hint">Confirmados + prováveis (verde) e suspeitos (azul) · respeita o filtro de região · <a id="microLink" href="#" target="_blank" rel="noopener">microdados oficiais</a></p>
  <div id="trend"></div>
 </section>
 <section class="card">
  <h2>Participação por região</h2><p class="hint">Distribuição no período selecionado</p>
  <div class="donut-wrap"><svg class="donut" id="donut" viewBox="0 0 120 120" aria-label="Gráfico de rosca por região"></svg><div class="legend-list" id="donutLegend"></div></div>
 </section>
</div>

<section class="card wide endemic">
 <h2>Curva endêmica — surto e epidemia</h2>
 <p class="hint">Semana epidemiológica · <span id="endemicStatus"></span> · compara o ano escolhido com os anos anteriores · respeita região e UF</p>
 <div id="endemic"></div>
 <div class="legend">
  <span><i class="sw" style="background:#2f7d5b"></i>Casos do ano</span>
  <span><i class="sw" style="background:#dfe5e9"></i>Canal endêmico (25º–75º percentil)</span>
  <span><i class="sw" style="background:#d98a34"></i>Limiar de surto (90º percentil)</span>
 </div>
 <p class="hint" style="margin-top:9px">Leitura estatística dos microdados oficiais, não uma classificação divulgada pelo Ministério da Saúde. Pontos acima do 90º percentil dos anos anteriores indicam epidemia.</p>
</section>

<section class="card wide">
 <h2>Confirmados × prováveis × suspeitos</h2>
 <p class="hint">Separação nacional (acumulado 2022–2026) e detalhes por estado onde a fonte divulgou</p>
 <div class="stack" id="stack"></div>
 <div class="legend">
  <span><i class="sw" style="background:var(--green)"></i>Confirmados <strong id="lgConf"></strong></span>
  <span><i class="sw" style="background:var(--amber)"></i>Prováveis <strong id="lgProv"></strong></span>
  <span><i class="sw" style="background:var(--blue)"></i>Suspeitos <strong id="lgSusp"></strong></span>
  <span><i class="sw" style="background:var(--red)"></i>Óbitos <strong id="lgObit"></strong></span>
 </div>
 <div class="split-list" id="splits"></div>
</section>

<section class="card wide table-card">
 <h2>Dados por estado</h2><p class="hint">Clique no cabeçalho para ordenar · mesma base da planilha</p>
 <div class="table-wrap"><table><thead><tr>
  <th data-k="uf">UF</th><th data-k="name">Estado</th><th data-k="region">Região</th>
  <th class="n" data-k="periodo">Casos no período</th><th class="n" data-k="acum">Acumulado 2022–2026</th>
 </tr></thead><tbody id="tbody"></tbody></table></div>
</section>

<div class="note" id="note"></div>
<footer>Dashboard gerado automaticamente · use o link da fonte para números atualizados</footer>
</div>

<script id="payload" type="application/json">__PAYLOAD__</script>
<script>
(function(){
 const D=JSON.parse(document.getElementById('payload').textContent);
 const REGIONS=['Norte','Nordeste','Centro-Oeste','Sudeste','Sul'];
 const COLORS={'Norte':'#3d6ea8','Nordeste':'#d98a34','Centro-Oeste':'#2f7d5b','Sudeste':'#1d5c41','Sul':'#7ba3d0'};
 const fmt=n=>Number(n).toLocaleString('pt-BR');
 const $=id=>document.getElementById(id);
 $('sourceLink').href=D.fonteUrl; $('sourceLink').textContent=D.fonte;
 $('updated').textContent=D.atualizado; $('generated').textContent=D.gerado;
 $('note').innerHTML='<strong>Leia assim:</strong> '+D.notaSeparacao+' <strong>Evolução:</strong> '+D.micro.nota;
 $('microLink').href=D.micro.url;

 const GRAN=[['ano','Ano'],['trimestre','Trimestre'],['mes','Mês'],['semana','Semana epidemiológica'],['dia','Dia']];
 const granSel=$('granSel');
 GRAN.forEach(([v,t])=>{const o=document.createElement('option');o.value=v;o.textContent=t;granSel.appendChild(o);});
 granSel.value='ano';

 const yearSel=$('yearSel'), regionSel=$('regionSel'), ALLR='Todas as regiões';
 Object.keys(D.anos).sort().forEach(y=>{const o=document.createElement('option');o.value=y;o.textContent='Ano de '+y;yearSel.appendChild(o);});
 const oa=document.createElement('option');oa.value='__all';oa.textContent='Acumulado 2022–2026';yearSel.appendChild(oa);
 yearSel.value=Object.keys(D.anos).sort().at(-1);
 [ALLR,...REGIONS].forEach(r=>{const o=document.createElement('option');o.value=r;o.textContent=r;regionSel.appendChild(o);});

 const inRegion=u=>regionSel.value===ALLR||D.regioes[u]===regionSel.value;
 const ufSel=$('ufSel');
 function fillUF(){
   const keep=ufSel.value;
   ufSel.innerHTML='';
   const oa=document.createElement('option');oa.value='__all';oa.textContent='Todas as UFs';ufSel.appendChild(oa);
   D.ufs.filter(inRegion).forEach(u=>{const o=document.createElement('option');o.value=u;o.textContent=D.nomes[u]+' ('+u+')';ufSel.appendChild(o);});
   ufSel.value=[...ufSel.options].some(o=>o.value===keep)?keep:'__all';
 }
 fillUF();
 const inUF=u=>ufSel.value==='__all'||u===ufSel.value;
 function values(){
   const sel=yearSel.value, arr=sel==='__all'?D.acumulado:D.anos[sel];
   const m={}; D.ufs.forEach((u,i)=>m[u]=arr[i]||0); return m;
 }
 function regionTotals(m){const t={};REGIONS.forEach(r=>t[r]=0);D.ufs.forEach(u=>{if(inRegion(u))t[D.regioes[u]]+=m[u];});return t;}
 function bars(el,items,cls,click){
   const max=Math.max(1,...items.map(x=>x.value));
   el.innerHTML=items.map(x=>'<div class="bar-row '+(click?'click':'')+'" '+(click?'data-name="'+x.name+'"':'')+'><div class="name" title="'+x.name+'">'+x.name+'</div><div class="track"><div class="fill '+cls+'" style="width:'+(x.value/max*100).toFixed(2)+'%"></div></div><div class="num">'+fmt(x.value)+'</div></div>').join('');
 }
 function donut(rt,total){
   const svg=$('donut'); let a=-90,parts='';
   REGIONS.forEach(r=>{const val=rt[r];if(!val)return;const frac=val/total,b=a+frac*360,large=frac>.5?1:0;
     const x1=60+50*Math.cos(a*Math.PI/180),y1=60+50*Math.sin(a*Math.PI/180),x2=60+50*Math.cos(b*Math.PI/180),y2=60+50*Math.sin(b*Math.PI/180);
     parts+='<path d="M 60 60 L '+x1.toFixed(2)+' '+y1.toFixed(2)+' A 50 50 0 '+large+' 1 '+x2.toFixed(2)+' '+y2.toFixed(2)+' Z" fill="'+COLORS[r]+'"><title>'+r+': '+fmt(val)+'</title></path>';a=b;});
   svg.innerHTML=parts+'<circle cx="60" cy="60" r="30" fill="#fff"></circle><text x="60" y="57" text-anchor="middle" font-size="11" fill="#66766d">Total</text><text x="60" y="72" text-anchor="middle" font-size="14" font-weight="700" fill="#1c2a23">'+fmt(total)+'</text>';
   $('donutLegend').innerHTML=REGIONS.map(r=>'<div><span><i class="sw" style="background:'+COLORS[r]+'"></i>'+r+'</span><strong>'+fmt(rt[r])+'</strong></div>').join('');
 }
 const pad=n=>String(n).padStart(2,'0');
 function epiWeek(ds){
   const d=new Date(ds+'T12:00:00Z'), y=d.getUTCFullYear();
   const jan4=new Date(Date.UTC(y,0,4));
   let start=new Date(jan4); start.setUTCDate(jan4.getUTCDate()-jan4.getUTCDay());
   if(d<start){
     const p=y-1, pj=new Date(Date.UTC(p,0,4));
     start=new Date(pj); start.setUTCDate(pj.getUTCDate()-pj.getUTCDay());
     return [p, Math.floor((d-start)/604800000)+1];
   }
   return [y, Math.floor((d-start)/604800000)+1];
 }
 function keyFor(ds,g){
   const [y,m]=ds.split('-').map(Number);
   if(g==='ano') return String(y);
   if(g==='trimestre') return y+'-T'+Math.ceil(m/3);
   if(g==='mes') return y+'-'+pad(m);
   if(g==='semana'){const [wy,w]=epiWeek(ds);return wy+'-S'+pad(w);}
   return ds;
 }
 function allKeys(g,present){
   if(!present.length) return [];
   if(g==='dia'){
     const a=new Date(present[0]+'T12:00:00Z'), b=new Date(present[present.length-1]+'T12:00:00Z'), out=[];
     for(let t=a.getTime();t<=b.getTime();t+=86400000) out.push(new Date(t).toISOString().slice(0,10));
     return out;
   }
   const out=[], years=[...new Set(present.map(k=>Number(k.slice(0,4))))].sort((a,b)=>a-b);
   years.forEach(y=>{
     if(g==='ano'){out.push(String(y));return;}
     if(g==='trimestre'){const qs=present.filter(k=>k.startsWith(y+'-T')).map(k=>Number(k.slice(-1)));for(let q=1;q<=Math.max(...qs);q++)out.push(y+'-T'+q);return;}
     if(g==='mes'){const ms=present.filter(k=>k.startsWith(y+'-')).map(k=>Number(k.slice(-2)));for(let m=1;m<=Math.max(...ms);m++)out.push(y+'-'+pad(m));return;}
     const ws=present.filter(k=>k.startsWith(y+'-S')).map(k=>Number(k.slice(-2)));
     for(let w=1;w<=Math.max(...ws);w++)out.push(y+'-S'+pad(w));
   });
   return out;
 }
 function trend(){
   const g=granSel.value, acc={};
   D.micro.linhas.forEach(l=>{
     const [ds,uf,c,p,s]=l;
     if(!inRegion(uf)||!inUF(uf)) return;
     const k=keyFor(ds,g);
     if(!acc[k]) acc[k]={c:0,p:0,s:0};
     acc[k].c+=c; acc[k].p+=p; acc[k].s+=s;
   });
   const keys=allKeys(g,Object.keys(acc).sort());
   const casos=keys.map(k=>acc[k]?acc[k].c+acc[k].p:0);
   const susp=keys.map(k=>acc[k]?acc[k].s:0);
   $('trendTitle').textContent='Evolução por '+(GRAN.find(x=>x[0]===g)[1]).toLowerCase();
   const W=560,H=250,L=46,R=14,T=16,B=48;
   const max=Math.max(1,...casos,...susp)*1.12;
   const px=i=>keys.length<2?L+(W-L-R)/2:L+i*(W-L-R)/(keys.length-1), py=v=>H-B-(v/max)*(H-T-B);
   let grid='';
   for(let k=0;k<=4;k++){const v=max*k/4,y=py(v);grid+='<line x1="'+L+'" y1="'+y.toFixed(1)+'" x2="'+(W-R)+'" y2="'+y.toFixed(1)+'" stroke="#e7ede9"/><text x="'+(L-6)+'" y="'+(y+4).toFixed(1)+'" text-anchor="end" font-size="10" fill="#87968e">'+Math.round(v).toLocaleString('pt-BR')+'</text>';}
   const line=(vals,color,dash)=>'<polyline points="'+vals.map((v,i)=>px(i).toFixed(1)+','+py(v).toFixed(1)).join(' ')+'" fill="none" stroke="'+color+'" stroke-width="'+(dash?2:3)+'"'+(dash?' stroke-dasharray="5 4"':'')+' stroke-linejoin="round"/>';
   const lstep=Math.max(1,Math.ceil(keys.length/12));
   const labels=keys.map((k,i)=>(i%lstep===0||i===keys.length-1)?'<text x="'+px(i).toFixed(1)+'" y="'+(H-16)+'" transform="rotate(-40 '+px(i).toFixed(1)+' '+(H-16)+')" text-anchor="end" font-size="10" fill="#66766d">'+k+'</text>':'').join('');
   const cstep=Math.max(1,Math.ceil(keys.length/40));
   const dots=casos.map((v,i)=>(i%cstep===0||i===keys.length-1)?'<circle cx="'+px(i).toFixed(1)+'" cy="'+py(v).toFixed(1)+'" r="3" fill="#fff" stroke="#2f7d5b" stroke-width="2"><title>'+keys[i]+': '+fmt(v)+' casos · '+fmt(susp[i])+' suspeitos</title></circle>':'').join('');
   $('trend').innerHTML='<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Evolução dos casos por '+g+'">'+grid+line(casos,'#2f7d5b',false)+line(susp,'#3d6ea8',true)+dots+labels+'</svg>'+
     '<div class="legend"><span><i class="sw" style="background:#2f7d5b"></i>Confirmados + prováveis</span><span><i class="sw" style="background:#3d6ea8"></i>Suspeitos (tracejado)</span></div>';
 }
 function quantile(a,q){
   if(!a.length)return 0;
   const pos=(a.length-1)*q, lo=Math.floor(pos), hi=Math.ceil(pos);
   return a[lo]+(a[hi]-a[lo])*(pos-lo);
 }
 function weeklyByUF(){
   const by={};
   D.micro.linhas.forEach(l=>{
     const [ds,uf,c,p]=l;
     if(!inRegion(uf)||!inUF(uf))return;
     const [wy,w]=epiWeek(ds);
     if(!by[wy])by[wy]={};
     by[wy][w]=(by[wy][w]||0)+c+p;
   });
   return by;
 }
 function endemic(){
   const by=weeklyByUF(), years=Object.keys(by).sort();
   const cur=yearSel.value==='__all'?String(Math.max(...years.map(Number))):yearSel.value;
   const hist=years.filter(y=>y!==cur);
   if(hist.length<2){
     $('endemicStatus').innerHTML='<span class="badge ok">Histórico insuficiente</span>';
     $('endemic').innerHTML='<div class="hint" style="padding:16px 0">Não há anos anteriores suficientes para comparar esta seleção. Escolha outra UF ou período.</div>';
     return;
   }
   const pts=[];
   for(let w=1;w<=53;w++){
     const hs=hist.map(y=>by[y][w]||0).sort((a,b)=>a-b);
     pts.push({w,p25:quantile(hs,.25),p75:quantile(hs,.75),p90:quantile(hs,.90),v:(by[cur]&&by[cur][w])||0});
   }
   const last=pts.filter(x=>x.v>0).at(-1)||pts[pts.length-1];
   const cls=last.v>last.p90?'epid':(last.v>last.p75?'alert':'ok');
   const lab=last.v>last.p90?'Epidemia':(last.v>last.p75?'Surto / alerta':'Dentro do canal endêmico');
   const peak=pts.reduce((a,b)=>b.v>a.v?b:a,pts[0]);
   const peakCls=peak.v>peak.p90?'epidemia':(peak.v>peak.p75?'surto':'canal');
   $('endemicStatus').innerHTML='<span class="badge '+cls+'">'+lab+'</span> sem '+last.w+': '+fmt(last.v)+' casos · pico sem '+peak.w+': '+fmt(peak.v)+' ('+peakCls+')';
   const W=560,H=250,L=44,R=14,T=16,B=40;
   const max=Math.max(1,...pts.map(x=>Math.max(x.v,x.p90,x.p75)))*1.12;
   const x=w=>L+(w-1)*(W-L-R)/52, y=v=>H-B-(v/max)*(H-T-B);
   let grid='';
   for(let k=0;k<=4;k++){const v=max*k/4,yy=y(v);grid+='<line x1="'+L+'" y1="'+yy.toFixed(1)+'" x2="'+(W-R)+'" y2="'+yy.toFixed(1)+'" stroke="#e7ede9"/><text x="'+(L-6)+'" y="'+(yy+4).toFixed(1)+'" text-anchor="end" font-size="10" fill="#87968e">'+Math.round(v).toLocaleString('pt-BR')+'</text>';}
   const band='<polygon points="'+pts.map(p=>x(p.w).toFixed(1)+','+y(p.p75).toFixed(1)).join(' ')+' '+pts.slice().reverse().map(p=>x(p.w).toFixed(1)+','+y(p.p25).toFixed(1)).join(' ')+'" fill="#dfe5e9" opacity="0.85"><title>Canal endêmico: 25º a 75º percentil dos anos '+hist.join(', ')+'</title></polygon>';
   const p90='<polyline points="'+pts.map(p=>x(p.w).toFixed(1)+','+y(p.p90).toFixed(1)).join(' ')+'" fill="none" stroke="#d98a34" stroke-width="2" stroke-dasharray="5 4"><title>Limiar de surto: 90º percentil</title></polyline>';
   const curline='<polyline points="'+pts.map(p=>x(p.w).toFixed(1)+','+y(p.v).toFixed(1)).join(' ')+'" fill="none" stroke="#2f7d5b" stroke-width="3"/>';
   const dots=pts.map(p=>{const col=p.v>p.p90?'#c0392b':(p.v>p.p75?'#d98a34':'#2f7d5b');return '<circle cx="'+x(p.w).toFixed(1)+'" cy="'+y(p.v).toFixed(1)+'" r="3" fill="'+col+'"><title>Semana '+p.w+': '+p.v+' casos · canal '+Math.round(p.p25)+'–'+Math.round(p.p75)+' · surto acima de '+Math.round(p.p90)+'</title></circle>';}).join('');
   const labels=pts.filter(p=>p.w%4===1).map(p=>'<text x="'+x(p.w).toFixed(1)+'" y="'+(H-14)+'" text-anchor="middle" font-size="10" fill="#66766d">'+p.w+'</text>').join('');
   $('endemic').innerHTML='<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Curva endêmica por semana epidemiológica">'+grid+band+p90+curline+dots+labels+'</svg>';
 }
 function separation(){
   const c=D.cards, parts=[['Confirmados',c.confirmados,'f-green'],['Prováveis',c.provaveis,'f-amber'],['Suspeitos',c.suspeitos,'f-blue']];
   const tot=c.confirmados+c.provaveis+c.suspeitos;
   $('stack').innerHTML=parts.map(p=>'<div class="'+p[2]+'" style="width:'+(p[1]/tot*100).toFixed(2)+'%" title="'+p[0]+': '+fmt(p[1])+'">'+fmt(p[1])+'</div>').join('');
   $('lgConf').textContent=fmt(c.confirmados);$('lgProv').textContent=fmt(c.provaveis);$('lgSusp').textContent=fmt(c.suspeitos);$('lgObit').textContent=fmt(c.obitos);
   const keys=Object.keys(D.splits);
   $('splits').innerHTML=keys.map(u=>{const s=D.splits[u];return '<div class="split"><h3>'+D.nomes[u]+' ('+u+') — 2026</h3>'+
     '<div class="ln"><span>Confirmados</span><strong>'+fmt(s.confirmados)+'</strong></div>'+
     '<div class="ln"><span>Prováveis</span><strong>'+fmt(s.provaveis)+'</strong></div>'+
     '<div class="ln"><span>Suspeitos</span><strong>'+fmt(s.suspeitos)+'</strong></div>'+
     '<div class="ln"><span>Óbitos</span><strong>'+fmt(s.obitos)+'</strong></div>'+
     '<small>Fonte: '+s.fonte+'</small></div>';}).join('')+
     '<div class="split"><h3>Demais estados</h3><div style="font-size:13px;color:#66766d">A separação confirmados/prováveis/suspeitos por UF não é divulgada em tabela no painel oficial. Consulte o link da fonte para detalhes.</div></div>';
 }
 let sortKey='periodo', sortDir=-1;
 function table(m){
   const shown=D.ufs.filter(u=>inRegion(u)&&inUF(u)).map(u=>({uf:u,name:D.nomes[u],region:D.regioes[u],periodo:m[u],acum:D.acumulado[D.ufs.indexOf(u)]}));
   shown.sort((a,b)=>{let x=a[sortKey],y=b[sortKey];if(typeof x==='string')return x.localeCompare(y,'pt-BR')*sortDir;return (x-y)*sortDir;});
   $('tbody').innerHTML=shown.map(x=>'<tr><td><strong>'+x.uf+'</strong></td><td>'+x.name+'</td><td><span class="pill">'+x.region+'</span></td><td class="n">'+fmt(x.periodo)+'</td><td class="n">'+fmt(x.acum)+'</td></tr>').join('');
 }
 function render(){
   const m=values(), shown=D.ufs.filter(u=>inRegion(u)&&inUF(u));
   const total=shown.reduce((s,u)=>s+m[u],0);
   $('kpiTotal').textContent=fmt(total);
   $('kpiTotalFoot').textContent=yearSel.value==='__all'?'2022 a 2026':('ano de '+yearSel.value);
   const topState=shown.slice().sort((a,b)=>m[b]-m[a])[0];
   $('kpiTopState').textContent=topState?D.nomes[topState]:'—';
   $('kpiTopStateFoot').textContent=topState?(fmt(m[topState])+' casos'):'';
   const rt=regionTotals(m), topRegion=REGIONS.slice().sort((a,b)=>rt[b]-rt[a])[0];
   $('kpiTopRegion').textContent=topRegion;$('kpiTopRegionFoot').textContent=fmt(rt[topRegion])+' casos';
   $('kpiPending').textContent=fmt(D.cards.provaveis+D.cards.suspeitos);
   const ri=REGIONS.map(r=>({name:r,value:rt[r]})).filter(x=>regionSel.value===ALLR||x.name===regionSel.value).sort((a,b)=>b.value-a.value);
   bars($('regionBars'),ri,'f-green',true);
   const si=shown.map(u=>({name:D.nomes[u],value:m[u]})).sort((a,b)=>b.value-a.value).slice(0,12);
   bars($('stateBars'),si,'f-blue',false);
   donut(rt,total); trend(); endemic(); separation(); table(m);
 }
 yearSel.addEventListener('change',render);
 regionSel.addEventListener('change',()=>{fillUF();render();});
 ufSel.addEventListener('change',render);
 granSel.addEventListener('change',render);
 $('regionBars').addEventListener('click',e=>{const row=e.target.closest('.bar-row');if(!row)return;const name=row.getAttribute('data-name');regionSel.value=(regionSel.value===name)?ALLR:name;render();});
 document.querySelectorAll('th[data-k]').forEach(th=>th.addEventListener('click',()=>{const k=th.dataset.k;sortDir=(sortKey===k)?-sortDir:-1;sortKey=k;render();}));
 render();
})();
</script>
</body>
</html>
"""

HTML = HTML.replace("__TITULO__", D["titulo"]).replace("__PAYLOAD__", payload)
out = os.path.join(BASE, "index.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(HTML)
print(out, os.path.getsize(out), "bytes")
