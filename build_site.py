#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把「软考架构师」目录下的全部 Markdown 打包成单文件离线阅读网站。"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "软考架构师"
OUT = ROOT / "软考架构师备考资料.html"


def group_of(rel: Path) -> str:
    parts = rel.parts
    if len(parts) == 1:
        name = parts[0]
        if name.startswith("00_"):
            return "总览"
        return "备考台账"
    folder = parts[0]
    return {
        "01_每日卡片": "每日学习卡",
        "02_知识点库": "知识点库",
    }.get(folder, folder)


def title_of(rel: Path, text: str) -> str:
    m = re.search(r"^#\s+(.+)$", text, re.M)
    if m:
        return m.group(1).strip().replace(".md", "")
    return rel.stem


def collect():
    docs = []
    for p in sorted(SRC.rglob("*.md")):
        rel = p.relative_to(SRC)
        text = p.read_text(encoding="utf-8")
        docs.append({
            "id": re.sub(r"[^A-Za-z0-9_-]+", "-", rel.as_posix()).strip("-"),
            "title": title_of(rel, text),
            "file": rel.as_posix(),
            "group": group_of(rel),
            "date": rel.stem if re.fullmatch(r"\d{4}-\d{2}-\d{2}", rel.stem) else "",
            "content": text,
        })
    return docs


