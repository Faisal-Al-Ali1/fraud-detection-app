import html
import json
import math
from pathlib import Path
import lightgbm as lgb
import pandas as pd
import streamlit as st

HERE = Path(__file__).parent
st.set_page_config(
    page_title="كشف الاحتيال المالي",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ----------------------------------------------------------------------------
# Global styles (presentation only)
# ----------------------------------------------------------------------------
CSS = """
<style>
:root{--ink:#f1f5f9;--muted:#9fb0cf;--brand:#6366f1;--brand2:#22d3ee;--ok:#34d399;--bad:#fb7185;--line:rgba(148,163,184,.16)}
html,body,[class*="css"]{font-family:"Segoe UI",Tahoma,"Noto Kufi Arabic",Arial,sans-serif}
.stApp{background:radial-gradient(1100px 520px at 85% -8%,rgba(79,70,229,.22),transparent 60%),radial-gradient(900px 480px at 5% 22%,rgba(8,145,178,.15),transparent 60%),radial-gradient(900px 600px at 50% 110%,rgba(16,185,129,.10),transparent 60%),#070b17;color:var(--ink)}
.stApp::before{content:"";position:fixed;inset:0;z-index:0;pointer-events:none;background:radial-gradient(620px 320px at var(--ax,18%) var(--ay,8%),rgba(99,102,241,.12),transparent 62%);animation:ambient 16s ease-in-out infinite alternate}
@keyframes ambient{0%{opacity:.45;transform:translate3d(-2%,-1%,0) scale(1)}100%{opacity:1;transform:translate3d(2%,2%,0) scale(1.08)}}
header[data-testid="stHeader"]{background:transparent!important;height:0!important}
[data-testid="stToolbar"],[data-testid="stDecoration"],#MainMenu,footer{display:none!important}
[data-testid="stAppViewBlockContainer"],.stMainBlockContainer{max-width:1180px!important;padding:1.4rem 1.25rem 3rem!important}
.stMain{position:relative;z-index:1;direction:rtl}
.stMarkdown{color:var(--ink)}
/* pipeline */
.pipe{display:flex;flex-direction:row;align-items:stretch;gap:8px;margin:18px 0 8px;perspective:1400px}
.pipe-card{flex:1;min-width:0;position:relative;overflow:hidden;border-radius:18px;padding:16px 16px 14px;background:linear-gradient(160deg,rgba(30,41,82,.62),rgba(15,23,42,.66));border:1px solid var(--line);transform-style:preserve-3d;transition:transform .55s cubic-bezier(.2,.8,.2,1),box-shadow .5s,border-color .3s;animation:riseIn .7s cubic-bezier(.2,.8,.2,1) backwards}
.pipe-card:nth-child(1){animation-delay:.05s}.pipe-card:nth-child(3){animation-delay:.15s}.pipe-card:nth-child(5){animation-delay:.25s}.pipe-card:nth-child(7){animation-delay:.35s}
.pipe-card::after{content:"";position:absolute;inset:0;background:linear-gradient(115deg,transparent 32%,rgba(129,140,248,.16) 50%,transparent 68%);transform:translateX(125%);transition:transform .9s ease;pointer-events:none}
.pipe-card:hover{transform:rotateX(9deg) rotateY(-9deg) translateY(-6px);border-color:rgba(129,140,248,.55);box-shadow:0 26px 44px -24px rgba(2,6,23,.95),0 0 36px -14px rgba(99,102,241,.85);z-index:2}
.pipe-card:hover::after{transform:translateX(-125%)}
.pipe-ico{width:38px;height:38px;border-radius:12px;display:grid;place-items:center;font-size:19px;margin-bottom:9px;background:linear-gradient(145deg,rgba(99,102,241,.38),rgba(34,211,238,.18));border:1px solid rgba(129,140,248,.38);box-shadow:0 10px 20px -10px rgba(99,102,241,.85);transform:translateZ(24px)}
.pipe-card b{display:block;font-size:15px;color:#f8fafc;margin-bottom:3px}
.pipe-card span{display:block;font-size:12.5px;line-height:1.7;color:var(--muted)}
.pipe-arrow{flex:0 0 16px;display:grid;place-items:center;color:#5b6b8c;font-size:20px;font-weight:700;animation:arrowPulse 1.9s ease-in-out infinite}
@keyframes arrowPulse{50%{color:#818cf8;transform:translateX(-3px)}}
@keyframes riseIn{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
@keyframes riseUp{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
/* tabs */
.stTabs [role="tablist"]{display:flex;gap:8px;width:100%;padding:7px;border-radius:16px;background:rgba(15,23,42,.62);border:1px solid var(--line);justify-content:flex-start}
.stTabs [role="tab"]{display:flex;align-items:center;padding:11px 18px!important;border-radius:11px!important;border:0!important;background:transparent!important;color:#93a4c3!important;cursor:pointer;transition:background .25s,color .25s,box-shadow .25s}
.stTabs [role="tab"]:hover{color:#e2e8f0!important;background:rgba(99,102,241,.14)!important}
.stTabs [role="tab"][aria-selected="true"]{background:linear-gradient(135deg,rgba(99,102,241,.95),rgba(8,145,178,.9))!important;color:#fff!important;box-shadow:0 12px 26px -12px rgba(99,102,241,.95)}
.stTabs [role="tab"] p{font-size:14.5px!important;font-weight:700!important;margin:0!important;color:inherit!important}
.stTabs [role="tab"] .react-aria-SelectionIndicator,.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{display:none!important}
.stTabs [role="tabpanel"]{margin-top:16px;border-radius:22px;padding:24px 24px 26px!important;background:linear-gradient(165deg,rgba(18,28,54,.74),rgba(10,17,36,.74));border:1px solid var(--line);box-shadow:0 34px 64px -44px rgba(0,0,0,.95),inset 0 1px 0 rgba(255,255,255,.04);animation:riseIn .55s cubic-bezier(.2,.8,.2,1) backwards}
.sec{display:flex;align-items:center;gap:10px;margin:0 0 4px;font-size:18px;font-weight:800;color:#f8fafc;line-height:1.5}
.sec .bar{width:4px;height:22px;border-radius:4px;background:linear-gradient(180deg,#818cf8,#22d3ee);box-shadow:0 0 12px rgba(99,102,241,.85)}
.sec-sub{color:var(--muted);font-size:13.5px;line-height:1.85;margin:0 0 14px}
/* widgets */
.stNumberInput label,.stSelectbox label,.stSlider label,.stRadio label p{color:#cbd5e1!important;font-weight:600!important;font-size:14px!important}
div[data-baseweb="select"] > div{background:rgba(9,15,32,.86)!important;border:1px solid rgba(129,140,248,.22)!important;border-radius:12px!important;min-height:44px;color:#e2e8f0!important;transition:border-color .2s,box-shadow .2s}
div[data-baseweb="select"] > div:hover{border-color:rgba(129,140,248,.55)!important}
div[data-baseweb="select"] > div:focus-within{border-color:#818cf8!important;box-shadow:0 0 0 3px rgba(99,102,241,.2)!important}
div[data-baseweb="select"] svg{color:#94a3b8}
div[data-baseweb="select"] span{color:#e2e8f0}
[data-testid="stNumberInputContainer"]{background:rgba(9,15,32,.86)!important;border:1px solid rgba(129,140,248,.22)!important;border-radius:12px!important;transition:border-color .2s,box-shadow .2s}
[data-testid="stNumberInputContainer"]:focus-within{border-color:#818cf8!important;box-shadow:0 0 0 3px rgba(99,102,241,.2)!important}
[data-testid="stNumberInputContainer"] input{background:transparent!important;color:#f1f5f9!important;-webkit-text-fill-color:#f1f5f9!important;font-weight:600}
[data-testid="stNumberInputContainer"] button{background:transparent!important;border:0!important;color:#94a3b8!important}
[data-testid="stNumberInputContainer"] button:hover{color:#fff!important;background:rgba(99,102,241,.18)!important}
[data-testid="stAlert"]{border-radius:14px!important;border:1px solid rgba(129,140,248,.25)!important;background:rgba(30,41,82,.55)!important;color:#dbe4ff!important}
[data-testid="stButton"],.st-key-check_manual,.st-key-draw_random{width:100%!important}
.stButton > button{width:100%!important;min-height:48px;border-radius:14px!important;font-weight:800!important;font-size:15.5px!important;border:1px solid rgba(129,140,248,.35)!important;transition:transform .2s,box-shadow .25s,filter .2s}
.stButton > button[kind="primary"],.stButton > button[data-testid="stBaseButton-primary"]{background:linear-gradient(135deg,#6366f1 0%,#4f46e5 45%,#0891b2 100%)!important;color:#fff!important;box-shadow:0 16px 32px -14px rgba(79,70,229,.9),inset 0 1px 0 rgba(255,255,255,.25)!important}
.stButton > button:hover{transform:translateY(-2px);filter:brightness(1.08)}
.stButton > button:active{transform:translateY(0) scale(.99)}
[data-testid="stTable"] table{width:100%;table-layout:fixed;border-collapse:separate;border-spacing:0;background:rgba(9,15,32,.6);border-radius:14px;overflow:hidden;border:1px solid var(--line)}
[data-testid="stTable"] thead th:first-child{width:46%}
[data-testid="stTable"] thead th:last-child{width:54%}
[data-testid="stTable"] thead th{background:linear-gradient(135deg,rgba(99,102,241,.35),rgba(8,145,178,.22))!important;color:#e0e7ff!important;font-weight:800!important;padding:11px 16px!important;border:0!important}
[data-testid="stTable"] tbody th{background:transparent!important;color:#cbd5e1!important;font-weight:600!important;padding:9px 16px!important;border-top:1px solid rgba(148,163,184,.1)!important}
[data-testid="stTable"] td{padding:9px 16px!important;border-top:1px solid rgba(148,163,184,.1)!important;color:#f8fafc!important;font-weight:700!important;font-variant-numeric:tabular-nums;background:transparent!important}
[data-testid="stTable"] tbody tr:nth-child(even) td,[data-testid="stTable"] tbody tr:nth-child(even) th{background:rgba(148,163,184,.045)!important}
/* verdict */
.verdict{display:flex;align-items:center;gap:22px;margin-top:22px;padding:20px 22px;border-radius:22px;position:relative;overflow:hidden;transform-origin:center top;animation:flipIn .7s cubic-bezier(.2,.8,.2,1) both}
.verdict.bad{background:linear-gradient(135deg,rgba(244,63,94,.17),rgba(15,23,42,.8) 55%);border:1px solid rgba(251,113,133,.42);box-shadow:0 26px 52px -32px rgba(244,63,94,.7),inset 0 1px 0 rgba(255,255,255,.06)}
.verdict.ok{background:linear-gradient(135deg,rgba(16,185,129,.16),rgba(15,23,42,.8) 55%);border:1px solid rgba(52,211,153,.42);box-shadow:0 26px 52px -32px rgba(16,185,129,.6),inset 0 1px 0 rgba(255,255,255,.06)}
.verdict::before{content:"";position:absolute;inset:0;pointer-events:none;background:linear-gradient(110deg,transparent 35%,rgba(255,255,255,.08) 50%,transparent 65%);transform:translateX(120%);animation:verdictShine 1.7s .35s ease-out both}
@keyframes verdictShine{to{transform:translateX(-120%)}}
@keyframes flipIn{from{opacity:0;transform:perspective(900px) rotateX(-18deg) translateY(18px) scale(.98)}to{opacity:1;transform:none}}
.gauge-wrap{position:relative;flex:0 0 132px;width:132px;height:132px;display:grid;place-items:center}
.gauge{position:absolute;inset:0;width:100%;height:100%;transform:rotate(-90deg)}
.gauge-track{fill:none;stroke:rgba(148,163,184,.15);stroke-width:9}
.gauge-meter{fill:none;stroke-width:9;stroke-linecap:round;stroke-dashoffset:326.7;animation:gaugeFill 1.15s .2s cubic-bezier(.2,.8,.2,1) forwards}
@keyframes gaugeFill{to{stroke-dashoffset:var(--off)}}
.gauge-center{position:relative;z-index:1;text-align:center;line-height:1.15}
.gauge-center b{display:block;font-size:25px;font-weight:800;color:#f8fafc;direction:ltr}
.gauge-center span{display:block;font-size:10.5px;font-weight:600;color:#93a4c3;margin-top:4px}
.verdict-info{min-width:0;flex:1}
.verdict-chip{display:inline-flex;align-items:center;gap:8px;padding:7px 14px;border-radius:999px;font-size:14.5px;font-weight:800}
.verdict.bad .verdict-chip{background:rgba(251,113,133,.16);color:#fecdd3;border:1px solid rgba(251,113,133,.42)}
.verdict.ok .verdict-chip{background:rgba(52,211,153,.14);color:#a7f3d0;border:1px solid rgba(52,211,153,.42)}
.verdict-sub{margin-top:10px;color:#a9b8d6;font-size:13.5px;line-height:1.8}
/* factors */
.factors{margin-top:14px;padding:18px 20px;border-radius:20px;background:rgba(9,15,32,.55);border:1px solid var(--line);animation:riseUp .7s .15s backwards}
.factors-title{font-size:14.5px;font-weight:800;color:#e2e8f0;margin-bottom:12px}
.factor{display:flex;align-items:center;gap:12px;margin:10px 0}
.factor-name{flex:0 0 190px;font-size:13.5px;color:#cbd5e1;font-weight:600}
.factor-track{flex:1;height:8px;border-radius:99px;background:rgba(148,163,184,.12);overflow:hidden}
.factor-fill{display:block;height:100%;border-radius:99px;transform-origin:right center;animation:barGrow 1s .3s cubic-bezier(.2,.8,.2,1) both}
.factor-fill.up{background:linear-gradient(90deg,#fb7185,#f43f5e)}
.factor-fill.down{background:linear-gradient(90deg,#34d399,#22d3ee)}
.factor-tag{flex:0 0 118px;text-align:left;font-size:12.5px;font-weight:700}
.factor-tag.up{color:#fda4af}
.factor-tag.down{color:#6ee7b7}
@keyframes barGrow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
/* performance */
.perf .tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:14px}
.perf .tile{position:relative;overflow:hidden;border-radius:18px;padding:16px 18px 15px;background:linear-gradient(160deg,rgba(30,41,82,.62),rgba(10,17,36,.72));border:1px solid var(--line);animation:riseUp .7s backwards}
.perf .tile:nth-child(1){animation-delay:.05s}.perf .tile:nth-child(2){animation-delay:.15s}.perf .tile:nth-child(3){animation-delay:.25s}
.perf .tile span{display:block;font-size:12.5px;font-weight:700;letter-spacing:.4px;color:#93a4c3;margin-bottom:6px}
.perf .tile b{display:block;font-size:32px;font-weight:800;line-height:1.2;background:linear-gradient(90deg,#e0e7ff,#a5b4fc 55%,#67e8f9);-webkit-background-clip:text;background-clip:text;color:transparent}
.perf .tile-bar{height:5px;border-radius:99px;background:rgba(148,163,184,.14);margin-top:12px;overflow:hidden}
.perf .tile-bar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#6366f1,#22d3ee);transform-origin:right center;animation:barGrow 1.1s .3s cubic-bezier(.2,.8,.2,1) both}
.perf .grid2{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:14px}
.perf .panel{border-radius:18px;padding:16px 18px;background:rgba(9,15,32,.55);border:1px solid var(--line);animation:riseUp .7s backwards}
.perf .grid2 .panel:nth-child(1){animation-delay:.2s}.perf .grid2 .panel:nth-child(2){animation-delay:.3s}.perf .cost{animation-delay:.4s}
.perf .panel h4{margin:0 0 12px;font-size:14.5px;font-weight:800;color:#e2e8f0}
.perf .hbar{display:flex;align-items:center;gap:10px;margin:9px 0}
.perf .hbar .lbl{flex:0 0 92px;font-size:13px;color:#a9b8d6}
.perf .hbar .track{flex:1;height:10px;border-radius:99px;background:rgba(148,163,184,.12);overflow:hidden}
.perf .hbar .fill{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#6366f1,#22d3ee);transform-origin:right center;animation:barGrow 1.1s .35s cubic-bezier(.2,.8,.2,1) both}
.perf .hbar .fill.rose{background:linear-gradient(90deg,#fb7185,#f43f5e)}
.perf .hbar .fill.dim{background:linear-gradient(90deg,#475569,#64748b)}
.perf .hbar b{flex:0 0 80px;text-align:left;font-size:13px;color:#f1f5f9;direction:ltr}
.perf .split{display:flex;height:14px;border-radius:99px;overflow:hidden;background:rgba(148,163,184,.12);gap:2px}
.perf .split i{display:block;height:100%;transform-origin:right center;animation:barGrow 1.1s .4s cubic-bezier(.2,.8,.2,1) both}
.perf .split .caught{background:linear-gradient(90deg,#34d399,#22d3ee)}
.perf .split .missed{background:linear-gradient(90deg,#fb7185,#f43f5e)}
.perf .legend{display:flex;flex-wrap:wrap;gap:14px;margin-top:12px;font-size:12.5px;color:#cbd5e1}
.perf .legend span{display:inline-flex;align-items:center;gap:6px}
.perf .dot{width:8px;height:8px;border-radius:50%;display:inline-block}
.perf .dot.ok{background:#34d399;box-shadow:0 0 8px #34d399}
.perf .dot.bad{background:#fb7185;box-shadow:0 0 8px #fb7185}
.perf .mini{margin-top:10px;font-size:12px;color:#8fa1c0;line-height:1.7}
.perf .saving{margin-top:11px;display:inline-flex;align-items:center;gap:8px;padding:8px 14px;border-radius:999px;background:rgba(52,211,153,.12);border:1px solid rgba(52,211,153,.35);color:#a7f3d0;font-size:13px;font-weight:700}
.perf .saving b{font-size:16px;color:#6ee7b7}
.perf .note{margin-top:10px;padding:12px 16px;border-radius:14px;background:rgba(99,102,241,.08);border:1px solid rgba(129,140,248,.2);color:#c7d2fe;font-size:13.5px;line-height:1.9}
.foot{text-align:center;color:#64748b;font-size:12.5px;margin-top:26px;line-height:1.9}
@media (max-width:820px){.pipe{flex-wrap:wrap}.pipe-card{flex:1 1 44%}.pipe-arrow{display:none}.perf .tiles{grid-template-columns:1fr}.perf .grid2{grid-template-columns:1fr}}
@media (max-width:640px){.verdict{flex-direction:column;align-items:flex-start}.factor{flex-wrap:wrap}.factor-name{flex-basis:100%}.factor-tag{flex:0 0 auto;text-align:right}.stTabs [data-baseweb="tab"]{padding:10px 12px;font-size:13px}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Hero: animated 3D scene (pure CSS 3D + pointer tilt, no external libraries)
# ----------------------------------------------------------------------------
HERO = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
*{box-sizing:border-box}
html,body{margin:0;height:100%;background:transparent;font-family:"Segoe UI",Tahoma,"Noto Kufi Arabic",Arial,sans-serif;color:#f8fafc;overflow:hidden}
.hero{position:relative;height:100%;border-radius:28px;overflow:hidden;display:flex;align-items:center;justify-content:space-between;gap:24px;padding:34px 46px;background:radial-gradient(820px 380px at 88% -12%,rgba(99,102,241,.42),transparent 62%),radial-gradient(680px 380px at 6% 112%,rgba(6,182,212,.30),transparent 62%),linear-gradient(135deg,#0b1228 0%,#101c40 52%,#091226 100%);border:1px solid rgba(148,163,184,.18);box-shadow:inset 0 1px 0 rgba(255,255,255,.08),0 34px 70px -38px rgba(0,0,0,.9)}
.grid{position:absolute;inset:auto -20% -48% -20%;height:72%;pointer-events:none;background-image:linear-gradient(rgba(129,140,248,.22) 1px,transparent 1px),linear-gradient(90deg,rgba(129,140,248,.22) 1px,transparent 1px);background-size:46px 46px;transform:perspective(520px) rotateX(62deg);transform-origin:top center;-webkit-mask-image:linear-gradient(to bottom,transparent,black 30%,transparent 96%);mask-image:linear-gradient(to bottom,transparent,black 30%,transparent 96%);animation:gridMove 3.2s linear infinite}
@keyframes gridMove{to{background-position:0 46px,0 0}}
.orb{position:absolute;border-radius:50%;filter:blur(56px);opacity:.55;pointer-events:none;animation:orb 12s ease-in-out infinite alternate}
.orb.a{width:250px;height:250px;background:#4f46e5;top:-100px;left:20%}
.orb.b{width:230px;height:230px;background:#0891b2;bottom:-110px;right:4%;animation-delay:-5s}
@keyframes orb{to{transform:translate3d(34px,26px,0) scale(1.18)}}
.scan{position:absolute;left:0;right:0;top:-25%;height:24%;pointer-events:none;background:linear-gradient(180deg,transparent,rgba(56,189,248,.09),transparent);animation:scan 7s linear infinite}
@keyframes scan{to{top:125%}}
.copy{position:relative;z-index:3;max-width:600px;min-width:0}
.eyebrow{display:inline-flex;align-items:center;gap:9px;padding:7px 14px;border-radius:999px;background:rgba(99,102,241,.16);border:1px solid rgba(129,140,248,.42);color:#c7d2fe;font-size:13px;font-weight:700;animation:rise .8s .05s backwards}
.eyebrow i{width:8px;height:8px;border-radius:50%;background:#34d399;box-shadow:0 0 0 0 rgba(52,211,153,.75);animation:ping 2s infinite}
@keyframes ping{70%{box-shadow:0 0 0 8px rgba(52,211,153,0)}100%{box-shadow:0 0 0 0 rgba(52,211,153,0)}}
h1{margin:14px 0 10px;font-size:clamp(28px,3.3vw,44px);line-height:1.28;font-weight:800;letter-spacing:-.3px;animation:rise .8s .15s backwards}
h1 em{font-style:normal;white-space:nowrap;background:linear-gradient(90deg,#818cf8,#22d3ee 55%,#34d399);-webkit-background-clip:text;background-clip:text;color:transparent;background-size:200% auto;animation:shine 5s linear infinite}
@keyframes shine{to{background-position:200% center}}
.sub{margin:0;color:#a9b8d6;font-size:15.5px;line-height:1.9;animation:rise .8s .25s backwards}
.badges{display:flex;flex-wrap:wrap;gap:7px;margin-top:18px;animation:rise .8s .35s backwards}
.badge{font-size:12px;font-weight:600;color:#dbe4ff;padding:6px 10px;border-radius:999px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);white-space:nowrap}
@keyframes rise{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
.stage{position:relative;z-index:2;flex:0 0 330px;height:300px;display:flex;align-items:center;justify-content:center;transform-style:preserve-3d;transform:perspective(1100px) rotateX(var(--rx,0deg)) rotateY(var(--ry,0deg));transition:transform .3s ease-out}
.orbit{position:absolute;border-radius:50%;border:1px solid rgba(129,140,248,.35);animation:orbit 14s linear infinite;pointer-events:none}
.orbit.r1{width:272px;height:272px}
.orbit.r2{width:352px;height:352px;border-color:rgba(34,211,238,.20);animation-duration:24s;animation-direction:reverse}
.orbit::before{content:"";position:absolute;top:-5px;left:50%;width:9px;height:9px;margin-left:-4px;border-radius:50%;background:#22d3ee;box-shadow:0 0 16px #22d3ee}
@keyframes orbit{from{transform:rotateX(72deg) rotateZ(0)}to{transform:rotateX(72deg) rotateZ(360deg)}}
.card{position:relative;width:292px;height:184px;border-radius:20px;overflow:hidden;transform-style:preserve-3d;background:linear-gradient(135deg,rgba(37,49,98,.96),rgba(14,23,52,.97) 46%,rgba(43,28,88,.95));border:1px solid rgba(165,180,252,.38);box-shadow:0 34px 60px -24px rgba(2,6,23,.95),inset 0 1px 0 rgba(255,255,255,.16),0 0 60px -14px rgba(99,102,241,.75);animation:cardFloat 7s ease-in-out infinite alternate}
@keyframes cardFloat{from{transform:translateY(6px) rotateY(-20deg) rotateX(8deg) rotateZ(-2deg)}to{transform:translateY(-10px) rotateY(16deg) rotateX(4deg) rotateZ(2deg)}}
.card::before{content:"";position:absolute;inset:-60%;pointer-events:none;mix-blend-mode:screen;background:conic-gradient(from 0deg,transparent 0 32%,rgba(129,140,248,.30) 42%,rgba(34,211,238,.30) 50%,transparent 60% 100%);animation:sheen 7s linear infinite}
@keyframes sheen{to{transform:rotate(360deg)}}
.card::after{content:"";position:absolute;left:0;right:0;height:36%;top:-40%;pointer-events:none;background:linear-gradient(180deg,transparent,rgba(125,211,252,.16),transparent);animation:cardScan 4.2s ease-in-out infinite}
@keyframes cardScan{0%{top:-40%}60%,100%{top:120%}}
.card .row{position:relative;z-index:2;display:flex;align-items:center;justify-content:space-between;padding:0 20px}
.card .top{margin-top:18px}
.chip{width:40px;height:30px;border-radius:7px;position:relative;background:linear-gradient(135deg,#fde68a,#f59e0b 45%,#d97706);box-shadow:inset 0 0 0 1px rgba(0,0,0,.15),0 4px 10px -4px rgba(245,158,11,.8)}
.chip::before{content:"";position:absolute;inset:6px 8px;border-radius:3px;border:1px solid rgba(120,53,15,.45);border-left:0;border-right:0}
.brand{font-size:12px;font-weight:800;letter-spacing:1.6px;color:#c7d2fe}
.number{margin-top:26px;justify-content:flex-start!important;font-size:16px;font-weight:700;letter-spacing:2.4px;color:#eef2ff;white-space:nowrap;direction:ltr}
.bottom{margin-top:16px}
.bottom small{display:block;font-size:9.5px;letter-spacing:1.2px;color:#8ea2cc;text-transform:uppercase;margin-bottom:3px}
.bottom b{font-size:12px;letter-spacing:1.1px;color:#e2e8f0;font-weight:700}
.chip-float{position:absolute;z-index:4;display:flex;align-items:center;gap:7px;padding:8px 12px;border-radius:12px;background:rgba(9,15,32,.82);border:1px solid rgba(129,140,248,.4);box-shadow:0 16px 30px -16px rgba(0,0,0,.9);font-size:11.5px;font-weight:700;color:#dbe4ff;white-space:nowrap;pointer-events:none;animation:floaty 5s ease-in-out infinite alternate}
.chip-float.a{top:18px;left:-14px}
.chip-float.b{bottom:16px;right:-18px;animation-delay:-2.4s}
.chip-float i{width:8px;height:8px;border-radius:50%;background:#34d399;box-shadow:0 0 10px #34d399}
.chip-float.b i{background:#818cf8;box-shadow:0 0 10px #818cf8}
@keyframes floaty{to{transform:translateY(-9px)}}
@media (max-width:820px){.stage{display:none}.hero{padding:26px 24px;justify-content:center}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>
</head>
<body>
<div class="hero" id="hero">
<div class="grid"></div><div class="orb a"></div><div class="orb b"></div><div class="scan"></div>
<div class="copy">
<div class="eyebrow"><i></i> نظام إنذار مبكر مدعوم بـ LightGBM</div>
<h1>كشف الاحتيال المالي <em>بذكاء فوري</em></h1>
<p class="sub">افحص عملية الشراء بالبطاقة خلال ثانية: احتمال الاحتيال، أهم العوامل وراء القرار، وتجربة مباشرة على عمليات حقيقية ما شافها المودل.</p>
<div class="badges"><span class="badge">11 معلومة مفهومة</span><span class="badge">حد الإنذار __THRESHOLD__</span><span class="badge">يعمل بدون إنترنت</span></div>
</div>
<div class="stage" id="stage">
<div class="orbit r1"></div><div class="orbit r2"></div>
<div class="card">
<div class="row top"><div class="chip"></div><div class="brand">FRAUD SHIELD</div></div>
<div class="row number">••••&nbsp;&nbsp;••••&nbsp;&nbsp;••••&nbsp;&nbsp;2026</div>
<div class="row bottom"><div><small>card holder</small><b>SECURE PAY</b></div><div><small>expires</small><b>12/26</b></div></div>
</div>
<div class="chip-float a"><i></i> تحليل فوري</div>
<div class="chip-float b"><i></i> 11 ميزة</div>
</div>
</div>
<script>
(function(){
  var hero=document.getElementById("hero"),stage=document.getElementById("stage");
  if(!hero||!stage)return;
  hero.addEventListener("pointermove",function(e){
    var r=hero.getBoundingClientRect();
    var x=(e.clientX-r.left)/r.width-0.5,y=(e.clientY-r.top)/r.height-0.5;
    stage.style.setProperty("--ry",(x*18).toFixed(2)+"deg");
    stage.style.setProperty("--rx",(-y*14).toFixed(2)+"deg");
  });
  hero.addEventListener("pointerleave",function(){
    stage.style.setProperty("--ry","0deg");stage.style.setProperty("--rx","0deg");
  });
})();
</script>
</body>
</html>
"""

PIPELINE = """
<div class="pipe">
<div class="pipe-card"><div class="pipe-ico">📊</div><b>بيانات Kaggle</b><span>IEEE-CIS — 590,540 عملية، 3.5% منها احتيال.</span></div>
<div class="pipe-arrow">←</div>
<div class="pipe-card"><div class="pipe-ico">⚡</div><b>Spark على Colab</b><span>دمج وتنظيف وحساب سلوك البطاقة وحفظ Parquet.</span></div>
<div class="pipe-arrow">←</div>
<div class="pipe-card"><div class="pipe-ico">🧠</div><b>مودل LightGBM</b><span>11 معلومة مفهومة وحد إنذار __THRESHOLD__.</span></div>
<div class="pipe-arrow">←</div>
<div class="pipe-card"><div class="pipe-ico">💳</div><b>تطبيق Streamlit</b><span>يشتغل محلياً على اللابتوب بدون إنترنت.</span></div>
</div>
"""


@st.cache_resource
def load():
    meta = json.loads((HERE / "meta.json").read_text(encoding="utf-8"))
    # model_str avoids problems with Arabic letters in Windows folder names
    model = lgb.Booster(model_str=(HERE / "model.txt").read_text(encoding="utf-8"))
    return meta, model, pd.read_parquet(HERE / "samples.parquet")


meta, model, samples = load()
AR = {
    "TransactionAmt": "المبلغ", "ProductCD": "نوع المنتج", "card4": "شركة البطاقة",
    "card6": "نوع البطاقة", "P_emaildomain": "بريد المشتري", "DeviceType": "نوع الجهاز",
    "hour": "الساعة", "tx_1h": "عمليات سابقة بآخر ساعة",
    "tx_24h": "عمليات سابقة بآخر 24 ساعة", "avg_before": "متوسط المبلغ السابق",
    "amt_ratio": "المبلغ مقارنة بالمتوسط",
}


def encode(row):
    out = {}
    for f in meta["features"]:
        if f in meta["categories"]:
            cats = meta["categories"][f]
            out[f] = cats.index(row[f]) if row[f] in cats else cats.index("other")
        else:
            out[f] = float(row[f])
    return pd.DataFrame([out])[meta["features"]]


def result_html(p, t, top):
    """Presentation only: gauge + verdict + top factors from the same prediction."""
    risk = p >= t
    cls = "bad" if risk else "ok"
    grad = "gBad" if risk else "gOk"
    icon = "🚨" if risk else "✅"
    title = "عملية مشبوهة" if risk else "عملية عادية"
    circumference = 2 * math.pi * 52
    offset = circumference * (1 - min(max(p, 0.0), 1.0))
    max_abs = max((abs(c) for _, c in top), default=1.0) or 1.0
    rows = []
    for f, c in top:
        width = max(8.0, abs(c) / max_abs * 100.0)
        tone = "up" if c > 0 else "down"
        label = "رفع الخطر ⬆️" if c > 0 else "خفّض الخطر ⬇️"
        rows.append(
            f'<div class="factor"><span class="factor-name">{html.escape(AR[f])}</span>'
            f'<div class="factor-track"><span class="factor-fill {tone}" style="width:{width:.1f}%"></span></div>'
            f'<span class="factor-tag {tone}">{label}</span></div>'
        )
    caption = f"النظام بيعطي إنذار إذا الاحتمال {t:.1%} أو أكثر."
    return (
        f'<div class="verdict {cls}" dir="rtl">'
        f'<div class="gauge-wrap"><svg class="gauge" viewBox="0 0 120 120" aria-hidden="true">'
        f'<defs><linearGradient id="gBad" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#fb7185"/><stop offset="100%" stop-color="#f43f5e"/></linearGradient>'
        f'<linearGradient id="gOk" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#34d399"/><stop offset="100%" stop-color="#22d3ee"/></linearGradient></defs>'
        f'<circle class="gauge-track" cx="60" cy="60" r="52"/>'
        f'<circle class="gauge-meter" cx="60" cy="60" r="52" stroke="url(#{grad})" style="stroke-dasharray:{circumference:.1f};--off:{offset:.1f}"/>'
        f'</svg><div class="gauge-center"><b>{p:.1%}</b><span>احتمال الاحتيال</span></div></div>'
        f'<div class="verdict-info"><div class="verdict-chip">{icon} {title}</div>'
        f'<div class="verdict-sub">{caption}</div></div></div>'
        f'<div class="factors" dir="rtl"><div class="factors-title">أهم العوامل بالقرار:</div>{"".join(rows)}</div>'
    )


def show(row):
    x = encode(row)
    p = float(model.predict(x)[0])
    t = meta["threshold"]
    contrib = model.predict(x, pred_contrib=True)[0][:-1]
    top = sorted(zip(meta["features"], contrib), key=lambda a: -abs(a[1]))[:4]
    st.markdown(result_html(p, t, top), unsafe_allow_html=True)
    return p >= t


def perf_html(m):
    """Presentation only: every number comes from meta.json metrics."""
    pr_max = max(m["pr_auc"], m["fraud_rate"]) or 1.0
    cost_max = max(m["cost_without_model"], m["cost_with_model"]) or 1.0
    pr_rand_w = max(3.0, m["fraud_rate"] / pr_max * 100.0)
    with_w = m["cost_with_model"] / cost_max * 100.0
    saved_pct = (1 - m["cost_with_model"] / m["cost_without_model"]) * 100.0
    saved_usd = m["cost_without_model"] - m["cost_with_model"]
    caught_w = m["tp"] / (m["tp"] + m["fn"]) * 100.0
    missed_w = 100.0 - caught_w
    return (
        f'<div class="perf" dir="rtl">'
        f'<div class="tiles">'
        f'<div class="tile"><span>Precision</span><b>{m["precision"]:.1%}</b><div class="tile-bar"><i style="width:{max(2.0, m["precision"] * 100):.1f}%"></i></div></div>'
        f'<div class="tile"><span>Recall</span><b>{m["recall"]:.1%}</b><div class="tile-bar"><i style="width:{m["recall"] * 100:.1f}%"></i></div></div>'
        f'<div class="tile"><span>PR-AUC</span><b>{m["pr_auc"]:.3f}</b><div class="tile-bar"><i style="width:{m["pr_auc"] / pr_max * 100:.1f}%"></i></div></div>'
        f'</div>'
        f'<div class="grid2">'
        f'<div class="panel"><h4>PR-AUC مقابل التخمين العشوائي</h4>'
        f'<div class="hbar"><span class="lbl">المودل</span><div class="track"><span class="fill" style="width:100%"></span></div><b>{m["pr_auc"]:.3f}</b></div>'
        f'<div class="hbar"><span class="lbl">تخمين عشوائي</span><div class="track"><span class="fill dim" style="width:{pr_rand_w:.1f}%"></span></div><b>{m["fraud_rate"]:.3f}</b></div>'
        f'<div class="mini">كل ما زاد PR-AUC عن نسبة الاحتيال ({m["fraud_rate"]:.2%})، كان المودل أفضل من التخمين العشوائي.</div></div>'
        f'<div class="panel"><h4>كشف الاحتيال على بيانات الاختبار</h4>'
        f'<div class="split"><i class="caught" style="width:{caught_w:.1f}%"></i><i class="missed" style="width:{missed_w:.1f}%"></i></div>'
        f'<div class="legend"><span><i class="dot ok"></i>كشفها المودل: {m["tp"]:,}</span><span><i class="dot bad"></i>فاتته: {m["fn"]:,}</span></div>'
        f'<div class="mini">من أصل {m["n_fraud"]:,} عملية احتيال ضمن {m["n_test"]:,} عملية اختبار ما شافها المودل وقت التدريب.</div></div>'
        f'</div>'
        f'<div class="panel cost"><h4>تقدير الخسارة على بيانات الاختبار</h4>'
        f'<div class="hbar"><span class="lbl">بدون مودل</span><div class="track"><span class="fill rose" style="width:100%"></span></div><b>${m["cost_without_model"]:,.0f}</b></div>'
        f'<div class="hbar"><span class="lbl">مع المودل</span><div class="track"><span class="fill" style="width:{with_w:.1f}%"></span></div><b>${m["cost_with_model"]:,.0f}</b></div>'
        f'<div class="saving">أقل بـ <b>{saved_pct:.0f}%</b> — توفير ≈ ${saved_usd:,.0f}</div>'
        f'<div class="mini">الفرضيات: الإنذار الكاذب بيكلف 5 دولار، وكل احتيال انكشف بيرجع مبلغه كامل.</div></div>'
        f'<div class="note">نسبة الاحتيال ببيانات الاختبار: {m["fraud_rate"]:.2%}. وقيمة PR-AUC لمودل عشوائي بتساوي نسبة الاحتيال تقريباً ({m["fraud_rate"]:.3f}).</div>'
        f'<div class="note">من {m["n_fraud"]:,} عملية احتيال، المودل كشف {m["tp"]:,} وفاته {m["fn"]:,}. والإنذارات الكاذبة: {m["fp"]:,}.</div>'
        f'</div>'
    )


THRESHOLD_TXT = f"{meta['threshold']:.1%}"
st.iframe(HERO.replace("__THRESHOLD__", THRESHOLD_TXT), height=420)
st.markdown(PIPELINE.replace("__THRESHOLD__", THRESHOLD_TXT), unsafe_allow_html=True)

manual, rand, perf = st.tabs(["🔎 إدخال عملية", "🎲 عملية من بيانات الاختبار", "📊 أداء المودل"])

with manual:
    st.markdown(
        '<div class="sec"><span class="bar"></span>إدخال عملية جديدة</div>'
        '<p class="sec-sub">عبّي تفاصيل العملية واضغط «افحص العملية» — النتيجة بتظهر مباشرة مع أهم العوامل وراء القرار.</p>',
        unsafe_allow_html=True,
    )
    c1, c2 = st.columns(2)
    c = meta["categories"]
    row = {}
    row["TransactionAmt"] = c1.number_input("المبلغ (دولار)", 0.5, 30000.0, 100.0)
    row["ProductCD"] = c2.selectbox("نوع المنتج (رمز)", [v for v in c["ProductCD"] if v != "other"])
    row["card4"] = c1.selectbox("شركة البطاقة", c["card4"])
    row["card6"] = c2.selectbox("نوع البطاقة", c["card6"])
    row["P_emaildomain"] = c1.selectbox("بريد المشتري", c["P_emaildomain"])
    row["DeviceType"] = c2.selectbox("نوع الجهاز", c["DeviceType"])
    row["hour"] = c1.slider("ساعة العملية", 0, 23, 14)
    row["avg_before"] = c2.number_input("متوسط مبلغ العمليات السابقة", 0.5, 30000.0, 100.0)
    row["tx_1h"] = c1.number_input("عمليات سابقة بآخر ساعة", 0, 5000, 0)
    row["tx_24h"] = c2.number_input("عمليات سابقة بآخر 24 ساعة", 0, 50000, 5)
    row["amt_ratio"] = row["TransactionAmt"] / row["avg_before"]
    if row["tx_24h"] < row["tx_1h"]:
        st.warning("عمليات آخر 24 ساعة لازم تكون أكثر من أو تساوي عمليات آخر ساعة.")
    elif st.button("افحص العملية", type="primary", key="check_manual"):
        show(row)

with rand:
    st.markdown(
        '<div class="sec"><span class="bar"></span>جرّب على عملية حقيقية</div>'
        '<p class="sec-sub">عمليات حقيقية ما شافها المودل وقت التدريب. اختار النوع واسحب عملية عشوائية وشوف القرار والإجابة الحقيقية.</p>',
        unsafe_allow_html=True,
    )
    kind = st.radio("اختار من", ["كل العمليات", "عمليات الاحتيال بس"], horizontal=True)
    if st.button("اسحب عملية عشوائية", type="primary", key="draw_random"):
        pool = samples if kind == "كل العمليات" else samples[samples["isFraud"] == 1]
        r = pool.sample(1).iloc[0].to_dict()
        st.table(pd.DataFrame({"القيمة": {AR[f]: (f"{r[f]:.2f}" if isinstance(r[f], float) else str(r[f]))
                                          for f in meta["features"]}}))
        flagged = show(r)
        st.info("الإجابة الحقيقية: " + ("احتيال" if r["isFraud"] else "عملية عادية"))
        st.write("المودل جاوب صح ✔️" if flagged == bool(r["isFraud"]) else "المودل أخطأ بهاي العملية ❌")

with perf:
    st.markdown(
        '<div class="sec"><span class="bar"></span>أداء المودل</div>'
        '<p class="sec-sub">النتائج على بيانات اختبار ما شافها المودل وقت التدريب.</p>',
        unsafe_allow_html=True,
    )
    st.markdown(perf_html(meta["metrics"]), unsafe_allow_html=True)

st.markdown(
    '<div class="foot">مشروع Big Data • IEEE-CIS Fraud Detection • LightGBM + Streamlit</div>',
    unsafe_allow_html=True,
)
