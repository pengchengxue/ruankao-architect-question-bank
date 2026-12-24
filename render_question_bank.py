#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 软考题库数据.json 打包成单文件离线刷题网站。"""
import base64
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "软考题库数据.json"
OUT = ROOT / "软考架构师刷题题库.html"
WEB_DIR = ROOT / "docs"

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>软考架构师 · 刷题题库</title>
<style>
:root{
  --bg:#f6f8fb; --surface:#fff; --surface-2:#f0f4f9; --surface-3:#e8eef7;
  --text:#1e293b; --text-soft:#475569; --muted:#7c8aa0; --border:#e2e8f0;
  --accent:#2563eb; --accent-soft:#dbeafe; --accent-text:#1d4ed8;
  --ok:#15803d; --ok-bg:#dcfce7; --bad:#b91c1c; --bad-bg:#fee2e2;
  --warn:#b45309; --warn-bg:#fef3c7; --shadow:0 1px 3px rgba(15,23,42,.06),0 8px 30px rgba(15,23,42,.04);
  --tk-arch:#1d4ed8; --tk-arch-bg:#dbeafe;
  --tk-data:#15803d; --tk-data-bg:#dcfce7;
  --tk-sec:#b91c1c; --tk-sec-bg:#fee2e2;
  --tk-eng:#7c3aed; --tk-eng-bg:#ede9fe;
  --tk-tech:#0e7490; --tk-tech-bg:#cffafe;
  --tk-calc:#b45309; --tk-calc-bg:#fef3c7;
  --fs:15px;
}
html[data-theme="dark"]{
  --bg:#0f172a; --surface:#162033; --surface-2:#1e293b; --surface-3:#26354d;
  --text:#e2e8f0; --text-soft:#cbd5e1; --muted:#94a3b8; --border:#2b3a52;
  --accent:#60a5fa; --accent-soft:#1e3a5f; --accent-text:#93c5fd;
  --ok:#4ade80; --ok-bg:#14532d; --bad:#f87171; --bad-bg:#7f1d1d;
  --warn:#fbbf24; --warn-bg:#78350f;
  --tk-arch:#93c5fd; --tk-arch-bg:#1e3a5f;
  --tk-data:#4ade80; --tk-data-bg:#14532d;
  --tk-sec:#fca5a5; --tk-sec-bg:#7f1d1d;
  --tk-eng:#c4b5fd; --tk-eng-bg:#4c1d95;
  --tk-tech:#67e8f9; --tk-tech-bg:#164e63;
  --tk-calc:#fbbf24; --tk-calc-bg:#78350f;
  --shadow:0 1px 3px rgba(0,0,0,.25),0 8px 30px rgba(0,0,0,.2);
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Segoe UI",sans-serif;font-size:var(--fs);line-height:1.7;-webkit-font-smoothing:antialiased}
a{color:var(--accent-text);text-decoration:none}
a:hover{text-decoration:underline}
button,input,select,textarea{font:inherit;color:inherit}
button{cursor:pointer}

.topbar{position:sticky;top:0;height:58px;background:var(--surface);border-bottom:1px solid var(--border);display:flex;align-items:center;gap:12px;padding:0 20px;z-index:40;box-shadow:var(--shadow)}
.brand{display:flex;align-items:center;gap:9px;cursor:pointer;white-space:nowrap}
.brand-icon{width:30px;height:30px;border-radius:8px;background:linear-gradient(135deg,#2563eb,#7c3aed);color:#fff;display:grid;place-items:center;font-weight:700;font-size:14px}
.brand-title{font-size:15px;font-weight:700}
.tabs{display:flex;gap:4px;margin-left:10px;overflow-x:auto}
.tab{border:0;background:none;padding:7px 12px;border-radius:8px;font-size:13px;color:var(--text-soft);white-space:nowrap}
.tab:hover{background:var(--surface-2)}
.tab.active{background:var(--accent-soft);color:var(--accent-text);font-weight:600}
.search-wrap{position:relative;flex:1;max-width:320px;margin-left:auto}
.search-wrap input{width:100%;height:34px;border:1px solid var(--border);background:var(--surface-2);border-radius:8px;padding:0 12px 0 30px;outline:none;font-size:13px}
.search-wrap input:focus{border-color:var(--accent);background:var(--surface)}
.search-wrap span{position:absolute;left:10px;top:7px;color:var(--muted);font-size:13px}
.icon-btn{height:34px;min-width:34px;padding:0 10px;border:1px solid var(--border);background:var(--surface);border-radius:8px;font-size:13px;color:var(--text-soft);white-space:nowrap;display:inline-flex;align-items:center;justify-content:center;flex:none}
.icon-btn:hover{background:var(--surface-2);border-color:var(--accent);color:var(--accent-text)}
.btn{border:0;border-radius:8px;padding:8px 16px;font-size:13px;font-weight:600;background:var(--accent);color:#fff;transition:opacity .15s}
.btn:hover{opacity:.88}
.btn.ghost{background:var(--surface-2);color:var(--text-soft);border:1px solid var(--border)}
.btn.ghost:hover{background:var(--accent-soft);color:var(--accent-text);border-color:var(--accent)}
.btn.sm{padding:5px 10px;font-size:12px}
.btn:disabled{opacity:.45;cursor:not-allowed}

.wrap{max-width:1360px;margin:0 auto;padding:22px 26px 90px;display:flex;gap:22px;align-items:flex-start}
.main{flex:1;min-width:0}
.card{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:20px 24px;box-shadow:var(--shadow);margin-bottom:16px}
.card h2{font-size:1.15em;margin:0 0 14px;display:flex;align-items:center;gap:8px}
.card h3{font-size:1em;margin:18px 0 8px}
.muted{color:var(--muted);font-size:12px}
.tag{display:inline-flex;align-items:center;gap:4px;font-size:11px;padding:2px 8px;border-radius:5px;background:var(--surface-2);border:1px solid var(--border);color:var(--text-soft);white-space:nowrap}
.tag.blue{background:var(--accent-soft);color:var(--accent-text);border-color:transparent}
.tag.green{background:var(--ok-bg);color:var(--ok);border-color:transparent}
.tag.red{background:var(--bad-bg);color:var(--bad);border-color:transparent}
.tag.amber{background:var(--warn-bg);color:var(--warn);border-color:transparent}
.tag.click{cursor:pointer}
.tag.click:hover{filter:brightness(.96);border-color:var(--accent)}

.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));gap:12px;margin-bottom:16px}
.stat{background:var(--surface);border:1px solid var(--border);border-radius:11px;padding:14px 16px;box-shadow:var(--shadow)}
.stat .num{font-size:24px;font-weight:700;line-height:1.2;color:var(--accent-text);font-variant-numeric:tabular-nums}
.stat .lbl{font-size:12px;color:var(--muted);margin-top:3px}
.notice{border-left:3px solid var(--accent);background:var(--surface-2);border-radius:0 8px 8px 0;padding:12px 16px;margin:10px 0;font-size:13px;color:var(--text-soft)}
.exam-bar{display:flex;flex-wrap:wrap;align-items:center;gap:14px;background:var(--accent-soft);border:1px solid var(--accent);border-radius:12px;padding:14px 18px;margin-bottom:16px}
.exam-bar .eb-ico{font-size:26px;line-height:1}
.exam-bar .eb-main{flex:1;min-width:250px}
.eb-line{font-size:14px;font-weight:600}
.eb-line a{font-size:12px;font-weight:500;color:var(--accent-text);text-decoration:none}
.eb-line a:hover{text-decoration:underline}
.eb-cd{text-align:right;min-width:132px}
.eb-num{font-size:30px;font-weight:800;color:var(--accent-text);font-variant-numeric:tabular-nums;line-height:1.1}
.eb-unit{font-size:11px;color:var(--muted)}
.cov-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;margin:10px 0 14px}
.cov-item{background:var(--surface-2);border:1px solid var(--border);border-radius:9px;padding:10px 12px}
.cov-item .n{font-size:19px;font-weight:700;color:var(--accent-text);font-variant-numeric:tabular-nums}
.cov-item .l{font-size:11px;color:var(--muted);margin-top:2px}
.cov-bar{display:flex;height:10px;border-radius:6px;overflow:hidden;background:var(--surface-3);margin:6px 0 3px}
.cov-bar i{display:block;height:100%}
.pending-item{border-left:3px solid var(--warn);background:var(--surface-2);border-radius:0 8px 8px 0;padding:10px 14px;margin:8px 0;font-size:13px}
.fc-table{width:100%;border-collapse:collapse;font-size:13px;margin:8px 0}
.fc-table th,.fc-table td{border-bottom:1px solid var(--border);padding:6px 8px;text-align:left}
.fc-table th{color:var(--muted);font-weight:600;font-size:12px}
.notice.warn{border-left-color:var(--warn)}
.notice b{color:var(--text)}