HTML = r"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>软考架构师 · 备考资料阅读站</title>
<style>
:root{
  --bg:#f6f8fb; --surface:#ffffff; --surface-2:#f0f4f9; --surface-3:#e8eef7;
  --text:#1e293b; --text-soft:#475569; --muted:#7c8aa0; --border:#e2e8f0;
  --accent:#2563eb; --accent-soft:#dbeafe; --accent-text:#1d4ed8;
  --code-bg:#f1f5f9; --quote-bg:#f8fafc; --shadow:0 1px 3px rgba(15,23,42,.06),0 8px 30px rgba(15,23,42,.04);
  --mark:#fef08a; --mark-text:#713f12;
  --sidebar-w:272px; --toc-w:220px; --fs:15px; --tb-h:58px;
}
html[data-theme="dark"]{
  --bg:#0f172a; --surface:#162033; --surface-2:#1e293b; --surface-3:#26354d;
  --text:#e2e8f0; --text-soft:#cbd5e1; --muted:#94a3b8; --border:#2b3a52;
  --accent:#60a5fa; --accent-soft:#1e3a5f; --accent-text:#93c5fd;
  --code-bg:#1e293b; --quote-bg:#18243a; --shadow:0 1px 3px rgba(0,0,0,.25),0 8px 30px rgba(0,0,0,.2);
  --mark:#854d0e; --mark-text:#fef9c3;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Segoe UI",Roboto,sans-serif;font-size:var(--fs);line-height:1.75;-webkit-font-smoothing:antialiased}
a{color:var(--accent-text);text-decoration:none}
a:hover{text-decoration:underline}
button,input{font:inherit;color:inherit}

/* progress */
#progress{position:fixed;top:0;left:0;height:3px;width:0;background:linear-gradient(90deg,var(--accent),#7c3aed);z-index:60;transition:width .1s linear}

/* top bar */
.topbar{position:fixed;top:0;left:0;right:0;height:var(--tb-h);background:var(--surface);border-bottom:1px solid var(--border);display:flex;align-items:center;gap:12px;padding:0 18px;z-index:40;box-shadow:var(--shadow)}
.brand{display:flex;align-items:center;gap:10px;min-width:var(--sidebar-w);cursor:pointer;user-select:none}
.brand-icon{width:30px;height:30px;border-radius:8px;background:linear-gradient(135deg,var(--accent),#7c3aed);color:#fff;display:grid;place-items:center;font-weight:700;font-size:14px;flex:none}
.brand-title{font-size:15px;font-weight:700;letter-spacing:.2px;white-space:nowrap}
.brand-sub{font-size:11px;color:var(--muted);white-space:nowrap}
.search-wrap{position:relative;flex:1;max-width:520px}
.search-wrap input{width:100%;height:36px;border:1px solid var(--border);background:var(--surface-2);border-radius:9px;padding:0 34px 0 34px;outline:none;transition:border .15s,background .15s}
.search-wrap input:focus{border-color:var(--accent);background:var(--surface)}
.search-icon{position:absolute;left:11px;top:9px;color:var(--muted);font-size:14px;pointer-events:none}
.search-kbd{position:absolute;right:10px;top:8px;font-size:11px;color:var(--muted);border:1px solid var(--border);border-radius:4px;padding:0 5px;line-height:18px;pointer-events:none}
.search-clear{position:absolute;right:10px;top:8px;border:0;background:none;color:var(--muted);cursor:pointer;display:none;padding:0 4px}
.top-actions{margin-left:auto;display:flex;align-items:center;gap:6px}
.icon-btn{height:34px;min-width:34px;padding:0 9px;border:1px solid var(--border);background:var(--surface);border-radius:8px;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:5px;font-size:13px;color:var(--text-soft);transition:all .15s}
.icon-btn:hover{background:var(--surface-2);border-color:var(--accent);color:var(--accent-text)}
.icon-btn.active{background:var(--accent-soft);color:var(--accent-text);border-color:var(--accent)}
.count-pill{font-size:12px;color:var(--muted);white-space:nowrap;padding:0 4px}

/* layout */
.layout{display:flex;padding-top:var(--tb-h);min-height:100vh}
.sidebar{position:fixed;top:var(--tb-h);bottom:0;left:0;width:var(--sidebar-w);background:var(--surface);border-right:1px solid var(--border);overflow-y:auto;padding:18px 12px 40px;z-index:30;transition:transform .22s ease}
.side-head{display:flex;align-items:center;justify-content:space-between;padding:0 6px 10px;margin-bottom:12px;border-bottom:1px solid var(--border)}
.side-head span{font-size:12px;font-weight:700;color:var(--text-soft)}
.side-head .icon-btn{height:28px;min-width:28px;padding:0 8px;font-size:12px}
body.collapsed .sidebar{transform:translateX(-100%)}
body.collapsed .main{margin-left:0}
body.collapsed .brand{min-width:auto}
#reopen{display:none;position:fixed;left:0;top:50%;transform:translateY(-50%);z-index:35;border:1px solid var(--border);border-right:0;background:var(--surface);color:var(--accent-text);border-radius:0 9px 9px 0;padding:14px 8px;cursor:pointer;font-size:12px;writing-mode:vertical-rl;letter-spacing:2px;box-shadow:var(--shadow)}
#reopen:hover{background:var(--accent-soft)}
body.collapsed #reopen{display:block}
.sidebar::-webkit-scrollbar,.toc::-webkit-scrollbar{width:6px}
.sidebar::-webkit-scrollbar-thumb,.toc::-webkit-scrollbar-thumb{background:var(--border);border-radius:3px}
.group{margin-bottom:18px}
.group-head{display:flex;align-items:center;justify-content:space-between;padding:0 10px;margin-bottom:6px;font-size:11px;font-weight:700;letter-spacing:.8px;color:var(--muted);text-transform:uppercase}
.group-head .badge{font-size:10px;font-weight:600;background:var(--surface-2);border-radius:10px;padding:1px 7px;letter-spacing:0}
.nav-item{display:flex;align-items:center;gap:8px;width:100%;text-align:left;border:0;background:none;border-radius:8px;padding:7px 10px;margin:1px 0;cursor:pointer;color:var(--text-soft);font-size:13px;line-height:1.45;transition:background .12s}
.nav-item:hover{background:var(--surface-2);color:var(--text)}
.nav-item.active{background:var(--accent-soft);color:var(--accent-text);font-weight:600}
.nav-item .dot{width:5px;height:5px;border-radius:50%;background:var(--muted);flex:none;opacity:.6}
.nav-item.active .dot{background:var(--accent);opacity:1}
.nav-item .label{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.nav-item .date{margin-left:auto;font-size:10px;color:var(--muted);font-variant-numeric:tabular-nums;flex:none}

.main{flex:1;min-width:0;margin-left:var(--sidebar-w);padding:24px 28px 90px;display:flex;justify-content:center}
.article-shell{width:100%;max-width:none;display:flex;gap:28px;align-items:flex-start}
.article{flex:1;min-width:0;background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:32px 40px 60px;box-shadow:var(--shadow)}
.toc{display:none;position:sticky;top:86px;width:var(--toc-w);max-height:calc(100vh - 110px);overflow-y:auto;padding:6px 0 20px;flex:none}
@media(min-width:1600px){.toc{display:block}}
.toc-title{font-size:11px;font-weight:700;letter-spacing:.8px;color:var(--muted);margin:0 0 10px;padding-left:10px}
.toc a{display:block;font-size:12px;line-height:1.5;color:var(--text-soft);padding:4px 8px 4px 10px;border-left:2px solid var(--border);margin-left:2px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.toc a:hover{color:var(--accent-text);text-decoration:none;border-left-color:var(--accent)}
.toc a.active{color:var(--accent-text);font-weight:600;border-left-color:var(--accent)}
.toc a.lvl-3{padding-left:20px}
.toc a.lvl-4{padding-left:30px}

/* meta & article content */
.doc-meta{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-bottom:18px;font-size:12px;color:var(--muted)}
.meta-tag{background:var(--surface-2);border:1px solid var(--border);border-radius:6px;padding:2px 8px}
.meta-tag.primary{background:var(--accent-soft);color:var(--accent-text);border-color:transparent;font-weight:600}
.article h1{font-size:1.85em;line-height:1.3;margin:0 0 20px;padding-bottom:14px;border-bottom:2px solid var(--border);letter-spacing:-.2px}
.article h2{font-size:1.35em;margin:36px 0 14px;padding-bottom:8px;border-bottom:1px solid var(--border);scroll-margin-top:78px}
.article h3{font-size:1.12em;margin:28px 0 12px;scroll-margin-top:78px;color:var(--accent-text)}
.article h4,.article h5,.article h6{font-size:1.02em;margin:22px 0 10px;scroll-margin-top:78px}
.article h2::before,.article h3::before{content:"#";color:var(--muted);font-weight:400;margin-right:7px;opacity:.55;font-size:.85em}
.article p{margin:10px 0}
.article ul,.article ol{margin:10px 0;padding-left:24px}
.article li{margin:4px 0}
.article li>ul,.article li>ol{margin:3px 0}
.article blockquote{margin:14px 0;padding:10px 16px;background:var(--quote-bg);border-left:3px solid var(--accent);border-radius:0 8px 8px 0;color:var(--text-soft)}
.article blockquote p{margin:4px 0}
.article hr{border:0;border-top:1px solid var(--border);margin:28px 0}
.article code{background:var(--code-bg);border:1px solid var(--border);border-radius:4px;padding:1px 5px;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.88em}
.article pre{background:var(--code-bg);border:1px solid var(--border);border-radius:8px;padding:14px 16px;overflow-x:auto}
.article pre code{background:none;border:0;padding:0}
.table-wrap{overflow-x:auto;margin:16px 0;border:1px solid var(--border);border-radius:10px}
.article table{border-collapse:collapse;width:100%;font-size:.9em}
.article th{background:var(--surface-3);text-align:left;font-weight:700;padding:10px 12px;border-bottom:1px solid var(--border)}
.article td{padding:9px 12px;border-bottom:1px solid var(--border);vertical-align:top}
.article tbody tr:nth-child(even){background:var(--surface-2)}
.article tbody tr:last-child td{border-bottom:0}
.article tbody tr:hover{background:var(--accent-soft)}
.article table a{word-break:break-all}
mark{background:var(--mark);color:var(--mark-text);border-radius:3px;padding:0 2px}
mark.hit-flash{animation:flash 1.6s ease}
@keyframes flash{0%,60%{box-shadow:0 0 0 4px var(--mark)}100%{box-shadow:0 0 0 0 transparent}}

.footer-nav{display:flex;justify-content:space-between;gap:12px;margin-top:36px;padding-top:20px;border-top:1px solid var(--border)}
.pager{flex:1;max-width:45%;text-align:left;background:var(--surface-2);border:1px solid var(--border);border-radius:10px;padding:10px 14px;cursor:pointer;transition:all .15s}
.pager:hover{border-color:var(--accent);background:var(--accent-soft)}
.pager.next{text-align:right}
.pager small{display:block;font-size:11px;color:var(--muted)}
.pager strong{display:block;font-size:13px;color:var(--accent-text);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}

/* search results */
#results{position:fixed;top:calc(var(--tb-h) + 6px);left:50%;transform:translateX(-50%);width:min(680px,calc(100vw - 32px));max-height:min(70vh,620px);overflow-y:auto;background:var(--surface);border:1px solid var(--border);border-radius:12px;box-shadow:0 20px 60px rgba(15,23,42,.22);z-index:50;display:none;padding:8px}
#results.open{display:block}
.result-head{font-size:11px;color:var(--muted);padding:6px 10px 8px;border-bottom:1px solid var(--border)}
.result-item{width:100%;text-align:left;border:0;background:none;border-radius:8px;padding:9px 10px;cursor:pointer;display:block}
.result-item:hover,.result-item.sel{background:var(--accent-soft)}
.result-item .rt{font-size:13px;font-weight:600;color:var(--text);margin-bottom:3px}
.result-item .rp{font-size:11px;color:var(--muted);margin-bottom:4px}
.result-item .rs{font-size:12px;color:var(--text-soft);line-height:1.5;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.empty{padding:24px;text-align:center;color:var(--muted);font-size:13px}

.mask{display:none}
.mask.on{display:block;position:fixed;inset:0;background:rgba(15,23,42,.45);z-index:29}
@media(max-width:1240px){.toc{display:none}}
@media(max-width:900px){
  html{-webkit-text-size-adjust:100%}
  /* 顶栏两行：第一行菜单+标题+操作，第二行全宽搜索框 */
  .topbar{height:auto;flex-wrap:wrap;row-gap:8px;padding:8px 12px}
  .brand{flex:1;min-width:0;gap:8px}
  .brand>div:last-child{min-width:0}
  .brand-sub,.count-pill{display:none}
  .brand-title{font-size:14px;overflow:hidden;text-overflow:ellipsis}
  .top-actions{margin-left:0;flex:none;gap:4px}
  .top-actions .icon-btn{height:34px;min-width:34px;padding:0 8px}
  #menuBtnText{display:none}
  .search-wrap{order:9;flex:0 0 100%;max-width:none}
  .search-wrap input{height:36px;font-size:16px}
  .search-kbd{display:none}
  #results{max-height:60vh}
  .sidebar{top:var(--tb-h);transform:translateX(-100%);box-shadow:0 0 40px rgba(0,0,0,.2)}
  .sidebar.open{transform:translateX(0)}
  .main{margin-left:0;padding:16px 12px 70px}
  .article{padding:20px 16px 40px;border-radius:12px}
  .article h1{font-size:1.45em;margin-bottom:16px}
  .article h2{font-size:1.2em;margin:28px 0 12px}
  .article h3{font-size:1.08em;margin:22px 0 10px}
  .article ul,.article ol{padding-left:20px}
  .article pre{padding:12px;font-size:13px}
  .footer-nav{flex-direction:column}
  .pager{max-width:none;width:100%}
  #reopen,body.collapsed #reopen{display:none!important}
}
@media print{
  .topbar,.sidebar,.toc,.footer-nav,#progress,#results,#reopen{display:none!important}
  .main{margin:0;padding:0;display:block}
  .article{border:0;box-shadow:none;padding:0;max-width:none}
  body{background:#fff}
}
</style>
</head>
<body>
<div id="progress"></div>
<header class="topbar">
  <div class="brand" id="brandBtn" title="回到总索引">
    <div class="brand-icon">架</div>
    <div><div class="brand-title">软考架构师 · 备考资料</div><div class="brand-sub">系统架构设计师 · 离线阅读站</div></div>
  </div>
  <div class="search-wrap">
    <span class="search-icon">🔍</span>
    <input id="search" type="search" placeholder="全文搜索标题、知识点、题目、资源…" autocomplete="off">
    <span class="search-kbd">/</span>
    <button class="search-clear" id="searchClear" title="清空">✕</button>
  </div>
  <div class="top-actions">
    <span class="count-pill" id="countPill"></span>
    <button class="icon-btn" id="menuBtn" title="收起目录">☰ <span id="menuBtnText">收起</span></button>
    <button class="icon-btn" id="fontBtn" title="调整字号">A+</button>
    <button class="icon-btn" id="themeBtn" title="切换深浅主题">🌙</button>
  </div>
</header>
<div class="mask" id="mask"></div>
<button id="reopen" title="展开目录">展开目录 »</button>
<div class="layout">
  <aside class="sidebar" id="sidebar"><div class="side-head"><span>文档目录</span><button class="icon-btn" id="collapseBtn" title="收起侧栏">« 收起</button></div><div id="nav"></div></aside>
  <main class="main">
    <div class="article-shell">
      <article class="article" id="article"></article>
      <nav class="toc" id="toc"></nav>
    </div>
  </main>
</div>
<div id="results"></div>

<script type="application/json" id="docs-data">__DATA__</script>
<script>
const DOCS = JSON.parse(document.getElementById('docs-data').textContent);
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');

/* ---------- Markdown -> HTML (self-contained, handles tables/lists/quotes/inline) ---------- */
function inline(s){
  const holds = [];
  const hold = html => { holds.push(html); return '\u0000' + (holds.length-1) + '\u0000'; };
  s = esc(s);
  s = s.replace(/&lt;br\s*\/?&gt;/gi,'<br>');
  s = s.replace(/`([^`]+)`/g, (_,c) => hold('<code>'+c+'</code>'));
  s = s.replace(/https?:\/\/[^\s<>"'）)]+/g, url => hold('<a href="'+url+'" target="_blank" rel="noopener">'+url+'</a>'));
  s = s.replace(/\*\*\*(.+?)\*\*\*/g,'<strong><em>$1</em></strong>');
  s = s.replace(/\*\*(.+?)\*\*/g,'<strong>$1</strong>');
  s = s.replace(/__(.+?)__/g,'<strong>$1</strong>');
  s = s.replace(/(^|[^*])\*([^*\n]+)\*/g,'$1<em>$2</em>');
  s = s.replace(/~~(.+?)~~/g,'<del>$1</del>');
  return s.replace(/\u0000(\d+)\u0000/g, (_,i) => holds[+i]);
}
function isTableSep(l){ return /^\s*\|?[\s:|-]+\|[\s:|-]*$/.test(l) && l.includes('-'); }
function splitRow(l){
  return l.trim().replace(/^\|/,'').replace(/\|$/,'').split('|').map(c=>c.trim());
}
function md(src){
  src = src.replace(/<!--[\s\S]*?-->/g,'');
  const lines = src.replace(/\r\n?/g,'\n').split('\n');
  const out = [];
  let i = 0;
  const isList = l => /^\s*([-*+]|\d+[.)])\s+/.test(l);
  while(i < lines.length){
    const l = lines[i], t = l.trim();
    if(!t){ i++; continue; }
    // fenced code
    if(/^```/.test(t)){
      const buf=[]; i++;
      while(i<lines.length && !/^```/.test(lines[i].trim())){ buf.push(lines[i]); i++; }
      i++;
      out.push('<pre><code>'+esc(buf.join('\n'))+'</code></pre>'); continue;
    }
    // heading
    const h = t.match(/^(#{1,6})\s+(.+)$/);
    if(h){
      const lv=h[1].length, txt=inline(h[2].replace(/\s+#+\s*$/,''));
      const id='h-'+out.length+'-'+lv;
      out.push('<h'+lv+' id="'+id+'">'+txt+'</h'+lv+'>'); i++; continue;
    }
    // hr
    if(/^([-*_])\1{2,}\s*$/.test(t)){ out.push('<hr>'); i++; continue; }
    // blockquote
    if(/^>/.test(t)){
      const buf=[];
      while(i<lines.length && /^>/.test(lines[i].trim())){ buf.push(lines[i].trim().replace(/^>\s?/,'')); i++; }
      out.push('<blockquote>'+md(buf.join('\n'))+'</blockquote>'); continue;
    }
    // table
    if(t.includes('|') && i+1<lines.length && isTableSep(lines[i+1])){
      const head=splitRow(t); i+=2;
      const rows=[];
      while(i<lines.length && lines[i].trim().includes('|') && lines[i].trim()!==''){ rows.push(splitRow(lines[i])); i++; }
      let html='<div class="table-wrap"><table><thead><tr>'+head.map(c=>'<th>'+inline(c)+'</th>').join('')+'</tr></thead><tbody>';
      for(const r of rows){ html+='<tr>'+head.map((_,k)=>'<td>'+inline(r[k]||'')+'</td>').join('')+'</tr>'; }
      out.push(html+'</tbody></table></div>'); continue;
    }
    // list
    if(isList(l)){
      const ordered=/^\s*\d+[.)]\s+/.test(l);
      const tag=ordered?'ol':'ul';
      const items=[];
      while(i<lines.length && (isList(lines[i]) || (/^\s{2,}\S/.test(lines[i]) && items.length))){
        const cur=lines[i];
        if(/^\s{2,}\|/.test(cur) && i+1<lines.length && isTableSep(lines[i+1])) break;
        if(isList(cur)){
          items.push({indent:cur.match(/^\s*/)[0].length, text:cur.replace(/^\s*([-*+]|\d+[.)])\s+/,''), cont:[]});
        } else if(items.length){ items[items.length-1].cont.push(cur.trim()); }
        i++;
      }
      let html='<'+tag+'>';
      for(const it of items){
        html+='<li>'+inline(it.text)+(it.cont.length?'<br>'+it.cont.map(inline).join('<br>'):'')+'</li>';
      }
      out.push(html+'</'+tag+'>'); continue;
    }
    // paragraph
    const buf=[t]; i++;
    while(i<lines.length){
      const nx=lines[i].trim();
      if(!nx || /^>|^#{1,6}\s|^```|^([-*_])\1{2,}\s*$/.test(nx) || isList(lines[i]) ||
         (nx.includes('|') && i+1<lines.length && isTableSep(lines[i+1]))) break;
      buf.push(nx); i++;
    }
    out.push('<p>'+buf.map(inline).join('<br>')+'</p>');
  }
  return out.join('\n');
}
const plain = s => s.replace(/[#>*`|\[\]()]/g,' ').replace(/\s+/g,' ').trim();

/* ---------- state ---------- */
const groups = [...new Set(DOCS.map(d=>d.group))];
const order = ['总览','每日学习卡','知识点库','备考台账'];
const sortedGroups = order.filter(g=>groups.includes(g)).concat(groups.filter(g=>!order.includes(g)));
let current = 0;
try{ current = Math.max(0, DOCS.findIndex(d=>d.id===location.hash.slice(1))); }catch(e){}
let saved = 0;
try{ saved = Number(localStorage.getItem('rk_hash')||0) || 0; }catch(e){}
if(!location.hash && saved>0 && saved<DOCS.length) current=saved;
let searchIdx = -1, searchHits = [];
let fontSize = 15;
try{ fontSize = Number(localStorage.getItem('rk_fs')||15)||15; }catch(e){}
let theme = 'light';
try{ theme = localStorage.getItem('rk_theme')||'light'; }catch(e){}

/* ---------- render nav ---------- */
function renderNav(){
  $('#nav').innerHTML = sortedGroups.map(g=>{
    const list=DOCS.map((d,i)=>({d,i})).filter(x=>x.d.group===g);
    return '<div class="group"><div class="group-head"><span>'+esc(g)+'</span><span class="badge">'+list.length+'</span></div>'+
      list.map(({d,i})=>'<button class="nav-item" data-i="'+i+'"><span class="dot"></span><span class="label" title="'+esc(d.title)+'">'+esc(d.title)+'</span>'+(d.date?'<span class="date">'+d.date.slice(5)+'</span>':'')+'</button>').join('')+
      '</div>';
  }).join('');
  $('#countPill').textContent = DOCS.length + ' 篇';
  $('#nav').addEventListener('click', e=>{
    const b=e.target.closest('.nav-item'); if(!b) return;
    show(+b.dataset.i); $('#sidebar').classList.remove('open'); syncMenuLabel();
  });
}
function renderToc(html){
  const tmp=document.createElement('div'); tmp.innerHTML=html;
  const hs=[...tmp.querySelectorAll('h2,h3,h4')];
  $('#toc').innerHTML = hs.length
    ? '<div class="toc-title">本页目录</div>'+hs.map(h=>'<a class="lvl-'+h.tagName[1]+'" href="#'+h.id+'">'+esc(h.textContent)+'</a>').join('')
    : '';
  $('#toc').addEventListener('click', e=>{
    const a=e.target.closest('a'); if(!a) return;
    e.preventDefault();
    const el=document.getElementById(a.getAttribute('href').slice(1));
    if(el) el.scrollIntoView({behavior:'smooth',block:'start'});
  });
}
function show(i, keepScroll){
  current=Math.max(0,Math.min(DOCS.length-1,i));
  const d=DOCS[current];
  document.title = d.title + ' · 软考架构师备考资料';
  const html=md(d.content);
  $('#article').innerHTML =
    '<div class="doc-meta"><span class="meta-tag primary">'+esc(d.group)+'</span>'+
    '<span class="meta-tag">'+esc(d.file)+'</span>'+
    (d.date?'<span class="meta-tag">'+d.date+'</span>':'')+
    '<span class="meta-tag">'+(d.content.length/1024).toFixed(1)+' KB</span></div>'+
    html+
    '<div class="footer-nav">'+
      (current>0?'<button class="pager prev" data-go="'+(current-1)+'"><small>← 上一篇</small><strong>'+esc(DOCS[current-1].title)+'</strong></button>':'<span></span>')+
      (current<DOCS.length-1?'<button class="pager next" data-go="'+(current+1)+'"><small>下一篇 →</small><strong>'+esc(DOCS[current+1].title)+'</strong></button>':'<span></span>')+
    '</div>';
  renderToc(html);
  document.querySelectorAll('.nav-item').forEach((b,k)=>b.classList.toggle('active',k===current));
  const act=document.querySelector('.nav-item.active'); if(act) act.scrollIntoView({block:'nearest'});
  if(!keepScroll) window.scrollTo({top:0,behavior:'instant'});
  history.replaceState(null,'','#'+d.id);
  try{ localStorage.setItem('rk_hash',current); }catch(e){}
  updateProgress();
}
$('#article').addEventListener('click', e=>{
  const b=e.target.closest('[data-go]'); if(b) show(+b.dataset.go);
});

/* ---------- search ---------- */
function highlight(text, q){
  if(!q) return esc(text);
  const re=new RegExp('('+q.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+')','gi');
  return esc(text).replace(re,'<mark>$1</mark>');
}
function runSearch(){
  const q=$('#search').value.trim();
  $('#searchClear').style.display=q?'block':'none';
  if(!q){ $('#results').classList.remove('open'); searchHits=[]; searchIdx=-1; clearMarks(); return; }
  const lq=q.toLowerCase();
  searchHits=[];
  DOCS.forEach((d,i)=>{
    const p=plain(d.content);
    const lp=p.toLowerCase(), lt=d.title.toLowerCase();
    let pos=lp.indexOf(lq), score=lt.includes(lq)?0:1, count=0, first='';
    while(pos!==-1 && count<3){ count++; if(!first) first=p.slice(Math.max(0,pos-45),pos+q.length+75); pos=lp.indexOf(lq,pos+q.length); }
    if(lt.includes(lq)||first){
      searchHits.push({i,d,score,snippet:first||p.slice(0,110)});
    }
  });
  searchHits.sort((a,b)=>a.score-b.score || a.i-b.i);
  searchIdx=-1;
  $('#results').innerHTML = searchHits.length
    ? '<div class="result-head">找到 '+searchHits.length+' 篇包含「'+esc(q)+'」的文档 · ↑↓ 选择，Enter 打开</div>'+
      searchHits.map((h,k)=>'<button class="result-item" data-hit="'+k+'"><div class="rt">'+highlight(h.d.title,q)+'</div><div class="rp">'+esc(h.d.group)+' · '+esc(h.d.file)+'</div><div class="rs">'+highlight(h.snippet,q)+'</div></button>').join('')
    : '<div class="empty">没有找到「'+esc(q)+'」相关内容</div>';
  $('#results').classList.add('open');
}
function clearMarks(){
  document.querySelectorAll('#article mark.hit-flash').forEach(m=>m.replaceWith(document.createTextNode(m.textContent)));
}
function openHit(k){
  const h=searchHits[k]; if(!h) return;
  $('#results').classList.remove('open');
  $('#search').blur();
  show(h.i);
  const q=$('#search').value.trim();
  if(q){
    const walker=document.createTreeWalker($('#article'),NodeFilter.SHOW_TEXT);
    let node, first=null;
    while(node=walker.nextNode()){
      if(node.parentElement.closest('script,style')) continue;
      const idx=node.textContent.toLowerCase().indexOf(q.toLowerCase());
      if(idx!==-1){
        const range=document.createRange(); range.setStart(node,idx); range.setEnd(node,idx+q.length);
        first=range; break;
      }
    }
    if(first){
      const mark=document.createElement('mark'); mark.className='hit-flash';
      try{ first.surroundContents(mark); mark.scrollIntoView({block:'center',behavior:'smooth'}); }catch(e){}
    }
  }
}
$('#search').addEventListener('input',runSearch);
$('#search').addEventListener('focus',()=>{ if($('#search').value.trim()) $('#results').classList.add('open'); });
$('#searchClear').addEventListener('click',()=>{ $('#search').value=''; runSearch(); $('#search').focus(); });
$('#results').addEventListener('click',e=>{ const b=e.target.closest('[data-hit]'); if(b) openHit(+b.dataset.hit); });

/* ---------- controls ---------- */
function applyTheme(){
  document.documentElement.dataset.theme=theme;
  $('#themeBtn').textContent=theme==='dark'?'☀️':'🌙';
}
function applyFont(){ document.documentElement.style.setProperty('--fs',fontSize+'px'); }
$('#themeBtn').addEventListener('click',()=>{ theme=theme==='dark'?'light':'dark'; applyTheme(); try{localStorage.setItem('rk_theme',theme);}catch(e){} });
$('#fontBtn').addEventListener('click',()=>{ fontSize=fontSize>=20?14:fontSize+1; applyFont(); try{localStorage.setItem('rk_fs',fontSize);}catch(e){} });
let collapsed=false;
try{ collapsed=localStorage.getItem('rk_collapsed')==='1'; }catch(e){}
function syncMenuLabel(){
  const isMobile = window.innerWidth<=900;
  const drawerOpen = isMobile && $('#sidebar').classList.contains('open');
  const open = isMobile ? drawerOpen : !collapsed;
  $('#menuBtnText').textContent = open?'收起':'展开';
  $('#menuBtn').title = open?'收起目录':'展开目录';
  $('#menuBtn').classList.toggle('active',!open);
  const mask=$('#mask');
  if(mask) mask.classList.toggle('on',drawerOpen);
  document.body.style.overflow = drawerOpen?'hidden':'';
}
function syncTopbarH(){
  const el=document.querySelector('.topbar'); if(!el) return;
  const h = window.innerWidth<=900 ? el.offsetHeight : 58;
  if(h) document.documentElement.style.setProperty('--tb-h',h+'px');
}
if(window.ResizeObserver) new ResizeObserver(syncTopbarH).observe(document.querySelector('.topbar'));
function setCollapsed(v){
  collapsed=!!v;
  document.body.classList.toggle('collapsed',collapsed);
  if(collapsed) $('#sidebar').classList.remove('open');
  try{ localStorage.setItem('rk_collapsed',collapsed?'1':'0'); }catch(e){}
  syncMenuLabel();
  setTimeout(updateProgress,260);
}
function toggleSidebar(){
  if(window.innerWidth<=900){ $('#sidebar').classList.toggle('open'); syncMenuLabel(); }
  else setCollapsed(!collapsed);
}
$('#menuBtn').addEventListener('click',toggleSidebar);
$('#collapseBtn').addEventListener('click',()=>setCollapsed(true));
$('#reopen').addEventListener('click',()=>setCollapsed(false));
$('#brandBtn').addEventListener('click',()=>show(0));
$('#mask').addEventListener('click',()=>{ $('#sidebar').classList.remove('open'); syncMenuLabel(); });
window.addEventListener('resize',syncMenuLabel);

document.addEventListener('keydown',e=>{
  if(e.key==='Escape'){ $('#results').classList.remove('open'); $('#sidebar').classList.remove('open'); syncMenuLabel(); $('#search').blur(); return; }
  if(e.key==='/' && document.activeElement!==$('#search')){ e.preventDefault(); $('#search').focus(); return; }
  if($('#results').classList.contains('open')){
    if(e.key==='ArrowDown'||e.key==='ArrowUp'){
      e.preventDefault(); searchIdx=(searchIdx+(e.key==='ArrowDown'?1:-1)+searchHits.length)%searchHits.length;
      document.querySelectorAll('.result-item').forEach((el,k)=>el.classList.toggle('sel',k===searchIdx));
      return;
    }
    if(e.key==='Enter' && searchIdx>=0){ e.preventDefault(); openHit(searchIdx); return; }
  }
  if(document.activeElement===$('#search')) return;
  if(e.key==='ArrowLeft' && current>0) show(current-1);
  if(e.key==='ArrowRight' && current<DOCS.length-1) show(current+1);
});
function updateProgress(){
  const max=document.documentElement.scrollHeight-window.innerHeight;
  $('#progress').style.width=(max>0?Math.min(100,window.scrollY/max*100):100)+'%';
}
window.addEventListener('scroll',updateProgress,{passive:true});
window.addEventListener('hashchange',()=>{
  const i=DOCS.findIndex(d=>d.id===location.hash.slice(1));
  if(i>=0 && i!==current) show(i);
});

window.addEventListener('resize',syncTopbarH);
applyTheme(); applyFont(); renderNav(); show(current); setCollapsed(collapsed); syncTopbarH();
</script>
</body>
</html>
"""


def main():
    docs = collect()
    data = json.dumps(docs, ensure_ascii=False, separators=(",", ":"))
    data = data.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    OUT.write_text(HTML.replace("__DATA__", data), encoding="utf-8")
    print(f"OK: {OUT}  ({OUT.stat().st_size:,} bytes, {len(docs)} docs)")


if __name__ == "__main__":
    main()