.quick{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.rank-row{display:grid;grid-template-columns:30px 1fr 90px 110px;gap:10px;align-items:center;padding:8px 0;border-bottom:1px solid var(--border)}
.rank-row:last-child{border-bottom:0}
.rank-num{font-weight:700;color:var(--muted);font-size:13px}
.rank-bar{height:7px;background:var(--surface-2);border-radius:4px;overflow:hidden;margin-top:5px}
.rank-bar i{display:block;height:100%;background:linear-gradient(90deg,var(--accent),#7c3aed);border-radius:4px}
.chart-row{display:grid;grid-template-columns:190px 1fr 60px;gap:10px;align-items:center;padding:4px 0;font-size:12px;cursor:pointer}
.chart-row:hover{background:var(--surface-2)}
.chart-bar{height:9px;background:var(--surface-2);border-radius:5px;overflow:hidden}
.chart-bar i{display:block;height:100%;background:var(--accent);border-radius:5px}

/* sidebar filters */
.filters{width:246px;flex:none;position:sticky;top:76px;max-height:calc(100vh - 96px);overflow-y:auto;background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:16px;box-shadow:var(--shadow)}
.filters::-webkit-scrollbar{width:6px}
.filters::-webkit-scrollbar-thumb{background:var(--border);border-radius:3px}
.fgroup{margin-bottom:14px;padding-bottom:12px;border-bottom:1px solid var(--border)}
.fgroup:last-child{border:0;margin:0;padding:0}
.ftitle{font-size:11px;font-weight:700;letter-spacing:.6px;color:var(--muted);margin-bottom:7px;display:flex;justify-content:space-between}
.fopt{display:flex;align-items:center;gap:7px;font-size:12px;padding:3px 0;cursor:pointer;color:var(--text-soft)}
.fopt input{accent-color:var(--accent)}
.fopt span:last-child{margin-left:auto;color:var(--muted);font-size:11px}
.filters select{width:100%;border:1px solid var(--border);background:var(--surface-2);border-radius:7px;padding:6px 8px;font-size:12px}

/* question */
.q-head{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-bottom:12px}
.q-stem{font-size:1.04em;font-weight:600;line-height:1.75;margin:0 0 14px;white-space:pre-wrap}
.q-stem .blank{color:var(--accent-text)}
.opts{display:flex;flex-direction:column;gap:8px}
.opt{display:flex;gap:10px;align-items:flex-start;border:1px solid var(--border);border-radius:9px;padding:10px 13px;cursor:pointer;background:var(--surface);transition:all .12s;font-size:14px}
.opt:hover{border-color:var(--accent);background:var(--surface-2)}
.opt .k{font-weight:700;color:var(--accent-text);min-width:20px}
.opt.sel{border-color:var(--accent);background:var(--accent-soft)}
.opt.correct{border-color:var(--ok);background:var(--ok-bg)}
.opt.wrong{border-color:var(--bad);background:var(--bad-bg)}
.opt.disabled{cursor:default}
.q-actions{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:16px;padding-top:14px;border-top:1px solid var(--border)}
.result{padding:12px 15px;border-radius:9px;margin-top:14px;font-size:13px}
.result.ok{background:var(--ok-bg);color:var(--ok)}
.result.bad{background:var(--bad-bg);color:var(--bad)}
.result.info{background:var(--surface-2);color:var(--text-soft)}
.result h4{margin:0 0 6px;font-size:14px}
.analysis{margin-top:10px;padding:10px 13px;background:var(--surface-2);border-radius:8px;color:var(--text-soft);white-space:pre-wrap;font-size:13px;line-height:1.75}
textarea{width:100%;min-height:110px;border:1px solid var(--border);background:var(--surface-2);border-radius:8px;padding:10px 12px;resize:vertical;outline:none;font-size:13px}
textarea:focus{border-color:var(--accent);background:var(--surface)}
.q-nav{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:14px}
.q-nav>button{flex:0 0 auto;white-space:nowrap}
.q-jump{display:flex;align-items:center;justify-content:center;gap:6px;flex:1;min-width:0}
.q-jump input{width:64px;height:34px;text-align:center;border:1px solid var(--border);border-radius:7px;background:var(--surface-2);color:var(--text);font-size:14px;outline:none}
.q-jump input:focus{border-color:var(--accent);box-shadow:0 0 0 2px var(--accent-soft)}
.q-jump .btn{padding:5px 10px;font-size:12px;white-space:nowrap}
.q-image{max-width:100%;height:auto;display:block;margin:10px auto;cursor:zoom-in;border-radius:6px}
.img-failed{display:inline-block;padding:5px 8px;border:1px dashed var(--border);border-radius:5px;color:var(--muted);font-size:12px}
.img-failed a{color:var(--accent)}
.jump-grid{display:flex;flex-wrap:wrap;gap:5px;margin-top:14px}
.jump{width:30px;height:28px;border:1px solid var(--border);border-radius:6px;background:var(--surface-2);font-size:11px;color:var(--text-soft)}
.jump.cur{border-color:var(--accent);background:var(--accent);color:#fff;font-weight:700}
.jump.ok{background:var(--ok-bg);color:var(--ok);border-color:transparent}
.jump.bad{background:var(--bad-bg);color:var(--bad);border-color:transparent}

/* builder */
.builder-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{border:1px solid var(--border);background:var(--surface-2);border-radius:7px;padding:4px 10px;font-size:12px;color:var(--text-soft)}
.chip.on{background:var(--accent-soft);border-color:var(--accent);color:var(--accent-text);font-weight:600}
.opts-line{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:10px 0}
.opts-line label{font-size:13px;display:flex;align-items:center;gap:5px;color:var(--text-soft)}
.opts-line select{border:1px solid var(--border);background:var(--surface-2);border-radius:7px;padding:5px 8px;font-size:13px}
.saved-paper{display:flex;align-items:center;justify-content:space-between;gap:10px;border:1px solid var(--border);border-radius:8px;padding:8px 12px;margin-top:8px;font-size:13px}

/* exam */
.exam-banner{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;background:var(--accent-soft);color:var(--accent-text);border-radius:9px;padding:10px 15px;margin-bottom:14px;font-size:13px;font-weight:600}
.clock{font-size:18px;font-variant-numeric:tabular-nums}
.empty{text-align:center;padding:40px;color:var(--muted)}

mark.blank-cur{background:var(--accent-soft);color:var(--accent-text);font-weight:700;padding:0 4px;border-radius:4px}
.blank-tip{font-size:12px;color:var(--accent-text);background:var(--accent-soft);border-radius:7px;padding:6px 11px;margin:0 0 10px}
.prog-line{height:5px;background:var(--surface-2);border-radius:3px;overflow:hidden;margin:10px 0 14px}
.prog-line i{display:block;height:100%;background:linear-gradient(90deg,var(--accent),#7c3aed);transition:width .2s}
.subj-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:16px}
.subj-card{border:1.5px solid var(--border);background:var(--surface-2);border-radius:10px;padding:12px 14px;cursor:pointer;transition:all .15s}
.subj-card:hover{border-color:var(--accent)}
.subj-card.on{border-color:var(--accent);background:var(--accent-soft)}
.subj-card b{display:block;font-size:14px;color:var(--text)}
.subj-card.on b{color:var(--accent-text)}
.subj-card span{display:block;font-size:11px;color:var(--muted);margin-top:4px;line-height:1.5}
.roadmap-card{border:1.5px solid var(--border);background:var(--surface-2);border-radius:10px;padding:14px 16px;display:flex;flex-direction:column}
.roadmap-card .quick{margin-top:auto;padding-top:10px}

/* diagram fill */
.dg{border:1px solid var(--border);background:var(--surface-2);border-radius:10px;padding:14px 16px;margin:12px 0}
.dg-title{font-size:12px;font-weight:700;color:var(--text-soft);margin-bottom:10px;text-align:center}
.dg-layers,.dg-flow,.dg-parts,.dg-hub{display:flex;flex-direction:column;gap:6px;align-items:stretch}
.dg-flow,.dg-parts{flex-direction:row;flex-wrap:wrap;justify-content:center;align-items:stretch}
.dg-box{border:1px solid var(--border);background:var(--surface);border-radius:8px;padding:8px 12px;font-size:12.5px;text-align:center;display:flex;align-items:center;justify-content:center;min-height:38px}
.dg-flow .dg-box,.dg-parts .dg-box{flex:1;min-width:120px}
.dg-arrow{text-align:center;color:var(--muted);font-size:12px;line-height:1.2}
.dg-slot{border:1.5px dashed var(--accent);background:var(--accent-soft);color:var(--accent-text);border-radius:8px;padding:8px 12px;font-size:12.5px;font-weight:600;min-height:38px;transition:all .12s}
.dg-slot:hover{filter:brightness(.96)}
.dg-slot.ok{border-style:solid;border-color:var(--ok);background:var(--ok-bg);color:var(--ok)}
.dg-slot.bad{border-style:solid;border-color:var(--bad);background:var(--bad-bg);color:var(--bad)}
.slot-picker{margin-top:12px;border-top:1px dashed var(--border);padding-top:10px}
.sp-row{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:6px 0;font-size:13px}
.sp-row b{color:var(--accent-text);min-width:22px}
.sp-row .chip.on{background:var(--accent-soft);border-color:var(--accent);color:var(--accent-text);font-weight:600}
.sp-row .chip.ok{background:var(--ok-bg);border-color:var(--ok);color:var(--ok)}
.sp-row .chip.bad{background:var(--bad-bg);border-color:var(--bad);color:var(--bad)}

/* guides */
.guide-block{margin-bottom:16px}
.guide-block h3{font-size:1.02em;margin:0 0 8px;color:var(--accent-text)}
.guide-block .gbody{white-space:pre-wrap;background:var(--surface-2);border-radius:9px;padding:12px 15px;font-size:13px;line-height:1.85;color:var(--text-soft)}
.topic-card{border:1px solid var(--border);border-radius:10px;padding:12px 15px;margin:8px 0;background:var(--surface)}
.topic-card h4{margin:0 0 6px;font-size:14px}
.topic-card .k{font-size:12px;color:var(--text-soft)}
.topic-card .a{font-size:12px;color:var(--muted);margin-top:5px}
.ed-field{margin:10px 0}
.ed-field label{display:block;font-size:12px;font-weight:700;color:var(--text-soft);margin-bottom:5px}
.ed-field textarea{min-height:90px}

.mat-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.mat-card{border:1px solid var(--border);border-radius:10px;padding:14px 16px;background:var(--surface)}
.mat-card h4{margin:0 0 8px;font-size:15px;font-weight:650;cursor:pointer;line-height:1.6}
.mat-card .muted{font-size:12.5px}
.mat-body{white-space:pre-wrap;font-size:14px;color:var(--text-soft);line-height:1.8}
.map-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}
.map-item{border:1px solid var(--border);border-radius:10px;overflow:hidden;cursor:pointer;background:var(--surface)}
.map-item img{width:100%;display:block}
.map-item div{padding:8px;font-size:13px;text-align:center}
.tk{border-radius:3px;padding:0 2px;font-weight:650}
.tk-arch{color:var(--tk-arch);background:var(--tk-arch-bg)}
.tk-data{color:var(--tk-data);background:var(--tk-data-bg)}
.tk-sec{color:var(--tk-sec);background:var(--tk-sec-bg)}
.tk-eng{color:var(--tk-eng);background:var(--tk-eng-bg)}
.tk-tech{color:var(--tk-tech);background:var(--tk-tech-bg)}
.tk-calc{color:var(--tk-calc);background:var(--tk-calc-bg)}
.tk-legend{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:0 0 12px;font-size:12px}
.tk-legend span{display:inline-flex;align-items:center;gap:5px;padding:3px 9px;border:1px solid var(--border);border-radius:6px;background:var(--surface-2)}
.tk-legend i{width:10px;height:10px;border-radius:3px;display:inline-block}
@media(max-width:1180px){.mat-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:720px){.mat-grid{grid-template-columns:1fr}}
#lightbox{display:none;position:fixed;inset:0;background:rgba(0,0,0,.78);z-index:80;align-items:center;justify-content:center;flex-direction:column;padding:20px;cursor:zoom-out}
#lightbox.open{display:flex}
#lightbox img{max-width:94vw;max-height:86vh;object-fit:contain;border-radius:6px;background:#fff}
#lightboxCap{color:#fff;font-size:13px;margin-top:10px}
#printArea{display:none}
/* 网页版首屏加载遮罩（单文件离线版不会用到） */
#mLoad{position:fixed;inset:0;z-index:200;display:flex;align-items:center;justify-content:center;background:var(--bg);padding:24px}
.mload-box{width:min(340px,100%);text-align:center}
.mload-icon{width:52px;height:52px;border-radius:14px;background:linear-gradient(135deg,#2563eb,#7c3aed);color:#fff;display:grid;place-items:center;font-weight:700;font-size:22px;margin:0 auto 14px}
.mload-title{font-size:16px;font-weight:700;margin-bottom:14px}
.mload-msg{font-size:13px;color:var(--text-soft);min-height:20px;margin-bottom:10px;line-height:1.6}
.mload-bar{height:6px;border-radius:4px;background:var(--surface-3);overflow:hidden;margin-bottom:12px}
.mload-bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--accent),#7c3aed);transition:width .2s}
.mload-tip{font-size:12px;color:var(--muted);line-height:1.6}
.mload-retry{display:none;margin-top:14px}
/* ---------- mobile ---------- */
.m-only{display:none!important}
.brand-title .bt-short{display:none}
.f-toggle{display:none}
@media(max-width:960px){
  html{-webkit-text-size-adjust:100%}
  .m-only{display:inline-flex!important}
  /* 顶栏两行：第一行品牌+操作，第二行可横滑标签（点搜索时切换为搜索框） */
  .topbar{height:auto;flex-wrap:wrap;gap:8px;padding:8px 12px}
  .brand{flex:1;min-width:0;gap:7px}
  .brand-title{display:block;font-size:14px;overflow:hidden;text-overflow:ellipsis}
  .brand-title .bt-full{display:none}
  .brand-title .bt-short{display:inline}
  .icon-btn{height:34px;padding:0 8px}
  #mSearchBtn.active{background:var(--accent-soft);color:var(--accent-text);border-color:var(--accent)}
  a.icon-btn .btn-label{display:none}
  .search-wrap{display:none;order:5;flex:0 0 100%;max-width:none;margin-left:0}
  body.m-search-open .search-wrap{display:block}
  body.m-search-open .tabs{display:none}
  .search-wrap input{height:36px;font-size:16px;padding-left:32px}
  .search-wrap span{top:8px}
  .tabs{order:9;flex:0 0 100%;width:100%;margin-left:0;flex-wrap:nowrap;overflow-x:auto;gap:4px;padding-bottom:2px;-webkit-overflow-scrolling:touch;scrollbar-width:none}
  .tabs::-webkit-scrollbar{display:none}
  .tab{flex:none;padding:6px 11px;min-height:32px;font-size:13px}
  .wrap{display:block;padding:12px 12px 80px}
  /* 手机端筛选器折叠为可展开面板，避免首屏被筛选条件占满 */
  .filters{width:auto;position:static;max-height:none;margin-bottom:12px;padding:10px 14px}
  .f-toggle{display:flex;align-items:center;justify-content:space-between;width:100%;border:0;background:none;padding:2px 0;font-size:13px;font-weight:700;color:var(--text-soft)}
  .f-toggle-meta{display:inline-flex;align-items:center;gap:6px;font-weight:400;font-size:12px;color:var(--muted)}
  .f-toggle .fa-caret{display:inline-block;transition:transform .15s}
  .filters.open .f-toggle .fa-caret{transform:rotate(180deg)}
  .f-body{display:none;margin-top:10px;border-top:1px solid var(--border);padding-top:10px}
  .filters.open .f-body{display:block}
  .fgroup{margin-bottom:12px;padding-bottom:10px}
  .fopt{padding:6px 0;font-size:13px}
  .fopt input{width:18px;height:18px;margin:0}
  .filters select{font-size:16px;padding:7px 8px}
  /* 卡片与标题 */
  .card{padding:14px;border-radius:10px;margin-bottom:12px}
  .card h2{display:block;font-size:1.08em;line-height:1.5;margin-bottom:12px}
  .card h2 .muted{display:inline-block;font-weight:400;margin-top:2px}
  .card h3{margin:14px 0 8px}
  .stats{gap:8px}
  .stat{padding:10px 12px;border-radius:9px}
  .stat .num{font-size:21px}
  .exam-bar{padding:12px 14px;gap:6px 10px}
  .exam-bar .eb-ico{font-size:22px}
  .exam-bar .eb-main{min-width:0;flex:1 1 180px}
  .eb-line{font-size:13px}
  .eb-cd{min-width:0;text-align:left}
  .eb-num{font-size:26px;display:inline-block;margin-right:4px}
  .eb-clock{margin-top:2px}
  .subj-grid{grid-template-columns:1fr}
  .rank-row{grid-template-columns:auto minmax(0,1fr) auto auto;gap:8px;font-size:13px}
  .chart-row{grid-template-columns:minmax(0,1.15fr) minmax(50px,.85fr) auto;gap:8px}
  .map-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
  .builder-grid{grid-template-columns:1fr;gap:12px}
  .saved-paper{flex-wrap:wrap}
  .topic-card{padding:10px 12px}
  .guide-block .gbody{padding:10px 12px}
  /* 题目与作答 */
  .q-head{gap:4px}
  .q-stem{font-size:1em;line-height:1.7}
  .opt{padding:10px 11px;font-size:14px;gap:8px}
  .q-actions{gap:6px}
  /* 手机端：上一题/下一题均分一行，跳转独占一行，避免三按钮挤成乱行 */
  .q-nav{gap:8px;flex-wrap:wrap}
  .q-nav>button{flex:1 1 calc(50% - 4px);min-width:0;padding:9px 8px;font-size:13px;display:inline-flex;align-items:center;justify-content:center}
  .q-jump{order:3;flex:0 0 100%;min-width:0;justify-content:center;gap:6px;border-top:1px dashed var(--border);padding-top:10px}
  .q-jump input{width:64px;height:34px;font-size:16px}
  .q-jump .btn{padding:6px 14px;font-size:13px}
  .result,.analysis{padding:10px 11px}
  .jump{width:34px;height:32px;font-size:12px}
  .fc-table{display:block;overflow-x:auto;-webkit-overflow-scrolling:touch}
  .card img,.mat-body img,.q-stem img,.analysis img,.q-image{max-width:100%;height:auto}
  .q-image{display:block;margin:8px auto;cursor:zoom-in}
  .img-failed{display:inline-block;padding:5px 8px;border:1px dashed var(--border);border-radius:5px;color:var(--muted);font-size:12px}
  .img-failed a{color:var(--accent)}
  .main svg{max-width:100%;height:auto}
  /* 表单与速记/导图 */
  .opts-line{gap:6px}
  .opts-line label{max-width:100%}
  .opts-line input{flex:1;min-width:0;width:auto!important;max-width:100%;font-size:16px}
  .opts-line select{min-width:0;max-width:100%;font-size:16px}
  textarea{font-size:16px}
  .ed-field textarea{min-height:80px}
  .mat-card{padding:12px}
  .mat-card h4{font-size:14px}
  .mat-card>div:first-child{flex-wrap:wrap}
  .dg{padding:10px}
  .dg-flow .dg-box,.dg-parts .dg-box{min-width:90px}
  .tk-legend{font-size:11px;gap:6px}
}
@media(max-width:380px){
  .brand-title{font-size:13px}
  .icon-btn{padding:0 6px}
  .stat .num{font-size:19px}
}
/* 主观题作答历史 */
.hist-bar{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:10px 0 14px}
.hist-bar .muted{margin-left:auto}
.hist-item{border:1px solid var(--border);border-radius:9px;background:var(--surface-2);padding:10px 12px;margin-top:8px}
.hist-item .hi-head{display:flex;flex-wrap:wrap;align-items:center;gap:6px;font-size:12px;color:var(--muted)}
.hist-item .hi-head b{color:var(--text)}
.hist-item .hi-body{white-space:pre-wrap;line-height:1.7;font-size:13px;margin-top:7px;color:var(--text);max-height:320px;overflow:auto}
.hist-item .hi-body.fold{max-height:88px;overflow:hidden}
.hist-item .hi-acts{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
/* 账号同步弹窗 */
.sync-dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--muted);flex:none}
.sync-dot.ok{background:#22c55e}.sync-dot.warn{background:#f59e0b}.sync-dot.busy{background:#3b82f6;animation:syncPulse 1s infinite}
@keyframes syncPulse{50%{opacity:.35}}
.sync-btn{display:inline-flex;align-items:center;gap:5px}
.modal{position:fixed;inset:0;background:rgba(15,23,42,.55);display:none;align-items:center;justify-content:center;z-index:90;padding:16px}
.modal.open{display:flex}
.modal-box{background:var(--surface);border:1px solid var(--border);border-radius:14px;max-width:780px;width:100%;max-height:88vh;overflow:auto;padding:22px 24px;box-shadow:0 20px 60px rgba(0,0,0,.25)}
.modal-box h2{font-size:1.15em;margin:0 0 14px;display:flex;align-items:center;gap:8px}
.modal-box h3{font-size:14px;margin:0 0 10px}
.sync-status{display:flex;align-items:center;flex-wrap:wrap;gap:8px;border:1px solid var(--border);border-radius:9px;padding:10px 12px;background:var(--surface-2);font-size:13px}
.sync-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:12px}
.sync-pane{border:1px solid var(--border);border-radius:10px;background:var(--surface-2);padding:14px 16px}
.sync-field{display:block;margin-bottom:9px;font-size:12px;color:var(--text-soft)}
.sync-field input{display:block;width:100%;height:34px;margin-top:4px;border:1px solid var(--border);border-radius:7px;background:var(--surface);padding:0 10px;font-size:13px;outline:none}
.sync-field input:focus{border-color:var(--accent);box-shadow:0 0 0 2px var(--accent-soft)}
.sync-msg{border-radius:8px;padding:9px 12px;margin-top:12px;font-size:13px;background:var(--surface-2);color:var(--text-soft)}
.sync-msg.ok{background:var(--ok-bg);color:var(--ok)}
.sync-msg.warn{background:var(--warn-bg);color:var(--warn)}
.sync-msg.err{background:var(--bad-bg);color:var(--bad)}
@media(max-width:680px){.sync-grid{grid-template-columns:1fr}}
.hist-q{border:1px solid var(--border);border-radius:11px;padding:14px 16px;margin-bottom:12px;background:var(--surface)}
.hist-q>h4{margin:0 0 8px;font-size:14px;display:flex;flex-wrap:wrap;align-items:center;gap:6px}
.hist-q .hq-stem{font-size:13px;color:var(--text-soft);margin-bottom:8px;line-height:1.6}
.hist-q .hq-ref{margin-top:8px;border-top:1px dashed var(--border);padding-top:8px;font-size:12px;color:var(--text-soft);max-height:200px;overflow:auto}
.hist-empty{padding:28px;text-align:center;color:var(--muted);font-size:13px}
@media print{
  body{background:#fff}
  .topbar,.wrap,#printArea .no-print{display:none!important}
  #printArea{display:block!important;padding:0}
  #printArea h1{font-size:20px;margin:0 0 6px}
  #printArea .pq{margin:14px 0;page-break-inside:avoid}
  #printArea .po{padding-left:22px;font-size:13px}
}
</style>
</head>
<body>
<header class="topbar">
  <div class="brand" onclick="nav('home')"><div class="brand-icon">题</div><div class="brand-title"><span class="bt-full">软考架构师 · 刷题题库</span><span class="bt-short">软考刷题</span></div></div>
  <nav class="tabs" id="tabs"></nav>
  <button class="icon-btn m-only" id="mSearchBtn" title="搜索" onclick="toggleSearch()">🔍</button>
  <div class="search-wrap"><span>🔍</span><input id="globalSearch" placeholder="搜索题干、解析、知识点…"></div>
  <a class="icon-btn" href="notes.html" title="打开配套知识点阅读站">📖<span class="btn-label"> 资料</span></a>
  <button class="icon-btn sync-btn" id="syncBtn" title="账号同步" onclick="openSyncModal()"><span class="sync-dot off" id="syncDot"></span>☁<span class="btn-label" id="syncBtnText"> 同步</span></button>
  <button class="icon-btn" id="fontBtn" title="字号">A+</button>
  <button class="icon-btn" id="themeBtn" title="主题">🌙</button>
</header>
<div class="wrap">
  <aside class="filters" id="filters"></aside>
  <main class="main" id="main"></main>
</div>
<div id="lightbox" onclick="closeLightbox()"><img id="lightboxImg" alt="思维导图"><div id="lightboxCap"></div></div>
<div id="syncModal" class="modal" onclick="if(event.target===this)closeSyncModal()"><div class="modal-box" id="syncModalBox"></div></div>
<div id="printArea"></div>
<script type="application/json" id="bank-data">__DATA__</script>
<script id="app-js">
const BANK = (typeof window.__BANK_DATA!=='undefined') ? window.__BANK_DATA : JSON.parse(document.getElementById('bank-data').textContent);
const QS = BANK.questions.filter(q=>!q.answerPending);   // 可判分题库（排除答案待核的争议回忆题）
const PENDING_QS = BANK.questions.filter(q=>q.answerPending);
const QM = Object.fromEntries(QS.map(q=>[q.id,q]));
const TYPE = {single:'单选',multi:'多选',fill:'图填空',calc:'计算专项',case:'案例分析',essay:'论文'};
const $ = s => document.querySelector(s);
const esc = s => String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
function fmt(s){
  return esc(s)
    .replace(/\[\[IMG:([^|\]]+)\|([^\]]*)\]\]/g,function(_,src,alt){ return '<img class="q-image" src="'+src+'" alt="'+alt+'" title="点击放大" loading="lazy" onclick="openQImg(this)" onerror="imgErr(this)">'; })
    .replace(/\[\[IMGFAIL:([^|\]]+)\|([^\]]*)\]\]/g,function(_,src,alt){ return '<span class="img-failed" title="'+alt+'">⚠️ 原图暂不可用（'+alt+'） <a href="'+src+'" target="_blank" rel="noopener noreferrer">查看原图</a></span>'; })
    .replace(/\n/g,'<br>').replace(/\*\*(.+?)\*\*/g,'<strong>$1</strong>').replace(/`([^`]+)`/g,'<code>$1</code>');
}
function openQImg(el){
  const box=$('#lightbox'); if(!box) return;
  $('#lightboxImg').src=el.src; $('#lightboxCap').textContent=el.alt||'题目原图';
  box.classList.add('open');
}
function imgErr(el){
  const s=document.createElement('span'); s.className='img-failed';
  s.textContent='⚠️ 原图加载失败（'+(el.alt||'题目原图')+'）：请确认 assets/question-images 目录与题库文件同级';
  el.replaceWith(s);
}
function shuffle(a){ a=[...a]; for(let i=a.length-1;i>0;i--){ const j=Math.floor(Math.random()*(i+1)); [a[i],a[j]]=[a[j],a[i]]; } return a; }

let ST = {answers:{},fav:{},rating:{},mastered:{},papers:[],examHistory:[],termHighlight:true,subjHistory:{},stamps:{},delTombstones:{},clearedAt:0,updatedAt:0,deviceId:''};
try{ ST = Object.assign(ST, JSON.parse(localStorage.getItem('rk_bank_state_v1')||'{}')); }catch(e){}
function normalizeST(s){
  s = s && typeof s==='object' ? s : {};
  return {
    answers: (s.answers&&typeof s.answers==='object'&&!Array.isArray(s.answers))?s.answers:{},
    fav: (s.fav&&typeof s.fav==='object'&&!Array.isArray(s.fav))?s.fav:{},
    rating: (s.rating&&typeof s.rating==='object'&&!Array.isArray(s.rating))?s.rating:{},
    mastered: (s.mastered&&typeof s.mastered==='object'&&!Array.isArray(s.mastered))?s.mastered:{},
    subjHistory: (s.subjHistory&&typeof s.subjHistory==='object'&&!Array.isArray(s.subjHistory))?s.subjHistory:{},
    stamps: (s.stamps&&typeof s.stamps==='object'&&!Array.isArray(s.stamps))?s.stamps:{},
    delTombstones: (s.delTombstones&&typeof s.delTombstones==='object'&&!Array.isArray(s.delTombstones))?s.delTombstones:{},
    papers: Array.isArray(s.papers)?s.papers:[],
    examHistory: Array.isArray(s.examHistory)?s.examHistory:[],
    session: (s.session&&typeof s.session==='object'&&!Array.isArray(s.session))?s.session:null,
    clearedAt: Number(s.clearedAt)||0,
    updatedAt: Number(s.updatedAt)||0,
    deviceId: String(s.deviceId||''),
    termHighlight: s.termHighlight!==false
  };
}
ST = normalizeST(ST);
ST.deviceId = ST.deviceId || ('dev-'+Math.random().toString(36).slice(2,10));
/* ---------- 主观题（案例/论文）作答历史：多次作答 + JSON 文件持久化 ---------- */
const HIST_SCHEMA='ruankao-architect-subjective-history-v1';
let HIST_FILE=null;                       // 会话内绑定的本地 JSON 文件句柄（File System Access API）
let HIST_DIRTY=false, HIST_TIMER=null;
let ST_SNAPSHOT=null;
function snapshotST(){
  return {
    answers: JSON.stringify(ST.answers||{}), fav: JSON.stringify(ST.fav||{}),
    rating: JSON.stringify(ST.rating||{}), mastered: JSON.stringify(ST.mastered||{}),
    papers: JSON.stringify(ST.papers||[]), examHistory: JSON.stringify(ST.examHistory||[]),
    session: JSON.stringify(ST.session||null)
  };
}
/* 每次 save() 自动为发生变化的题目/字段打时间戳，供跨设备 updated_at 合并使用 */
function stampChanges(now){
  const snap=snapshotST();
  if(!ST_SNAPSHOT){ ST_SNAPSHOT=snap; return; }
  ST.stamps=ST.stamps||{};
  ['answers','fav','rating','mastered'].forEach(g=>{
    let a={},b={};
    try{ a=JSON.parse(ST_SNAPSHOT[g]||'{}'); b=JSON.parse(snap[g]||'{}'); }catch(e){}
    const keys=new Set([...Object.keys(a),...Object.keys(b)]);
    ST.stamps[g]=ST.stamps[g]||{};
    keys.forEach(k=>{ if(JSON.stringify(a[k])!==JSON.stringify(b[k])) ST.stamps[g][k]=now; });
  });
  ['papers','examHistory','session'].forEach(g=>{ if(ST_SNAPSHOT[g]!==snap[g]) ST.stamps['list_'+g]=now; });
  ST_SNAPSHOT=snap;
}
function save(opt){
  const now=Date.now();
  ST.updatedAt=now;
  stampChanges(now);
  try{ localStorage.setItem('rk_bank_state_v1',JSON.stringify(ST)); }catch(e){}
  if(HIST_DIRTY) scheduleHISTWrite();
  if(!(opt&&opt.skipSync)) onStateSaved();
}
function subjHistory(id){ return (ST.subjHistory&&ST.subjHistory[id])||[]; }
function subjHistCount(){ return Object.values(ST.subjHistory).reduce((n,a)=>n+(a?a.length:0),0); }
function addSubjHistory(id,text,source,self){
  text=String(text||'').trim();
  if(!text) return false;
  ST.subjHistory=ST.subjHistory||{};
  const arr=ST.subjHistory[id]=ST.subjHistory[id]||[];
  if(arr[0]&&arr[0].text===text) return false;   // 连续重复内容不重复留档
  arr.unshift({ts:Date.now(),at:new Date().toLocaleString('zh-CN',{hour12:false}),
    words:text.replace(/\s/g,'').length,source:source||'练习',self:self||'',text});
  if(arr.length>200) arr.length=200;
  HIST_DIRTY=true; save();
  return true;
}
function delSubjHistory(id,ts){
  const arr=ST.subjHistory[id]; if(!arr) return;
  ST.subjHistory[id]=arr.filter(x=>x.ts!==ts);
  if(!ST.subjHistory[id].length) delete ST.subjHistory[id];
  ST.delTombstones=ST.delTombstones||{};
  const tb=ST.delTombstones[id]=ST.delTombstones[id]||[];
  if(!tb.includes(ts)) tb.push(ts);
  if(tb.length>500) tb.splice(0,tb.length-500);
  HIST_DIRTY=true; save(); render();
}
function historyPayload(){
  const questions={}; let count=0;
  Object.keys(ST.subjHistory).sort().forEach(id=>{
    const arr=(ST.subjHistory[id]||[]).slice().sort((a,b)=>(b.ts||0)-(a.ts||0));
    if(arr.length){ questions[id]=arr; count+=arr.length; }
  });
  return {schema:HIST_SCHEMA,exportedAt:new Date().toLocaleString('zh-CN',{hour12:false}),
    updatedAt:ST.updatedAt||Date.now(),deviceId:ST.deviceId,
    total:count,questionCount:Object.keys(questions).length,questions,
    state:JSON.parse(JSON.stringify(ST))};
}
function downloadHistoryJSON(){
  const payload=historyPayload(), s=JSON.stringify(payload,null,2);
  const blob=new Blob([s],{type:'application/json;charset=utf-8'});
  const a=document.createElement('a');
  a.href=URL.createObjectURL(blob);
  const d=new Date(), pad=n=>String(n).padStart(2,'0');
  a.download='软考架构师_学习记录备份_'+d.getFullYear()+pad(d.getMonth()+1)+pad(d.getDate())+'.json';
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  HIST_DIRTY=false;
  const st=document.getElementById('histFileStatus'); if(st) st.textContent='⬇ 已导出 '+payload.total+' 条作答历史及全部学习记录到 JSON 文件';
}
function importHistoryJSON(file){
  if(!file) return;
  const rd=new FileReader();
  rd.onload=()=>{
    try{
      const d=JSON.parse(rd.result);
      if(d&&d.state&&typeof d.state==='object'){
        const m=mergeStates(ST,d.state);
        ST=m.state; ST_SNAPSHOT=snapshotST(); HIST_DIRTY=true; save(); render();
        alert('导入完成：已按 updated_at / 题目时间戳合并全部学习记录，新增 '+m.added+' 条');
        return;
      }
      const qs=d.questions||d.subjHistory||null;
      if(!qs||typeof qs!=='object') throw new Error('未找到 questions 字段');
      ST.subjHistory=ST.subjHistory||{};
      let added=0;
      Object.keys(qs).forEach(id=>{
        if(!QM[id]) return;
        const incoming=Array.isArray(qs[id])?qs[id]:[];
        const cur=ST.subjHistory[id]=ST.subjHistory[id]||[];
        const seen=new Set(cur.map(x=>x.ts+'|'+x.text));
        incoming.forEach(x=>{
          if(!x||!x.text) return;
          const rec={ts:Number(x.ts)||Date.now(),at:String(x.at||''),words:Number(x.words)||String(x.text).replace(/\s/g,'').length,
            source:String(x.source||'导入'),self:String(x.self||''),text:String(x.text)};
          const k=rec.ts+'|'+rec.text;
          if(!seen.has(k)){ cur.push(rec); seen.add(k); added++; }
        });
        cur.sort((a,b)=>(b.ts||0)-(a.ts||0));
      });
      HIST_DIRTY=true; save(); render();
      alert('导入完成：新增 '+added+' 条作答历史（已自动去重合并）');
    }catch(e){ alert('导入失败：JSON 格式不符合作答历史文件（'+e.message+'）'); }
  };
  rd.readAsText(file,'utf-8');
}
async function bindHistoryFile(){
  if(typeof window.showSaveFilePicker!=='function'){
    alert('当前浏览器不支持自动写本地文件，请使用「⬇ 导出 JSON 文件」手动保存；Chrome / Edge 桌面版可使用自动绑定。');
    return;
  }
  try{
    HIST_FILE=await window.showSaveFilePicker({suggestedName:'软考架构师_主观题作答历史.json',
      types:[{description:'作答历史 JSON',accept:{'application/json':['.json']}}]});
    await writeHistoryFile();
    render();
    alert('已绑定 '+HIST_FILE.name+'，之后每次保存案例/论文作答都会自动写入该 JSON 文件。');
  }catch(e){ if(e&&e.name!=='AbortError') alert('绑定本地文件失败：'+e.message+'（可改用导出 JSON）'); }
}
async function writeHistoryFile(){
  if(!HIST_FILE) return;
  try{
    const w=await HIST_FILE.createWritable();
    await w.write(JSON.stringify(historyPayload(),null,2));
    await w.close();
    HIST_DIRTY=false;
    const st=document.getElementById('histFileStatus');
    if(st) st.textContent='✅ 已自动同步至 '+HIST_FILE.name+' · '+new Date().toLocaleTimeString('zh-CN',{hour12:false});
  }catch(e){ console.warn('写作答历史文件失败',e); }
}
function scheduleHISTWrite(){
  clearTimeout(HIST_TIMER);
  HIST_TIMER=setTimeout(writeHistoryFile,600);
}
/* ---------- Supabase 账号同步 · 离线本地兜底 · 按 updated_at 字段级合并 ---------- */
const SYNC_CFG_KEY='rk_sync_cfg', SYNC_AUTH_KEY='rk_sync_auth';
let SYNC={busy:false,pending:false,lastAt:0,lastErr:'',timer:null,remoteSessionNewer:false};
let SYNC_UI={open:false,mode:'login',email:'',password:'',url:'',anonKey:'',msg:'',msgType:''};
class SyncError extends Error{ constructor(msg,status){ super(msg); this.status=status||0; this.name='SyncError'; } }
function stableJSON(v){
  if(v===null||typeof v!=='object') return JSON.stringify(v);
  if(Array.isArray(v)) return '['+v.map(stableJSON).join(',')+']';
  return '{'+Object.keys(v).sort().map(k=>JSON.stringify(k)+':'+stableJSON(v[k])).join(',')+'}';
}
function syncPresetCfg(){
  const p=window.RK_SYNC_CONFIG||{};
  return p.url?{url:String(p.url||'').trim().replace(/\/+$/,''),anonKey:String(p.anonKey||'').trim()}:null;
}
function syncCfg(){
  const preset=syncPresetCfg();
  let c=preset?{url:preset.url,anonKey:preset.anonKey}:{url:'',anonKey:''};
  try{
    const s=JSON.parse(localStorage.getItem(SYNC_CFG_KEY)||'null');
    // 部署方预置配置优先；仅当用户通过弹窗明确手动保存（manual=true）时才覆盖预置，
    // 避免此前填错 URL 的旧本地配置持续干扰连接。
    if(s&&s.url&&(!preset||s.manual===true)) c={url:String(s.url||'').trim(),anonKey:String(s.anonKey||'').trim()};
  }catch(e){}
  return {url:c.url.replace(/\/+$/,''),anonKey:c.anonKey};
}
function setSyncCfg(url,key,manual){
  const o={url:String(url||'').trim().replace(/\/+$/,''),anonKey:String(key||'').trim(),manual:manual===true};
  try{ localStorage.setItem(SYNC_CFG_KEY,JSON.stringify(o)); }catch(e){}
  return o;
}
function resetSyncCfgToPreset(){
  const p=syncPresetCfg();
  if(!p) return {ok:false,msg:'当前版本未预置 Supabase 配置'};
  localStorage.removeItem(SYNC_CFG_KEY);
  SYNC_UI.url=p.url; SYNC_UI.anonKey=p.anonKey; SYNC_UI.msg='✅ 已恢复预置配置'; SYNC_UI.msgType='ok';
  renderSyncModal();
  return {ok:true,msg:'已恢复预置配置'};
}
function syncAuth(){ try{ return JSON.parse(sessionStorage.getItem(SYNC_AUTH_KEY)||'null'); }catch(e){ return null; } }
function setSyncAuth(a){ try{ if(a) sessionStorage.setItem(SYNC_AUTH_KEY,JSON.stringify(a)); else sessionStorage.removeItem(SYNC_AUTH_KEY); }catch(e){} }
function syncConfigured(){ const c=syncCfg(); return !!(c.url&&c.anonKey); }
function syncLoggedIn(){ const a=syncAuth(); return !!(a&&a.access_token&&a.user&&a.user.id); }
function onStateSaved(){
  SYNC.pending=true;
  if(syncConfigured()&&syncLoggedIn()&&navigator.onLine) scheduleSync();
  updateSyncBadge();
}
function scheduleSync(){
  clearTimeout(SYNC.timer);
  SYNC.timer=setTimeout(()=>{ if(SYNC.pending&&!SYNC.busy&&navigator.onLine&&syncLoggedIn()) syncNow(); },8000);
}
async function refreshSyncSession(){
  const a=syncAuth(); if(!a||!a.refresh_token) return false;
  try{
    const cfg=syncCfg();
    const r=await fetch(cfg.url+'/auth/v1/token?grant_type=refresh_token',{
      method:'POST',headers:{'apikey':cfg.anonKey,'Content-Type':'application/json'},
      body:JSON.stringify({refresh_token:a.refresh_token})
    });
    if(!r.ok) return false;
    const d=await r.json();
    if(!d.access_token) return false;
    setSyncAuth({access_token:d.access_token,refresh_token:d.refresh_token||a.refresh_token,
      expires_at:Math.floor(Date.now()/1000)+(Number(d.expires_in)||3600),user:d.user||a.user});
    return true;
  }catch(e){ return false; }
}
async function sbRequest(path,opt){
  opt=opt||{};
  const cfg=syncCfg();
  if(!cfg.url||!cfg.anonKey) throw new SyncError('请先填写 Supabase 项目 URL 与 anon public key');
  const headers={'apikey':cfg.anonKey,'Content-Type':'application/json'};
  if(opt.headers) Object.assign(headers,opt.headers);
  if(opt.auth){
    const a=syncAuth();
    if(a&&a.access_token) headers.Authorization='Bearer '+a.access_token;
    else throw new SyncError('登录状态已失效，请重新登录',401);
  }
  const doFetch=()=>new Promise((resolve,reject)=>{
    const ctrl=('AbortController' in window)?new AbortController():null;
    let done=false;
    const timer=setTimeout(()=>{ if(done) return; done=true; if(ctrl){ try{ctrl.abort();}catch(e){} } reject(new SyncError('连接超时，作答已保留在本机，联网后可补同步',408)); },15000);
    fetch(cfg.url+path,{
      method:opt.method||'GET',headers,
      body:opt.body!==undefined?JSON.stringify(opt.body):undefined,
      signal:ctrl?ctrl.signal:undefined
    }).then(async res=>{
      let data=null;
      const txt=await res.text();
      if(txt){ try{ data=JSON.parse(txt); }catch(e){ throw new SyncError('服务返回格式异常（HTTP '+res.status+'）',res.status); } }
      if(!res.ok) throw new SyncError((data&&(data.msg||data.message))||('HTTP '+res.status),res.status);
      resolve(data);
    }).then(d=>{ if(!done){ done=true; clearTimeout(timer); resolve(d); } })
      .catch(e=>{ if(!done){ done=true; clearTimeout(timer); reject(e); } });
  });
  for(let attempt=0;attempt<3;attempt++){
    try{ return await doFetch(); }
    catch(e){
      if(!e.status||e.status===408) throw new SyncError(syncFriendlyError(e),e.status||0);
      if(e.status===401&&opt.auth&&attempt===0){
        if(await refreshSyncSession()){
          const a=syncAuth(); if(a) headers.Authorization='Bearer '+a.access_token;
          continue;
        }
        setSyncAuth(null);
        throw new SyncError('登录已过期，请重新登录',401);
      }
      const retryable=e.status>=500||e.status===429;
      if(retryable&&attempt<2&&navigator.onLine){ await new Promise(r=>setTimeout(r,500*(attempt+1))); continue; }
      throw new SyncError(syncFriendlyError(e),e.status);
    }
  }
}
function syncFriendlyError(e){
  const raw=String((e&&e.message)||e||'');
  const url=syncCfg().url;
  if(/Failed to fetch|NetworkError|Load failed|ERR_|Network request failed/i.test(raw))
    return '无法连接到 Supabase（网络不可达、跨境链路阻断或浏览器 CORS 拦截）。请在系统浏览器直接打开 '+url+'/auth/v1/health 自测；若打不开，请切换网络或检查 Supabase 项目是否被暂停（7 天无活动会自动暂停，控制台点 Resume 恢复）。本机作答记录已安全保留。';
  if(/timeout|abort|408/i.test(raw))
    return '连接超时（国内访问 Supabase 常因跨境链路受阻），本机记录已保留，可稍后重试或切换网络。';
  if(/Invalid login credentials|invalid_grant/i.test(raw)) return '邮箱或密码错误，或账号尚未完成邮箱验证。';
  if(/User already registered/i.test(raw)) return '该邮箱已注册，请切换为「登录已有账号」。';
  if(/Email not confirmed/i.test(raw)) return '请先到邮箱点击验证链接，再回来登录。';
  if(/Could not find the table|relation .* does not exist|42P01/i.test(raw))
    return '云端尚未创建 study_records 表：请在 Supabase Dashboard → SQL Editor 执行仓库中的 supabase/migrations/001_study_records.sql，然后重试同步。';
  if(/42501|permission denied for table/i.test(raw))
    return '数据表权限不足：需先登录同步账号后才可读写 study_records；若已登录仍报此错，请在 Supabase SQL Editor 重新执行 supabase/migrations/001_study_records.sql（含 RLS 策略）。';
  if(/Invalid API key|JWT|row-level security|permission denied/i.test(raw))
    return '密钥或权限不正确：请确认填写的是 Project URL 与 anon / publishable key（非 service_role），并已在 SQL Editor 执行建表脚本。';
  return raw;
}
async function syncTestConnection(){
  if(!syncConfigured()) return {ok:false,msg:'请先填写 Project URL 与 anon public key'};
  try{ await sbRequest('/auth/v1/health',{method:'GET'}); return {ok:true,msg:'连接正常：Supabase 服务可达且未暂停，可以登录同步。'}; }
  catch(e){ return {ok:false,msg:syncFriendlyError(e)}; }
}
async function syncTestBtn(){
  SYNC_UI.msg='正在检测 Supabase 连通性与 CORS…'; SYNC_UI.msgType=''; renderSyncModal();
  const r=await syncTestConnection();
  SYNC_UI.msg=(r.ok?'✅ ':'❌ ')+r.msg; SYNC_UI.msgType=r.ok?'ok':'err';
  renderSyncModal();
}
/* 按 user_id + updated_at 字段级合并，绝不整包覆盖 */
function mergeStates(local,remote){
  const L=normalizeST(local), R=normalizeST(remote);
  const out=normalizeST({});
  const stamps={};
  [L.stamps,R.stamps].forEach(s=>Object.keys(s||{}).forEach(g=>{
    if(!stamps[g]) stamps[g]={};
    Object.keys(s[g]||{}).forEach(k=>{ stamps[g][k]=Math.max(Number(stamps[g][k])||0,Number(s[g][k])||0); });
  }));
  // 客观题：按每题 lastAt / updatedAt 取较新（相等时取作答次数更多者）
  const ans={};
  new Set([...Object.keys(L.answers),...Object.keys(R.answers)]).forEach(id=>{
    const a=L.answers[id], b=R.answers[id];
    if(!a||!b){ ans[id]=a||b; return; }
    const ta=Number(a.lastAt||a.updatedAt||0), tb=Number(b.lastAt||b.updatedAt||0);
    ans[id]= tb>ta ? b : (ta>tb ? a : (Number(b.times||0)>Number(a.times||0)?b:a));
  });
  out.answers=ans;
  // 收藏 / 自评 / 掌握：按每题时间戳取较新，无时间戳时并集
  ['fav','rating','mastered'].forEach(g=>{
    const obj={};
    new Set([...Object.keys(L[g]),...Object.keys(R[g])]).forEach(id=>{
      const a=L[g][id], b=R[g][id];
      if(a===undefined){ obj[id]=b; return; }
      if(b===undefined){ obj[id]=a; return; }
      const la=Number((L.stamps[g]&&L.stamps[g][id])||0), rb=Number((R.stamps[g]&&R.stamps[g][id])||0);
      obj[id]= rb>la ? b : (la>rb ? a : (a||b));
    });
    out[g]=obj;
  });
  // 主观题历史：并集去重 + 删除墓碑 + 清空时间点过滤
  const clearedAt=Math.max(L.clearedAt||0,R.clearedAt||0);
  const tombstones={};
  new Set([...Object.keys(L.delTombstones),...Object.keys(R.delTombstones)]).forEach(id=>{
    tombstones[id]=[...new Set([].concat(L.delTombstones[id]||[],R.delTombstones[id]||[]).map(Number))];
  });
  const sh={};
  new Set([...Object.keys(L.subjHistory),...Object.keys(R.subjHistory)]).forEach(id=>{
    const map=new Map();
    [].concat(L.subjHistory[id]||[],R.subjHistory[id]||[]).forEach(x=>{
      if(!x||!x.text) return;
      const ts=Number(x.ts)||0;
      if(ts<=clearedAt||(tombstones[id]||[]).includes(ts)) return;
      const k=ts+'|'+String(x.text);
      if(!map.has(k)) map.set(k,Object.assign({},x,{ts}));
    });
    const arr=[...map.values()].sort((a,b)=>(Number(b.ts)||0)-(Number(a.ts)||0));
    if(arr.length>200) arr.length=200;
    if(arr.length) sh[id]=arr;
  });
  out.subjHistory=sh; out.clearedAt=clearedAt; out.delTombstones=tombstones;
  // 组卷 / 模考记录：按内容去重合并
  ['papers','examHistory'].forEach(g=>{
    const map=new Map();
    [].concat(L[g]||[],R[g]||[]).forEach(x=>{
      if(!x||typeof x!=='object') return;
      const k=stableJSON(x);
      if(!map.has(k)) map.set(k,x);
    });
    const arr=[...map.values()];
    arr.sort((a,b)=>g==='examHistory'?String(b.at||'').localeCompare(String(a.at||'')):Number(b.at||b.createdAt||0)-Number(a.at||a.createdAt||0));
    out[g]=arr.slice(0,100);
  });
  // 练习进度（断点续练）：按 session.updatedAt 取较新者；清除进度也记录为带时间戳的 session，
  // 避免旧设备再次同步时把已清除的进度带回。
  const ls=L.session, rs=R.session;
  const lt=Number(ls&&ls.updatedAt)||0, rt=Number(rs&&rs.updatedAt)||0;
  out.session = rt>lt ? rs : (lt>rt ? ls : (ls||rs));
  out.stamps=stamps;
  out.deviceId=L.deviceId||R.deviceId||('dev-'+Math.random().toString(36).slice(2,10));
  out.termHighlight=L.termHighlight;   // 主题/字号等本机偏好不跨设备覆盖学习记录
  out.updatedAt=Math.max(L.updatedAt||0,R.updatedAt||0,Date.now());
  const cnt=o=>Object.values(o||{}).reduce((n,a)=>n+(Array.isArray(a)?a.length:1),0);
  const shCnt=o=>Object.values(o||{}).reduce((n,a)=>n+(Array.isArray(a)?a.length:0),0);
  const before=cnt(L.answers)+cnt(L.fav)+cnt(L.rating)+cnt(L.mastered)+shCnt(L.subjHistory)+L.papers.length+L.examHistory.length;
  const after=cnt(out.answers)+cnt(out.fav)+cnt(out.rating)+cnt(out.mastered)+shCnt(out.subjHistory)+out.papers.length+out.examHistory.length;
  return {state:out,added:Math.max(0,after-before),changed:stateFingerprint(out)!==stateFingerprint(L)};
}
function stateFingerprint(o){
  const x=Object.assign({},normalizeST(o));
  delete x.stamps; delete x.updatedAt; delete x.deviceId;
  return stableJSON(x);
}
async function syncNow(opts){
  opts=opts||{};
  if(SYNC.busy) return {ok:false,reason:'正在同步中'};
  if(!syncConfigured()) return {ok:false,reason:'尚未配置 Supabase 项目地址与 anon key'};
  if(!navigator.onLine){ SYNC.pending=true; updateSyncBadge(); return {ok:false,reason:'当前离线，作答已保留在本机，联网后自动补同步'}; }
  if(!syncLoggedIn()){ SYNC.pending=true; updateSyncBadge(); return {ok:false,reason:'请先登录同步账号'}; }
  SYNC.busy=true; updateSyncBadge();
  try{
    if(view==='practice') saveSession();   // 合并前先把本机内存中的练习断点落到 ST.session
    const a=syncAuth(), uid=a.user.id;
    const localSessAt=Number((ST.session&&ST.session.updatedAt)||0);
    const rows=await sbRequest('/rest/v1/study_records?user_id=eq.'+encodeURIComponent(uid)+'&select=state,rev,updated_at',{auth:true});
    const remote=(rows&&rows[0])||null;
    const remoteSessAt=Number((remote&&remote.state&&remote.state.session&&remote.state.session.updatedAt)||0);
    const merged=mergeStates(ST,remote?remote.state:null);
    const next=merged.state;
    const remoteChanged=remote&&stateFingerprint(remote.state)!==stateFingerprint(next);
    if(!remote||merged.changed||remoteChanged||opts.force){
      await sbRequest('/rest/v1/study_records?on_conflict=user_id',{
        method:'POST',auth:true,
        headers:{'Prefer':'resolution=merge-duplicates,return=representation'},
        body:{user_id:uid,state:next,rev:(Number(remote&&remote.rev)||0)+1}
      });
    }
    ST=next; ST_SNAPSHOT=snapshotST();
    // 云端练习断点较新：非练习页直接载入内存以便首页「继续练习」显示最新进度；
    // 练习页中不打断当前作答，改为提示用户一键接续。
    const cloudSessNewer=remoteSessAt>localSessAt && !!(next.session&&next.session.queue&&next.session.queue.length);
    SYNC.remoteSessionNewer=cloudSessNewer;
    // 非练习页已直接接受云端断点，冲突标记应立即清除，否则后续新进度会被 saveSession 跳过
    if(cloudSessNewer&&view!=='practice'&&applySessionToMemory(next.session)) SYNC.remoteSessionNewer=false;
    SYNC.pending=false; SYNC.lastAt=Date.now(); SYNC.lastErr='';
    save({skipSync:true});
    if(view!=='practice'||cloudSessNewer) render();   // 云端断点较新时立即刷新练习页提示条
    return {ok:true,added:merged.added,changed:!remote||merged.changed||remoteChanged,sessionSynced:!cloudSessNewer};
  }catch(e){
    SYNC.pending=true; SYNC.lastErr=syncFriendlyError(e);
    if(e.status===401) setSyncAuth(null);
    return {ok:false,reason:SYNC.lastErr};
  }finally{ SYNC.busy=false; updateSyncBadge(); if(SYNC_UI.open) renderSyncModal(); }
}
async function syncLogin(email,password,register){
  const cfg=syncCfg();
  if(!cfg.url||!cfg.anonKey) throw new SyncError('请先填写 Supabase 项目 URL 与 anon public key');
  email=String(email||'').trim(); password=String(password||'');
  if(!email||!password) throw new SyncError('请输入邮箱和密码');
  const d=await sbRequest(register?'/auth/v1/signup':'/auth/v1/token?grant_type=password',
    {method:'POST',body:{email,password}});
  if(!d.access_token) throw new SyncError(register?'注册成功，请到邮箱完成验证后再登录':'登录未返回访问令牌');
  setSyncAuth({access_token:d.access_token,refresh_token:d.refresh_token||'',
    expires_at:Math.floor(Date.now()/1000)+(Number(d.expires_in)||3600),user:d.user||{email}});
  SYNC.pending=true; updateSyncBadge();
  return await syncNow();
}
function syncLogout(){ setSyncAuth(null); SYNC.pending=false; SYNC.lastErr=''; updateSyncBadge(); renderSyncModal(); }
function updateSyncBadge(){
  const dot=document.getElementById('syncDot'), btn=document.getElementById('syncBtn');
  if(!dot||!btn) return;
  let cls='', title='';
  if(SYNC.busy){ cls='busy'; title='正在同步学习记录与练习进度…'; }
  else if(!syncConfigured()||!syncLoggedIn()){ cls='off'; title='未登录同步账号（学习记录与练习进度已保存在本机）'; }
  else if(!navigator.onLine){ cls='warn'; title='离线中：作答与进度已存本地，联网后自动补同步'; }
  else if(SYNC.pending){ cls='warn'; title='有本地记录/练习进度待同步，稍后自动补同步'; }
  else { cls='ok'; title='已同步 · '+new Date(SYNC.lastAt).toLocaleTimeString('zh-CN',{hour12:false}); }
  dot.className='sync-dot '+cls; btn.title=title;
  const lbl=document.getElementById('syncBtnText');
  if(lbl) lbl.textContent=SYNC.busy?'同步中':((SYNC.pending&&syncLoggedIn())?'待同步':'同步');
}
function collectSyncInputs(){
  const g=id=>document.getElementById(id);
  if(g('syncUrl')) SYNC_UI.url=g('syncUrl').value;
  if(g('syncKey')) SYNC_UI.anonKey=g('syncKey').value;
  if(g('syncEmail')) SYNC_UI.email=g('syncEmail').value;
  if(g('syncPassword')) SYNC_UI.password=g('syncPassword').value;
  if(g('syncMode')) SYNC_UI.mode=g('syncMode').value;
}
function openSyncModal(){
  const c=syncCfg(); SYNC_UI.url=c.url; SYNC_UI.anonKey=c.anonKey;
  const a=syncAuth(); if(a&&a.user&&a.user.email) SYNC_UI.email=a.user.email;
  SYNC_UI.msg=''; SYNC_UI.msgType=''; SYNC_UI.open=true;
  document.getElementById('syncModal').classList.add('open');
  renderSyncModal();
}
function closeSyncModal(){ SYNC_UI.open=false; document.getElementById('syncModal').classList.remove('open'); }
function syncStatusHTML(){
  const cfg=syncConfigured(), auth=syncLoggedIn(), a=syncAuth();
  let cls='off', text='未登录（仅本机保存）';
  if(SYNC.busy){ cls='busy'; text='正在同步…'; }
  else if(!cfg){ cls='off'; text='未配置 Supabase（本地 + JSON 兜底）'; }
  else if(!auth){ cls='off'; text='已配置，待登录'; }
  else if(!navigator.onLine){ cls='warn'; text='离线中 · 联网后自动补同步'; }
  else if(SYNC.pending){ cls='warn'; text='有本地记录待同步'; }
  else { cls='ok'; text='已同步 · '+(SYNC.lastAt?new Date(SYNC.lastAt).toLocaleString('zh-CN',{hour12:false}):'刚刚'); }
  const sess=(ST.session&&!ST.session.cleared&&ST.session.queue&&ST.session.queue.length)
    ?' · 断点：'+esc(ST.session.title||'未命名练习')+' '+((ST.session.qi||0)+1)+'/'+ST.session.queue.length+' 题':'';
  return '<div class="sync-status"><span class="sync-dot '+cls+'"></span><b>'+text+'</b>'+
    (a&&a.user&&a.user.email?'<span class="muted">'+esc(a.user.email)+'</span>':'')+
    '<span class="muted" style="margin-left:auto">本机 '+Object.keys(ST.answers).length+' 题答题记录 · '+subjHistCount()+' 次主观题作答'+sess+'</span></div>';
}
function renderSyncModal(){
  if(!SYNC_UI.open) return;
  collectSyncInputs();
  const cfg=syncCfg(), auth=syncAuth(), logged=syncLoggedIn();
  const cfgHTML='<div class="sync-pane"><h3>① Supabase 项目配置</h3>'+
    '<label class="sync-field">Project URL<input id="syncUrl" placeholder="https://xxxx.supabase.co" value="'+esc(SYNC_UI.url||cfg.url)+'"></label>'+
    '<label class="sync-field">anon public key<input id="syncKey" placeholder="eyJhbGciOi..." value="'+esc(SYNC_UI.anonKey||cfg.anonKey)+'"></label>'+
    '<div class="quick"><button class="btn ghost sm" onclick="saveSyncCfgFromUI()">保存配置</button>'+
    '<button class="btn ghost sm" onclick="syncTestBtn()">🔌 测试连接</button>'+
    (syncPresetCfg()?'<button class="btn ghost sm" onclick="resetSyncCfgToPreset()">↺ 恢复预置配置</button>':'')+
    '<button class="btn ghost sm" onclick="window.open(\'https://supabase.com/dashboard\',\'_blank\')">打开 Supabase 控制台</button></div>'+
    '<div class="muted" style="margin-top:8px">仅填写公开的 Project URL 与 anon / publishable key（如 <code>https://xxxx.supabase.co</code>，由 RLS 保证按 user_id 隔离），<b>严禁填写 postgresql:// 数据库连接串或 service_role key</b>；配置保存在本机，也可由部署方预置到 assets/sync-config.js。</div></div>';
  const authHTML=logged
    ? '<div class="sync-pane"><h3>② 同步账号</h3>'+
      '<div class="notice" style="margin:0 0 10px">当前账号：<b>'+esc(auth.user.email||auth.user.id)+'</b></div>'+
      '<div class="quick"><button class="btn sm" onclick="syncNowBtn()">☁ 立即同步</button>'+
      '<button class="btn ghost sm" onclick="syncLogout()">退出登录</button></div>'+
      '<div class="muted" style="margin-top:8px">登录态仅保存在当前浏览器标签会话中；退出或关闭标签后需重新登录，本机作答记录不会丢失。</div></div>'
    : '<div class="sync-pane"><h3>② 登录 / 注册同步账号</h3>'+
      '<label class="sync-field">邮箱<input id="syncEmail" type="email" placeholder="you@example.com" value="'+esc(SYNC_UI.email||'')+'"></label>'+
      '<label class="sync-field">密码<input id="syncPassword" type="password" placeholder="至少 6 位" value="'+esc(SYNC_UI.password||'')+'" onkeydown="if(event.key===\'Enter\')syncLoginSubmit()"></label>'+
      '<select id="syncMode" style="height:34px;border:1px solid var(--border);border-radius:7px;background:var(--surface);padding:0 8px;font-size:13px;margin-bottom:10px">'+
        '<option value="login"'+(SYNC_UI.mode!=='register'?' selected':'')+'>登录已有账号</option>'+
        '<option value="register"'+(SYNC_UI.mode==='register'?' selected':'')+'>注册新账号</option></select>'+
      '<div class="quick"><button class="btn sm" onclick="syncLoginSubmit()">登录并同步</button></div>'+
      '<div class="muted" style="margin-top:8px">登录时会立即把本机记录与云端按 <b>updated_at</b> 字段级合并；手机/电脑切换只需登录同一账号。</div></div>';
  const jsonHTML='<div class="sync-pane" style="margin-top:12px"><h3>③ 纯 JSON 导出 / 导入（断网兜底，无需账号）</h3>'+
    '<div class="quick"><button class="btn ghost sm" onclick="downloadHistoryJSON()">⬇ 导出全部学习记录 JSON</button>'+
    '<button class="btn ghost sm" onclick="document.getElementById(\'syncImportInput\').click()">⬆ 导入 JSON 文件</button>'+
    '<input type="file" id="syncImportInput" accept=".json,application/json" style="display:none" onchange="importHistoryJSON(this.files[0]);this.value=\'\'">'+
    (typeof window.showSaveFilePicker==='function'?'<button class="btn ghost sm" onclick="bindHistoryFile()">🔗 绑定本地 JSON 文件（自动写入）</button>':'')+
    '</div><div class="muted" style="margin-top:8px">断网时读写全部走本机 localStorage，恢复联网后自动补同步；也可随时导出/导入 JSON 做跨设备备份。导入与云端同步共用同一套按时间戳合并逻辑，不会覆盖较新的记录。</div></div>';
  document.getElementById('syncModalBox').innerHTML=
    '<h2>☁ 账号同步与学习记录 <button class="btn ghost sm" style="margin-left:auto" onclick="closeSyncModal()">✕ 关闭</button></h2>'+
    syncStatusHTML()+
    '<div class="sync-grid">'+cfgHTML+authHTML+'</div>'+jsonHTML+
    (SYNC_UI.msg?'<div class="sync-msg '+(SYNC_UI.msgType||'')+'">'+esc(SYNC_UI.msg)+'</div>':'')+
    (SYNC.lastErr?'<div class="muted" style="margin-top:8px">最近一次同步异常：'+esc(SYNC.lastErr)+'（本机记录完整保留）</div>':'');
}
function saveSyncCfgFromUI(){
  collectSyncInputs();
  const c=setSyncCfg(SYNC_UI.url,SYNC_UI.anonKey,true);
  SYNC_UI.msg=(c.url&&c.anonKey)?'✅ Supabase 配置已保存到本机':'⚠️ 请填写完整的项目 URL 与 anon key';
  SYNC_UI.msgType=(c.url&&c.anonKey)?'ok':'warn';
  renderSyncModal();
}
async function syncLoginSubmit(){
  collectSyncInputs();
  const c=setSyncCfg(SYNC_UI.url,SYNC_UI.anonKey,true);
  SYNC_UI.url=c.url; SYNC_UI.anonKey=c.anonKey;
  SYNC_UI.msg='正在连接并合并学习记录…'; SYNC_UI.msgType='';
  renderSyncModal();
  try{
    const r=await syncLogin(SYNC_UI.email,SYNC_UI.password,SYNC_UI.mode==='register');
    SYNC_UI.password='';
    const pw=document.getElementById('syncPassword'); if(pw) pw.value='';
    SYNC_UI.msg=r.ok?('✅ 登录并同步成功：合并 '+r.added+' 条记录'):('⚠️ 已登录，但同步暂未成功：'+r.reason+'（本机记录已保留，联网后会自动补同步）');
    SYNC_UI.msgType=r.ok?'ok':'warn';
  }catch(e){ SYNC_UI.msg='❌ '+syncFriendlyError(e); SYNC_UI.msgType='err'; }
  renderSyncModal();
}
async function syncNowBtn(){
  SYNC_UI.msg='正在按 updated_at 合并本机与云端记录…'; SYNC_UI.msgType='';
  renderSyncModal();
  const r=await syncNow({force:true});
  SYNC_UI.msg=r.ok?('✅ 同步完成：'+(r.changed?'已合并并更新云端':'本机与云端一致')+'（新增 '+r.added+' 条）'):('⚠️ '+r.reason+'；本机记录完整保留');
  SYNC_UI.msgType=r.ok?'ok':'warn';
  renderSyncModal();
}
window.addEventListener('online',()=>{ updateSyncBadge(); if(syncConfigured()&&syncLoggedIn()) syncNow(); });
window.addEventListener('offline',()=>{ SYNC.pending=true; updateSyncBadge(); });
document.addEventListener('visibilitychange',()=>{ if(!document.hidden&&SYNC.pending&&syncConfigured()&&syncLoggedIn()&&navigator.onLine) syncNow(); });
let theme='light', fs=15;
try{ theme=localStorage.getItem('rk_bank_theme')||'light'; fs=Number(localStorage.getItem('rk_bank_fs')||15)||15; }catch(e){}
function applyTheme(){ document.documentElement.dataset.theme=theme; $('#themeBtn').textContent=theme==='dark'?'☀️':'🌙'; }
function applyFs(){ document.documentElement.style.setProperty('--fs',fs+'px'); }

let view='home', queue=[], qi=0, mode='browse', customTitle='', draft={}, revealed={}, exam=null;
let redoIds=new Set();
function blankF(extra){ return Object.assign({types:[],sources:[],topics:[],subTopics:[],chapters:[],years:[],subjects:[],originTypes:[],onlyWrong:false,onlyFav:false,onlyUndone:false,onlyAnalysis:false},extra||{}); }
let F=blankF();

function nav(v){
  view=v;
  document.body.classList.remove('m-search-open');
  const msb=$('#mSearchBtn'); if(msb) msb.classList.remove('active');
  render(); window.scrollTo({top:0});
}
function toggleSearch(){
  const on=document.body.classList.toggle('m-search-open');
  const btn=$('#mSearchBtn'); if(btn) btn.classList.toggle('active',on);
  if(on) setTimeout(()=>{ const i=$('#globalSearch'); if(i){ i.focus(); } },30);
}
function render(){
  const tabs=[['home','📊 概览'],['practice','✍️ 刷题'],['builder','🎯 自由组卷'],['guide','🎓 应试辅导'],['exam','⏱ 模拟考'],['wrong','❌ 错题本'],['history','📝 作答历史'],['fav','⭐ 收藏'],['materials','📚 速记与导图'],['report','📈 学习报告']];
  $('#tabs').innerHTML=tabs.map(([k,l])=>'<button class="tab '+(view===k?'active':'')+'" onclick="nav(\''+k+'\')">'+l+'</button>').join('');
  const tEl=$('#tabs'), aEl=tEl.querySelector('.tab.active');
  if(aEl){ const max=tEl.scrollWidth-tEl.clientWidth; if(max>0){ const x=aEl.offsetLeft-tEl.offsetLeft; tEl.scrollLeft=Math.max(0,Math.min(max,x-(tEl.clientWidth-aEl.offsetWidth)/2)); } }
  $('#filters').style.display=(view==='practice'||view==='wrong'||view==='fav')?'block':'none';
  if(view==='practice'||view==='wrong'||view==='fav') renderFilters();
  if(view==='home') renderHome();
  else if(view==='practice') renderPractice();
  else if(view==='builder') renderBuilder();
  else if(view==='wrong') renderWrongCenter();
  else if(view==='history') renderHistory();
  else if(view==='fav') renderList('fav');
  else if(view==='exam') renderExam();
  else if(view==='guide') renderGuide();
  else if(view==='materials') renderMaterials();
  else if(view==='report') renderReport();
  if(view==='practice') saveSession();
  if(view==='home') updateExamCountdown();
}

/* ---------- stats & focus ---------- */
function myStats(){
  const done=Object.values(ST.answers).filter(a=>a&&a.done).length;
  const ok=Object.values(ST.answers).filter(a=>a&&a.done&&a.correct).length;
  const wrong=Object.keys(ST.answers).filter(id=>ST.answers[id]&&ST.answers[id].done&&!ST.answers[id].correct).length;
  return {done,ok,wrong,rate:done?Math.round(ok/done*100):0,fav:Object.values(ST.fav).filter(Boolean).length};
}
function renderHome(){
  const s=myStats(), f=BANK.focus;
  let h=examBar()+'<div class="stats">'+
    stat(QS.length,'可判分题库')+stat(QS.filter(q=>q.source==='历年真题').length,'历年真题')+
    stat(BANK.stats.bySource['自编拓展·2026新趋势']+BANK.stats.bySource['自编拓展·AI新技术']+BANK.stats.bySource['自编拓展·精细考点'],'专项自编题')+
    stat(s.done,'已练习')+stat(s.rate+'%','正确率')+stat(s.wrong,'待攻克错题')+'</div>';
  if(ST.session&&!ST.session.cleared&&ST.session.queue&&ST.session.queue.length){
    const ss=ST.session, doneIn=ss.queue.filter(id=>ST.answers[id]&&ST.answers[id].done).length;
    const cur=Math.min((ss.qi||0)+1,ss.queue.length), pct=Math.round(cur/ss.queue.length*100);
    const fromOther=ss.deviceId&&ss.deviceId!==ST.deviceId;
    h+='<div class="card" style="border-color:var(--accent);background:var(--accent-soft)"><div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px">'+
      '<div><b>💾 继续上次练习</b> <span class="tag blue">'+esc(ss.title||'未命名练习')+'</span> '+
      (fromOther?'<span class="tag green">☁ 来自另一台设备</span>':'<span class="tag">本机</span>')+
      '<div class="muted" style="margin-top:4px">停在 第 '+cur+' / '+ss.queue.length+' 题 · 本卷已答 '+doneIn+' 题 · '+new Date(ss.updatedAt||Date.now()).toLocaleString('zh-CN',{hour12:false})+'</div></div>'+
      '<div class="quick"><button class="btn" onclick="resumeSession()">▶ 从这里继续</button>'+
      '<button class="btn ghost sm" onclick="clearSession()">清除进度</button></div></div>'+
      '<div class="prog-line" style="margin-top:10px"><i style="width:'+pct+'%"></i></div></div>';
  }
  h+='<div class="card"><h2>📌 2026 教材改版与考情提示 <span class="tag blue">'+f.updated+'</span></h2>'+
    '<div class="notice"><b>现行教材：</b>'+esc(f.textbook)+'</div>'+
    '<div class="notice"><b>命题趋势：</b>'+esc(f.trend)+'</div>'+
    '<div class="notice warn"><b>数据说明：</b>'+esc(f.caveat)+'</div>'+
    '<div class="quick">'+
      '<button class="btn" onclick="startQuick(\'random\',20,\'随机 20 题\')">🎲 随机 20 题</button>'+
      '<button class="btn ghost" onclick="startQuick(\'single\',30,\'单选专项 30 题\')">单选专项</button>'+
      '<button class="btn ghost" onclick="startQuick(\'multi\',24,\'多选专项\')">多选 24 题</button>'+
      '<button class="btn ghost" onclick="startQuick(\'fill\',42,\'图填空 / 精细考点\')">🖼 图填空 42 题</button>'+
      '<button class="btn ghost" onclick="startQuick(\'calc\',24,\'计算题专项\')">🧮 计算专项 24 题</button>'+
      '<button class="btn ghost" onclick="startQuick(\'ai\',51,\'AI 新技术专项\')">🤖 AI 新技术专项</button>'+
    '</div></div>';
  h+=subjectRoadmapCard();
  h+=desktopIndexCard();
  h+=coverageCard();
  h+='<div class="card"><h2>🎯 重点知识点掌握分析 <span class="muted">基于 2016—2025 真题频次 + 近 3 年权重 + 2026 考情</span></h2>';
  const max=f.topicRanking[0].score;
  f.topicRanking.forEach((r,i)=>{
    h+='<div class="rank-row"><div class="rank-num">'+(i+1)+'</div>'+
      '<div><div style="font-weight:600;font-size:13px">'+esc(r.topic)+' <span class="muted">历史 '+r.hist+' 题 · 近3年 '+r.recent+' 题 · 趋势系数 '+r.boost+'</span></div>'+
      '<div class="rank-bar"><i style="width:'+(r.score/max*100)+'%"></i></div>'+
      '<div class="muted" style="margin-top:3px">'+esc(r.advice)+'</div></div>'+
      '<div style="font-weight:700;color:var(--accent-text)">'+r.score+'</div>'+
      '<button class="btn ghost sm" onclick="startTopic(\''+esc(r.topic)+'\')">练专题</button></div>';
  });
  h+='</div>';
  const chmax=Math.max(...f.chapterRanking.map(x=>x.hist));
  h+='<div class="card"><h2>📈 教材 20 章真题分布 <span class="muted">点击任意章节即练</span></h2>';
  f.chapterRanking.forEach(c=>{
    h+='<div class="chart-row" onclick="startChapter('+c.chapterNo+')"><div>第'+c.chapterNo+'章 '+esc(c.chapter)+'</div>'+
      '<div class="chart-bar"><i style="width:'+(c.hist/chmax*100)+'%"></i></div><div class="muted">'+c.hist+' 题</div></div>';
  });
  h+='</div>';
  $('#main').innerHTML=h;
}
/* ---------- 备考顾问视角：按正式三科组织练习路径 ---------- */
function subjectRoadmapCard(){
  const n=s=>QS.filter(q=>q.examSubject===s).length;
  const d=p=>QS.filter(q=>q.source==='桌面题库·用户本地导出·'+p).length;
  const y=QS.filter(q=>q.source==='历年真题'&&q.examSubject==='综合知识').length;
  const et=(BANK.guides&&BANK.guides.essayTopics||[]).length;
  const cards=[
    ['综合知识','comprehensive','机考 75 题 · 45 分合格 · 与案例连考共 240 分钟',
      '先按教材 20 章刷客观题 → 桌面单选题专项巩固 → 75 题限时模考 → 错题回炉；含图题与计算题单独补短板。',
      'blue','全量 '+n('综合知识')+' 题 · 桌面单选 '+d('单选')+' 题 · 历年真题 '+y+' 题',
      [['进入综合知识练习','startSubject(\'综合知识\')','btn'],['桌面单选专项','startDesktop(\'单选\')','btn ghost'],['75 题限时模考','startExam()','btn ghost'],['按章节练','nav(\'practice\')','btn ghost']]],
    ['案例分析','case','连考内建议 90 分钟 · 45 分合格 · 材料题 + 分问作答',
      '先读「案例技巧」掌握模块三问采分法 → 练材料型/分问案例 → 对照参考答案自评 → 5 题限时演练，务必手写要点。',
      'green','全量 '+n('案例分析')+' 题 · 桌面案例 '+d('案例')+' 题',
      [['进入案例练习','startSubject(\'案例分析\')','btn'],['桌面案例专项','startDesktop(\'案例\')','btn ghost'],['案例限时 5 题','startQuickExam(\'案例分析\',5,90)','btn ghost'],['案例技巧','nav(\'guide\')','btn ghost']]],
    ['论文','essay','下午 120 分钟 · 2000–2500 字 · 45 分合格',
      '按高频论题先列 3–5 个理论过滤点 → 用在线草稿按模板手写摘要/项目背景/主体论述 → 对照真题与提纲自评。',
      'amber','全量 '+n('论文')+' 题 · 桌面论文 '+d('论文')+' 题 · 高频论题 '+et+' 个',
      [['进入论文练习','startSubject(\'论文\')','btn'],['桌面论文真题','startDesktop(\'论文\')','btn ghost'],['限时写 1 篇','startQuickExam(\'论文\',1,120)','btn ghost'],['论文模板与草稿','nav(\'guide\')','btn ghost']]]
  ];
  let h='<div class="card"><h2>🧭 软考高级三科备考路径 <span class="muted">按正式考试科目分科练习，不混卷</span></h2>'+
    '<div class="notice">三科须同一次全部达到 45 分，单科成绩不保留。建议先「分科打基础 → 专项突破 → 三科限时模考 → 错题回炉」，案例与论文必须自己动手写。</div>'+
    '<div class="subj-grid">';
  cards.forEach(([label,key,meta,advice,cls,count,acts])=>{
    h+='<div class="roadmap-card"><div><span class="tag '+cls+'">'+label+'</span></div>'+
      '<div class="muted" style="font-size:12px;margin-top:8px">'+esc(meta)+'</div>'+
      '<div style="font-size:12px;color:var(--accent-text);font-weight:600;margin-top:6px">'+esc(count)+'</div>'+
      '<div class="muted" style="font-size:12px;line-height:1.7;margin-top:8px">'+esc(advice)+'</div>'+
      '<div class="quick">'+acts.map(([t,fn,c])=>'<button class="'+c+' sm" onclick="'+fn+'">'+t+'</button>').join('')+'</div></div>';
  });
  return h+'</div></div>';
}
function desktopIndexCard(){
  const types=[['单选题','综合知识'],['完形类单选题','综合知识'],['[材料型]问答题','案例分析'],['问答题','案例分析'],['论文题','论文']];
  const cnt=t=>QS.filter(q=>q.originType===t).length;
  const total=types.reduce((a,[t])=>a+cnt(t),0);
  let h='<div class="card"><h2>🗂 桌面题库分科索引 <span class="muted">用户本地导出 '+total+' 题 · 按原始题型拆分，选择/案例/论文不再混在一起</span></h2>'+
    '<div class="chips">'+types.map(([t,sub])=>'<button class="chip" onclick="startOriginType(\''+esc(t).replace(/'/g,"\\'")+'\')"><b>'+esc(t)+'</b> · '+cnt(t)+' 题 <span class="tag">'+sub+'</span></button>').join('')+'</div>'+
    '<div class="muted" style="margin-top:8px">左侧筛选也支持「考试科目（三科）」「桌面原始题型」「来源（单选/案例/论文）」三级组合定位。</div></div>';
  return h;
}
function startOriginType(t){ F=blankF({originTypes:[t]}); setQueue(shuffle(QS.filter(matchQ).map(q=>q.id)),'桌面原始题型：'+t,'custom'); }
function startQuickExam(sub,count,duration){
  const ids=shuffle(QS.filter(q=>q.examSubject===sub)).slice(0,count).map(q=>q.id);
  if(!ids.length) return;
  exam={paperId:'subject-'+sub,name:sub+' · 限时演练（'+ids.length+' 题）',kind:sub==='综合知识'?'comprehensive':(sub==='案例分析'?'case':'essay'),
    ids,idx:0,ans:{},ratings:{},start:Date.now(),duration:duration*60,pass:sub==='综合知识'?45:0,submitted:false};
  view='exam'; render(); window.scrollTo({top:0});
}
function stat(n,l){ return '<div class="stat"><div class="num">'+n+'</div><div class="lbl">'+l+'</div></div>'; }
function cov(n,l){ return '<div class="cov-item"><div class="n">'+n+'</div><div class="l">'+esc(l)+'</div></div>'; }

/* ---------- 考期推演：首页提示行 + 倒计时 ---------- */
function examBar(){
  const EF=(BANK.guides||{}).examForecast;
  if(!EF) return '';
  return '<div class="exam-bar">'+
    '<div class="eb-ico">📅</div>'+
    '<div class="eb-main"><div class="eb-line">2027 上半年考期预计：<b>'+esc(EF.dateLabel)+'</b>　<a href="'+esc(EF.officialUrl)+'" target="_blank" rel="noopener noreferrer">官方主站 ↗</a></div>'+
    (EF.registrationForecast?'<div class="eb-line" style="margin-top:4px;font-size:12px">预计报名有效时间：<b>'+esc(EF.registrationForecast.label)+'</b>；'+esc(EF.registrationForecast.recommendedLabel)+'（以本省官方通知为准）</div>':'')+'</div>'+
    '<div class="eb-cd"><div class="eb-num" id="ebDays">—</div><div class="eb-unit">天后开考（预计）</div></div>'+
  '</div>';
}
function updateExamCountdown(){
  const EF=(BANK.guides||{}).examForecast, d=$('#ebDays');
  if(!EF||!d) return;
  let ms=new Date(EF.target).getTime()-Date.now();
  if(!isFinite(ms)) return;
  d.textContent = ms<=0 ? '—' : Math.floor(ms/86400000);
}

/* ---------- 覆盖度自查（基于内嵌题库实时统计） ---------- */
function coverageCard(){
  const total=QS.length, cnt=t=>QS.filter(q=>q.type===t).length;
  const comp=cnt('single')+cnt('multi')+cnt('fill')+cnt('calc');
  const an=QS.filter(q=>q.analysis&&q.analysis.trim()).length;
  const aiAn=QS.filter(q=>q.analysisSource).length;
  const mapped=QS.filter(q=>q.chapterNo>0).length;
  const kp=QS.filter(q=>q.kpIds&&q.kpIds.length).length;
  const chapters=new Set(QS.filter(q=>q.chapterNo>0).map(q=>q.chapterNo)).size;
  const years=new Set(QS.filter(q=>q.source==='历年真题').map(q=>q.year)).size;
  const pct=n=>Math.round(n/total*100);
  const seg=[['综合知识',comp,'var(--accent)'],['案例分析',cnt('case'),'var(--ok)'],['论文',cnt('essay'),'var(--warn)']];
  let h='<div class="card"><h2>🔍 题库覆盖度自查 <span class="muted">官方教程 20 章映射 + 当前内嵌题库实时统计</span></h2>';
  h+='<div class="cov-grid">'+
    cov(total,'可判分题目')+cov('6 类','题型（单选/多选/图填空/计算/案例/论文）')+
    cov(chapters+' / 20','教程第 2 版章节覆盖')+cov(years+' 场','真题考期（2016—2025）')+
    cov(pct(mapped)+'%','题目已锚定教材章节')+cov(pct(an-aiAn)+'%','原始解析（清洗稿/自编题自带）')+
    cov(aiAn+' 题','AI 辅助解析（需核实）')+cov(pct(kp)+'%','细粒度知识点 ID 关联')+
    cov((BANK.examPapers||[]).length+' 套','模拟与专项试卷')+'</div>';
  h+='<b style="font-size:13px">三科题量结构</b><div class="cov-bar">'+
    seg.map(([l,n,c])=>'<i style="width:'+(n/total*100)+'%;background:'+c+'" title="'+l+' '+n+' 题"></i>').join('')+'</div>'+
    '<div class="muted">'+seg.map(([l,n])=>l+' '+n+' 题（'+pct(n)+'%）').join(' · ')+'</div>';
  h+='<div class="notice"><b>结论（通用方法 + 本库实测，不保证通过）：</b>题量、题型、三科结构、2016—2025 共 '+years+' 个考期真题、教程 20 章映射、'+(BANK.examPapers||[]).length+' 套试卷与错题/报告/速记模块，足以支撑系统训练、限时模考与短板回补；按「模块三问 → 三科专项 → 冲刺日历」配合教材使用，可形成完整备考闭环。</div>';
  h+='<div class="notice warn"><b>必须配合教材与自己动手（缺口如实列出）：</b><br>'+
    '① 原清洗稿 '+aiAn+' 题无文字解析（2023—2025 回忆版真题为主），现已补 AI 辅助解析并逐题标注「📌 解析来源」；这是依据题干/选项/答案与同考点真题解析片段整理的辅助骨架，非官方解析，仍须回看教材，勿当作标准答案背诵；<br>'+
    '② 细粒度知识点 ID 关联仅 '+pct(kp)+'%，主要靠 16 个专题 + 章节 + 章节指南定位；下篇 12—19 章客观题少却是案例/论文高频，按「应试辅导 → 章节指南」补齐；<br>'+
    '③ 案例与论文必须自己动手写，本站只给题面、采分骨架与提纲，不代写全文；论文题多无文字解析，需按模板自评；<br>'+
    '④ 自编/据公开回忆版改编题均不等于官方原卷；'+PENDING_QS.length+' 道答案待核争议题已排除判分（见应试辅导）；<br>'+
    '⑤ 依据：官方《系统架构设计师教程》第 2 版 20 章体系、考试大纲第 2 版、2026 官方考务通告；2027 考期为推演值（需核实）。</div>';
  return h+'</div>';
}

/* ---------- 应试辅导：考期依据 + 答案待核真题 ---------- */
function forecastCard(){
  const EF=(BANK.guides||{}).examForecast;
  if(!EF) return '';
  let h='<div class="card"><h2>📅 2027 上半年考期推演依据 <span class="tag amber">非官方公布</span> <span class="muted">'+esc(EF.updated)+'</span></h2>';
  h+='<div class="notice"><b>预计：</b>'+esc(EF.dateLabel)+'；'+esc(EF.window)+'</div>';
  h+='<div class="notice"><b>科目频次：</b>'+esc(EF.subjectNote)+'</div>';
  h+='<h3>近 6 年上半年开考日期（官方年度安排 / 考务文件的公开转述）</h3>';
  h+='<table class="fc-table"><tr><th>年份</th><th>上半年日期</th><th>说明</th></tr>'+
    (EF.history||[]).map(x=>'<tr><td>'+esc(x.year)+'</td><td>'+esc(x.date)+'</td><td class="muted">'+esc(x.note)+'</td></tr>').join('')+'</table>';
  h+='<div class="guide-block"><h3>推演依据</h3><div class="gbody">'+fmt(EF.basis)+'</div></div>';
  h+='<div class="guide-block"><h3>报名与公告节奏</h3><div class="gbody">'+fmt(EF.registration)+'</div></div>';
  const RF=EF.registrationForecast;
  if(RF){
    h+='<div class="notice"><b>2027 上半年预计报名有效时间：</b>'+esc(RF.label)+'<br><b>操作建议：</b>'+esc(RF.recommendedLabel)+'。报名窗口按省设置、通常不设补报，缴费成功才算完成报名。</div>';
    h+='<table class="fc-table"><tr><th>地区</th><th>考期</th><th>公开通知中的报名窗口</th></tr>'+(RF.history||[]).map(x=>'<tr><td>'+esc(x.area)+'</td><td>'+esc(x.period)+'</td><td>'+esc(x.window)+'</td></tr>').join('')+'</table>';
    h+='<div class="guide-block"><h3>报名预估依据</h3><div class="gbody">'+fmt(RF.basis)+'</div></div>';
    h+='<div class="quick">'+(RF.sources||[]).map(x=>'<a class="btn ghost sm" href="'+esc(x.url)+'" target="_blank" rel="noopener noreferrer">↗ '+esc(x.label)+'</a>').join('')+'<a class="btn ghost sm" href="https://bm.ruankao.org.cn/" target="_blank" rel="noopener noreferrer">↗ 官方报名平台</a></div>';
  }
  h+='<div class="notice warn"><b>需核实：</b>'+esc(EF.caveat)+'</div>';
  h+='<div class="muted">'+esc(EF.officialNote)+'</div>';
  h+='<div class="quick"><a class="btn ghost sm" href="'+esc(EF.officialUrl)+'" target="_blank" rel="noopener noreferrer">↗ 中国计算机技术职业资格网</a></div></div>';
  return h;
}
function pendingCard(){
  if(!PENDING_QS.length) return '';
  let h='<div class="card"><h2>⚠️ 答案待核真题 <span class="muted">'+PENDING_QS.length+' 题 · 不参与判分 / 组卷 / 模拟考</span></h2>'+
    '<div class="notice warn">以下题目来自公开考生回忆版，原清洗稿标注「正确答案：待核」，核查记录显示题面或选项存在异文、多个选项均可判错。本站<b>不编造答案</b>，只保留题面供辨析考点方向；请勿据此背答案，结论以官方教程第 2 版与官方渠道核实。</div>';
  PENDING_QS.forEach(q=>{
    const stem=q.stem.replace(/^【共用题干[^】]*】\n/,'').split('\n').slice(0,2).join(' ');
    h+='<div class="pending-item"><b>'+esc(q.no||q.id)+'</b> <span class="tag">'+esc(q.year)+'</span> <span class="tag blue">'+esc(q.chapter||'章节待核')+'</span>'+
      '<div style="margin-top:4px">'+fmt(stem.slice(0,180))+'</div>'+
      '<div class="muted" style="margin-top:4px">选项：'+Object.keys(q.options||{}).sort().map(k=>k+'. '+esc(q.options[k]).slice(0,46)).join('　')+'</div></div>';
  });
  return h+'</div>';
}

/* ---------- filters ---------- */
function counts(key){ const c={}; QS.forEach(q=>{ const v=key==='year'?q.year:key==='chapterNo'?q.chapterNo:q[key]; (Array.isArray(v)?v:[v]).forEach(x=>{ if(x) c[x]=(c[x]||0)+1; }); }); return c; }
function renderFilters(){
  const ct=counts('type'), cs=counts('source'), cp=counts('topics'), cc=counts('chapterNo'), cy=counts('year');
  const csub=counts('subTopic'), csbj=counts('examSubject'), corig=counts('originType');
  let h='<div class="fgroup"><div class="ftitle">筛选条件 <a href="javascript:resetF()">清空</a></div><div id="fcount" class="muted"></div></div>';
  const group=(title,key,obj,fmtLabel)=>{
    let s='<div class="fgroup"><div class="ftitle">'+title+'</div>';
    Object.entries(obj).sort((a,b)=>b[1]-a[1]).slice(0,key==='chapterNo'?20:24).forEach(([k,v])=>{
      s+='<label class="fopt"><input type="checkbox" data-f="'+key+'" value="'+esc(k)+'" '+(F[key].includes(k)?'checked':'')+'><span>'+esc(fmtLabel?fmtLabel(k):k)+'</span><span>'+v+'</span></label>';
    });
    return s+'</div>';
  };
  h+=group('考试科目（三科）','subjects',Object.fromEntries(['综合知识','案例分析','论文'].filter(k=>csbj[k]).map(k=>[k,csbj[k]])));
  h+=group('题型','types',ct,k=>TYPE[k]||k);
  h+=group('桌面原始题型','originTypes',corig);
  h+=group('来源','sources',cs,k=>k.replace('桌面题库·用户本地导出·','桌面导出·'));
  h+=group('专题分类','topics',cp);
  h+=group('设计模式考法 / 易混辨析','subTopics',csub);
  h+=group('教材章节','chapters',cc,k=>'第'+k+'章 '+(BANK.chapters[k]||''));
  const yrs=Object.keys(cy).filter(y=>/^\d{4}/.test(y)).sort();
  h+=group('年份场次','years',Object.fromEntries(yrs.map(y=>[y,cy[y]])));
  h+='<div class="fgroup"><div class="ftitle">状态</div>'+
    chk('onlyWrong','仅错题',Object.keys(ST.answers).filter(i=>ST.answers[i]&&ST.answers[i].done&&!ST.answers[i].correct).length)+
    chk('onlyFav','仅收藏',myStats().fav)+
    chk('onlyUndone','仅未做过',QS.length-myStats().done)+
    chk('onlyAnalysis','仅含解析',BANK.stats.withAnalysis)+'</div>';
  h='<button type="button" class="f-toggle" onclick="this.parentNode.classList.toggle(\'open\')"><span>🔎 筛选条件</span><span class="f-toggle-meta"><span id="factive"></span><span class="fa-caret">▾</span></span></button><div class="f-body">'+h+'</div>';
  $('#filters').innerHTML=h;
  $('#filters').onchange=e=>{
    const t=e.target, k=t.dataset.f;
    if(k){ const v=t.value; F[k]=t.checked?[...F[k],v]:F[k].filter(x=>x!==v); }
    else if(t.dataset.flag){ F[t.dataset.flag]=t.checked; }
    mode='browse'; customTitle='筛选练习';
    applyFilter();
  };
  applyFilter();
}
function chk(flag,label,n){ return '<label class="fopt"><input type="checkbox" data-flag="'+flag+'" '+(F[flag]?'checked':'')+'><span>'+label+'</span><span>'+n+'</span></label>'; }
function resetF(){ F=blankF(); mode='browse'; customTitle='筛选练习'; renderFilters(); }
function matchQ(q){
  if(F.subjects.length&&!F.subjects.includes(q.examSubject)) return false;
  if(F.types.length&&!F.types.includes(q.type)) return false;
  if(F.originTypes.length&&!F.originTypes.includes(q.originType||'')) return false;
  if(F.sources.length&&!F.sources.includes(q.source)) return false;
  if(F.topics.length&&!q.topics.some(t=>F.topics.includes(t))) return false;
  if(F.subTopics.length&&!F.subTopics.includes(q.subTopic||'')) return false;
  if(F.chapters.length&&!F.chapters.includes(String(q.chapterNo))) return false;
  if(F.years.length&&!F.years.includes(q.year)) return false;
  if(F.onlyWrong&&!(ST.answers[q.id]&&ST.answers[q.id].done&&!ST.answers[q.id].correct)) return false;
  if(F.onlyFav&&!ST.fav[q.id]) return false;
  if(F.onlyUndone&&ST.answers[q.id]&&ST.answers[q.id].done) return false;
  if(F.onlyAnalysis&&!q.analysis) return false;
  const kw=($('#globalSearch').value||'').trim().toLowerCase();
  if(kw&&!(q.stem+' '+q.analysis+' '+(q.options?Object.values(q.options).join(' '):'')+' '+q.topics.join(' ')+' '+q.section).toLowerCase().includes(kw)) return false;
  return true;
}
function filtered(){ return QS.filter(matchQ); }
let F_SIG='';
function filterSig(){ return JSON.stringify(F)+'|'+($('#globalSearch').value||''); }
function applyFilter(){
  if(window._resuming||window._lockFilter) return;
  const list=filtered();
  if($('#fcount')) $('#fcount').textContent='当前命中 '+list.length+' 题';
  if($('#factive')){
    const n=['subjects','types','originTypes','sources','topics','subTopics','chapters','years'].reduce((a,k)=>a+F[k].length,0)+['onlyWrong','onlyFav','onlyUndone','onlyAnalysis'].filter(k=>F[k]).length;
    $('#factive').textContent=n?('已选 '+n+' 项'):'';
  }
  const sig=filterSig();
  if(view==='practice' && sig!==F_SIG){
    SYNC.remoteSessionNewer=false;
    F_SIG=sig; queue=list.map(q=>q.id); qi=0; draft={}; redoIds=new Set(); mode='browse'; customTitle='筛选练习';
    renderPractice();
  }
}

/* ---------- practice ---------- */
function setQueue(ids,title,m,isRedo){
  SYNC.remoteSessionNewer=false;
  queue=ids.filter(id=>QM[id]); qi=0; mode=m||'custom'; customTitle=title||'自定义练习'; draft={}; revealed={};
  redoIds=new Set(isRedo?queue:[]);
  F=blankF();
  F_SIG=filterSig();
  window._lockFilter=true; nav('practice'); window._lockFilter=false;
}
function startQuick(kind,n,title){
  let pool=QS;
  if(kind==='random') pool=QS.filter(q=>q.source==='历年真题');
  if(kind==='single') pool=QS.filter(q=>q.type==='single');
  if(kind==='multi') pool=QS.filter(q=>q.type==='multi');
  if(kind==='case') pool=QS.filter(q=>q.type==='case');
  if(kind==='essay') pool=QS.filter(q=>q.type==='essay');
  if(kind==='trend') pool=QS.filter(q=>q.source==='自编拓展·2026新趋势');
  if(kind==='fill') pool=QS.filter(q=>q.type==='fill');
  if(kind==='ai') pool=QS.filter(q=>q.source==='自编拓展·AI新技术');
  if(kind==='calc') pool=QS.filter(q=>q.type==='calc');
  if(kind==='pattern') pool=QS.filter(q=>q.topics.includes('设计模式与 UML'));
  if(kind==='pdf') pool=QS.filter(q=>q.source==='机构/本地资料补充');
  setQueue(shuffle(pool).slice(0,n).map(q=>q.id),title,'custom');
}
function startTopic(t){ F=blankF({topics:[t]}); setQueue(shuffle(QS.filter(matchQ).map(q=>q.id)),'专题：'+t,'custom'); }
function startPattern(name){
  const key=String(name).replace(/^[①②③④⑤⑥⑦⑧]\s*/,'');
  F=blankF({topics:['设计模式与 UML'],subTopics:[key]});
  setQueue(shuffle(QS.filter(matchQ).map(q=>q.id)),'设计模式考法：'+key,'custom');
}
function startChapter(c){ F=blankF({chapters:[String(c)]}); setQueue(shuffle(QS.filter(matchQ).map(q=>q.id)),'第'+c+'章 '+(BANK.chapters[c]||''),'custom'); }
function startSubject(s,title){
  F=blankF({subjects:[s]});
  setQueue(shuffle(QS.filter(matchQ).map(q=>q.id)),title||(s+' · 专项练习'),'custom');
}
function startDesktop(part,n){
  const src='桌面题库·用户本地导出·'+part;
  const pool=QS.filter(q=>q.source===src);
  const ids=(n&&n<pool.length)?shuffle(pool).slice(0,n).map(q=>q.id):pool.map(q=>q.id);
  setQueue(ids,'桌面题库·'+part+'（'+ids.length+' 题）','custom');
}
function startWrong(){ setQueue(shuffle(wrongIds()),'错题重做','custom',true); }

function renderPractice(){
  if(!queue.length){ $('#main').innerHTML='<div class="card empty">当前筛选下没有题目，请勾选左侧条件或点「清空」。</div>'; return; }
  const q=QM[queue[qi]];
  const doneIn=queue.filter(id=>ST.answers[id]&&ST.answers[id].done).length;
  const pct=Math.round((qi+1)/queue.length*100);
  const syncTag=(syncConfigured()&&syncLoggedIn())
    ?(SYNC.pending?'<span class="tag amber">☁ 进度待同步</span>':'<span class="tag green">☁ 进度已跨设备同步</span>')
    :'<span class="tag blue">💾 进度已存本机</span>';
  let h='<div class="card"><div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:center">'+
    '<div><b>'+esc(customTitle||'自由练习')+'</b> <span class="muted">第 '+(qi+1)+' / '+queue.length+' 题 · '+(redoIds.size?'待重做 '+redoIds.size+' 题':'本轮已答 '+doneIn+' 题')+'</span> '+
    (redoIds.size?'<span class="tag amber">🔒 重做模式 · 不显示上次答案</span>':'')+' '+syncTag+'</div>'+
    '<div style="display:flex;gap:6px"><button class="btn ghost sm" onclick="gotoQ(0)">↺ 回到第1题</button>'+
    '<button class="btn ghost sm" onclick="shuffleQueue()">🔀 打乱顺序</button>'+
    '<button class="btn ghost sm" onclick="printPaper()">🖨 打印本卷</button></div></div>'+
    '<div class="prog-line"><i style="width:'+pct+'%"></i></div>'+
    (SYNC.remoteSessionNewer&&ST.session&&ST.session.queue&&ST.session.queue.length
      ?'<div class="notice warn" style="margin:10px 0"><b>☁ 云端有更新的练习进度</b>：'+esc(ST.session.title||'未命名练习')+
       ' 第 '+((ST.session.qi||0)+1)+' / '+ST.session.queue.length+' 题'+
       '<div class="quick" style="margin-top:8px"><button class="btn sm" onclick="resumeSession()">接续云端进度</button>'+
       '<button class="btn ghost sm" onclick="keepLocalSession()">保留本机进度</button></div></div>':'')+
    renderQuestion(q)+qNav()+'</div>';
  $('#main').innerHTML=h;
}
function saveSession(){
  if(view!=='practice'||!queue.length||SYNC.remoteSessionNewer) return;
  const next={mode,title:customTitle,queue,qi,draft,redoIds:[...redoIds],
    filters:JSON.parse(JSON.stringify(F)),deviceId:ST.deviceId};
  const cur=ST.session||{};
  // 仅有实际变化时才刷新 updatedAt，避免页面重绘把旧断点误标为「本机最新」而覆盖另一台设备
  if(!cur.cleared && cur.mode===next.mode && cur.title===next.title && cur.qi===next.qi &&
     JSON.stringify(cur.queue)===JSON.stringify(next.queue) &&
     JSON.stringify(cur.draft)===JSON.stringify(next.draft) &&
     JSON.stringify(cur.redoIds)===JSON.stringify(next.redoIds) &&
     JSON.stringify(cur.filters)===JSON.stringify(next.filters)) return;
  ST.session=Object.assign(next,{updatedAt:Date.now()});
  save();
}
function applySessionToMemory(s){
  if(!s||!s.queue||!s.queue.length) return false;
  mode=s.mode||'browse'; customTitle=s.title||'上次练习';
  queue=s.queue.filter(id=>QM[id]); qi=Math.max(0,Math.min(s.qi||0,queue.length-1));
  draft=s.draft||{}; redoIds=new Set(s.redoIds||[]);
  F=blankF(s.filters||{});
  F_SIG=filterSig();
  return true;
}
function resumeSession(){
  const s=ST.session; if(!s||!s.queue||!s.queue.length){ alert('没有可恢复的练习进度'); return; }
  if(!applySessionToMemory(s)){ alert('保存的练习题目已不可用，请重新开始练习'); return; }
  SYNC.remoteSessionNewer=false;
  window._resuming=true; view='practice'; render(); window._resuming=false; window.scrollTo({top:0});
}
function keepLocalSession(){
  SYNC.remoteSessionNewer=false; view='practice'; saveSession(); render();
}
function clearSession(){
  ST.session={cleared:true,updatedAt:Date.now(),deviceId:ST.deviceId};
  queue=[]; qi=0; mode='browse'; customTitle=''; draft={}; redoIds=new Set();
  SYNC.remoteSessionNewer=false; view='home'; save(); render();
}
function qNav(){
  return '<div class="q-nav"><button class="btn ghost" '+(qi<=0?'disabled':'')+' onclick="gotoQ('+(qi-1)+')">← 上一题</button>'+
    '<form class="q-jump" onsubmit="event.preventDefault();jumpToInput()"><span class="muted">跳至第</span><input id="qJumpInput" type="number" min="1" max="'+queue.length+'" value="'+(qi+1)+'" inputmode="numeric" aria-label="跳转到第几题"><span class="muted">/ '+queue.length+' 题</span><button class="btn ghost sm" type="submit">跳转</button></form>'+
    '<button class="btn ghost" '+(qi>=queue.length-1?'disabled':'')+' onclick="gotoQ('+(qi+1)+')">下一题 →</button></div>'+
    '<div class="jump-grid">'+(queue.length<=120?queue.map((id,i)=>'<button class="jump '+(i===qi?'cur':(!redoIds.has(id)&&ST.answers[id]?(ST.answers[id].correct?'ok':'bad'):''))+'" title="'+(i+1)+'" onclick="gotoQ('+i+')">'+(i+1)+'</button>').join(''):'<span class="muted">本卷共 '+queue.length+' 题，可在上方输入题号跳转；小题库会显示题号格。</span>')+'</div>';
}
function jumpToInput(){
  const el=$('#qJumpInput'); if(!el) return;
  const n=Number(el.value);
  if(!Number.isInteger(n)||n<1||n>queue.length){ alert('请输入 1—'+queue.length+' 之间的整数题号'); el.focus(); el.select(); return; }
  gotoQ(n-1);
}
function jumpExamToInput(){
  const el=$('#examJumpInput'); if(!el||!exam) return;
  const n=Number(el.value);
  if(!Number.isInteger(n)||n<1||n>exam.ids.length){ alert('请输入 1—'+exam.ids.length+' 之间的整数题号'); el.focus(); el.select(); return; }
  exam.idx=n-1; render(); window.scrollTo({top:0});
}
function gotoQ(i){ qi=Math.max(0,Math.min(queue.length-1,i)); draft={}; render(); window.scrollTo({top:0}); }
function shuffleQueue(){ queue=shuffle(queue); qi=0; draft={}; render(); }
function qTags(q){
  const srcCls=q.source==='历年真题'?'blue':(q.source.includes('自编')?'amber':'');
  const subCls=q.examSubject==='论文'?'amber':(q.examSubject==='案例分析'?'green':'blue');
  return '<span class="tag '+subCls+'">'+esc(q.examSubject||'综合知识')+'</span><span class="tag blue">'+TYPE[q.type]+'</span>'+
    (q.originType?'<span class="tag">'+esc(q.originType)+'</span>':'')+
    '<span class="tag '+srcCls+'">'+esc(q.source.replace('桌面题库·用户本地导出·','桌面导出·'))+'</span>'+
    (q.year?'<span class="tag">'+esc(q.year)+'</span>':'')+
    (q.chapterNo?'<span class="tag click" onclick="startChapter('+q.chapterNo+')">'+esc(q.chapter)+'</span>':'')+
    (q.section&&q.section!=='章节待核'?'<span class="tag">'+esc(q.section)+'</span>':'')+
    q.topics.map(t=>'<span class="tag click" onclick="startTopic(\''+esc(t)+'\')">'+esc(t)+'</span>').join('')+
    q.kpIds.map(k=>'<span class="tag green">'+esc(k)+'</span>').join('')+
    (q.alt?'<span class="tag red">'+esc(q.alt)+'</span>':'');
}
function renderQuestion(q){
  const a=ST.answers[q.id], ans=a&&a.done&&!redoIds.has(q.id);
  const isObj=q.type==='single'||q.type==='multi', isFill=q.type==='fill';
  let h='<div class="q-head">'+qTags(q)+'<span class="muted" style="margin-left:auto">'+esc(q.no)+' · '+esc(q.id)+'</span></div>';
  let stemHtml=fmt(q.stem);
  if(q.blankNo){ const n=q.blankNo.replace(/[()（）]/g,''); stemHtml=stemHtml.replace(new RegExp('[（(]'+n+'[）)]','g'),'<mark class="blank-cur">$&</mark>'); }
  h+='<div class="q-stem">'+stemHtml+'</div>';
  if(q.blankNo) h+='<div class="blank-tip">📌 共用题干多空题：本组共 '+(q.groupBlanks||[]).length+' 空，当前只作答 <b>'+esc(q.blankNo)+'</b>，其余空由同组其他小题作答。</div>';
  if(isFill){
    h+=diagramHTML(q);
  } else if(isObj){
    const keys=Object.keys(q.options||{}).sort();
    const picked=draft[q.id]||[];
    h+='<div class="opts">'+keys.map(k=>{
      let cls='opt'+(picked.includes(k)?' sel':'')+(ans?' disabled':'');
      if(ans&&q.answer.includes(k)) cls+=' correct';
      if(ans&&picked.includes(k)&&!q.answer.includes(k)) cls+=' wrong';
      return '<div class="'+cls+'" '+(ans?'':'onclick="pick(\''+q.id+'\',\''+k+'\')"')+'><span class="k">'+k+'.</span><span>'+fmt(q.options[k])+'</span></div>';
    }).join('')+'</div>';
  } else {
    const val=(draft[q.id]&&draft[q.id][0])||'';
    const hn=subjHistory(q.id).length;
    h+='<textarea id="ta-'+q.id+'" placeholder="'+(q.type==='case'?'请写出你的分析要点（质量属性识别、架构战术、权衡理由…）':'请列出写作提纲与关键论点')+'" oninput="draft[\''+q.id+'\']=[this.value]">'+esc(val)+'</textarea>';
    h+='<div class="muted" id="subjSaveTip" style="margin-top:4px">💾 可反复修改并多次保存作答，每次都会单独留存历史'+(hn?'（已存 <b>'+hn+'</b> 次）':'')+'；准备好后点「查看参考答案」自评。</div>';
  }
  const isSubj=!isObj&&!isFill;
  h+='<div class="q-actions">';
  if(isSubj){
    h+='<button class="btn" onclick="saveSubjAnswer(\''+q.id+'\')">💾 保存作答</button>';
    h+='<button class="btn ghost" onclick="toggleSubjHistory(\''+q.id+'\')">🕘 作答历史 ('+subjHistory(q.id).length+')</button>';
    if(!ans) h+='<button class="btn ghost" onclick="revealQ(\''+q.id+'\')">查看参考答案</button>';
    else h+='<button class="btn ghost" onclick="unrevealQ(\''+q.id+'\')">↺ 重新作答</button>';
  } else if(!ans){
    h+='<button class="btn" onclick="submitQ(\''+q.id+'\')">提交答案</button>';
  }
  h+='<button class="btn ghost" onclick="toggleFav(\''+q.id+'\')">'+(ST.fav[q.id]?'★ 已收藏':'☆ 收藏')+'</button>';
  if(ans&&!isSubj) h+='<button class="btn ghost" onclick="resetQ(\''+q.id+'\')">↺ 重做本题</button>';
  if(ans&&isSubj){
    h+='<span class="muted">自评：</span>'+
      [['ok','掌握'],['mid','模糊'],['bad','未掌握']].map(([k,l])=>'<button class="btn ghost sm" onclick="rateQ(\''+q.id+'\',\''+k+'\')" '+(ST.rating[q.id]===k?'style="border-color:var(--accent);background:var(--accent-soft);color:var(--accent-text)"':'')+'>'+l+'</button>').join('');
  }
  h+='</div>';
  if(ans) h+=resultBlock(q,a);
  if(isSubj) h+=subjHistoryBlock(q);
  return h;
}
function saveSubjAnswer(id){
  const ta=document.getElementById('ta-'+id), val=ta?ta.value:'';
  draft[id]=[val];
  const ok=addSubjHistory(id,val,'练习',ST.rating[id]||'');
  render();
  const el=document.getElementById('subjSaveTip');
  if(el) el.textContent=ok?('✅ 已保存第 '+subjHistory(id).length+' 次作答 · '+new Date().toLocaleTimeString('zh-CN',{hour12:false})+'，可继续修改再次保存'):'⚠️ 作答内容为空，或与此前最近一次完全相同，未重复留档';
}
function toggleSubjHistory(id){ window._histOpen=window._histOpen||{}; window._histOpen[id]=!window._histOpen[id]; render(); }
function unrevealQ(id){ redoIds.delete(id); delete ST.answers[id]; delete draft[id]; save(); render(); }
function loadSubjHistory(id,ts){
  const rec=subjHistory(id).find(x=>x.ts===ts); if(!rec) return;
  draft[id]=[rec.text]; render();
  const ta=document.getElementById('ta-'+id); if(ta) ta.scrollIntoView({block:'center',behavior:'smooth'});
}
function histItemHTML(id,x,showRef){
  const selfTxt={'ok':'掌握','mid':'模糊','bad':'未掌握'}[x.self]||'';
  return '<div class="hist-item"><div class="hi-head"><b>#'+x.at+'</b>'+
    '<span class="tag">'+esc(x.source||'练习')+'</span><span class="tag">'+x.words+' 字</span>'+
    (selfTxt?'<span class="tag '+(x.self==='ok'?'green':(x.self==='bad'?'red':'amber'))+'">自评：'+selfTxt+'</span>':'')+
    '<button class="btn ghost sm" style="margin-left:auto" onclick="toggleHistFold(this)">展开/收起</button>'+
    '</div><div class="hi-body fold">'+esc(x.text)+'</div>'+
    '<div class="hi-acts"><button class="btn ghost sm" onclick="loadSubjHistory(\''+id+'\','+x.ts+')">↺ 载入此答案继续修改</button>'+
    '<button class="btn ghost sm" onclick="if(confirm(\'删除这条作答历史？\'))delSubjHistory(\''+id+'\','+x.ts+')">🗑 删除</button>'+
    (showRef?'<button class="btn ghost sm" onclick="toggleHistRef(this)">查看参考答案</button>':'')+'</div>'+
    (showRef?'<div class="hq-ref" style="display:none">'+fmt(QM[id].analysis||'暂无参考答案')+'</div>':'')+'</div>';
}
function toggleHistFold(btn){ const b=btn.parentElement.nextElementSibling; if(b) b.classList.toggle('fold'); }
function toggleHistRef(btn){ const b=btn.parentElement.nextElementSibling; if(b) b.style.display=b.style.display==='none'?'block':'none'; }
function subjHistoryBlock(q){
  const arr=subjHistory(q.id);
  if(!(window._histOpen&&window._histOpen[q.id])) return '';
  return '<div class="card" style="margin-top:14px;box-shadow:none"><h2>🕘 本题作答历史 <span class="muted">共 '+arr.length+' 次 · 按时间倒序</span></h2>'+
    (arr.length?arr.map(x=>histItemHTML(q.id,x,true)).join(''):'<div class="hist-empty">暂无保存记录，作答后点「💾 保存作答」即可留档。</div>')+'</div>';
}
function pick(id,k){
  const q=QM[id];
  if(q.type==='single'){ draft[id]=[k]; submitQ(id); }
  else { draft[id]=draft[id]||[]; const arr=draft[id]; const i=arr.indexOf(k); if(i>=0) arr.splice(i,1); else arr.push(k); render(); }
}
function diagramHTML(q){
  const a=ST.answers[q.id], ans=a&&a.done;
  const picked=ans?(a.choice?JSON.parse(a.choice):{}):(draft[q.id]||{});
  const d=q.diagram, slots=d.slots;
  const num=k=>({'1':'①','2':'②','3':'③','4':'④','5':'⑤','6':'⑥'}[k]||k);
  const nodeHTML=nd=>{
    if(typeof nd==='string') return '<div class="dg-box">'+fmt(nd)+'</div>';
    const k=nd.slot, sel=picked[k], ok=sel===slots[k].answer;
    let cls='dg-slot'+(ans?(ok?' ok':' bad'):'');
    const text=ans?(num(k)+' '+sel):(sel?num(k)+' '+sel:num(k)+' 点击下方选择');
    return '<button class="'+cls+'" '+(ans?'':'onclick="document.getElementById(\'sp-'+q.id+'-'+k+'\').scrollIntoView({block:\'center\',behavior:\'smooth\'})"')+'>'+esc(text)+'</button>';
  };
  const ar='<div class="dg-arrow">↓</div>';
  let body='';
  if(d.layout==='layers') body=d.nodes.map((nd,i)=>nodeHTML(nd)+(i<d.nodes.length-1?ar:'')).join('');
  else if(d.layout==='flow'||d.layout==='parts') body=d.nodes.map((nd,i)=>nodeHTML(nd)+(i<d.nodes.length-1?'<div class="dg-arrow">→</div>':'')).join('');
  else body=d.nodes.map(nodeHTML).join('');
  let h='<div class="dg"><div class="dg-title">'+esc(d.title)+'</div><div class="dg-'+d.layout+'">'+body+'</div><div class="slot-picker">';
  for(const k of Object.keys(slots).sort((a,b)=>a-b)){
    const s=slots[k];
    h+='<div class="sp-row" id="sp-'+q.id+'-'+k+'"><b>'+num(k)+'</b>';
    for(let ci=0;ci<s.choices.length;ci++){
      const c=s.choices[ci];
      let cls='chip'+(picked[k]===c?' on':'');
      if(ans){ if(c===s.answer) cls='chip ok'; else if(picked[k]===c) cls='chip bad'; }
      h+='<button class="'+cls+'" '+(ans?'':'onclick="pickSlotIdx(\''+q.id+'\',\''+k+'\','+ci+')"')+'>'+esc(c)+'</button>';
    }
    h+='</div>';
  }
  return h+'</div></div>';
}
function pickSlotIdx(id,k,ci){ draft[id]=draft[id]||{}; draft[id][k]=QM[id].diagram.slots[k].choices[ci]; render(); }
function submitQ(id){
  const q=QM[id], redo=redoIds.has(id);
  if(q.type==='fill'){
    const picked=draft[id]||{}, slots=q.diagram.slots, keys=Object.keys(slots);
    if(!keys.every(k=>picked[k])) return;
    const score=keys.filter(k=>picked[k]===slots[k].answer).length;
    ST.answers[id]={done:true,correct:score===keys.length,score,total:keys.length,choice:JSON.stringify(picked),times:((ST.answers[id]&&ST.answers[id].times)||0)+1,lastAt:Date.now()};
    if(redo){ redoIds.delete(id); if(ST.answers[id].correct&&ST.mastered) delete ST.mastered[id]; }
    save(); render(); return;
  }
  const picked=(draft[id]||[]).slice().sort().join('');
  if(!picked) return;
  const ok=picked===q.answer.split('').sort().join('');
  ST.answers[id]={done:true,correct:ok,choice:picked,times:((ST.answers[id]&&ST.answers[id].times)||0)+1,lastAt:Date.now()};
  if(redo){ redoIds.delete(id); if(ok&&ST.mastered) delete ST.mastered[id]; }
  save(); render();
}
function revealQ(id){
  const ta=document.getElementById('ta-'+id), redo=redoIds.has(id), val=ta?ta.value:'';
  if(val.trim()) addSubjHistory(id,val,'练习',ST.rating[id]||'');
  ST.answers[id]={done:true,correct:false,choice:val,times:((ST.answers[id]&&ST.answers[id].times)||0)+1,lastAt:Date.now(),self:1};
  if(redo) redoIds.delete(id);
  HIST_DIRTY=true; save(); render();
}
function resetQ(id){ redoIds.add(id); delete draft[id]; render(); }
function rateQ(id,v){
  ST.rating[id]=v;
  const arr=subjHistory(id);
  if(arr.length) arr[0].self=v;
  HIST_DIRTY=true; save(); render();
}
function toggleFav(id){ ST.fav[id]=!ST.fav[id]; save(); render(); }
function resultBlock(q,a){
  let h='<div class="result '+(a.correct?'ok':'bad')+'"><h4>'+(a.correct?'✅ 回答正确':'❌ 回答错误')+(a.times>1?' · 累计作答 '+a.times+' 次':'')+'</h4>';
  if(q.type==='single'||q.type==='multi') h+='<div>你的答案：<b>'+(a.choice||'未作答')+'</b>　正确答案：<b>'+esc(q.answer)+'</b></div>';
  else if(q.type==='fill'){
    const picked=a.choice?JSON.parse(a.choice):{}, slots=q.diagram.slots, keys=Object.keys(slots).sort((x,y)=>x-y);
    const num=k=>({'1':'①','2':'②','3':'③','4':'④','5':'⑤','6':'⑥'}[k]||k);
    h+='<div>填对 <b>'+(a.score||0)+' / '+(a.total||keys.length)+'</b> 空</div>';
    keys.forEach(k=>{ const ok=picked[k]===slots[k].answer;
      h+='<div style="margin-top:3px">'+(ok?'✅':'❌')+' '+num(k)+' 你的答案：'+esc(picked[k]||'未填')+(ok?'':'　正确答案：<b>'+esc(slots[k].answer)+'</b>')+'</div>'; });
  }
  else h+='<div>已显示参考答案，请对照自评。</div>';
  h+='</div>';
  if(q.analysisSource) h+='<div class="notice warn" style="margin:10px 0 0;padding:8px 12px;font-size:12px">📌 解析来源：'+esc(q.analysisSource)+'</div>';
  if(q.analysis) h+='<div class="analysis"><b>解析 / 参考答案：</b><br>'+fmt(q.analysis)+'</div>';
  if(!q.analysis) h+='<div class="result info">本题来源未提供文字解析，可结合上方关联章节与专题回顾教材对应知识点。</div>';
  h+='<div class="muted" style="margin-top:8px">来源标注：'+esc(q.verified)+' · '+esc(q.origin)+(q.exam?' · '+esc(q.exam):'')+'</div>';
  return h;
}

/* ---------- guide: case skills & essay template ---------- */
function analysisSourceCard(){
  const n=QS.filter(q=>q.analysisSource).length;
  if(!n) return '';
  return '<div class="card"><h2>📌 解析来源与可信度分层 <span class="muted">做题时解析上方有「📌 解析来源」提示</span></h2>'+
    '<div class="notice"><b>① 清洗交叉校对版真题解析（2016—2022 为主）：</b>来自公开真题解析的清洗稿并交叉校对，非官方原卷，结论以官方教程第 2 版为准。</div>'+
    '<div class="notice"><b>② 自编题解析：</b>依据官方教程第 2 版考点与 2026 考情自行编写，题目来源已标注「自编拓展（非真题）」。</div>'+
    '<div class="notice warn"><b>③ AI 辅助解析（'+n+' 题）：</b>2023—2025 回忆版真题及部分早期真题原稿无解析，由 AI 依据本题题干 / 选项 / 答案、官方教程章节映射与本库同考点真题解析片段，整理成「考点定位 → 本题判据 → 选项对照 → 同考点参考解析 → 回补锚点 → 需核实」骨架；<b>不编造标准答案与技术结论</b>，非官方解析、非真题原解析，需核实。论文题为写作骨架，不代写全文。</div>'+
    '<div class="muted">使用原则：先闭卷作答 → 看判据与选项对照 → 按回补锚点回看教材章节 → 错题按三问法四件套归因。解析只是辅助，结论性知识一律以官方教程与大纲为准。</div></div>';
}
function renderGuide(){
  const G=BANK.guides||{}, PG=BANK.patternGuide||{};
  let h=forecastCard()+pendingCard()+analysisSourceCard();
  if(G.freeResources){
    const FR=G.freeResources;
    h+='<div class="card"><h2>'+esc(FR.title)+'</h2><div class="muted" style="margin-bottom:12px">'+esc(FR.subtitle)+'</div>';
    (FR.sections||[]).forEach(s=>{ h+='<div class="guide-block"><h3>'+esc(s.h)+'</h3><div class="gbody">'+fmt(s.body)+'</div></div>'; });
    h+='<div class="quick"><button class="btn ghost sm" onclick="nav(\'materials\')">📚 速记与导图</button>'+
       '<button class="btn ghost sm" onclick="startQuick(\'fill\',42,\'图填空 / 精细考点\')">🖼 刷图填空</button>'+
       '<button class="btn ghost sm" onclick="startQuick(\'case\',25,\'案例分析专项\')">✍️ 刷案例题</button></div>';
    if(FR.resources&&FR.resources.length){
      h+='<h3 style="margin-top:18px">🔗 公开免费资源清单（'+FR.resources.length+' 项）</h3>';
      FR.resources.forEach(r=>{
        h+='<div class="topic-card"><h4>'+esc(r.name)+' <span class="tag blue">'+esc(r.kind)+'</span> <span class="tag green">'+esc(r.free)+'</span></h4>'+
          '<div class="k"><b>覆盖：</b>'+esc(r.covers)+'</div>'+
          '<div class="a"><b>说明：</b>'+esc(r.note)+'</div>'+
          '<div class="quick"><a class="btn ghost sm" href="'+esc(r.url)+'" target="_blank" rel="noopener noreferrer">↗ 打开公开页面</a></div></div>';
      });
    }
    h+='</div>';
  }
  if(PG.categories){
    h+='<div class="card"><h2>🧩 '+esc(PG.title)+'</h2><div class="muted" style="margin-bottom:12px">'+esc(PG.subtitle)+'</div>';
    PG.categories.forEach(c=>{
      h+='<div class="topic-card"><h4>'+esc(c.name)+'</h4><div class="k">'+esc(c.desc)+'</div><div class="a"><b>得分口诀：</b>'+esc(c.tip)+'</div>'+
        '<div class="quick"><button class="btn ghost sm" onclick="startPattern(\''+esc(c.name).replace(/'/g,'')+'\')">只练此类考法</button></div></div>';
    });
    h+='<div class="quick"><button class="btn" onclick="startQuick(\'pattern\',45,\'设计模式 8 类考法\')">🧩 刷设计模式全专项</button>'+
      '<button class="btn ghost" onclick="startTopic(\'设计模式与 UML\')">📚 练 UML / 设计模式全部题</button></div></div>';
  }
  if(G.caseSkills){
    h+='<div class="card"><h2>📋 '+esc(G.caseSkills.title)+'</h2><div class="muted" style="margin-bottom:12px">'+esc(G.caseSkills.subtitle)+'</div>';
    G.caseSkills.sections.forEach(s=>{ h+='<div class="guide-block"><h3>'+esc(s.h)+'</h3><div class="gbody">'+fmt(s.body)+'</div></div>'; });
    h+='<div class="quick"><button class="btn" onclick="startQuick(\'case\',25,\'案例分析专项\')">✍️ 刷案例题</button>'+
       '<button class="btn ghost" onclick="startQuick(\'fill\',42,\'图填空 / 精细考点\')">🖼 刷图填空</button></div></div>';
  }
  if(G.essayTemplate){
    h+='<div class="card"><h2>📝 '+esc(G.essayTemplate.title)+'</h2><div class="muted" style="margin-bottom:12px">'+esc(G.essayTemplate.subtitle)+'</div>';
    G.essayTemplate.sections.forEach(s=>{ h+='<div class="guide-block"><h3>'+esc(s.h)+'</h3><div class="gbody">'+fmt(s.body)+'</div></div>'; });
    h+='</div>';
  }
  // 论文在线写作草稿
  const topics=(G.essayTopics||[]).map(x=>x.topic);
  ST.essayDrafts=ST.essayDrafts||{};
  const cur=window._essayTopic||topics[0]||'';
  const d=ST.essayDrafts[cur]||{};
  h+='<div class="card"><h2>✍️ 论文在线写作草稿 <span class="muted">按模板分段写作，自动保存到本机</span></h2>';
  h+='<div class="opts-line"><label>选择论题 <select id="essayTopicSel" onchange="window._essayTopic=this.value;renderGuide()">'+
    topics.map(t=>'<option '+(t===cur?'selected':'')+'>'+esc(t)+'</option>').join('')+'</select></label>'+
    '<span class="tag blue" id="essayWords">'+wordCount(d)+' 字</span>'+
    '<button class="btn sm" onclick="copyEssay()">📋 复制全文</button></div>';
  [['summary','① 摘要 / 概要（项目+职责+方案+量化效果）'],['background','② 项目背景与本人职责'],
   ['theory','③ 理论知识点过滤（列出 3–5 个及各自的项目决策落点）'],['body','④ 主体论述（方案设计 + 关键决策权衡 + 落地问题与效果）'],['ending','⑤ 结尾（总结 + 不足与演进）']].forEach(([k,label])=>{
    h+='<div class="ed-field"><label>'+label+'</label><textarea data-ef="'+k+'" placeholder="在此撰写…" oninput="saveDraft(\''+esc(cur).replace(/'/g,"")+'\',\''+k+'\',this.value)">'+esc(d[k]||'')+'</textarea></div>';
  });
  h+='</div>';
  if(G.essayTopics&&G.essayTopics.length){
    h+='<div class="card"><h2>🗂 高频论文论题 · 理论过滤与提纲库 <span class="muted">'+G.essayTopics.length+' 个论题</span></h2>';
    G.essayTopics.forEach(t=>{
      const related=QS.filter(q=>q.type==='essay'&&q.stem.includes(t.topic.replace(/^论/,'').slice(0,4)));
      h+='<div class="topic-card"><h4>'+esc(t.topic)+' <span class="tag">第'+t.chapter+'章</span></h4>'+
        '<div class="k"><b>理论过滤：</b>'+esc(t.keys)+'</div>'+
        '<div class="a"><b>切入角度：</b>'+esc(t.angle)+'</div>'+
        '<div class="quick"><button class="btn ghost sm" onclick="window._essayTopic='+JSON.stringify(t.topic).replace(/"/g,'&quot;')+';renderGuide();window.scrollTo({top:220,behavior:\'smooth\'})">✍️ 用此论题写草稿</button>'+
        (related.length?'<button class="btn ghost sm" onclick="setQueue(['+JSON.stringify(related.map(q=>q.id)).replace(/"/g,'&quot;')+'],\''+esc(t.topic)+'\',\'custom\')">📖 练相关真题（'+related.length+'）</button>':'')+'</div></div>';
    });
    h+='</div>';
  }
  $('#main').innerHTML=h;
}
function wordCount(d){ return Object.values(d||{}).join('').replace(/\s/g,'').length; }
function saveDraft(topic,k,v){ ST.essayDrafts=ST.essayDrafts||{}; ST.essayDrafts[topic]=ST.essayDrafts[topic]||{}; ST.essayDrafts[topic][k]=v; save(); const w=document.getElementById('essayWords'); if(w) w.textContent=wordCount(ST.essayDrafts[topic])+' 字'; }
function copyEssay(){ const t=window._essayTopic||'', d=(ST.essayDrafts||{})[t]||{};
  const txt='【'+t+'】\n'+['summary','background','theory','body','ending'].map(k=>d[k]||'').join('\n\n');
  if(navigator.clipboard) navigator.clipboard.writeText(txt).then(()=>alert('已复制论文全文到剪贴板'));
  else alert('请把各段内容手动复制');
}

/* ---------- builder: 按考试三科组卷 ---------- */
const SUBJECTS={
  comprehensive:{label:'综合知识',types:['single','multi','fill','calc'],count:75,duration:120,pass:45,desc:'机考连考首科 · 官方最长 150 / 最短 120 分钟；75 题 / 45 分合格，本模考默认 120 分钟'},
  case:{label:'案例分析',types:['case'],count:5,duration:90,pass:0,desc:'与综合知识连考（合计 240 分钟，不单独计时）；90 分钟为练习建议分配，分问作答自评'},
  essay:{label:'论文',types:['essay'],count:1,duration:120,pass:0,desc:'下午科目 · 官方 120 分钟且不得提前交卷；2000–2500 字，真实项目 + 理论过滤 + 权衡 + 量化效果'}
};
const DESK_SOURCES=['桌面题库·用户本地导出·单选','桌面题库·用户本地导出·案例','桌面题库·用户本地导出·论文'];
let B={subject:'comprehensive',types:[...SUBJECTS.comprehensive.types],sources:['历年真题','自编拓展·2026新趋势','自编拓展·AI新技术','自编拓展·精细考点','自编拓展·计算与薄弱章节','自编拓展·设计模式','机构/本地资料补充','自编拓展·目录补缺','本地模拟卷·希赛摸底','本地案例模拟题','本地练习','公开免费资源整理·自编',...DESK_SOURCES],topics:[],subTopics:[],chapters:[],years:[],count:75,duration:120,onlyUndone:true,onlyAnalysis:false};
try{ const sb=JSON.parse(localStorage.getItem('rk_bank_builder')||'null'); if(sb&&SUBJECTS[sb.subject]) { B=Object.assign(B,sb); [...DESK_SOURCES,'自编拓展·设计模式','机构/本地资料补充','自编拓展·目录补缺','本地模拟卷·希赛摸底','本地案例模拟题','公开免费资源整理·自编'].forEach(x=>{ if(!B.sources.includes(x)) B.sources.push(x); }); } }catch(e){}
function saveB(){ try{ localStorage.setItem('rk_bank_builder',JSON.stringify(B)); }catch(e){} }
function setSubject(k){
  const s=SUBJECTS[k];
  B.subject=k; B.types=[...s.types]; B.count=s.count; B.duration=s.duration; saveB(); renderBuilder();
}
function renderBuilder(){
  const sub=SUBJECTS[B.subject], pool=poolBuilder();
  const countOpts=B.subject==='comprehensive'?[10,20,30,50,75]:B.subject==='case'?[1,2,3,5,10]:[1,2,3,5,10];
  let h='<div class="card"><h2>🎯 自由组卷 <span class="muted">先按系统架构设计师三科定卷，再按专题 / 章节 / 来源精细抽题</span></h2>';
  h+='<div class="subj-grid">'+Object.entries(SUBJECTS).map(([k,v])=>
    '<div class="subj-card '+(B.subject===k?'on':'')+'" onclick="setSubject(\''+k+'\')"><b>'+(B.subject===k?'✓ ':'')+esc(v.label)+'</b><span>'+esc(v.desc)+'</span></div>').join('')+'</div>';
  h+='<div class="builder-grid">'+
    '<div><div class="ftitle">本科目题型（按考试形态预设）</div><div class="chips">'+sub.types.map(k=>'<span class="chip on">'+TYPE[k]+'</span>').join('')+'</div></div>'+
    '<div><div class="ftitle">来源（可多选）</div><div class="chips">'+[['历年真题','历年真题'],['桌面题库·用户本地导出·单选','桌面单选'],['桌面题库·用户本地导出·案例','桌面案例'],['桌面题库·用户本地导出·论文','桌面论文'],['本地练习','本地练习'],['自编拓展·2026新趋势','2026自编'],['自编拓展·AI新技术','AI新技术'],['自编拓展·精细考点','图填空'],['自编拓展·计算与薄弱章节','计算/薄弱'],['自编拓展·设计模式','设计模式'],['机构/本地资料补充','机构/PDF易混'],['自编拓展·目录补缺','目录补缺'],['本地模拟卷·希赛摸底','本地模拟卷'],['本地案例模拟题','本地案例'],['公开免费资源整理·自编','公开资源整理']].map(([k,v])=>chip('B.sources',k,v,B.sources.includes(k))).join('')+'</div></div>'+
    '<div><div class="ftitle">专题（不选=全部）</div><div class="chips">'+BANK.topics.map(t=>chip('B.topics',t,t,B.topics.includes(t))).join('')+'</div></div>'+
    '<div><div class="ftitle">教材章节（不选=全部）</div><div class="chips">'+Object.entries(BANK.chapters).map(([k,v])=>chip('B.chapters',k,'第'+k+'章',B.chapters.includes(k))).join('')+'</div></div>'+
    '</div>';
  h+='<div class="opts-line"><label>抽题数量 <select id="bCount">'+countOpts.map(n=>'<option '+(B.count===n?'selected':'')+'>'+n+'</option>').join('')+'</select></label>'+
    '<label>限时 <input id="bDur" type="number" min="10" max="240" value="'+B.duration+'" style="width:70px;border:1px solid var(--border);background:var(--surface-2);border-radius:7px;padding:5px 8px"> 分钟</label>'+
    '<label><input type="checkbox" id="bUndone" '+(B.onlyUndone?'checked':'')+'> 仅抽未做过的题</label>'+
    '<label><input type="checkbox" id="bAnalysis" '+(B.onlyAnalysis?'checked':'')+'> 仅抽含解析的题</label>'+
    '<span class="tag blue">当前符合条件 '+pool.length+' 题 · 将抽 '+Math.min(B.count,pool.length)+' 题</span></div>';
  h+='<div class="quick">'+
    '<button class="btn" onclick="genPaper()" '+(pool.length?'':'disabled')+'>🚀 生成练习卷</button>'+
    '<button class="btn ghost" onclick="genExamPaper()" '+(pool.length?'':'disabled')+'>⏱ 限时模考（'+B.duration+' 分钟）</button>'+
    '<button class="btn ghost" onclick="savePaper()" '+(pool.length?'':'disabled')+'>💾 保存组卷方案</button>'+
    '<button class="btn ghost" onclick="printIds(\''+encodeURIComponent(shuffle(pool).slice(0,B.count).map(q=>q.id).join(','))+'\')">🖨 打印空白处卷</button>'+
    '</div></div>';
  h+='<div class="card"><h2>📁 已保存的组卷方案</h2>'+(ST.papers.length?ST.papers.map((p,i)=>'<div class="saved-paper"><div><b>'+esc(p.name)+'</b> <span class="muted">'+(p.subject?'['+esc(p.subject)+'] ':'')+p.ids.length+' 题 · '+esc(p.created)+'</span></div><div><button class="btn ghost sm" onclick="startSaved('+i+')">开始练习</button> <button class="btn ghost sm" onclick="delPaper('+i+')">删除</button></div></div>').join(''):'<div class="muted">暂无保存方案。设置筛选条件后点「保存组卷方案」即可复用。</div>')+'</div>';
  $('#main').innerHTML=h;
  $('#bCount').onchange=e=>{B.count=+e.target.value;saveB();renderBuilder();};
  $('#bDur').onchange=e=>{B.duration=Math.max(10,Math.min(240,+e.target.value||120));saveB();};
  $('#bUndone').onchange=e=>{B.onlyUndone=e.target.checked;saveB();renderBuilder();};
  $('#bAnalysis').onchange=e=>{B.onlyAnalysis=e.target.checked;saveB();renderBuilder();};
}
function chip(arrIdx,val,label,on){
  return '<button class="chip '+(on?'on':'')+'" onclick="toggleChips(\''+arrIdx+'\',\''+esc(val).replace(/'/g,"\\'")+'\')">'+esc(label)+'</button>';
}
function toggleChips(arrIdx,val){ const a=arrIdx==='B.types'?B.types:arrIdx==='B.sources'?B.sources:arrIdx==='B.topics'?B.topics:arrIdx==='B.chapters'?B.chapters:B.years; const i=a.indexOf(val); i>=0?a.splice(i,1):a.push(val); saveB(); renderBuilder(); }
function poolBuilder(){ return QS.filter(q=>B.types.includes(q.type)&&B.sources.includes(q.source)&&(!B.topics.length||q.topics.some(t=>B.topics.includes(t)))&&(!B.chapters.length||B.chapters.includes(String(q.chapterNo)))&&(!B.years.length||B.years.includes(q.year))&&(!B.onlyUndone||!(ST.answers[q.id]&&ST.answers[q.id].done))&&(!B.onlyAnalysis||q.analysis)); }
function genPaper(){ const ids=shuffle(poolBuilder()).slice(0,B.count).map(q=>q.id); setQueue(ids,SUBJECTS[B.subject].label+' · 自组卷（'+ids.length+' 题）','custom'); }
function genExamPaper(){ const ids=shuffle(poolBuilder()).slice(0,B.count).map(q=>q.id); if(!ids.length) return;
  exam={paperId:'custom',name:SUBJECTS[B.subject].label+' · 自组限时卷（'+ids.length+' 题）',kind:B.subject,ids,idx:0,ans:{},ratings:{},start:Date.now(),duration:B.duration*60,pass:SUBJECTS[B.subject].pass,submitted:false};
  view='exam'; render(); window.scrollTo({top:0});
}
function savePaper(){ const ids=shuffle(poolBuilder()).slice(0,B.count).map(q=>q.id); const name=prompt('给这套试卷起个名字：',SUBJECTS[B.subject].label+' 自组卷 '+new Date().toLocaleDateString()); if(!name) return; ST.papers.unshift({name,subject:SUBJECTS[B.subject].label,ids,created:new Date().toLocaleString()}); save(); renderBuilder(); }
function startSaved(i){ const p=ST.papers[i]; if(p) setQueue(p.ids,p.name,'custom'); }
function delPaper(i){ ST.papers.splice(i,1); save(); renderBuilder(); }

/* ---------- wrong / fav list ---------- */
function renderList(kind){
  let ids=Object.keys(ST.answers).filter(i=>ST.answers[i]&&ST.answers[i].done&&(kind==='wrong'?!ST.answers[i].correct:true));
  if(kind==='fav') ids=Object.keys(ST.fav).filter(i=>ST.fav[i]);
  ids=ids.filter(id=>QM[id]&&matchQ(QM[id]));
  let h='<div class="card"><h2>'+(kind==='wrong'?'❌ 错题本':'⭐ 收藏题')+' <span class="muted">'+ids.length+' 题</span></h2>';
  if(kind==='wrong'&&ids.length) h+='<button class="btn" onclick="startWrong()">🔁 重做全部错题</button> ';
  if(!ids.length) h+='<div class="empty">暂无记录，去刷题吧。</div>';
  else h+='<div style="margin-top:12px">'+ids.map((id,i)=>{
    const q=QM[id], a=ST.answers[id];
    return '<div style="border-bottom:1px solid var(--border);padding:10px 0"><div class="q-head">'+(i+1)+'. '+qTags(q)+
      '<button class="btn ghost sm" style="margin-left:auto" onclick="setQueue([\''+id+'\'],\''+(kind==='wrong'?'错题重做':'收藏练习')+'\',\'custom\','+(kind==='wrong'?'true':'false')+')">练习</button></div>'+
      '<div style="font-size:13px">'+fmt(q.stem.slice(0,260))+(q.stem.length>260?'…':'')+'</div>'+
      (a?'<div class="muted">答错 '+(a.times||1)+' 次 · 你的答案 '+(a.choice||'主观题')+'</div>':'')+'</div>';
  }).join('')+'</div>';
  h+='</div>';
  $('#main').innerHTML=h;
}

/* ---------- exam center ---------- */
function startExam(paperId){
  const p=(BANK.examPapers||[]).find(x=>x.id===paperId);
  let ids,name,duration,pass,kind;
  if(p){ ids=[...p.ids]; name=p.name; duration=p.duration; pass=p.pass; kind=p.kind; }
  else { ids=shuffle(QS.filter(q=>q.type==='single'&&q.source==='历年真题')).slice(0,75).map(q=>q.id);
         name='自由全真模拟 · 综合知识 75 题'; duration=120; pass=45; kind='comprehensive'; }
  exam={paperId:p?p.id:'free',name,kind,ids,idx:0,ans:{},ratings:{},start:Date.now(),duration:duration*60,pass,submitted:false};
  view='exam'; render(); window.scrollTo({top:0});
}
function startWrongExam(){
  const ids=shuffle(wrongIds()).slice(0,75);
  if(!ids.length){ alert('暂无错题，先完成一套模拟卷或专题练习吧'); return; }
  exam={paperId:'wrong',name:'错题回炉卷（'+ids.length+' 题）',kind:'wrong',ids,idx:0,ans:{},ratings:{},start:Date.now(),duration:Math.max(20,Math.round(ids.length*1.2))*60,pass:0,submitted:false};
  view='exam'; render(); window.scrollTo({top:0});
}
function examCenterHTML(){
  let h='<div class="card"><h2>⏱ 模拟考试中心 <span class="muted">出卷评审团命题 · '+BANK.examPapers.length+' 套模拟卷 + 自由全真模拟 + 错题回炉卷</span></h2>'+
    '<div class="notice">'+esc(BANK.committeeNote)+'</div>'+
    '<div class="guide-block"><h3>⚠️ 先对齐官方机考规则（2026 年官方批次安排通告）</h3><div class="gbody">'+
      '全部机考、科目连考、分批次实施，<b>第一科节余时长可供第二科使用</b>；高级资格综合知识 + 案例分析连考共 <b>240 分钟</b>（综合知识最长 150 / 最短 120 分钟，交卷后可选择离场或继续作答案例，结束前 60 分钟方可交卷）；论文 <b>120 分钟且不得提前交卷</b>，需键盘录入。三科满分均 75 分、各 45 分合格，须同一次全部达标，单科成绩不保留。'+
      '<br>本模块倒计时为<b>练习设定</b>：综合知识默认 120 分钟（官方最短作答时长），案例 90 分钟是连考内的建议分配，可在「自由组卷」里调限时。规则详情与来源见「🎓 应试辅导 → 公开免费资源导航」。'+
      '</div></div>'+
    '<div class="quick"><button class="btn" onclick="startExam()">🎲 自由全真模拟（75 题 / 120 分钟）</button>'+
    '<button class="btn ghost" onclick="startWrongExam()">🔥 错题回炉卷（'+wrongIds().length+' 题）</button>'+
    '<button class="btn ghost" onclick="nav(\'report\')">📈 学习报告与薄弱诊断</button>'+
    '<button class="btn ghost" onclick="nav(\'guide\')">🎓 案例技巧 / 论文模板</button></div></div>';
  h+='<div class="builder-grid">';
  (BANK.examPapers||[]).forEach(p=>{
    h+='<div class="topic-card"><h4>'+esc(p.name)+' <span class="tag blue">'+p.actualCount+' 题</span> <span class="tag">'+p.duration+' 分钟</span></h4>'+
      '<div class="k">'+esc(p.committee)+'</div>'+
      '<div class="a"><b>重点：</b>'+p.focus.map(esc).join(' / ')+'</div>'+
      '<div class="a"><b>复盘：</b>'+esc(p.review)+'</div>'+
      '<div class="quick"><button class="btn sm" onclick="startExam(\''+p.id+'\')">▶ 限时模考</button>'+
      '<button class="btn ghost sm" onclick="setQueue('+JSON.stringify(p.ids).replace(/"/g,'&quot;')+',\''+esc(p.name).replace(/'/g,'')+'\',\'custom\')">✍️ 练习模式（不计时）</button></div></div>';
  });
  h+='</div>';
  if(ST.examHistory&&ST.examHistory.length){
    h+='<div class="card"><h2>📜 历史模考成绩 <span class="muted">最近 '+Math.min(10,ST.examHistory.length)+' 次</span></h2>'+
      ST.examHistory.slice(0,10).map(r=>'<div class="saved-paper"><div><b>'+esc(r.name)+'</b> <span class="muted">'+esc(r.at)+' · '+r.score+' / '+r.total+' 分 · 正确率 '+r.rate+'%</span></div>'+
      (r.pass?'<span class="tag '+(r.score>=r.pass?'green':'amber')+'">'+(r.score>=r.pass?'✅ 达标':'未达标')+'</span>':'<span class="tag">主观自评</span>')+'</div>').join('')+'</div>';
  }
  return h;
}
function examObjAns(q,val){
  if(q.type==='fill'){
    const picked=val||{}, slots=q.diagram.slots, keys=Object.keys(slots);
    return keys.every(k=>picked[k]) && keys.filter(k=>picked[k]===slots[k].answer).length===keys.length;
  }
  return String(val||'').split('').sort().join('')===String(q.answer||'').split('').sort().join('');
}
function renderExam(){
  if(!exam){ $('#main').innerHTML=examCenterHTML(); return; }
  if(exam.submitted) return renderExamResult();
  const left=Math.max(0,exam.duration-Math.floor((Date.now()-exam.start)/1000));
  const q=QM[exam.ids[exam.idx]];
  const obj=q.type==='single'||q.type==='multi'||q.type==='calc'||q.type==='fill';
  let h='<div class="exam-banner"><span>⏱ '+esc(exam.name)+' · 已答 '+Object.keys(exam.ans).length+' / '+exam.ids.length+' 题</span>'+
    '<span class="clock" id="clock">'+Math.floor(left/60)+':'+String(left%60).padStart(2,'0')+'</span>'+
    '<button class="btn sm" onclick="submitExam()">交卷</button><button class="btn ghost sm" onclick="exam=null;render()">返回中心</button></div>';
  h+='<div class="card"><div class="q-head"><span class="tag blue">第 '+(exam.idx+1)+' / '+exam.ids.length+' 题</span><span class="tag">'+TYPE[q.type]+'</span>'+
    (q.year?'<span class="tag">'+esc(q.year)+'</span>':'')+q.topics.map(t=>'<span class="tag">'+esc(t)+'</span>').join('')+'</div>';
  let stemHtml=fmt(q.stem);
  if(q.blankNo){ const n=q.blankNo.replace(/[()（）]/g,''); stemHtml=stemHtml.replace(new RegExp('[（(]'+n+'[）)]','g'),'<mark class="blank-cur">$&</mark>'); }
  h+='<div class="q-stem">'+stemHtml+'</div>';
  if(q.blankNo) h+='<div class="blank-tip">📌 共用题干多空题：本组共 '+(q.groupBlanks||[]).length+' 空，当前只作答 <b>'+esc(q.blankNo)+'</b>。</div>';
  if(q.type==='fill'){
    const picked=exam.ans[q.id]||{};
    const d=q.diagram, slots=d.slots, num=k=>({'1':'①','2':'②','3':'③','4':'④','5':'⑤','6':'⑥'}[k]||k);
    h+='<div class="dg"><div class="dg-title">'+esc(d.title)+'</div><div class="dg-'+d.layout+'">'+
      d.nodes.map(nd=>typeof nd==='string'?'<div class="dg-box">'+fmt(nd)+'</div>':'<div class="dg-slot">'+num(nd.slot)+' '+(picked[nd.slot]||'待填')+'</div>').join('<div class="dg-arrow">'+(d.layout==='layers'?'↓':'→')+'</div>')+'</div><div class="slot-picker">';
    for(const k of Object.keys(slots).sort((a,b)=>a-b)){
      h+='<div class="sp-row"><b>'+num(k)+'</b>'+slots[k].choices.map((c,ci)=>'<button class="chip '+(picked[k]===c?'on':'')+'" onclick="pickExamSlot(\''+q.id+'\',\''+k+'\','+ci+')">'+esc(c)+'</button>').join('')+'</div>';
    }
    h+='</div></div>';
  } else if(obj){
    h+='<div class="opts">'+Object.keys(q.options).sort().map(k=>'<div class="opt '+(String(exam.ans[q.id]||'').includes(k)?'sel':'')+'" onclick="pickExam(\''+q.id+'\',\''+k+'\')"><span class="k">'+k+'.</span><span>'+fmt(q.options[k])+'</span></div>').join('')+'</div>';
  } else {
    h+='<textarea id="eta-'+q.id+'" placeholder="请按「要点分条 + 场景依据 + 权衡」作答，交卷后自动存入作答历史并对照参考答案自评" oninput="exam.ans[\''+q.id+'\']=this.value" onblur="exam.ans[\''+q.id+'\']=this.value">'+esc(exam.ans[q.id]||'')+'</textarea>';
  }
  h+='<div class="q-nav"><button class="btn ghost" '+(exam.idx<=0?'disabled':'')+' onclick="exam.idx--;render()">← 上一题</button>'+
    '<form class="q-jump" onsubmit="event.preventDefault();jumpExamToInput()"><span class="muted">跳至第</span><input id="examJumpInput" type="number" min="1" max="'+exam.ids.length+'" value="'+(exam.idx+1)+'" inputmode="numeric" aria-label="跳转到第几题"><span class="muted">/ '+exam.ids.length+' 题</span><button class="btn ghost sm" type="submit">跳转</button></form>'+
    '<button class="btn ghost" '+(exam.idx>=exam.ids.length-1?'disabled':'')+' onclick="exam.idx++;render()">下一题 →</button></div>'+
    '<div class="jump-grid">'+(exam.ids.length<=120?exam.ids.map((id,i)=>'<button class="jump '+(i===exam.idx?'cur':(exam.ans[id]?'ok':''))+'" onclick="exam.idx='+i+';render()">'+(i+1)+'</button>').join(''):'<span class="muted">本卷共 '+exam.ids.length+' 题，可在上方输入题号跳转；小题库会显示题号格。</span>')+'</div></div>';
  $('#main').innerHTML=h;
  if(window._clk) clearInterval(window._clk);
  window._clk=setInterval(()=>{
    if(view!=='exam'||!exam||exam.submitted){ clearInterval(window._clk); return; }
    const sec=Math.max(0,exam.duration-Math.floor((Date.now()-exam.start)/1000));
    const el=document.getElementById('clock'); if(el) el.textContent=Math.floor(sec/60)+':'+String(sec%60).padStart(2,'0');
    if(sec===0) submitExam(true);
  },1000);
}
function pickExam(id,k){
  const q=QM[id];
  if(q.type==='multi'){ const cur=String(exam.ans[id]||'').split('').filter(Boolean); const i=cur.indexOf(k); i>=0?cur.splice(i,1):cur.push(k); exam.ans[id]=cur.sort().join(''); }
  else exam.ans[id]=k;
  renderExam();
}
function pickExamSlot(id,k,ci){ exam.ans[id]=exam.ans[id]||{}; exam.ans[id][k]=QM[id].diagram.slots[k].choices[ci]; renderExam(); }
function submitExam(auto){
  if(!auto && !confirm('确认交卷？交卷后将自动判分并生成学习报告。')) return;
  exam.submitted=true;
  const objIds=exam.ids.filter(id=>['single','multi','calc','fill'].includes(QM[id].type));
  const wrongIds=[];
  let right=0;
  objIds.forEach(id=>{
    const q=QM[id], val=exam.ans[id], ok=examObjAns(q,val);
    if(ok) right++; else wrongIds.push(id);
    ST.answers[id]={done:true,correct:ok,choice:typeof val==='object'?JSON.stringify(val):(val||''),times:((ST.answers[id]&&ST.answers[id].times)||0)+1,lastAt:Date.now()};
  });
  exam.result={objTotal:objIds.length,right,wrong:wrongIds,rating:exam.ratings};
  const score=exam.pass?Math.round(right/exam.ids.length*45):0;
  ST.examHistory=ST.examHistory||[];
  ST.examHistory.unshift({name:exam.name,at:new Date().toLocaleString(),score:exam.pass?right:0,total:exam.ids.length,rate:objIds.length?Math.round(right/objIds.length*100):0,pass:exam.pass});
  // 案例/论文作答自动留档，保留多次作答历史
  let subjSaved=0;
  exam.ids.forEach(id=>{
    const q=QM[id];
    if(q&&(q.type==='case'||q.type==='essay')&&String(exam.ans[id]||'').trim()){
      if(addSubjHistory(id,exam.ans[id],exam.name,exam.ratings[id]||'')) subjSaved++;
    }
  });
  if(subjSaved) HIST_DIRTY=true;
  save(); render();
}
function renderExamResult(){
  const r=exam.result, rate=r.objTotal?Math.round(r.right/r.objTotal*100):0;
  const usedMin=Math.max(1,Math.round((Date.now()-exam.start)/60000));
  let h='<div class="card"><h2>📊 模考成绩报告 · '+esc(exam.name)+'</h2><div class="stats">'+
    stat(r.right+' / '+r.objTotal,'客观题答对')+stat(rate+'%','正确率')+stat(usedMin+' 分钟','用时')+
    stat(exam.pass?(r.right>=exam.pass?'🎉 达标':'📖 未达标'):'主观自评','结论')+'</div>';
  if(exam.pass) h+='<div class="notice">按综合知识 75 题 / 满分 75 分折算：本次约 <b>'+Math.round(r.right/exam.ids.length*45)+' 分</b>（合格线 45 分）。注意：真实考试须三科一次全部 ≥45 分。</div>';
  if(r.wrong.length){
    const tw={},tc={};
    r.wrong.forEach(id=>{ QM[id].topics.forEach(t=>tw[t]=(tw[t]||0)+1); if(QM[id].chapterNo) tc[QM[id].chapterNo]=(tc[QM[id].chapterNo]||0)+1; });
    const topT=Object.entries(tw).sort((a,b)=>b[1]-a[1]).slice(0,6);
    const topC=Object.entries(tc).sort((a,b)=>b[1]-a[1]).slice(0,5);
    h+='<h3>薄弱专题（优先补这些）</h3><div>'+topT.map(([t,n])=>'<span class="tag red" style="margin:3px" onclick="startTopic(\''+esc(t)+'\')">'+esc(t)+' 错 '+n+' 题 →</span>').join('')+'</div>';
    h+='<h3>薄弱章节</h3><div>'+topC.map(([c,n])=>'<span class="tag amber" style="margin:3px" onclick="startChapter('+c+')">第'+c+'章 '+esc(BANK.chapters[c]||'')+' 错 '+n+' 题 →</span>').join('')+'</div>';
  } else h+='<div class="notice">✅ 本卷客观题全部正确，可挑战更高难度或进入案例/论文实战。</div>';
  h+='<div class="quick"><button class="btn" onclick="setQueue('+JSON.stringify(r.wrong).replace(/"/g,'&quot;')+',\''+esc(exam.name)+' · 错题\',\'custom\',true)">❌ 重做本卷错题（'+r.wrong.length+'）</button>'+
    '<button class="btn ghost" onclick="startExam(\''+exam.paperId+'\')">🔁 重新模考</button>'+
    '<button class="btn ghost" onclick="exam=null;render()">📋 返回模拟考试中心</button>'+
    '<button class="btn ghost" onclick="nav(\'report\')">📈 查看学习报告</button></div></div>';
  const subjective=exam.ids.filter(id=>['case','essay'].includes(QM[id].type));
  if(subjective.length){
    h+='<div class="card"><h2>📝 主观题作答记录与参考答案对照（自评）</h2><div class="muted" style="margin-bottom:10px">本次交卷已自动把主观题作答存入历史，可在「📝 作答历史」中回看历次答案或导出 JSON 文件。</div>'+subjective.map((id,i)=>{
      const q=QM[id], my=String(exam.ans[id]||'').trim(), hn=subjHistory(id).length;
      return '<div class="topic-card"><h4>'+(i+1)+'. '+esc(q.no||q.stem.slice(0,40))+
        ' <span class="tag '+(q.type==='essay'?'amber':'green')+'">'+TYPE[q.type]+'</span></h4>'+
        '<div class="hist-item" style="margin-top:4px"><div class="hi-head"><b>本次作答</b>'+
        (my?'<span class="tag">'+my.replace(/\s/g,'').length+' 字</span>':'<span class="tag red">未作答</span>')+
        '<span class="tag blue">累计历史 '+hn+' 次</span>'+
        '<button class="btn ghost sm" style="margin-left:auto" onclick="openSubjHistoryOf(\''+id+'\')">🕘 查看历次答案</button>'+
        (my?'<button class="btn ghost sm" onclick="toggleHistFold(this)">展开/收起</button>':'')+'</div>'+
        (my?'<div class="hi-body fold">'+esc(my)+'</div>':'')+'</div>'+
        (q.analysisSource?'<div class="notice warn" style="font-size:12px;padding:8px 12px;margin:6px 0">📌 解析来源：'+esc(q.analysisSource)+'</div>':'')+
        '<div class="gbody">'+fmt(q.analysis||'暂无参考答案')+'</div>'+
        '<div class="quick">'+[['ok','掌握'],['mid','模糊'],['bad','未掌握']].map(([k,l])=>'<button class="btn ghost sm" onclick="rateExamSubj(\''+id+'\',\''+k+'\',this)" '+(exam.ratings[id]===k?'style="border-color:var(--accent);background:var(--accent-soft);color:var(--accent-text)"':'')+'>'+l+'</button>').join('')+'</div></div>';
    }).join('')+'</div>';
  }
  $('#main').innerHTML=h;
}
function rateExamSubj(id,k,btn){
  exam.ratings[id]=k;
  const arr=subjHistory(id);
  if(arr.length){ arr[0].self=k; HIST_DIRTY=true; save(); }
  btn.parentElement.querySelectorAll('button').forEach(b=>{ b.style.opacity=.6; b.style.borderColor=''; b.style.background=''; });
  btn.style.opacity=1; btn.style.borderColor='var(--accent)'; btn.style.background='var(--accent-soft)';
}
function openSubjHistoryOf(id){ window._histFilterQ=id; nav('history'); }

/* ---------- wrong center & learning report ---------- */
function wrongIds(){ return Object.keys(ST.answers).filter(id=>ST.answers[id]&&ST.answers[id].done&&!ST.answers[id].correct&&QM[id]&&!((ST.mastered||{})[id])); }
function renderWrongCenter(){
  ST.mastered=ST.mastered||{};
  const all=wrongIds(), ids=all.filter(id=>matchQ(QM[id])).sort((a,b)=>(ST.answers[b].times||1)-(ST.answers[a].times||1));
  const tw={},tc={};
  all.forEach(id=>{ QM[id].topics.forEach(t=>tw[t]=(tw[t]||0)+1); if(QM[id].chapterNo) tc[QM[id].chapterNo]=(tc[QM[id].chapterNo]||0)+1; });
  let h='<div class="card"><h2>❌ 错题中心 <span class="muted">按错误次数排序，支持定向重做与掌握标记</span></h2>'+
    '<div class="stats">'+stat(all.length,'待攻克错题')+stat(Object.keys(tw).length,'涉及专题')+stat(Object.keys(tc).length,'涉及章节')+
    stat(Object.values(ST.answers).filter(a=>a&&a.done&&a.correct).length,'累计答对')+'</div>';
  if(Object.keys(tw).length) h+='<h3>错题专题分布</h3><div>'+Object.entries(tw).sort((a,b)=>b[1]-a[1]).slice(0,12).map(([t,n])=>
    '<span class="tag red click" style="margin:3px" onclick="startTopic(\''+esc(t)+'\')">'+esc(t)+' '+n+'</span>').join('')+'</div>';
  if(Object.keys(tc).length) h+='<h3>错题章节分布</h3><div>'+Object.entries(tc).sort((a,b)=>b[1]-a[1]).slice(0,12).map(([c,n])=>
    '<span class="tag amber click" style="margin:3px" onclick="startChapter('+c+')">第'+c+'章 '+esc(BANK.chapters[c]||'')+' '+n+'</span>').join('')+'</div>';
  h+='<div class="quick">'+(ids.length?'<button class="btn" onclick="setQueue('+JSON.stringify(ids).replace(/"/g,'&quot;')+',\'错题重做\',\'custom\',true)">🔁 重做当前 '+ids.length+' 道错题</button>'+
    '<button class="btn ghost" onclick="exportWrong()">📋 导出错题清单</button>':'<span class="muted">当前筛选下没有错题</span>')+'</div></div>';
  if(ids.length){
    h+='<div class="card"><h2>错题明细</h2>'+ids.map((id,i)=>{
      const q=QM[id],a=ST.answers[id];
      return '<div style="border-bottom:1px solid var(--border);padding:10px 0"><div class="q-head">'+(i+1)+'. '+qTags(q)+
        '<span class="tag red">错 '+((a.times||1)-1)+' 次</span>'+
        '<button class="btn ghost sm" style="margin-left:auto" onclick="setQueue([\''+id+'\'],\'错题重做\',\'custom\',true)">练习</button>'+
        '<button class="btn ghost sm" onclick="markMastered(\''+id+'\')">✓ 已掌握</button></div>'+
        '<div style="font-size:13px">'+fmt(q.stem.slice(0,300).replace(/\[\[(?:IMG|IMGFAIL):[^\]]*$/,''))+(q.stem.length>300?'…':'')+'</div>'+
        '<div class="muted">你的答案：'+esc(a.choice||'主观题')+'　正确答案：<b>'+esc(q.answer)+'</b></div></div>';
    }).join('')+'</div>';
  }
  $('#main').innerHTML=h;
}
function markMastered(id){ ST.mastered=ST.mastered||{}; ST.mastered[id]=true; save(); render(); }
function exportWrong(){ const ids=wrongIds().filter(id=>matchQ(QM[id]));
  const txt=ids.map((id,i)=>{ const q=QM[id]; return (i+1)+'. ['+TYPE[q.type]+'|'+q.chapter+'] '+q.stem.replace(/\n/g,' ')+'\n   答案：'+q.answer; }).join('\n');
  if(navigator.clipboard) navigator.clipboard.writeText(txt).then(()=>alert('已复制 '+ids.length+' 道错题到剪贴板'));
  else alert('请手动复制'); }

/* ---------- 作答历史总览（案例 / 论文） ---------- */
let HIST_UI={type:'all',q:'',expand:false};
function renderHistory(){
  window._histFilterQ=window._histFilterQ||'';
  const all=Object.keys(ST.subjHistory).filter(id=>QM[id]&&subjHistory(id).length);
  const total=subjHistCount();
  const caseCnt=all.filter(id=>QM[id].type==='case').reduce((n,id)=>n+subjHistory(id).length,0);
  const essayCnt=all.filter(id=>QM[id].type==='essay').reduce((n,id)=>n+subjHistory(id).length,0);
  let ids=all;
  if(window._histFilterQ&&QM[window._histFilterQ]) ids=ids.filter(id=>id===window._histFilterQ);
  if(HIST_UI.type!=='all') ids=ids.filter(id=>QM[id].type===HIST_UI.type);
  const kw=HIST_UI.q.trim().toLowerCase();
  if(kw) ids=ids.filter(id=>{
    const q=QM[id];
    return (q.stem||'').toLowerCase().includes(kw)||subjHistory(id).some(x=>String(x.text||'').toLowerCase().includes(kw));
  });
  ids.sort((a,b)=>{
    const ta=a===window._histFilterQ?1:0, tb=b===window._histFilterQ?1:0;
    if(ta!==tb) return ta-tb;
    return (subjHistory(b)[0]?.ts||0)-(subjHistory(a)[0]?.ts||0);
  });
  let h='<div class="card"><h2>📝 主观题作答历史 <span class="muted">案例分析 / 论文 · 多次作答逐次留档</span></h2>'+
    '<div class="stats">'+stat(total,'累计作答次数')+stat(all.length,'涉及题目')+stat(caseCnt,'案例作答')+stat(essayCnt,'论文作答')+'</div>'+
    '<div class="notice">每次在练习页点「💾 保存作答」、查看参考答案或模拟考交卷时，案例/论文作答都会追加一条历史记录（不会覆盖旧答案）。断网时读写全走本机；登录 Supabase 账号后跨设备按 <b>updated_at</b> 合并同步，也可随时导出/导入 JSON 文件兜底。</div>'+
    '<div class="hist-bar">'+
      '<button class="btn" onclick="openSyncModal()">☁ 账号同步 / 配置</button>'+
      (window.showSaveFilePicker?'<button class="btn ghost" onclick="bindHistoryFile()">🔗 '+(HIST_FILE?'重新绑定':'绑定本地')+' JSON 文件（自动保存）</button>':'')+
      '<button class="btn ghost" onclick="downloadHistoryJSON()">⬇ 导出 JSON 文件</button>'+
      '<button class="btn ghost" onclick="document.getElementById(\'histImportInput\').click()">⬆ 导入 JSON 文件</button>'+
      '<input type="file" id="histImportInput" accept=".json,application/json" style="display:none" onchange="importHistoryJSON(this.files[0]);this.value=\'\'">'+
      (total?'<button class="btn ghost" onclick="if(confirm(\'确定清空全部主观题作答历史？建议先导出 JSON 备份。\')){ST.subjHistory={};ST.clearedAt=Date.now();HIST_DIRTY=true;save();render();}">🗑 清空历史</button>':'')+
      '<span class="muted" id="histFileStatus">'+(HIST_FILE?'✅ 已绑定 '+HIST_FILE.name:'尚未绑定本地文件')+'</span>'+
    '</div>'+
    '<div class="hist-bar" style="margin-bottom:0">'+
      '<span class="tag click '+(HIST_UI.type==='all'?'blue':'')+'" onclick="HIST_UI.type=\'all\';renderHistory()">全部 ('+total+')</span>'+
      '<span class="tag click '+(HIST_UI.type==='case'?'blue':'')+'" onclick="HIST_UI.type=\'case\';renderHistory()">案例分析 ('+caseCnt+')</span>'+
      '<span class="tag click '+(HIST_UI.type==='essay'?'blue':'')+'" onclick="HIST_UI.type=\'essay\';renderHistory()">论文 ('+essayCnt+')</span>'+
      '<input id="histSearch" placeholder="搜索题干或作答内容…" value="'+esc(HIST_UI.q)+'" oninput="HIST_UI.q=this.value;renderHistory();const i=document.getElementById(\'histSearch\');if(i){i.focus();i.setSelectionRange(i.value.length,i.value.length)}" style="min-width:220px;height:32px;border:1px solid var(--border);border-radius:7px;background:var(--surface-2);padding:0 10px;font-size:13px;outline:none">'+
      (window._histFilterQ?'<button class="btn ghost sm" onclick="window._histFilterQ=\'\';renderHistory()">✕ 取消单题筛选</button>':'')+
    '</div></div>';
  if(!ids.length){
    h+='<div class="card"><div class="hist-empty">暂无符合条件的作答历史。到「✍️ 刷题」选择案例/论文题，作答后点「💾 保存作答」即可开始积累。</div></div>';
  } else {
    h+='<div class="card"><h2>答题记录明细 <span class="muted">共 '+ids.length+' 题 · 点击下方按钮可载入旧答案继续修改</span></h2>'+
      ids.map(id=>{
        const q=QM[id], arr=subjHistory(id);
        return '<div class="hist-q"><h4>'+esc(q.no||q.id)+' <span class="tag '+(q.type==='essay'?'amber':'green')+'">'+TYPE[q.type]+'</span>'+
          '<span class="tag blue">'+arr.length+' 次作答</span>'+
          (q.examSubject?'<span class="tag">'+esc(q.examSubject)+'</span>':'')+
          '<button class="btn ghost sm" style="margin-left:auto" onclick="practiceOne(\''+id+'\')">✍️ 再练此题</button></h4>'+
          '<div class="hq-stem">'+fmt(q.stem.slice(0,260).replace(/\[\[(?:IMG|IMGFAIL):[^\]]*$/,''))+(q.stem.length>260?'…':'')+'</div>'+
          arr.map(x=>histItemHTML(id,x,true)).join('')+
          '<div class="hq-ref"><b>参考答案 / 解析：</b><br>'+fmt(q.analysis||'暂无参考答案')+'</div></div>';
      }).join('')+'</div>';
  }
  $('#main').innerHTML=h;
}
function practiceOne(id){
  const idx=QS.findIndex(q=>q.id===id);
  if(idx<0){ alert('该题不在可练习题库中'); return; }
  F=blankF(); queue=QS.map(q=>q.id); qi=idx; mode='browse'; customTitle='单题练习'; draft={};
  window._histOpen=window._histOpen||{}; window._histOpen[id]=true;
  nav('practice');
}

function renderReport(){
  const done=Object.values(ST.answers).filter(a=>a&&a.done);
  const ok=done.filter(a=>a.correct).length;
  const rate=done.length?Math.round(ok/done.length*100):0;
  const hist=ST.examHistory||[];
  const sc=myStats();
  let h='<div class="card"><h2>📈 学习报告 <span class="muted">基于本机答题记录实时生成</span></h2>'+
    '<div class="stats">'+stat(done.length,'累计作答')+stat(rate+'%','总体正确率')+stat(sc.wrong,'待攻克错题')+
    stat(sc.fav,'收藏题')+stat(hist.length,'模考次数')+
    stat(subjHistCount(),'主观题作答留档')+
    stat(hist.length?Math.max(...hist.map(x=>x.rate||0))+'%':'—','最高模考正确率')+
    '</div><div class="quick"><button class="btn ghost sm" onclick="nav(\'history\')">📝 查看案例/论文作答历史并导出 JSON</button></div>';
  // 动态建议
  const byCh={},byT={},byTy={};
  done.forEach(a=>{ const q=QM[Object.keys(ST.answers).find(id=>ST.answers[id]===a)]; if(!q) return;
    if(q.chapterNo){ byCh[q.chapterNo]=byCh[q.chapterNo]||[0,0]; byCh[q.chapterNo][0]++; if(a.correct) byCh[q.chapterNo][1]++; }
    q.topics.forEach(t=>{ byT[t]=byT[t]||[0,0]; byT[t][0]++; if(a.correct) byT[t][1]++; });
    byTy[q.type]=byTy[q.type]||[0,0]; byTy[q.type][0]++; if(a.correct) byTy[q.type][1]++;
  });
  const weakT=Object.entries(byT).filter(([,v])=>v[0]>=3).sort((a,b)=>a[1][1]/a[1][0]-b[1][1]/b[1][0]).slice(0,5);
  let advice='';
  if(!done.length) advice='尚未开始练习。建议先做「2026 全真模拟卷 A」摸底，再按下方评审团路线图分阶段学习。';
  else{
    advice='已完成 '+done.length+' 题，总体正确率 '+rate+'%。';
    if(rate<60) advice+=' 基础尚不稳固，建议先回到第一梯队章节（第 2/5/6/7/8 章）逐章精读并刷专题题，暂缓综合模考。';
    else if(rate<80) advice+=' 已具备基础，重点转向薄弱专题与计算/图填空专项，并限时完成模拟卷 A/B。';
    else advice+=' 基础扎实，建议主攻案例分析与论文写作，用 P6 实战卷与论文模板打磨得分表达。';
    if(weakT.length) advice+=' 当前最薄弱的专题是：'+weakT.map(([t,v])=>t+'('+Math.round(v[1]/v[0]*100)+'%)').join('、')+'，请优先回看对应教材章节并定向练习。';
  }
  h+='<div class="notice">'+esc(advice)+'</div>'+
    '<div class="quick"><button class="btn" onclick="nav(\'exam\')">⏱ 进入模拟考试中心</button>'+
    '<button class="btn ghost" onclick="nav(\'wrong\')">❌ 错题中心（'+sc.wrong+'）</button>'+
    '<button class="btn ghost" onclick="nav(\'guide\')">🎓 案例技巧 / 论文模板</button></div></div>';

  // 模考趋势
  if(hist.length){
    const hs=hist.slice(0,8).reverse();
    const pts=hs.map((r,i)=>[20+i*(560/Math.max(1,hs.length-1)),110-(r.rate||0)*0.9]).map(p=>p.join(',')).join(' ');
    h+='<div class="card"><h2>📉 模考正确率趋势</h2><svg viewBox="0 0 600 130" style="width:100%;max-width:700px">'+
      '<line x1="20" y1="110" x2="580" y2="110" stroke="var(--border)"/><line x1="20" y1="65" x2="580" y2="65" stroke="var(--border)" stroke-dasharray="4 4"/>'+
      '<text x="2" y="68" font-size="10" fill="var(--muted)">50%</text><text x="2" y="113" font-size="10" fill="var(--muted)">0%</text>'+
      '<polyline fill="none" stroke="var(--accent)" stroke-width="2.5" points="'+pts+'"/>'+
      hs.map((r,i)=>'<circle cx="'+(20+i*(560/Math.max(1,hs.length-1)))+'" cy="'+(110-(r.rate||0)*0.9)+'" r="4" fill="var(--accent)"><title>'+esc(r.name)+' '+r.rate+'%</title></circle>').join('')+
      '</svg><div class="muted">'+hs.map((r,i)=>'第'+(i+1)+'次：'+r.rate+'%').join('　')+'</div></div>';
  }
  // 题型与专题掌握度
  if(Object.keys(byTy).length){
    h+='<div class="card"><h2>🧩 题型掌握度</h2>'+Object.entries(byTy).map(([k,v])=>
      '<div class="chart-row" style="cursor:default"><div>'+TYPE[k]+'</div><div class="chart-bar"><i style="width:'+Math.round(v[1]/v[0]*100)+'%;background:'+(v[1]/v[0]>=0.7?'var(--ok)':'var(--bad)')+'"></i></div><div class="muted">'+Math.round(v[1]/v[0]*100)+'% ('+v[0]+'题)</div></div>').join('')+'</div>';
  }
  if(weakT.length){
    h+='<div class="card"><h2>🎯 薄弱专题 TOP 5（优先补齐）</h2>'+weakT.map(([t,v])=>
      '<div class="rank-row"><div class="rank-num">'+(v[0]-v[1])+'错</div><div><b>'+esc(t)+'</b><div class="rank-bar"><i style="width:'+Math.round(v[1]/v[0]*100)+'%"></i></div><div class="muted">正确率 '+Math.round(v[1]/v[0]*100)+'% · '+esc((BANK.guides&&BANK.guides.essayTemplate&&'')||'')+'</div></div>'+
      '<div>'+Math.round(v[1]/v[0]*100)+'%</div><button class="btn ghost sm" onclick="startTopic(\''+esc(t)+'\')">定向练习</button></div>').join('')+'</div>';
  }
  // 20 章掌握度
  h+='<div class="card"><h2>📚 教材 20 章掌握度 <span class="muted">绿色 ≥70% / 红色 &lt;60%，点击练该章</span></h2>';
  (BANK.roadmap.chapterGuide||[]).forEach(g=>{
    const v=byCh[g.ch]||[0,0], pct=v[0]?Math.round(v[1]/v[0]*100):-1;
    const col=pct<0?'var(--muted)':(pct>=70?'var(--ok)':(pct<60?'var(--bad)':'var(--warn)'));
    h+='<div class="chart-row" onclick="startChapter('+g.ch+')"><div>第'+g.ch+'章 '+esc(BANK.chapters[g.ch]||'')+' <span class="tag">'+esc(g.priority)+'</span></div>'+
      '<div class="chart-bar"><i style="width:'+(pct<0?0:pct)+'%;background:'+col+'"></i></div>'+
      '<div class="muted">'+(pct<0?'未练':pct+'% ('+v[0]+'题)')+'</div></div>';
  });
  h+='</div>';
  // 评审团路线图
  const R=BANK.roadmap||{};
  if(R.tiers){
    h+='<div class="card"><h2>🧭 出卷评审团 · 备考优先级与「从哪学」</h2>';
    R.tiers.forEach(t=>{
      h+='<div class="topic-card"><h4>'+esc(t.name)+'</h4><div class="k"><b>覆盖章节：</b>'+t.chapters.map(c=>'第'+c+'章').join('、')+'</div>'+
        '<div class="k"><b>掌握标准：</b>'+esc(t.standard)+'</div><div class="a"><b>从哪学：</b>'+esc(t.where)+'</div>'+
        '<div class="quick">'+t.chapters.slice(0,5).map(c=>'<button class="btn ghost sm" onclick="startChapter('+c+')">练第'+c+'章</button>').join('')+'</div></div>';
    });
    h+='</div>';
  }
  if(R.phases){
    h+='<div class="card"><h2>🗓 四阶段备考执行计划</h2>'+R.phases.map(p=>
      '<div class="topic-card"><h4>'+esc(p.phase)+'</h4><div class="k"><b>目标：</b>'+esc(p.goal)+'</div><div class="a">'+esc(p.actions)+'</div></div>').join('')+'</div>';
  }
  $('#main').innerHTML=h;
}

/* ---------- 关键专业术语着色：按考点族分色，辅助归类记忆 ----------
   词表逐条对照题库与速记卡真实文本校验过，仅做着色不改原文；长词优先，ASCII 缩写加词边界避免误伤（如 SOA/SOAP）。 */
const TERM_GROUPS=[
 {k:'arch',label:'架构设计与评估',terms:['架构风格','质量属性','架构评估','ATAM','SAAM','CBAM','效用树','敏感点','权衡点','风险点','非风险点','4+1视图','逻辑视图','开发视图','进程视图','物理视图','场景视图','ABSD','DSSA','架构复用','软件产品线','分层架构','管道-过滤器','事件驱动','黑板风格','微内核','MVC','微服务','SOA','ESB','架构演化','架构决策','ADR','中间件','构件','特定领域软件架构','质量属性场景','架构描述语言']},
 {k:'data',label:'数据库与数据架构',terms:['范式','事务','隔离级别','B+ 树','Redis','缓存穿透','缓存击穿','缓存雪崩','分布式事务','NoSQL','数据湖','Lambda','Kappa','主从复制','RDB','AOF','分片','最终一致性','数据仓库','ETL','关系代数','函数依赖','规范化','索引','封锁','两段锁','分布式数据库','湖仓一体']},
 {k:'sec',label:'信息安全与安全架构',terms:['PKI','数字签名','国密','BLP','Biba','零信任','等保','访问控制','加解密','数字证书','防火墙','入侵检测','安全审计','WPDRRC','对称加密','非对称加密','散列','MD5','RSA','重放攻击','SQL注入','消息摘要','鉴别','抗抵赖','安全模型']},
 {k:'eng',label:'软件工程 / 设计模式',terms:['UML','设计模式','需求工程','CMMI','软件过程','瀑布模型','螺旋模型','敏捷','原型模型','V模型','白盒测试','黑盒测试','关键路径','PERT','挣值','配置管理','软件维护','重构','单一职责','开闭原则','工厂模式','单例模式','观察者模式','适配器模式','用例图','类图','顺序图','活动图','状态图','需求跟踪','测试用例','软件测试','项目管理','风险管理','软件生命周期']},
 {k:'tech',label:'新技术与未来信息',terms:['大模型','RAG','Agent','云原生','Kubernetes','K8s','Docker','Service Mesh','Serverless','边缘计算','数字孪生','CPS','区块链','DDD','可观测性','机器学习','深度学习','人工智能','知识图谱','物联网','5G','SDN','网络切片','数据中台','微服务治理','容器','智能体','生成式']},
 {k:'calc',label:'计算机系统 / 可靠性 / 计算',terms:['流水线','吞吐率','加速比','Cache','命中率','死锁','PV操作','磁盘调度','RAID','MTBF','MTTR','可用度','可靠度','奈奎斯特','香农','虚拟存储','总线','嵌入式','RTOS','BSP','HAL','看门狗','实时性','抢占调度','容错','冗余','N版本程序设计','恢复块','系统可靠性','平均无故障时间']}
];
const TERM_MAP={}; TERM_GROUPS.forEach(g=>g.terms.forEach(t=>TERM_MAP[t]=g.k));
const TERM_RE=(function(){
  const escRe=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
  const words=Object.keys(TERM_MAP).sort((a,b)=>b.length-a.length).map(t=>{
    const e=escRe(t);
    return /^[A-Za-z0-9+]+$/.test(t) ? '(?<![A-Za-z0-9])'+e+'(?![A-Za-z0-9])' : e;
  });
  return new RegExp(words.join('|'),'g');
})();
function hlText(s){ return s.replace(TERM_RE,m=>'<mark class="tk tk-'+TERM_MAP[m]+'">'+m+'</mark>'); }
function hlTerms(html){
  if(ST.termHighlight===false) return html;
  return html.split(/(<[^>]*>)/).map(x=>x.charAt(0)==='<'?x:hlText(x)).join('');
}

/* ---------- materials: 速记卡 / 思维导图 / 课程知识地图 ---------- */
/* 网页版把速记/导图拆成按需加载的 assets/materials.json；单文件离线版数据内嵌，直接命中缓存 */
function loadMaterials(cb){
  if(BANK.materials){ if(cb) cb(); else if(view==='materials') renderMaterials(); return; }
  if(window.__matLoading){ if(cb) (window.__matQueue=window.__matQueue||[]).push(cb); return; }
  window.__matLoading=true; window.__matQueue=cb?[cb]:[];
  window.__matLoadingErr='';
  fetch(window.__MAT_URL||'assets/materials.json').then(r=>{ if(!r.ok) throw new Error('HTTP '+r.status); return r.json(); }).then(m=>{
    BANK.materials=m; window.__matLoading=false;
    const q=window.__matQueue||[]; window.__matQueue=[];
    if(q.length) q.forEach(f=>f&&f()); else if(view==='materials') renderMaterials();
  }).catch(err=>{
    window.__matLoading=false; window.__matQueue=[];
    window.__matLoadingErr=String((err&&err.message)||err||'网络错误');
    if(view==='materials') renderMaterials();
  });
}
function renderMaterials(){
  if(!BANK.materials){
    if(window.__matLoadingErr){
      $('#main').innerHTML='<div class="card empty">⚠️ 速记与导图加载失败（'+esc(window.__matLoadingErr)+'）<div style="margin-top:12px"><button class="btn" onclick="window.__matLoadingErr=\'\';renderMaterials()">重试</button></div></div>';
    }else{
      $('#main').innerHTML='<div class="card empty">⏳ 正在加载速记与导图…</div>';
      loadMaterials();
    }
    return;
  }
  const M=BANK.materials||{}, cards=M.flashcards||[], maps=M.mindmaps||[], outline=M.outline||[];
  ST.memorized=ST.memorized||{};
  const tab=window._matTab||'cards';
  let h='<div class="card"><h2>📚 速记与导图 <span class="muted">来自本地《架构默写本》《考前20问》《考前几页纸》《重要知识点100条》《易混淆知识点精简版》与 21 张思维导图</span></h2>'+
    '<div class="quick">'+
      '<button class="btn '+(tab==='cards'?'':'ghost')+' sm" onclick="window._matTab=\'cards\';renderMaterials()">🗂 简答速记 / 默写卡（'+cards.length+'）</button>'+
      '<button class="btn '+(tab==='maps'?'':'ghost')+' sm" onclick="window._matTab=\'maps\';renderMaterials()">🧠 思维导图（'+maps.length+'）</button>'+
      '<button class="btn '+(tab==='outline'?'':'ghost')+' sm" onclick="window._matTab=\'outline\';renderMaterials()">🗺 2026 课程知识地图（'+outline.reduce((a,b)=>a+b.chapters.reduce((x,c)=>x+c.nodes.length,0),0)+' 节点）</button>'+
    '</div>';
  if(tab==='cards'){
    const srcs=[...new Set(cards.map(c=>c.source))];
    const src=window._matSrc||'全部';
    const kw=(window._matKw||'').toLowerCase();
    const list=cards.filter(c=>(src==='全部'||c.source===src)&&(!kw||(c.title+' '+c.body).toLowerCase().includes(kw)));
    h+='<div class="opts-line"><label>搜索 <input id="matKw" value="'+esc(window._matKw||'')+'" placeholder="输入知识点关键词…" style="width:220px;border:1px solid var(--border);background:var(--surface-2);border-radius:7px;padding:6px 9px"></label>'+
      '<span class="tag blue">命中 '+list.length+' 张</span>'+
      '<span class="tag green">已背会 '+Object.values(ST.memorized).filter(Boolean).length+' 张</span>'+
      '<button class="btn ghost sm" onclick="window._matHide=!window._matHide;renderMaterials()">'+(window._matHide?'👁 显示全部正文':'🙈 背诵模式（隐藏正文）')+'</button>'+
      '<button class="btn ghost sm" onclick="ST.termHighlight=(ST.termHighlight===false);save();renderMaterials()">'+(ST.termHighlight===false?'🎨 开启术语着色':'🎨 关闭术语着色')+'</button></div>';
    h+='<div class="chips" style="margin-bottom:12px">'+['全部',...srcs].map(s=>'<button class="chip '+(s===src?'on':'')+'" onclick="window._matSrc='+JSON.stringify(s).replace(/"/g,'&quot;')+';renderMaterials()">'+esc(s)+'</button>').join('')+'</div>';
    if(ST.termHighlight!==false) h+='<div class="tk-legend"><span class="muted">🎨 术语按考点族分色（共 '+Object.keys(TERM_MAP).length+' 词，长词优先）：</span>'+
      TERM_GROUPS.map(g=>'<span><i style="background:var(--tk-'+g.k+'-bg);border:1px solid var(--tk-'+g.k+')"></i>'+esc(g.label)+' <span class="muted">'+g.terms.length+'</span></span>').join('')+'</div>';
    h+='<div class="mat-grid">'+list.map(c=>{
      const hid=window._matHide&&!ST.memorized[c.id], saved=!!ST.memorized[c.id];
      return '<div class="mat-card"><div style="display:flex;gap:6px;align-items:flex-start"><h4 onclick="window._matOpen=\''+c.id+'\';renderMaterials()">'+(saved?'✅ ':'')+hlTerms(esc(c.title))+'</h4>'+
        '<button class="btn ghost sm" style="margin-left:auto" onclick="ST.memorized[\''+c.id+'\']=!ST.memorized[\''+c.id+'\'];save();renderMaterials()">'+(saved?'已背会':'标记背会')+'</button></div>'+
        '<div class="muted" style="margin-bottom:6px">'+esc(c.source)+'</div>'+
        (hid?'<div class="mat-body muted" style="cursor:pointer" onclick="window._matOpen=\''+c.id+'\';renderMaterials()">【背诵模式】点击展开正文…</div>'
            :'<div class="mat-body">'+(window._matOpen===c.id||!window._matHide?hlTerms(fmt(c.body)):'')+'</div>')+
        '</div>';
    }).join('')+'</div>';
  } else if(tab==='maps'){
    h+='<div class="map-grid">'+maps.map(m=>'<div class="map-item" onclick="openLightbox(\''+m.id+'\')"><img src="'+(m.src||m.data)+'" alt="'+esc(m.title)+'" loading="lazy"><div>'+esc(m.title)+'</div></div>').join('')+'</div>'+
      '<div class="muted" style="margin-top:10px">点击任意思维导图可放大查看；图片已压缩并内置在本页面中，离线可用。</div>';
  } else {
    const kw=(window._mapKw||'').toLowerCase();
    h+='<div class="notice">来源：希赛《【2026版本】系统架构设计师精讲视频课程》目录（用户本地保存的课程大纲），仅作**学习路径与知识点覆盖核对**，不含视频或付费题库内容。考点细节以当季官方教程/大纲为准。</div>'+
      '<div class="opts-line"><label>搜索知识点 <input id="mapKw" value="'+esc(window._mapKw||'')+'" placeholder="如：区块链 / 银行家 / 质量属性…" style="width:260px;border:1px solid var(--border);background:var(--surface-2);border-radius:7px;padding:6px 9px"></label></div>';
    outline.forEach((b,bi)=>{
      const chs=b.chapters.filter(c=>!kw||c.name.toLowerCase().includes(kw)||c.nodes.some(n=>n.toLowerCase().includes(kw)));
      if(!chs.length) return;
      h+='<div class="topic-card"><h4>'+esc(b.book)+'</h4>';
      chs.forEach(c=>{
        const ns=kw?c.nodes.filter(n=>n.toLowerCase().includes(kw)):c.nodes;
        h+='<details style="margin:8px 0" '+(kw?'open':'')+'><summary style="cursor:pointer;font-weight:600;font-size:13px">'+esc(c.name)+' <span class="muted">('+ns.length+' 节)</span></summary>'+
          '<div style="padding:6px 0 0 18px;display:flex;flex-wrap:wrap;gap:6px">'+ns.map(n=>'<span class="tag">'+esc(n)+'</span>').join('')+'</div></details>';
      });
      h+='</div>';
    });
  }
  h+='</div>';
  $('#main').innerHTML=h;
  const k1=document.getElementById('matKw'); if(k1) k1.oninput=e=>{window._matKw=e.target.value;renderMaterials();const el=document.getElementById('matKw');if(el){el.focus();el.setSelectionRange(el.value.length,el.value.length);}};
  const k2=document.getElementById('mapKw'); if(k2) k2.oninput=e=>{window._mapKw=e.target.value;renderMaterials();const el=document.getElementById('mapKw');if(el){el.focus();el.setSelectionRange(el.value.length,el.value.length);}};
}
function openLightbox(id){
  const m=(BANK.materials.mindmaps||[]).find(x=>x.id===id); if(!m) return;
  $('#lightboxImg').src=m.src||m.data; $('#lightboxCap').textContent=m.title; $('#lightbox').classList.add('open');
}
function closeLightbox(){ $('#lightbox').classList.remove('open'); }

/* ---------- print ---------- */
function printPaper(){ printIds(encodeURIComponent(queue.join(','))); }
function printIds(enc){
  const ids=decodeURIComponent(enc).split(',').filter(Boolean);
  let h='<h1>软考系统架构设计师 · 自组练习卷（'+ids.length+' 题）</h1><div class="muted">姓名：__________　日期：__________　得分：__________</div>';
  ids.forEach((id,i)=>{ const q=QM[id]; if(!q) return;
    h+='<div class="pq"><b>'+(i+1)+'. ['+TYPE[q.type]+'] '+fmt(q.stem)+'</b>';
    if(q.type==='single'||q.type==='multi') h+='<div class="po">'+Object.keys(q.options).sort().map(k=>k+'. '+fmt(q.options[k])).join('<br>')+'</div>';
    else if(q.type==='fill'){ const d=q.diagram, sn=['①','②','③','④','⑤','⑥'];
      h+='<div class="po"><i>'+esc(d.title)+'：</i>'+d.nodes.map(nd=>typeof nd==='string'?esc(nd):'【'+(sn[+nd.slot-1]||nd.slot)+' ____ 】').join(' → ')+'<br>'+
        Object.keys(d.slots).sort().map(k=>(sn[+k-1]||k)+' 选项：'+d.slots[k].choices.join(' / ')).join('<br>')+'</div>';
    }
    else h+='<div class="po" style="min-height:60px;border-bottom:1px dashed #ccc">答：<br><br></div>';
    h+='</div>';
  });
  h+='<div style="page-break-before:always"><h1>参考答案与解析</h1>';
  ids.forEach((id,i)=>{ const q=QM[id]; if(!q) return;
    h+='<div class="pq"><b>'+(i+1)+'. 答案：'+esc(q.answer)+'</b> <span class="muted">['+esc(q.source)+' · '+esc(q.chapter)+' · '+q.topics.join('/')+']</span>';
    if(q.analysisSource) h+='<div class="po" style="font-size:12px">📌 解析来源：'+esc(q.analysisSource)+'</div>';
    if(q.analysis) h+='<div class="po">'+fmt(q.analysis)+'</div>';
    h+='</div>';
  });
  h+='</div>';
  $('#printArea').innerHTML=h; window.print();
}

/* ---------- global ---------- */
$('#globalSearch').addEventListener('input',()=>{ if(view==='practice') applyFilter(); else if(['wrong','fav','builder','guide'].includes(view)) render(); else if(view==='history'){ HIST_UI.q=$('#globalSearch').value; renderHistory(); } else if(view==='home'){ mode='browse'; customTitle='搜索结果'; nav('practice'); } });
$('#themeBtn').onclick=()=>{ theme=theme==='dark'?'light':'dark'; applyTheme(); try{localStorage.setItem('rk_bank_theme',theme);}catch(e){} };
$('#fontBtn').onclick=()=>{ fs=fs>=20?14:fs+1; applyFs(); try{localStorage.setItem('rk_bank_fs',fs);}catch(e){} };
document.addEventListener('keydown',e=>{
  if(['INPUT','TEXTAREA'].includes(document.activeElement.tagName)) return;
  if(e.key==='ArrowLeft'&&view==='practice'&&qi>0) gotoQ(qi-1);
  if(e.key==='ArrowRight'&&view==='practice'&&qi<queue.length-1) gotoQ(qi+1);
  if(e.key==='ArrowLeft'&&view==='exam'&&exam&&!exam.submitted&&exam.idx>0){ exam.idx--; render(); }
  if(e.key==='ArrowRight'&&view==='exam'&&exam&&!exam.submitted&&exam.idx<exam.ids.length-1){ exam.idx++; render(); }
});
applyTheme(); applyFs(); render(); updateSyncBadge();
updateExamCountdown(); setInterval(updateExamCountdown,60000);
if(syncConfigured()&&syncLoggedIn()&&navigator.onLine) setTimeout(()=>syncNow(),1200);
</script>
</body>
</html>
"""


WEB_LOADER = r"""
<div id="mLoad" role="status" aria-live="polite">
  <div class="mload-box">
    <div class="mload-icon">题</div>
    <div class="mload-title">软考架构师 · 刷题题库</div>
    <div class="mload-msg" id="mLoadMsg">正在加载题库数据…</div>
    <div class="mload-bar"><i id="mLoadBar"></i></div>
    <div class="mload-tip" id="mLoadTip">网页版仅首屏加载题库（约 1 MB，走压缩传输），速记与思维导图按需加载；加载完成后浏览器会缓存。</div>
    <button class="btn mload-retry" id="mLoadRetry" onclick="location.reload()">重新加载</button>
  </div>
</div>
<script>
(function(){
  /* 仓库根目录 index.html 是网页版壳；本地 file:// 直接打开时自动跳到单文件离线版 */
  if(location.protocol==='file:'){ location.replace('软考架构师刷题题库.html'); return; }
  var VER='__VER__';
  function el(id){ return document.getElementById(id); }
  function msg(t){ var e=el('mLoadMsg'); if(e) e.textContent=t; }
  function pct(p){ var b=el('mLoadBar'); if(b) b.style.width=Math.max(0,Math.min(100,p*100)).toFixed(1)+'%'; }
  function showRetry(){ var r=el('mLoadRetry'); if(r) r.style.display='inline-block'; }
  function onErr(e){
    var m=String((e&&e.message)||e||'网络异常');
    if(/timeout|abort/i.test(m)) msg('加载超时：当前网络访问 GitHub Pages 较慢，请切换 Wi-Fi / 移动网络后点击「重新加载」。');
    else if(/Failed to fetch|NetworkError|Load failed/i.test(m)) msg('题库数据下载失败：当前网络可能无法访问页面资源，请检查网络后重试。');
    else msg('题库加载失败：'+m);
    showRetry();
  }
  function fetchText(url, timeoutMs){
    return new Promise(function(resolve,reject){
      var ctrl=('AbortController' in window)?new AbortController():null;
      var done=false;
      var timer=setTimeout(function(){ if(done) return; done=true; if(ctrl){ try{ctrl.abort();}catch(e){} } reject(new Error('timeout')); },timeoutMs||60000);
      fetch(url, ctrl?{signal:ctrl.signal}:undefined).then(function(res){
        if(!res.ok) throw new Error('HTTP '+res.status);
        var total=+(res.headers.get('Content-Length')||0);
        if(!res.body||!res.body.getReader){ return res.text(); }
        var reader=res.body.getReader(), chunks=[], got=0;
        function pump(){
          return reader.read().then(function(r){
            if(r.done){
              var out=new Uint8Array(got), off=0;
              for(var i=0;i<chunks.length;i++){ out.set(chunks[i],off); off+=chunks[i].length; }
              return new TextDecoder('utf-8').decode(out);
            }
            chunks.push(r.value); got+=r.value.length;
            if(total){ pct(got/total); msg('正在加载题库数据… '+(got/1024|0)+' KB'); }
            else { pct(Math.min(.9,.1+got/1600000)); msg('正在加载题库数据… 已下载 '+(got/1024|0)+' KB'); }
            return pump();
          });
        }
        return pump();
      }).then(function(text){ if(done) return; done=true; clearTimeout(timer); resolve(text); })
        .catch(function(e){ if(done) return; done=true; clearTimeout(timer); reject(e); });
    });
  }
  function start(text){
    var data;
    try{ data=JSON.parse(text); }catch(e){ msg('题库数据解析失败，请点击「重新加载」'); showRetry(); return; }
    window.__BANK_DATA=data; window.__MAT_URL='assets/materials.json?v='+VER;
    pct(1); msg('数据已就绪，正在渲染页面…');
    var s=document.createElement('script');
    s.src='assets/app.js?v='+VER;
    s.onload=function(){
      var ov=el('mLoad'); if(ov&&ov.parentNode) ov.parentNode.removeChild(ov);
      setTimeout(function(){ try{ if(typeof loadMaterials==='function') loadMaterials(null); }catch(e){} },1200);
    };
    s.onerror=function(){ msg('页面脚本加载失败，请检查网络后点击「重新加载」'); showRetry(); };
    document.body.appendChild(s);
  }
  msg('正在加载题库数据…');
  fetchText('assets/bank.json?v='+VER, 60000).then(start).catch(onErr);
})();
</script>
"""


def build_web(data, app_js):
    """生成拆包网页版：HTML 壳秒开，题库 JSON/脚本/导图按需加载。
    同时写入仓库根目录（兼容 Pages 分支部署）和 docs/（兼容 Actions 部署），两边内容一致。"""
    import shutil
    assets = ROOT / "assets"
    maps_dir = assets / "maps"
    maps_dir.mkdir(parents=True, exist_ok=True)
    core = {k: v for k, v in data.items() if k != "materials"}
    mat = json.loads(json.dumps(data.get("materials", {})))
    used = set()
    for m in mat.get("mindmaps", []):
        d = m.pop("data", "")
        if isinstance(d, str) and d.startswith("data:image/") and "," in d:
            head, b64 = d.split(",", 1)
            ext = "png" if "png" in head else ("webp" if "webp" in head else "jpg")
            fn = re.sub(r"[^A-Za-z0-9_-]", "_", str(m.get("id", "map"))) + "." + ext
            (maps_dir / fn).write_bytes(base64.b64decode(b64))
            m["src"] = "assets/maps/" + fn
            used.add(fn)
    for f in maps_dir.iterdir():
        if f.is_file() and f.name not in used:
            f.unlink()
    core_s = json.dumps(core, ensure_ascii=False, separators=(",", ":"))
    mat_s = json.dumps(mat, ensure_ascii=False, separators=(",", ":"))
    ver = hashlib.sha1((core_s + mat_s + app_js).encode("utf-8")).hexdigest()[:8]
    for m in mat.get("mindmaps", []):
        if "src" in m:
            m["src"] = m["src"] + "?v=" + ver
    mat_s = json.dumps(mat, ensure_ascii=False, separators=(",", ":"))
    (assets / "app.js").write_text(app_js, encoding="utf-8")
    (assets / "bank.json").write_text(core_s, encoding="utf-8")
    (assets / "materials.json").write_text(mat_s, encoding="utf-8")
    m = re.search(r'<script id="app-js">(.*?)</script>', HTML, re.S)
    shell = HTML.replace("__DATA__", "").replace(m.group(0), WEB_LOADER.replace("__VER__", ver))
    # 若部署方在本地放置了 assets/sync-config.js（不入仓库），仅内联到本机 index.html，
    # 公开的 docs/index.html 保持无预置配置，避免本机配置进入公开仓库。
    public_shell = shell
    cfg_file = assets / "sync-config.js"
    if cfg_file.exists():
        cfg_js = cfg_file.read_text(encoding="utf-8")
        shell = shell.replace("</head>", "<script>\n" + cfg_js + "\n</script>\n</head>", 1)
    (ROOT / "index.html").write_text(shell, encoding="utf-8")
    WEB_DIR.mkdir(parents=True, exist_ok=True)
    (WEB_DIR / "index.html").write_text(public_shell, encoding="utf-8")
    (WEB_DIR / ".nojekyll").write_text("", encoding="utf-8")
    # docs/ 同步一份 assets，供 Actions 工作流部署
    docs_assets = WEB_DIR / "assets"
    if docs_assets.resolve() != assets.resolve():
        # 只增量同步，避免删除整个资源目录导致部署中断或触发批量删除保护。
        # 本机预置的 sync-config.js 不进入公开仓库 docs/，仅内联到本机 index.html。
        shutil.copytree(assets, docs_assets, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("sync-config.js"))
        stray = docs_assets / "sync-config.js"
        if stray.exists():
            stray.unlink()
    return ver, len(core_s), len(mat_s)


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    OUT.write_text(HTML.replace("__DATA__", payload), encoding="utf-8")
    print(f"OK: {OUT} ({OUT.stat().st_size:,} bytes, {len(data['questions'])} questions)")
    m = re.search(r'<script id="app-js">(.*?)</script>', HTML, re.S)
    app_js = m.group(1)
    ver, core_len, mat_len = build_web(data, app_js)
    shell_size = (ROOT / "index.html").stat().st_size
    n_maps = len(list((ROOT / "assets" / "maps").iterdir()))
    print(f"OK WEB: index.html {shell_size:,} bytes (ver {ver}); app.js {(ROOT/'assets'/'app.js').stat().st_size:,} bytes; bank.json {core_len:,} bytes; materials.json {mat_len:,} bytes; maps {n_maps} files")


if __name__ == "__main__":
    main()
