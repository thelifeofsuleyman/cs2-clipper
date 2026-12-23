"""Self-contained HTML pages (inline CSS + vanilla JS).

Kept as Python strings so PyInstaller has no template/static files to locate.
The pages are static shells; all data flows through the JSON API in web.py.
"""

from .brand import logo_svg

_BASE_CSS = """
:root{
  --bg:#101216; --panel:#171a20; --panel2:#20242c; --line:#2b303a; --line2:#3b424f;
  --txt:#eff1f5; --muted:#a6afbd; --faint:#858e9e;
  --accent:#d6f582; --accent-bg:#252d20; --accent-line:#3e4b2b;
  --accent2:#94bcff; --ok:#75dcb5; --warn:#f5bd65; --err:#ff818e;
  --r:10px; --r2:14px; --shadow:0 10px 30px rgba(0,0,0,.45);
}
*{box-sizing:border-box}
html{color-scheme:dark}
body{margin:0;color:var(--txt);background:var(--bg);
  font:14px/1.55 'Segoe UI Variable Text','Segoe UI',system-ui,-apple-system,sans-serif}
[hidden]{display:none!important}
:focus-visible{outline:2px solid var(--accent2);outline-offset:3px}
.skip-content{position:fixed;inset:8px auto auto 8px;z-index:70;padding:8px 12px;background:var(--panel);color:var(--txt);border-radius:var(--r)}
.skip-content:not(:focus){clip-path:inset(50%);pointer-events:none}
a{color:var(--accent2);text-decoration:none}
.ico{width:18px;height:18px;flex:none;fill:none;stroke:currentColor;stroke-width:2;
  stroke-linecap:round;stroke-linejoin:round}
button{font:inherit;cursor:pointer;border:1px solid var(--line);border-radius:var(--r);
  padding:9px 14px;background:var(--panel2);color:var(--txt);font-weight:500;
  display:inline-flex;align-items:center;gap:8px;transition:.14s}
button:hover{background:#20252e;border-color:var(--line2)}
button:active{transform:translateY(1px)}
button:disabled{opacity:.5;cursor:default}
button.primary{background:var(--accent);border-color:transparent;color:#18201a;font-weight:700}
button.primary:hover:not(:disabled){background:#e6ffac}
button.ghost{background:transparent}
.btn-icon{width:34px;height:34px;padding:0;justify-content:center;color:var(--muted)}
.btn-icon:hover{color:var(--txt)}
.btn-icon.danger:hover{color:var(--err);border-color:var(--err)}
input,select{font:inherit;background:#0f1218;border:1px solid var(--line);color:var(--txt);
  border-radius:var(--r);padding:10px 12px;width:100%;transition:.14s}
input:focus,select:focus{border-color:var(--accent2);box-shadow:0 0 0 3px rgba(76,159,254,.16)}
.search input:focus-visible{outline-offset:-2px}
@media(forced-colors:active){
  :focus-visible,.card .title[contenteditable]:focus{outline:2px solid Highlight;outline-offset:2px}
  .rail .rail-item[aria-current=page]{forced-color-adjust:none;
    background:Highlight;color:HighlightText;border-color:Highlight}
}
header.topbar{display:flex;align-items:center;gap:16px;padding:13px 24px;
  background:#14171c;
  border-bottom:1px solid var(--line);position:sticky;top:0;z-index:20}
.brand{display:flex;align-items:center;gap:11px;font-weight:650;font-size:15px;letter-spacing:.2px}
.brand svg{filter:drop-shadow(0 1px 5px rgba(214,245,130,.16))}
main{width:100%;max-width:min(1560px,96vw);margin:0 auto;padding:clamp(16px,2.2vw,30px) clamp(14px,1.8vw,28px)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,clamp(168px,22vw,270px)),1fr));
  gap:clamp(10px,1.35vw,16px);align-items:start}
.card{background:var(--panel);border:1px solid var(--line);border-radius:var(--r2);overflow:hidden;
  display:flex;flex-direction:column;transition:border-color .16s}
.card:hover,.card:focus-within{border-color:var(--line2)}
.card .thumb{position:relative;aspect-ratio:16/9;background:#05070a;cursor:pointer;overflow:hidden}
.card .thumb img{width:100%;height:100%;object-fit:cover}
.card .thumb-missing,.card .thumb-text{display:grid;place-items:center;background:var(--panel2);
  color:var(--muted);font-size:13px}
.card .thumb-text{background:linear-gradient(145deg,#252a33,#181b21);color:#c3cad5}
.thumb-placeholder{display:grid;justify-items:center;gap:8px;font-weight:600}
.thumb-placeholder-icon{width:40px;height:40px;display:grid;place-items:center;border:1px solid var(--line2);
  border-radius:50%;background:#12151b;color:var(--txt)}
.thumb-placeholder-icon .ico{width:17px;height:17px;fill:currentColor;stroke:none;margin-left:2px}
.card .thumb-missing{cursor:default}
.card .thumb .play{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;
  opacity:.8;transition:.16s;background:linear-gradient(transparent,rgba(0,0,0,.25))}
.card .thumb:hover .play,.card .thumb:focus-visible .play{opacity:1}
.play .pbtn{width:46px;height:46px;border-radius:50%;background:rgba(10,12,16,.82);
  border:1px solid rgba(255,255,255,.25);display:grid;place-items:center}
.play .ico{width:20px;height:20px;fill:#fff;stroke:none;margin-left:2px}
.badge{position:absolute;top:9px;left:9px;background:var(--accent);color:#18201a;font-weight:700;
  font-size:11px;letter-spacing:.3px;padding:3px 8px;border-radius:7px}
.badge.dur{left:auto;right:9px;background:rgba(5,7,10,.78);font-weight:600;color:#d7dce4}
.card .body{padding:13px 14px;display:flex;flex-direction:column;gap:9px}
.card .title{margin:0;font-weight:600;font-size:14px;outline:none;border-radius:6px;line-height:1.35;overflow-wrap:anywhere}
.card .title[contenteditable]:focus{box-shadow:0 0 0 2px var(--accent2);padding:1px 4px;margin:-1px -4px}
.meta{font-size:12px;color:var(--muted);display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.meta .sep{width:3px;height:3px;border-radius:50%;background:var(--faint)}
.targets{display:flex;gap:6px;flex-wrap:wrap}
.tg{font-size:11px;padding:3px 8px 3px 7px;border-radius:20px;border:1px solid var(--line);
  color:var(--muted);display:inline-flex;align-items:center;gap:5px}
.tg::before{content:'';width:6px;height:6px;border-radius:50%;background:var(--faint)}
.tg.ok{color:var(--ok)}.tg.ok::before{background:var(--ok)}
.tg.err{color:var(--err)}.tg.err::before{background:var(--err)}
.card .actions{display:flex;gap:7px;align-items:center;margin-top:2px}
.card .actions button,.card-more summary{padding:4px 8px;min-height:28px;font-size:12px}
.card-more{margin:0;border:0;min-width:0}
.card-more summary{display:list-item;cursor:pointer;color:var(--muted)}
.card-more summary:hover,.card-more[open] summary{color:var(--txt)}
.card-more-actions{display:flex;flex-wrap:wrap;gap:4px;padding-top:4px}
.card-more[open] .card-more-actions{position:fixed;z-index:45;display:grid;min-width:170px;max-width:min(230px,calc(100vw - 16px));max-height:calc(100vh - 16px);overflow:auto;padding:6px;background:var(--panel2);border:1px solid var(--line2);border-radius:var(--r);box-shadow:var(--shadow)}
.card-more[open] .card-more-actions button{text-align:left;width:100%}
.card-more-actions .danger{color:var(--warn)}
.fav{color:var(--muted)}.fav.on{color:var(--warn)}.fav.on .ico{fill:var(--warn)}
.empty{grid-column:1/-1;text-align:center;color:var(--muted);padding:48px 20px;
  min-height:48vh;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px}
.empty .ico{width:46px;height:46px;stroke:var(--faint);margin-bottom:8px}
.empty .sub{font-size:12.5px;color:var(--faint);max-width:380px}
.empty>a{display:inline-flex;align-items:center;justify-content:center;min-height:36px;margin-top:8px;
  padding:7px 13px;border-radius:var(--r);background:var(--accent);color:#18201a;font-weight:700}
.empty>a:hover{background:#e6ffac}
.diagnostic-copy{width:100%;min-height:110px;resize:vertical;background:var(--panel);color:var(--txt);padding:8px;border:1px solid var(--line);border-radius:var(--r)}
.logbox{background:#07090d;border:1px solid var(--line);border-radius:var(--r2);padding:16px 18px;
  font-family:'Cascadia Mono',Consolas,monospace;font-size:12.5px;line-height:1.7;color:#b8c0cc;
  min-height:120px;max-height:clamp(150px,52vh,540px);overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere}
.logbox[data-empty=true]{height:auto;min-height:72px;display:flex;align-items:center;color:var(--muted)}
.dialog{background:var(--panel);border:1px solid var(--line2);border-radius:var(--r2);
  padding:clamp(12px,4vw,24px);max-width:430px;overflow-wrap:anywhere;box-shadow:var(--shadow)}
.dialog h3{margin:0 0 8px;font-size:17px}
.dialog p{margin:0 0 18px;color:var(--muted);font-size:13.5px;line-height:1.6}
.dialog-actions{display:flex;gap:10px;flex-wrap:wrap}
dialog.dialog{color:var(--txt);width:min(430px,calc(100% - 32px))}
dialog::backdrop{background:#000a}
.video-dialog{width:min(920px,calc(100vw - 32px));max-height:calc(100vh - 32px);overflow:auto;
  margin:auto;padding:18px;color:var(--txt);background:var(--panel);border:1px solid var(--line2);
  border-radius:var(--r2);box-shadow:var(--shadow)}
.video-head{position:sticky;top:0;z-index:1;background:var(--panel);
  display:flex;justify-content:space-between;align-items:center;gap:12px;padding-bottom:12px}
.video-head h2{font-size:18px;margin:0;overflow-wrap:anywhere}
.video-head button{flex:none}
.video-dialog video{display:block;width:100%;max-height:52vh;background:#000;border-radius:var(--r)}
@media(max-height:540px){
  .video-dialog{width:min(920px,calc(100vw - 20px));max-height:calc(100vh - 20px);padding:10px}
  .video-head{padding-bottom:8px}
  .video-head h2{font-size:16px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
}
.player-error{color:var(--warn)}
.trim-editor{margin-top:12px}
.trim-editor summary{cursor:pointer;font-weight:650}
.trim-timeline{position:relative;height:5px;background:var(--line2);border-radius:5px;margin:16px 0}
.trim-timeline span{position:absolute;height:100%;background:var(--accent);border-radius:5px}
.trim-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin-bottom:14px}
@media(max-width:520px){.trim-grid{grid-template-columns:minmax(0,1fr)}}
.trim-edge{display:grid;gap:7px}
.trim-edge label{display:flex;justify-content:space-between;gap:5px;color:var(--muted)}
.trim-edge output{color:var(--txt);font-variant-numeric:tabular-nums}
.trim-edge input{width:100%;padding:0;margin:0;accent-color:var(--accent);cursor:ew-resize}
.trim-edge button{justify-self:start;font-size:12px;padding:5px 8px}
.trim-status{color:var(--muted);margin:8px 0 0}
.trim-status:empty{display:none}
.share-copy{margin-top:18px;padding-top:14px;border-top:1px solid var(--line)}
#shareDialog{max-height:calc(100dvh - 24px);overflow-y:auto}
#collectionDialog{max-height:calc(100dvh - 24px);overflow-y:auto}
.share-copy summary{cursor:pointer;font-weight:600}
.share-copy[open] summary{margin-bottom:8px}
.share-copy p{margin:8px 0}
.share-copy p:empty{display:none}
.share-copy select{width:auto}
.bar{display:flex;align-items:center;gap:10px;margin-bottom:18px;flex-wrap:wrap}
.toast{position:fixed;bottom:22px;left:50%;transform:translateX(-50%) translateY(8px);
  background:var(--panel2);border:1px solid var(--line2);padding:12px 18px;border-radius:var(--r);
  box-shadow:var(--shadow);z-index:60;opacity:0;transition:.25s;font-size:13px}
.toast.show{opacity:1;transform:translateX(-50%) translateY(0)}
.topbar .settings-link,.topbar .settings-controls{margin-left:auto}
.settings-controls{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.settings-controls .settings-link{margin-left:0}
.settings-controls [hidden]{display:none}
.settings-link{color:var(--txt);background:var(--panel2);border:1px solid var(--line);
  border-radius:var(--r);padding:8px 14px;font-weight:600}
.settings-link:hover{border-color:var(--line2);background:#20252e}
.desktop{min-height:100vh;display:grid;grid-template-columns:184px minmax(0,1fr)}
.rail{position:sticky;top:0;height:100vh;display:flex;flex-direction:column;gap:18px;padding:14px 10px;overflow-y:auto;
  background:#14171c;border-right:1px solid var(--line)}
.rail .brand{position:relative;min-height:38px;padding:4px 7px;white-space:nowrap;background:none;border-color:transparent}
.rail .brand:hover{background:var(--panel2)}
.rail .brand svg{flex:none;width:24px;height:24px}
.rail-toggle-icon{margin-left:auto;color:var(--muted)}
.rail .brand .rail-toggle-icon{width:15px;height:15px}
.desktop[data-rail=compact]{grid-template-columns:52px minmax(0,1fr)}
.desktop[data-rail=compact] .rail{padding-inline:6px}
.desktop[data-rail=compact] .rail :is(.rail-label,#updStatus){display:none}
.desktop[data-rail=compact] .rail .brand .rail-toggle-icon{position:absolute;right:0;bottom:0;
  width:13px;height:13px;background:#14171c;border:1px solid var(--line2);border-radius:4px;transform:rotate(180deg)}
.desktop[data-rail=compact] .rail :is(.brand,.rail-item){justify-content:center;padding-inline:0}
.desktop[data-rail=compact] .rail-item[aria-current=page]{box-shadow:inset 3px 0 var(--accent)}
.dashboard-heading{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px}
.rail nav{display:grid;gap:5px}
.rail-item{display:flex;align-items:center;gap:9px;padding:7px 9px;min-height:36px;border:1px solid transparent;
  border-radius:8px;background:transparent;color:var(--muted);font-weight:600;text-align:left}
.rail-item:hover{background:var(--panel2);color:var(--txt)}
.rail-item[aria-current=page]{background:var(--accent-bg);border-color:var(--accent-line);color:var(--accent)}
.rail-foot{margin-top:auto;padding:0 7px;display:grid;gap:9px;color:var(--faint);font-size:12px}
.rail-foot button{justify-self:start;padding:6px 9px;font-size:12px;color:var(--muted)}
.rail-foot button .ico{display:none}
.desktop[data-rail=compact] .rail-foot{padding:0}
.desktop[data-rail=compact] .rail-foot button{width:100%;min-height:34px;justify-content:center;padding:0}
.desktop[data-rail=compact] .rail-foot button .ico{display:block}
.workspace{max-width:1440px;padding:clamp(12px,2.4vw,34px);min-width:0}
.page-heading{margin-bottom:16px}
.page-heading h1{font-size:clamp(24px,3vw,36px);line-height:1.1;letter-spacing:-.045em;margin:0}
.capture-panel{display:flex;align-items:center;justify-content:space-between;gap:18px;
  padding:11px 13px;margin:0 0 15px;background:var(--panel);border:1px solid var(--line);border-radius:var(--r2)}
.capture-info{display:flex;gap:14px;align-items:center;min-width:0}
.capture-symbol,.empty-symbol{display:grid;place-items:center;flex:none;width:42px;height:42px;
  border-radius:11px;background:var(--accent-bg);color:var(--accent)}
.capture-panel[data-ready=true] .capture-symbol{background:#1b352e;color:var(--ok)}
.capture-panel h2{font-size:16px;line-height:1.25;margin:0 0 3px}
.capture-panel p{margin:0;color:var(--muted);max-width:62ch;overflow-wrap:anywhere}
.capture-actions{display:flex;gap:9px;align-items:center;flex-wrap:wrap;flex:none}
.capture-panel .receipt{margin-top:6px;color:var(--ok)}
.capture-panel .receipt[data-error=true]{color:var(--warn)}
.storage-warning{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;overflow-wrap:anywhere;
  gap:10px;padding:12px 16px;margin:0 0 14px;color:var(--warn);background:var(--panel);
  border:1px solid var(--line);border-radius:var(--r)}
.match-group{grid-column:1/-1;justify-self:start;width:100%;max-width:1240px;min-width:0;border:1px solid var(--line);
  border-radius:var(--r2);background:var(--panel)}
.match-group[data-clips="1"]{max-width:540px}
.match-group[data-clips="2"]{max-width:900px}
.match-group>summary{padding:14px 16px;cursor:pointer;overflow-wrap:anywhere;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.match-group>summary::marker{content:''}
.match-group>summary::before{content:'›';color:var(--muted);font-size:23px;line-height:16px;transform:rotate(0deg);transition:transform .15s}
.match-group[open]>summary::before{transform:rotate(90deg)}
.match-group>summary .match-map{font-size:16px;line-height:1.25}
.match-group>summary .match-meta{color:var(--muted);font-size:12px;line-height:1.4}
.match-group>summary .match-total{margin-left:auto;color:var(--txt);font-size:12px;font-weight:650;background:var(--panel2);border:1px solid var(--line);border-radius:999px;padding:4px 9px;white-space:nowrap}
.match-group[open]>summary{border-bottom:1px solid var(--line);margin-bottom:12px}
.match-rounds{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr));align-items:start;gap:14px;padding:0 12px 12px}
.match-round-actions{grid-column:1/-1;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.match-round-nav{grid-column:1/-1;position:sticky;top:8px;z-index:2;justify-self:start;display:flex;align-items:center;
  gap:8px;flex-wrap:wrap;max-width:100%;padding:6px 9px;border:1px solid var(--line);border-radius:var(--r);
  background:var(--panel);box-shadow:0 4px 12px #0004;color:var(--muted);font-size:13px}
.match-round-nav select{width:auto;max-width:100%}
.match-round{min-width:0;container-type:inline-size}
.match-round{scroll-margin-top:72px}
.match-round>summary{cursor:pointer;list-style:none;display:flex;align-items:center;gap:7px}
.match-round>summary::-webkit-details-marker{display:none}
.match-round>summary::before{content:'›';color:var(--muted);font-size:19px;line-height:1;transition:transform .15s}
.match-round[open]>summary::before{transform:rotate(90deg)}
.match-round-content{padding-top:8px}
.match-round h3{display:flex;flex:1;min-width:0;align-items:center;gap:10px;margin:0;font-size:14px;color:var(--txt);font-variant-numeric:tabular-nums}
.match-round h3 .round-count{font-size:12px;font-weight:500;color:var(--muted)}
.match-round h3::after{content:"";flex:1;height:1px;background:var(--line)}
.match-round-content>[data-merge-round]{margin-bottom:8px;max-width:100%;white-space:normal}
.match-round-content>.sub{display:block;margin-bottom:8px}
.match-round .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,316px),1fr));gap:10px}
.match-round .card{display:grid;grid-template-columns:104px minmax(0,1fr);min-width:0;background:#14171c}
.match-round .card .thumb{aspect-ratio:auto;height:88px;align-self:start;text-align:center}
.match-round .card .thumb img{display:block}
.match-round .play .pbtn,.match-round .thumb-placeholder-icon{width:30px;height:30px}
.match-round .play .ico{width:14px;height:14px}
.match-round .badge{top:4px;left:4px;padding:2px 5px}
.match-round .badge.dur{left:auto;right:4px}
.match-round .card-more[open]{flex-basis:100%}
.match-round .card-more-actions button{max-width:100%;white-space:normal;overflow-wrap:anywhere}
@container (max-width:239px){
  .match-round .card{grid-template-columns:minmax(0,1fr)}
  .match-round .card .thumb{height:104px}
}
.match-round .card .body{min-width:0;padding:8px 10px;gap:5px}
.match-round .card .title{font-size:13px}
.match-round .card .actions{gap:5px;flex-wrap:wrap}
.batch-actions,.batch-job{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;
  gap:8px 14px;padding:12px 16px;background:var(--panel);border:1px solid var(--line);
  border-radius:var(--r);margin:8px 0 16px}
.batch-actions select{width:auto}
.batch-picker{display:flex;align-items:center;gap:7px;margin-top:7px;font-size:12px;color:var(--muted)}
.batch-picker input{width:16px;height:16px;accent-color:var(--accent)}
.deleted-toolbar{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin:12px 0}
#deletedDialog[open]{max-height:calc(100dvh - 24px);display:flex;flex-direction:column}
.deleted-toolbar .dialog-actions{margin:0}
#deletedList{list-style:none;margin:12px 0;padding:0;min-height:0;max-height:min(52vh,440px);overflow:auto}
#deletedList li{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 12px;
  margin-bottom:8px;border:1px solid var(--line);border-radius:var(--r);background:var(--panel2)}
#deletedList li p{min-width:0;overflow-wrap:anywhere;margin:0}
#deletedList li .dialog-actions{flex:none;margin:0}
#deletedList li .batch-picker{margin:0;flex:1;min-width:0}
#deletedDialog[data-selecting=true] #deletedList li .dialog-actions{display:none}
.deleted-empty{padding:24px 16px;text-align:center;border:1px dashed var(--line2);border-radius:var(--r);
  background:var(--panel2);color:var(--muted)}
.deleted-empty strong{display:block;margin-bottom:4px;color:var(--txt)}
@media (max-width:520px){#deletedList li{align-items:flex-start;flex-direction:column}#deletedList li .dialog-actions{width:100%;justify-content:flex-start}}
.batch-job{align-items:start}
.batch-job ul{margin:6px 0 0;padding-left:18px}
.batch-job>div{min-width:0}
.batch-job li{line-height:1.65;overflow-wrap:anywhere}
.batch-job li span{color:var(--muted)}
.app-health{margin:0 0 16px;padding:12px 16px;background:var(--panel);
  border:1px solid var(--line);border-radius:var(--r)}
.app-health summary{cursor:pointer}
.health-releases{margin-left:8px;color:var(--muted);font-size:12px;font-weight:400}
.app-health label{display:flex;align-items:center;gap:8px;margin:10px 0}
.app-health dl{display:grid;grid-template-columns:repeat(auto-fit,minmax(132px,1fr));gap:10px}
.app-health dd{margin:0;font-size:20px}
.app-health dt,.app-health p{color:var(--muted)}
.diagnosis{margin:0 0 18px;padding:16px;background:var(--panel);border:1px solid var(--line);border-radius:var(--r2)}
.diagnosis-head{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.diagnosis h2{margin:0;font-size:17px}.diagnosis p{margin:5px 0 0;color:var(--muted);overflow-wrap:anywhere}
.diagnosis-list{display:grid;gap:10px;margin-top:14px}
.diagnosis-item{padding:12px;border:1px solid var(--line);border-radius:var(--r);overflow-wrap:anywhere}
.diagnosis-item strong{display:block}.diagnosis-item .settings-link{display:inline-block;margin-top:4px}
.diagnosis-item p{line-height:1.5}.diagnosis-item .primary{margin:10px 0 0 12px}
.diagnosis-next{display:block;margin-top:14px;font-size:11px;font-weight:700;color:var(--muted);text-transform:uppercase;letter-spacing:.08em}
.diagnosis[data-state=ready]{border-color:color-mix(in srgb,var(--ok) 35%,var(--line))}
.diagnosis[data-state=attention]{border-color:color-mix(in srgb,var(--warn) 40%,var(--line))}
.diagnosis-kicker{display:block;margin-bottom:6px;color:var(--muted);font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase}
.diagnosis[data-state=ready] .diagnosis-kicker{color:var(--ok)}
.diagnosis[data-state=attention] .diagnosis-kicker{color:var(--warn)}
.diagnosis[data-state=waiting] .diagnosis-kicker{color:var(--muted)}
.activity-log-note{margin:-4px 0 14px;color:var(--muted);font-size:13px}
.activity-details{margin:0 0 16px;padding:0 16px;background:var(--panel);border:1px solid var(--line);border-radius:var(--r2)}
.activity-details>summary{cursor:pointer;padding:14px 0;font-weight:650}
.activity-details>summary::marker{color:var(--accent)}
.activity-details[open]>summary{border-bottom:1px solid var(--line)}
.activity-details-body{padding-top:16px}
#diagnosisAction:empty{display:none}
.kill-timeline{margin:10px 0 14px;color:var(--muted);font-size:13px}
.kill-track{position:relative;margin:6px 12px 0;height:26px}
.kill-track::before{content:'';position:absolute;inset:11px 0 auto;height:4px;
  border-radius:4px;background:var(--line2)}
.kill-track button{position:absolute;top:3px;transform:translateX(-50%);width:20px;height:20px;
  min-width:0;padding:0;border:2px solid var(--panel);border-radius:50%;background:var(--accent)}
.kill-track button:hover{background:var(--txt);z-index:1}
.library-bar{justify-content:space-between;min-height:43px}
.library-count{color:var(--muted);font-size:13px;overflow-wrap:anywhere}
.library-tools{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.library-bar .library-tools{min-width:0;max-width:100%}
.library-refine{position:relative;margin:0;border:0;min-width:0}
.library-refine summary{list-style:none;padding:8px 10px;border:1px solid var(--line);border-radius:var(--r);font-weight:500;white-space:nowrap}
.library-refine summary::-webkit-details-marker{display:none}
.library-refine summary{cursor:pointer}
.library-refine summary::after{content:'';display:inline-block;width:6px;height:6px;border:solid currentColor;border-width:0 1px 1px 0;transform:translateY(-3px) rotate(45deg);margin-left:10px}
.library-refine[open] summary::after{transform:rotate(225deg)}
.library-refine[data-active=true] summary{color:var(--accent);background:var(--accent-bg)}
.library-refine summary:focus-visible{outline:2px solid var(--accent2);outline-offset:2px}
.library-refine[open] summary{border-color:var(--accent2)}
.library-refine-panel{position:absolute;top:calc(100% + 7px);right:0;z-index:25;display:grid;gap:8px;min-width:200px;
  max-width:min(260px,85vw);padding:10px;background:var(--panel);border:1px solid var(--line);border-radius:var(--r);box-shadow:var(--shadow)}
.search{display:flex;align-items:center;gap:8px;background:#12151b;border:1px solid var(--line);
  border-radius:var(--r);padding-left:11px;color:var(--muted)}
.search:focus-within{border-color:var(--accent2);box-shadow:0 0 0 3px rgba(148,188,255,.16)}
.search input{width:min(210px,45vw);padding:8px 10px 8px 0;background:none;border:0;box-shadow:none}
.search input:focus,.search input:focus-visible{border-color:transparent;box-shadow:none;outline:0}
.library-tools select{width:auto;max-width:100%;min-width:0;padding:8px 10px}
#collectionFilter{max-width:min(100%,28ch);text-overflow:ellipsis}
#collectionChoices{min-width:0;overflow-wrap:anywhere}
#newCollection{width:100%;margin-block:6px 12px}
#collectionStatus:empty{display:none}
.card button.thumb{display:block;border:0;border-radius:0;padding:0;width:100%;color:var(--txt)}
.thumb:focus-visible{outline-offset:-3px;z-index:1}
.card .thumb img{display:block}
.empty{min-height:260px;background:var(--panel);border:1px dashed var(--line2);border-radius:var(--r2)}
.empty-symbol .ico{width:22px;height:22px;color:inherit;stroke:currentColor;margin:0}
.empty strong{font-size:17px;color:var(--txt);margin-top:5px}
.empty a{margin-top:5px}
.empty .sub{color:var(--muted)}
.loading-msg,.panel-error{grid-column:1/-1;color:var(--muted);padding:24px}
.panel-error{color:var(--warn)}
.toast{pointer-events:none;max-width:min(560px,92vw)}
.transfer-status{position:fixed;right:16px;bottom:16px;z-index:55;max-width:min(340px,calc(100vw - 32px));
  padding:11px 14px;border:1px solid var(--accent2);border-radius:var(--r);background:var(--panel2);
  box-shadow:var(--shadow);color:var(--txt);font-size:13px;pointer-events:none}
button[aria-busy=true]{cursor:progress}
@media(prefers-reduced-motion:reduce){
  button,input,select,.card,.card .thumb .play,.toast{transition:none}
  button:active{transform:none}
  .toast,.toast.show{transform:translateX(-50%)}
}
@media(max-width:820px){
  header.topbar{flex-wrap:wrap;gap:8px;padding:9px 13px}
  .workspace{padding:14px 12px}
  .capture-panel{flex-wrap:wrap;gap:9px}
  .capture-symbol{width:30px;height:30px;border-radius:8px}
  .card .body{padding:8px;gap:5px}
  .card .title{font-size:13px}
  .card .actions{gap:4px;flex-wrap:wrap}
  .play .pbtn{width:32px;height:32px}
  .play .ico{width:14px;height:14px}
  .library-tools{gap:6px}
  .library-tools .search{flex:1 1 140px;min-width:0}
  .library-refine[open]{flex:1 0 100%;max-width:100%}
  .library-refine[open] .library-refine-panel{position:static;min-width:0;max-width:100%;margin-top:6px;box-shadow:none}
  .search input{width:100%;min-width:0}
}
@media(max-width:720px){
  .desktop[data-rail=expanded]{display:block}
  .desktop[data-rail=expanded] .rail{position:static;height:auto;gap:8px;border-bottom:1px solid var(--line)}
  .desktop[data-rail=expanded] .rail nav{display:flex;flex-wrap:wrap}
  .desktop[data-rail=expanded] .rail-foot{display:flex;align-items:center;flex-wrap:wrap}
  .desktop[data-rail=compact]{display:block}
  .desktop[data-rail=compact] .rail{position:static;height:auto;flex-direction:row;align-items:center;gap:8px;
    padding:8px 10px;border-right:0;border-bottom:1px solid var(--line);overflow-x:auto;overflow-y:hidden}
  .desktop[data-rail=compact] .rail .brand{position:relative;flex:0 0 40px;width:40px;min-width:40px}
  .desktop[data-rail=compact] .rail nav{display:flex;flex:0 0 auto;gap:4px}
  .desktop[data-rail=compact] .rail .rail-item{flex:0 0 36px;width:36px;height:36px;min-height:36px}
  .desktop[data-rail=compact] .rail-foot{display:flex;flex:0 0 auto;align-items:center;gap:4px;margin:0 0 0 auto}
  .desktop[data-rail=compact] .rail-foot button{flex:0 0 34px;width:34px;min-height:34px}
}
@media(max-width:380px){
  .desktop[data-rail=compact] .rail{gap:5px;padding-inline:6px}
  .desktop[data-rail=compact] .rail .brand{flex-basis:36px;width:36px;min-width:36px}
  .desktop[data-rail=compact] .rail nav{gap:2px}
  .desktop[data-rail=compact] .rail .rail-item{flex-basis:36px;width:36px;height:36px;min-height:36px}
  .desktop[data-rail=compact] .rail-foot{gap:2px}
  .desktop[data-rail=compact] .rail-foot button{flex-basis:30px;width:30px;min-height:30px}
}
@media(max-width:720px){
  .desktop[data-rail=compact] .rail{overflow:visible}
  .desktop[data-rail=compact] .rail .brand{flex:0 0 auto;width:auto;min-width:0;gap:6px;padding:5px 8px}
  .desktop[data-rail=compact] .rail .brand::after{content:'Menu';color:var(--txt);font-size:13px}
  .desktop[data-rail=compact] .rail::after{content:attr(data-current-page);color:var(--muted);font-size:13px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
  .desktop[data-rail=compact] .rail nav,.desktop[data-rail=compact] .rail-foot{display:none}
  .desktop[data-rail=expanded] .rail nav{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}
}

"""

DASHBOARD_HTML = """<!doctype html><html lang=en><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>RoundLatch</title><style>%CSS%
.update-banner{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;background:#1a2433;
  border:1px solid var(--accent2);border-radius:var(--r);padding:10px 12px;margin-bottom:14px}
.update-copy{flex:1 1 160px;min-width:0;overflow-wrap:anywhere}
.update-copy span{display:block;color:var(--muted);font-size:12px}
.update-actions{display:flex;gap:6px;flex-wrap:wrap}
.update-banner progress{width:100%;height:7px;accent-color:var(--accent2)}
#batchJobs [data-zip-wait]{display:none}
#batchJobs[data-zip-available="false"] [data-batch-zip]{display:none}
#batchJobs[data-zip-available="false"] [data-zip-wait]{display:inline}
#clipGrid:not([data-export-selection]) .batch-picker{display:none}
#clipGrid:not([data-export-selection]) [data-select-match]{display:none}
</style></head><body>
<a class=skip-content href="#pageTitle">Skip to content</a>
<div class=desktop id=desktop data-rail=expanded>
<aside class=rail data-current-page="Clip library">
  <button class=brand id=railToggle type=button aria-expanded=true aria-controls=mainNav aria-label="Collapse navigation" title="Collapse navigation">
    %BRAND_LOGO% <span class=rail-label>RoundLatch</span>
    <svg class="ico rail-toggle-icon" viewBox="0 0 24 24" aria-hidden=true><path d="m14 6-6 6 6 6"/></svg>
  </button>
  <nav id=mainNav aria-label="Main navigation">
    <button class=rail-item data-tab=clips aria-label="Clip library" title="Clip library" aria-current=page>%FILM_ICON% <span class=rail-label>Clip library</span></button>
    <button class=rail-item data-tab=matches aria-label="Matches" title="Matches"><svg class=ico viewBox="0 0 24 24" aria-hidden=true><path d="M4 6h16M4 12h16M4 18h10"/></svg> <span class=rail-label>Matches</span></button>
    <button class=rail-item data-tab=collections aria-label="Collections" title="Collections"><svg class=ico viewBox="0 0 24 24" aria-hidden=true><path d="M3 7h7l2 2h9v11H3z"/></svg> <span class=rail-label>Collections</span></button>
    <button class=rail-item data-tab=favorites aria-label="Favorites" title="Favorites">%STAR_ICON% <span class=rail-label>Favorites</span></button>
    <button class=rail-item data-tab=logs aria-label="Activity" title="Activity">%ACTIVITY_ICON% <span class=rail-label>Activity</span></button>
    <a class=rail-item href="/setup" aria-label="Settings" title="Settings">%SETTINGS_ICON% <span class=rail-label>Settings</span></a>
  </nav>
  <div class=rail-foot>
    <a class=rail-label href="https://github.com/thelifeofsuleyman/cs2-clipper/releases" target=_blank rel=noopener>Version %VER%</a>
    <button class=ghost id=checkUpd aria-label="Check for updates" title="Check for updates">
      <svg class=ico viewBox="0 0 24 24" aria-hidden=true><path d="M12 3v12m-4-4 4 4 4-4M5 17v3h14v-3"/></svg>
      <span class=rail-label>Check for updates</span>
    </button>
    <span id=updStatus role=status></span>
  </div>
</aside>
<main class=workspace>
  <header class="page-heading dashboard-heading"><h1 id=pageTitle tabindex="-1">Clip library</h1>
    <button class=primary id=saveReplay hidden disabled>Save replay</button>
  </header>
  <section class=update-banner id=updateBanner aria-label="App update" hidden>
    <div class=update-copy><strong id=upVer>RoundLatch update</strong><span id=upNotes></span></div>
    <div class=update-actions>
      <button class=primary id=upBtn>Update now</button>
      <button class=ghost id=upDismiss>Later</button>
    </div>
    <progress id=upBar max=100 aria-label="Update download progress" hidden></progress>
  </section>
  <div id=captureArea>
  <section class=capture-panel id=capturePanel aria-label="Capture status">
    <div class=capture-info>
      <span class=capture-symbol>%ACTIVITY_ICON%</span>
      <div><h2 id=captureTitle>Connecting to RoundLatch</h2><p id=captureDetail aria-live=polite>Checking the replay buffer.</p>
        <p class=receipt id=replayReceipt role=status></p>
        <p class=receipt id=highlightNotice role=status></p></div>
    </div>
    <div class=capture-actions>
      <a class=settings-link href="/setup#connection" id=connectionLink>CS2 setup</a>
      <button class=ghost id=retryCaptureStatus type=button hidden>Retry status</button>
    </div>
  </section>

  <div class=storage-warning id=cpuCaptureWarning hidden>
    <span>Recording is using the CPU. If CS2 slows down, choose the Low impact preset in Advanced capture settings.</span>
    <a class=settings-link href="/setup#recording">Recording settings</a>
  </div>
  <div class=storage-warning id=audioWarning hidden><span id=audioWarningText role=status></span>
    <a class=settings-link href="/setup#recording">Recording audio</a></div>
  <section class=app-health id=verifyReplay hidden aria-labelledby=verifyHeading>
    <h2 id=verifyHeading>Test a replay</h2>
    <p id=verifyStep aria-live=polite></p>
    <div class=dialog-actions>
      <a class=settings-link href="/setup#recording" id=verifySettings>Recording settings</a>
      <button id=verifyPlay hidden>Play test replay</button>
      <button class=primary id=verifyConfirm hidden>Looks and sounds right</button>
      <button class=ghost id=verifyLater>Later</button>
    </div>
    <p id=verifyStatus role=status></p>
  </section>
  </div>
  <div class=storage-warning id=storageWarning hidden><span id=storageMessage role=status></span>
    <button id=reviewStorage hidden>Review largest clips</button>
    <a class=settings-link id=checkClipFolder href="/setup#storage" hidden>Storage settings</a></div>
  <div class=storage-warning id=undoDeleteBar hidden><span id=undoDeleteMessage role=status></span>
    <button id=undoDelete>Undo</button></div>

  <section data-panel=clips>
    <div class="bar library-bar">
      <div class=library-tools>
        <span class=library-count id=clipCount role=status hidden></span>
        <button class=ghost id=clearClipFilters type=button hidden>Clear filters</button>
        <button class=ghost id=openDeleted type=button aria-label="Open trash">Trash</button>
      </div>
      <div class=library-tools>
        <label class=search id=clipSearchBox hidden>%SEARCH_ICON%<input type=search id=clipSearch aria-label="Search clips" placeholder="Search clips"></label>
        <details class=library-refine id=libraryRefine hidden><summary>Filter &amp; sort</summary>
          <div class=library-refine-panel>
            <select id=clipFilter aria-label="Filter clips" hidden><option value=all>All clips</option><option value=multi>Multi-kills (2K+)</option><option value=ace>5K or more</option><option value=manual>Manual replays</option><option value=no-audio>No audio track</option><option value=missing>Missing files</option><option value=test>Test clips</option></select>
            <select id=clipSort aria-label="Sort clips" hidden><option value=newest>Newest first</option><option value=kills>Most kills</option><option value=largest>Largest first</option><option value=oldest>Oldest first</option></select>
            <button type=button class=ghost id=resetRefine hidden>Reset filter and sort</button>
          </div>
        </details>
        <select id=collectionFilter aria-label="Choose a collection" hidden></select>
        <button class=ghost id=toggleClipSelection type=button aria-pressed=false hidden>Select clips</button>
        <button class=ghost id=selectClipResults type=button hidden>Select results</button>
        <button class=ghost id=selectCollection hidden>Select all</button>
      </div>
    </div>
    <div class=batch-actions id=batchSelection hidden>
      <span id=batchCount role=status></span>
      <div class=library-tools>
        <button class=ghost id=clearBatch type=button>Clear selection</button>
        <button class=primary id=trashSelected type=button>Move to trash</button>
        <details class=library-refine id=batchExportOptions><summary>Export selected</summary>
          <div class=library-refine-panel>
            <label for=batchLimit>Limit per clip</label>
            <select id=batchLimit><option value=10>10 MB</option><option value=25 selected>25 MB</option></select>
            <button class=ghost id=queueBatch>Queue exports</button>
          </div>
        </details>
      </div>
    </div>
    <div class=foot id=batchLoadError hidden>
      <span role=status id=batchLoadMessage></span>
      <button id=retryBatchLoad type=button>Retry exports</button>
    </div>
    <p id=batchStatus role=status aria-live=polite hidden></p>
    <section id=batchJobs hidden aria-label="After-match exports"></section>
    <div class=bar id=clipRefreshNotice hidden>
      <span class=library-count id=clipRefreshMessage role=status></span>
      <button type=button id=retryClipRefresh>Retry library refresh</button>
    </div>
    <div class=bar id=clipUpdateNotice hidden>
      <span class=library-count role=status>Library updates are ready.</span>
      <button type=button id=showClipUpdates>Show updates</button>
    </div>
    <div class=grid id=clipGrid><div class=loading-msg>
      <span id=clipLoadMessage role=status>Loading clips…</span>
      <button class=btn id=retryClips type=button hidden>Retry</button>
    </div></div>
    <button id=moreClips hidden style="margin-top:16px">Show more clips</button>
  </section>

  <section data-panel=logs hidden>
    <section class=diagnosis aria-labelledby=diagnosisHeading>
      <div class=diagnosis-head><div><span class=diagnosis-kicker id=diagnosisKicker>Checking</span><h2 id=diagnosisHeading>Recording status</h2>
        <p id=diagnosisSummary role=status>Checking your setup…</p></div>
        <button class=ghost id=refreshDiagnosis type=button>Check again</button></div>
      <div class=diagnosis-list id=diagnosisList></div>
      <p id=diagnosisAction role=status></p>
      <a class=settings-link id=highlightSettingsLink href="/setup?from=logs#highlights" hidden>Review automatic highlight settings</a>
      <button class=ghost id=showRecorderLog type=button hidden>View recorder log</button>
    </section>
    <details class=activity-details id=activityLogDetails>
      <summary>Recorder log and support</summary>
      <div class=activity-details-body>
    <div class=bar>
      <h2>Recorder log</h2>
      <div class=library-tools>
        <label class=search>%SEARCH_ICON%<input type=search id=logSearch placeholder="Search activity" aria-label="Search activity" aria-controls=logBox disabled></label>
        <button class=ghost id=retryLogs hidden>Retry log</button>
        <button class=ghost id=latestLog disabled>Jump to latest</button>
      </div>
    </div>
    <p class=activity-log-note>Recent recording events and errors. Search here when a clip is missing.</p>
    <p id=logStatus class=library-count role=status hidden></p>
    <p id=logMatches class=library-count role=status hidden></p>
    <div class=logbox id=logBox role=region aria-label="Recorder log" tabindex=0>Loading…</div>
    <p class=library-count id=footStatus></p>
    <div class=bar>
      <button class=ghost id=copyDiagnostics>Copy recorder diagnostics</button>
      <a class=settings-link href="https://github.com/thelifeofsuleyman/cs2-clipper/issues/new?template=recording.yml" target=_blank rel=noopener>Report a recording issue</a>
    </div>
    <textarea class=diagnostic-copy id=diagnosticCopy aria-label="Recorder diagnostics" readonly hidden></textarea>
      </div>
    </details>
    <details class=app-health id=appHealth>
      <summary>How RoundLatch is doing <span class=health-releases>Latest release · <strong id=downloadCount>Not checked</strong></span></summary>
      <div class=library-tools>
        <button id=refreshDownloads>Refresh GitHub downloads</button>
      </div>
      <p id=healthMessage role=status></p>
      <label><input type=checkbox id=healthEnabled>Collect app health counts on this PC</label>
      <p>Reports contain only counts and timings and stay local until you copy and share them.</p>
      <div id=healthReport hidden>
        <dl id=healthCounts></dl>
        <button id=copyHealth>Copy app health report</button>
        <textarea class=diagnostic-copy id=healthCopy aria-label="App health report" readonly hidden></textarea>
      </div>
    </details>
  </section>
</main>
</div>

<dialog class=video-dialog id=modal aria-labelledby=playerTitle>
  <div class=video-head>
    <h2 id=playerTitle>Clip</h2>
    <button class=btn-icon id=modalClose aria-label="Close video"><svg class=ico viewBox="0 0 24 24" aria-hidden=true><path d="M6 6l12 12M18 6 6 18"/></svg></button>
  </div>
  <video id=player controls playsinline aria-label="Clip playback"></video>
  <div class=dialog-actions>
    <button id=playerShare type=button>Share clip</button>
    <button class=ghost id=playerOrganize type=button>Edit collections</button>
  </div>
  <p class=player-error id=playerAudioNotice hidden>This clip has no audio track.
    <a class=settings-link href="/setup#recording">Recording settings</a>
  </p>
  <p class=player-error id=playerError hidden><span id=playerErrorMessage role=status></span>
    <a class=settings-link id=playerDownload hidden>Download original</a>
    <a class=settings-link id=playerReconnect hidden>Reconnect clips</a>
    <button id=playerRetry type=button hidden>Retry playback</button>
  </p>
  <div class=kill-timeline id=killTimeline hidden><span id=killTimelineLabel>Jump to a kill</span>
    <div class=kill-track id=killTrack role=group aria-labelledby=killTimelineLabel></div>
    <span id=killPosition role=status></span></div>
  <details class=trim-editor id=trimEditor hidden>
    <summary>Trim clip</summary>
    <div class=trim-timeline aria-hidden=true><span id=trimWindow></span></div>
    <div class=trim-grid>
      <div class=trim-edge>
        <label for=trimStart>Start <output id=trimStartTime for=trimStart></output></label>
        <input id=trimStart type=range min=0 step=.01 aria-label="Trim start">
        <button class=ghost id=markStart>Set start here</button>
      </div>
      <div class=trim-edge>
        <label for=trimEnd>End <output id=trimEndTime for=trimEnd></output></label>
        <input id=trimEnd type=range min=0 step=.01 aria-label="Trim end">
        <button class=ghost id=markEnd>Set end here</button>
      </div>
    </div>
    <div class=dialog-actions>
      <button id=previewTrim>Preview selection</button>
      <button class=ghost id=resetTrim disabled>Reset selection</button>
      <button id=shareTrim disabled>Share selection</button>
      <button class=primary id=saveTrim disabled>Save trimmed copy</button>
    </div>
    <p id=trimEstimate></p>
    <p class=trim-status id=trimStatus role=status></p>
  </details>
</dialog>
<dialog class=dialog id=deletedDialog aria-labelledby=deletedTitle>
  <h3 id=deletedTitle>Recently deleted</h3>
  <p>Restore clips you want to keep, or delete them permanently to free space.</p>
  <div class=deleted-toolbar><span id=deletedSummary role=status></span>
    <div class=dialog-actions id=deletedToolbarActions hidden><button id=selectAllDeleted type=button>Select all</button>
      <button class=ghost id=emptyDeleted type=button>Empty trash</button></div></div>
  <div class=dialog-actions id=deletedBulk hidden><span id=deletedSelectedCount role=status></span>
    <button id=restoreSelected type=button>Restore selected</button>
    <button class=ghost id=deleteSelected type=button>Delete selected permanently</button></div>
  <ul id=deletedList></ul>
  <div class=deleted-empty id=deletedEmpty hidden><strong>Trash is empty</strong>Clips you remove from the library will appear here.</div>
  <p id=deletedStatus role=status aria-live=polite></p>
  <button id=retryDeleted hidden>Retry</button>
  <button id=closeDeleted>Close</button>
</dialog>
<dialog class=dialog id=collectionDialog aria-labelledby=collectionTitle>
  <h3 id=collectionTitle>Organize clip</h3>
  <p>Choose where this clip belongs, or add a new collection.</p>
  <p id=collectionClipTitle></p>
  <fieldset id=collectionChoices><legend>Collections</legend></fieldset>
  <label for=newCollection>New collection name</label>
  <input id=newCollection maxlength=60 placeholder="Premier wins">
  <p id=collectionStatus role=status></p>
  <div class=dialog-actions><button id=closeCollection>Cancel</button><button class=primary id=saveCollection>Save changes</button></div>
</dialog>
<dialog class=dialog id=shareDialog aria-labelledby=shareTitle>
  <h3 id=shareTitle>Share clip</h3>
  <p id=shareName></p>
  <div class=dialog-actions>
    <a class=settings-link id=downloadClip download>Download original</a>
    <button id=sendClip hidden>Send to destinations</button>
    <a class=settings-link id=setupShareDestinations href="/setup#sharing" hidden>Set up sharing destinations</a>
  </div>
  <details class=share-copy id=shareCopyOptions>
    <summary id=shareCopySummary>Make a smaller copy</summary>
    <div class=dialog-actions>
      <select id=shareLimit aria-label="File size limit"><option value=10>10 MB limit</option><option value=25>25 MB limit</option></select>
      <button id=prepareCopy>Prepare copy</button>
      <button id=queueCopy>Queue after match</button>
      <a class=settings-link id=downloadCopy download hidden>Download smaller copy</a>
      <button id=viewQueuedExports hidden>View queued exports</button>
    </div>
    <p>Encoding waits for a break in CS2. You keep the original.</p>
    <p id=shareStatus role=status></p>
  </details>
  <div class=dialog-actions><button class=ghost id=closeShare>Close</button></div>
</dialog>
%EXIT_DIALOG%
<div class=transfer-status id=shareProgress role=status hidden>Sending clip to your destinations… This can take a few minutes.</div>
<div class=toast id=toast role=status></div>

<script>
const $ = selector => document.querySelector(selector);
const $$ = selector => [...document.querySelectorAll(selector)];
%API_JS%
const ICONS={
  play:'<polygon points="6 4 20 12 6 20"></polygon>',
  star:'<polygon points="12 2 15.1 8.3 22 9.3 17 14.1 18.2 21 12 17.8 5.8 21 7 14.1 2 9.3 8.9 8.3 12 2"></polygon>',
  share:'<circle cx="18" cy="5" r="3"></circle><circle cx="6" cy="12" r="3"></circle><circle cx="18" cy="19" r="3"></circle><line x1="8.6" y1="13.5" x2="15.4" y2="17.5"></line><line x1="15.4" y1="6.5" x2="8.6" y2="10.5"></line>',
  trash:'<polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>',
  film:'<rect x="2" y="2" width="20" height="20" rx="2.5"></rect><line x1="7" y1="2" x2="7" y2="22"></line><line x1="17" y1="2" x2="17" y2="22"></line><line x1="2" y1="12" x2="22" y2="12"></line><line x1="2" y1="7" x2="7" y2="7"></line><line x1="2" y1="17" x2="7" y2="17"></line><line x1="17" y1="17" x2="22" y2="17"></line><line x1="17" y1="7" x2="22" y2="7"></line>',
};
const ic=n=>`<svg class=ico viewBox="0 0 24 24">${ICONS[n]||''}</svg>`;
const PLAY=`<div class=play><div class=pbtn>${ic('play')}</div></div>`;
const fallbackPreview=()=>'<span class=thumb-placeholder><span class=thumb-placeholder-icon>'+ic('play')+'</span><span>Play clip</span></span>';
let library = [], activePage = 'clips', clipRequest = 0;
let libraryRevision = '';
let clipsById = new Map();
let collectionNames, roundMergeSources;
const cardPageSize = 48;
const clipPageSize = 12;
let visibleCards = cardPageSize;
let lastView = '';
const selectedForExport = new Set();
let exportViewIds = new Set();
let batchRevision = '';
let pendingBatchRequests = 0;
let batchRequest = 0;
let playerTrigger, playerTriggerClip, playerClipId, playerClip, playerGeneration = 0, previewEnd;
let shareClip, shareGeneration = 0, shareUrl, shareWindow, shareTargets = false, shareTargetNames = [];
let collectionClip, initialCollections, collectionGeneration = 0;
const exportsPage = () => activePage === 'matches' || activePage === 'collections';
const selectionPage = () => activePage === 'clips' || exportsPage();
const escape = value => String(value ?? '').replace(/[&<>"']/g, ch => ({
  '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'
}[ch]));
const clipApi = id => '/api/clips/' + encodeURIComponent(id);
const clipMedia = (id, kind) => '/clip/' + encodeURIComponent(id) + '/' + kind;

function fileSize(bytes) {
  if (bytes >= 1e9) return (bytes / 1e9).toFixed(1) + ' GB';
  if (bytes >= 1e6) return (bytes / 1e6).toFixed(1) + ' MB';
  return Math.ceil(bytes / 1000) + ' KB';
}

function mapLabel(mapId) {
  const prefix = /^(de|cs|ar|dz)_/i;
  if (!mapId || !prefix.test(mapId)) return mapId || 'Unknown map';
  const name = mapId.replace(prefix, '').replaceAll('_', ' ');
  return name === 'dust2' ? 'Dust II' : name.replace(/\\b[a-z]/g, letter => letter.toUpperCase());
}

// Keep the library visible on small windows. The logo can expand the menu.
const narrowRail = matchMedia('(max-width: 820px)');
const railToggle = $('#railToggle');
let railPreference;
try { railPreference = localStorage.getItem('roundlatchRail'); } catch {}
function updateRail() {
  const compact = railPreference ? railPreference === 'compact' : narrowRail.matches;
  $('#desktop').dataset.rail = compact ? 'compact' : 'expanded';
  railToggle.setAttribute('aria-expanded', String(!compact));
  railToggle.title = compact ? 'Expand navigation' : 'Collapse navigation';
  railToggle.setAttribute('aria-label', railToggle.title);
}
railToggle.onclick = () => {
  railPreference = $('#desktop').dataset.rail === 'compact' ? 'expanded' : 'compact';
  try { localStorage.setItem('roundlatchRail', railPreference); } catch {}
  updateRail();
};
narrowRail.addEventListener('change', updateRail);
updateRail();

$('.skip-content').onclick = event => {
  event.preventDefault();
  $('#pageTitle').focus();
};
let captureNeedsAttention = true;
let replayAvailable = false;
function updateCaptureVisibility() {
  const libraryPage = activePage === 'clips';
  const replay = $('#saveReplay');
  const saving = replay.getAttribute('aria-busy') === 'true';
  $('#captureArea').hidden = !libraryPage;
  $('#capturePanel').hidden = !captureNeedsAttention;
  replay.hidden = !libraryPage || (!replayAvailable && !saving);
  replay.disabled = !replayAvailable || saving;
}
const dashboardTabs = {clips:'Clip library', matches:'Matches', collections:'Collections',
  favorites:'Favorites', logs:'Activity'};
const settingsLinks = $$('a[href="/setup"], a[href^="/setup#"]');
const libraryViews = new Map();
const libraryFilters = ['#clipSearch', '#clipFilter', '#clipSort'];
const returnViewKey = 'roundlatchDashboardReturn';
let pendingReturnView = null;
function openTab(tab) {
  const previous = activePage;
  if (previous !== tab) {
    libraryViews.set(previous, {
      filters: libraryFilters.map(id => $(id).value),
      scroll: window.scrollY,
      limit: visibleCards,
      matches: previous === 'matches' ? matchExpansion() : undefined
    });
  }
  activePage = tab;
  const hash = tab === 'clips' ? '' : '#' + tab;
  if (location.hash !== hash) history.replaceState(history.state, '', location.pathname + location.search + hash);
  updateCaptureVisibility();
  for (const button of $$('.rail button[data-tab]')) {
    if (button.dataset.tab === tab) button.setAttribute('aria-current', 'page');
    else button.removeAttribute('aria-current');
  }
  $('#pageTitle').textContent = dashboardTabs[tab];
  $('#desktop').dataset.currentPage = dashboardTabs[tab];
  $('.rail').dataset.currentPage = dashboardTabs[tab];
  if (previous !== tab && matchMedia('(max-width: 720px)').matches && $('#desktop').dataset.rail === 'expanded') {
    railPreference = 'compact';
    try { localStorage.setItem('roundlatchRail', railPreference); } catch {}
    updateRail();
    railToggle.focus({preventScroll:true});
  }
  for (const link of settingsLinks) {
    const url = new URL(link.href);
    if (tab === 'clips') url.searchParams.delete('from');
    else url.searchParams.set('from', tab);
    link.href = url.pathname + url.search + url.hash;
  }
  $('section[data-panel=clips]').hidden = tab === 'logs';
  $('section[data-panel=logs]').hidden = tab !== 'logs';
  $('#batchJobs').hidden = !exportsPage() || !$('#batchJobs').childElementCount;
  $('#batchStatus').hidden = !exportsPage() || !$('#batchStatus').textContent;
  $('#batchLoadError').hidden = !exportsPage() || !$('#batchLoadMessage').textContent;
  renderBatchSelection();
  if (exportsPage()) loadBatchJobs();
  if (tab === 'logs') {
    if (previous !== tab) window.scrollTo(0, libraryViews.get(tab)?.scroll ?? 0);
    loadLogs();
    loadDiagnostics();
    loadAppHealth();
    return;
  }
  if (previous !== tab) {
    const view = libraryViews.get(tab);
    const values = view?.filters || ['', 'all', 'newest'];
    libraryFilters.forEach((id, index) => { $(id).value = values[index]; });
    renderClips(view);
    window.scrollTo(0, view?.scroll ?? 0);
  }
  loadClips();
}
for (const b of $$('.rail button[data-tab]')) b.onclick = () => openTab(b.dataset.tab);
function rememberDashboardView() {
  try {
    sessionStorage.setItem(returnViewKey, JSON.stringify({
      tab:activePage, filters:libraryFilters.map(id => $(id).value),
      scroll:window.scrollY, limit:visibleCards,
      matches:activePage === 'matches' ? [...matchExpansion()] : undefined,
      logScroll:activePage === 'logs' ? logBox.scrollTop : undefined,
      logFollow:activePage === 'logs' ? atLatestLog() : undefined
    }));
  } catch {}
}
for (const link of settingsLinks) link.addEventListener('click', rememberDashboardView);

let statusRequestPending = false;
async function loadStatus() {
  if (statusRequestPending) return;
  statusRequestPending = true;
  let s;
  try {
    s = await api('/api/status', {}, 6000);
  } finally {
    statusRequestPending = false;
  }
  if (s.error || !s.recorder) {
    captureNeedsAttention = true;
    replayAvailable = false;
    updateCaptureVisibility();
    const detail = s.error || 'Could not read capture status.';
    $('#captureTitle').textContent = 'RoundLatch disconnected';
    if ($('#captureDetail').textContent !== detail) $('#captureDetail').textContent = detail;
    $('#capturePanel').dataset.ready = false;
    $('#connectionLink').hidden = true;
    $('#retryCaptureStatus').hidden = false;
    for (const id of ['#cpuCaptureWarning', '#audioWarning', '#verifyReplay', '#storageWarning']) {
      $(id).hidden = true;
    }
    $('#footStatus').textContent = '';
    return;
  }
  $('#retryCaptureStatus').hidden = true;
  shareTargetNames = (s.enabled_targets || []).filter(name => name !== 'gallery');
  shareTargets = shareTargetNames.length > 0;
  renderShareTargets();
  const rec = s.recorder;
  const replayButton = $('#saveReplay');
  if (replayButton.getAttribute('aria-busy') !== 'true') {
    const seconds = s.replay_seconds;
    const hasDuration = Number.isFinite(seconds) && seconds > 0;
    const label = hasDuration ? 'Save replay · ' + seconds + 's' : 'Save replay';
    if (replayButton.textContent !== label) replayButton.textContent = label;
    replayButton.title = hasDuration ? 'Save up to ' + seconds + ' seconds of recent gameplay' : 'Save buffered gameplay';
  }
  $('#cpuCaptureWarning').hidden = !rec.cpu_encoding;
  const audioWarning = rec.audio_warning || '';
  if ($('#audioWarningText').textContent !== audioWarning) $('#audioWarningText').textContent = audioWarning;
  $('#audioWarning').hidden = !audioWarning;
  renderReplayCheck(s);
  const idleStatus = rec.backend !== 'obs'
    ? (s.gsi_connected
      ? ['Capture idle', 'Review Recording settings to start the replay buffer.']
      : ['Waiting for CS2', 'Launch CS2 to start saving highlights.'])
    : rec.obs_connected === false
      ? ['Waiting for OBS', 'Open OBS and check its WebSocket server, port, and password.']
      : ['OBS Replay Buffer is off', 'Start the Replay Buffer in OBS to save replays.'];
  const states = {
    paused_window: ['Capture paused', 'Switch to the CS2 window to resume recording.'],
    waiting_game: ['Waiting for CS2', 'Launch CS2 to start capturing.'],
    starting: ['Starting capture', 'RoundLatch is preparing the replay buffer.'],
    error: ['Capture unavailable', rec.detail || 'Open Activity to see recording errors.'],
    idle: idleStatus
  };
  replayAvailable = Boolean(s.replay_available);
  const retained = replayAvailable && !s.capturing;
  const routinePause = rec.state === 'paused_window' && !retained;
  captureNeedsAttention = !s.gsi_connected || (!s.capturing && !routinePause);
  updateCaptureVisibility();
  const status = retained
    ? ['Last replay available', 'Save your last replay before the buffer expires in ' + rec.replay_expires_in + 's.' +
        (rec.state === 'paused_window' ? ' Focus CS2 to resume capture.' : '')]
    : s.capturing
    ? ['Replay buffer ready', s.gsi_connected
      ? (s.automatic_highlights === false ? 'Automatic highlights are off. You can still save replays.'
         : s.round_highlights ? 'Your kills save together when the round ends.'
         : 'Highlights save automatically after a gap between kills.')
      : 'You can save replays now. Automatic highlights will start once CS2 sends game updates.']
    : states[rec.state] || states.idle;
  if ($('#captureTitle').textContent !== status[0]) $('#captureTitle').textContent = status[0];
  const detail = s.pending_kills && s.capturing && s.gsi_connected
    ? s.pending_kills + (s.pending_kills === 1 ? ' kill in the current highlight.' : ' kills in the current highlight.')
    : status[1];
  const audioName = rec.audio_source === 'cs2' ? 'CS2-only audio' : 'desktop audio';
  const audio = rec.audio === 'unavailable' && !audioWarning ? ' ' + (rec.audio_detail ||
    (rec.audio_source === 'cs2' ? 'CS2-only audio is unavailable.' : 'Desktop audio is unavailable.')) : '';
  if ($('#captureDetail').textContent !== detail + audio) $('#captureDetail').textContent = detail + audio;
  const highlight = s.highlight_notice?.message || '';
  if ($('#highlightNotice').textContent !== highlight) $('#highlightNotice').textContent = highlight;
  const receipt = $('#replayReceipt');
  if (s.replay_receipt && receipt.dataset.id !== s.replay_receipt.id) {
    const {id, ok, message} = s.replay_receipt;
    receipt.dataset.id = id;
    receipt.dataset.error = !ok;
    receipt.textContent = message;
    if (activePage !== 'clips' || !captureNeedsAttention) toast(message);
    if (ok) loadClips();
  }
  const {clips, buffer} = s.storage || {};
  const warnings = [];
  const clipSpace = clips?.low ? fileSize(clips.free_bytes) : '';
  const bufferSpace = buffer?.low ? fileSize(buffer.free_bytes) : '';
  if (clipSpace && clipSpace === bufferSpace) {
    warnings.push('Low space for clips and replay buffering (' + clipSpace + ' free).');
  } else {
    if (clipSpace) warnings.push(clipSpace + ' free on the clip drive.');
    if (bufferSpace) warnings.push(bufferSpace + ' free on the replay buffer drive.');
  }
  if (clips?.available === false) warnings.push('The clip folder is unavailable.');
  if (buffer?.available === false) warnings.push('The replay buffer location is unavailable.');
  const warning = warnings.join(' ');
  if ($('#storageMessage').textContent !== warning) $('#storageMessage').textContent = warning;
  $('#reviewStorage').hidden = !clips?.low;
  $('#checkClipFolder').hidden = clips?.available !== false;
  $('#storageWarning').hidden = !warning;
  $('#capturePanel').dataset.ready = Boolean(s.replay_available);
  $('#connectionLink').hidden = Boolean(s.gsi_connected);
  $('#footStatus').textContent = rec.encoder && rec.encoder !== '?' ? rec.encoder +
    (rec.method ? ' · ' + rec.method : '') + (rec.fps ? ' · capture target ' + rec.fps + ' fps' : '') +
    (rec.audio && rec.audio !== 'off' ? ' · ' + audioName + ' ' + rec.audio : '') : '';
}

let shortcutClip, playedShortcut;
function renderReplayCheck(state) {
  const clipId = state.replay_receipt?.ok ? state.replay_receipt.clip_id : undefined;
  const visible = state.verify_first_replay && (state.gsi_connected || clipId);
  $('#verifyReplay').hidden = !visible;
  if (!visible) return;
  const shortcut = state.replay_shortcut;
  const audioOff = state.recorder?.audio_source === 'off';
  const shortcutReady = shortcut && state.replay_hotkey !== 'unavailable';
  shortcutClip = clipId;
  let step;
  if (shortcutClip) step = 'Play your test replay and check the picture and sound.';
  else if (audioOff) step = 'Turn on recording audio to test sound.';
  else if (!shortcutReady) step = 'Choose an available Save replay shortcut in Recording settings.';
  else if (!state.replay_available) step = 'Once capture starts, save a few seconds of gameplay.';
  else step = 'Press ' + shortcut + ' while game audio is playing.';
  if ($('#verifyStep').textContent !== step) $('#verifyStep').textContent = step;
  $('#verifySettings').hidden = !state.gsi_connected || Boolean(shortcutClip) || Boolean(shortcutReady && !audioOff);
  $('#verifyPlay').hidden = !shortcutClip;
  $('#verifyConfirm').hidden = !shortcutClip || playedShortcut !== shortcutClip;
}
$('#verifyPlay').onclick = () => playVideo(shortcutClip);
async function finishReplayCheck(action) {
  const result = await api('/api/verify-replay', jsonPost({action, clip_id:shortcutClip}));
  if (result.ok) $('#verifyReplay').hidden = true;
  else $('#verifyStatus').textContent = result.error || 'Could not save your replay check.';
}
$('#verifyConfirm').onclick = () => busy($('#verifyConfirm'), '', () => finishReplayCheck('confirm'));
$('#verifyLater').onclick = () => busy($('#verifyLater'), '', () => finishReplayCheck('dismiss'));

$('#retryCaptureStatus').onclick = () => busy($('#retryCaptureStatus'), 'Checking…', loadStatus);
$('#saveReplay').onclick = () => busy($('#saveReplay'), 'Saving replay…', async () => {
  const generation = playerGeneration;
  // The recorder can retry without audio before probing and cataloging the clip.
  const r = await api('/api/replay', {method:'POST'}, 75000);
  if (!r.ok) toast(r.error || r.detail || 'Could not save the replay.');
  else {
    loadClips(true);
    toast(r.warning || 'Replay saved to your library.');
    if (activePage === 'clips' && playerGeneration === generation) playVideo(r.clip_id, r.clip);
  }
}).finally(() => {
  updateCaptureVisibility();
  return loadStatus();
});

$('#reviewStorage').onclick = () => {
  openTab('clips');
  $('#clipSearch').value = '';
  $('#clipFilter').value = 'all';
  $('#clipSort').value = 'largest';
  renderClips();
  $('#libraryRefine summary').focus();
};

let pendingClipRequests = 0;
let deferredClipResponse;
function clipGridHasFocus() {
  return $('#clipGrid').contains(document.activeElement);
}
$('#clipGrid').addEventListener('focusout', () => setTimeout(() => {
  if (clipGridHasFocus() || !deferredClipResponse) return;
  const response = deferredClipResponse;
  deferredClipResponse = undefined;
  $('#clipUpdateNotice').hidden = true;
  applyClipResponse(response, false);
}, 0));
$('#showClipUpdates').onclick = () => {
  const response = deferredClipResponse;
  if (!response) return;
  deferredClipResponse = undefined;
  $('#clipUpdateNotice').hidden = true;
  applyClipResponse(response, false);
  $('#clipGrid .card .thumb, #clipGrid .empty button')?.focus();
};
async function loadClips(force = false) {
  if (!force && (document.hidden || backgrounded || pendingClipRequests || deferredClipResponse)) return;
  const seq = ++clipRequest;
  pendingClipRequests++;
  let r;
  try {
    r = await api('/api/clips?since=' + (force ? '' : libraryRevision));
  } finally {
    pendingClipRequests--;
  }
  if (seq !== clipRequest) return;
  if (!force && !r.error && Array.isArray(r.clips) && r.revision !== libraryRevision && clipGridHasFocus()) {
    deferredClipResponse = r;
    $('#clipUpdateNotice').hidden = false;
    return;
  }
  deferredClipResponse = undefined;
  $('#clipUpdateNotice').hidden = true;
  applyClipResponse(r, force);
}
function applyClipResponse(r, force) {
  if (r.unchanged) {
    showClipRefreshError('');
    return;
  }
  if (r.error || !Array.isArray(r.clips) || typeof r.revision !== 'string' || !r.revision) {
    const error = r.error || 'Could not load the clip library.';
    if (!libraryRevision) {
      const status = $('#clipLoadMessage');
      if (status.textContent !== error) status.textContent = error;
      $('#retryClips').hidden = false;
    } else {
      showClipRefreshError(error);
      if (force) toast(error);
    }
    return;
  }
  showClipRefreshError('');
  if (!force && r.revision === libraryRevision) return;
  libraryRevision = r.revision;
  library = r.clips;
  collectionNames = undefined;
  roundMergeSources = undefined;
  clipsById = new Map(library.map(clip => [clip.id, clip]));
  for (const id of selectedForExport) {
    const clip = clipsById.get(id);
    if (!clip) selectedForExport.delete(id);
  }
  const returnView = pendingReturnView;
  pendingReturnView = null;
  renderClips(returnView || undefined);
  if (returnView && returnView.tab === activePage) {
    requestAnimationFrame(() => window.scrollTo(0, returnView.scroll));
  }
}

function showClipRefreshError(error) {
  const message = $('#clipRefreshMessage');
  const text = error ? 'Showing the last loaded clips. ' + error : '';
  if (message.textContent !== text) message.textContent = text;
  $('#clipRefreshNotice').hidden = !error;
}
$('#retryClipRefresh').onclick = () => busy($('#retryClipRefresh'), 'Retrying…', () => loadClips(true));
$('#retryClips').onclick = () => busy($('#retryClips'), 'Retrying…', () => loadClips(true));

function normalizeClipSearch(text) {
  return text.toLowerCase().normalize('NFD').replace(/(\\p{Script=Latin})\\p{M}+/gu, '$1')
    .replace(/[_-]+/g, ' ').trim();
}
const clipSearchText = new WeakMap();
const roundSearchPattern = /\\bround\\s+(\\d+)\\b/;
function matchesClipSearch(clip, terms) {
  let text = clipSearchText.get(clip);
  if (text === undefined) {
    const round = clip.round ? 'round ' + clip.round : '';
    text = normalizeClipSearch([clip.title, clip.map, mapLabel(clip.map), clip.match_mode, round, clip.kills + 'K',
      ...(Array.isArray(clip.tags) ? clip.tags : []), ...(clip.collections || [])].join(' '));
    clipSearchText.set(clip, text);
  }
  return terms.every(term => text.includes(term));
}

let clipSearchTimer;
const refine = $('#libraryRefine');
const refineSummary = refine.querySelector('summary');
function syncRefine() {
  const filter = $('#clipFilter'), sort = $('#clipSort');
  const filtered = !filter.hidden && filter.value !== 'all';
  const sorted = !sort.hidden && sort.value !== 'newest';
  const label = filter.hidden ? 'Sort' : 'Filter & sort';
  const active = [filtered && filter.selectedOptions[0]?.text, sorted && sort.selectedOptions[0]?.text].filter(Boolean);
  refine.dataset.active = String(active.length > 0);
  $('#resetRefine').hidden = !active.length;
  $('#resetRefine').textContent = filter.hidden ? 'Reset sort' : 'Reset filter and sort';
  refineSummary.textContent = active.length > 1 ? label + ' (2)' : active[0] || label;
  refineSummary.setAttribute('aria-label', [label, ...active].join(', '));
  if (refine.hidden) refine.open = false;
}
refine.addEventListener('keydown', event => {
  if (event.key !== 'Escape' || !refine.open || event.isComposing) return;
  event.preventDefault();
  refine.open = false;
  refineSummary.focus();
});
function dismissRefine(event) {
  if (refine.open && !refine.contains(event.target)) refine.open = false;
}
document.addEventListener('click', dismissRefine);
document.addEventListener('keyup', event => {
  if (event.key === 'Tab') dismissRefine(event);
});
$('#resetRefine').onclick = () => {
  $('#clipFilter').value = 'all';
  $('#clipSort').value = 'newest';
  refine.open = false;
  renderClips();
  refineSummary.focus();
};
function clearClipFilters() {
  $('#clipSearch').value = '';
  $('#clipFilter').value = 'all';
  renderClips();
  $('#clipSearch').focus();
}
$('#clearClipFilters').onclick = clearClipFilters;

function renderClips({limit = activePage === 'matches' ? cardPageSize : clipPageSize, matches: expandedMatches} = {}) {
  clearTimeout(clipSearchTimer);
  if (!libraryRevision) return;
  const query = normalizeClipSearch($('#clipSearch').value);
  const roundQuery = query.match(roundSearchPattern);
  const generalQuery = roundQuery ? query.replace(roundQuery[0], '').trim() : query;
  const terms = generalQuery ? generalQuery.split(/\\s+/) : [];
  const round = roundQuery ? Number(roundQuery[1]) : null;
  const filter = $('#clipFilter').value;
  const favorites = activePage === 'favorites';
  const matches = activePage === 'matches';
  const collections = activePage === 'collections';
  const chooser = $('#collectionFilter');
  if (collections) {
    let current = chooser.value;
    if (!current) {
      try { current = sessionStorage.getItem('roundlatchCollection'); } catch {}
    }
    const names = allCollections();
    if (chooser.options.length !== names.length || names.some((name, index) => chooser.options[index].value !== name)) {
      chooser.replaceChildren(...names.map(name => new Option(name, name)));
      // A blank chooser makes an otherwise populated Collections tab look empty
      // on first use. Restore the last choice when possible, then start with the
      // first available collection for new users.
      chooser.value = names.includes(current) ? current : (names[0] || '');
    }
  }
  const scope = favorites ? library.filter(c => c.favorite) : matches ? library.filter(c => c.match_id) :
    collections ? library.filter(c => c.collections?.includes(chooser.value)) : library;
  const hasClips = scope.length > 0;
  $('#clipSearchBox').hidden = !hasClips;
  $('#clipCount').hidden = !hasClips;
  $('#clipFilter').hidden = !hasClips || exportsPage();
  $('#clipSort').hidden = !hasClips || matches;
  $('#libraryRefine').hidden = $('#clipFilter').hidden && $('#clipSort').hidden;
  syncRefine();
  chooser.hidden = !collections || !chooser.options.length;
  $('#selectCollection').hidden = !collections || !hasClips;
  const clips = scope.filter(c => {
    const tags = Array.isArray(c.tags) ? c.tags : [];
    const included = exportsPage() || filter === 'all' ||
      (filter === 'test' && tags.includes('test')) ||
      (filter === 'multi' && c.kills >= 2) ||
      (filter === 'ace' && c.kills >= 5) ||
      (filter === 'no-audio' && c.has_audio === false) ||
      (filter === 'missing' && c.missing) ||
      (filter === 'manual' && (tags.includes('manual-replay') || c.title === 'Manual replay'));
    if (!included) return false;
    if (round !== null) {
      const clipRound = c.round || Number(normalizeClipSearch(c.title || '').match(roundSearchPattern)?.[1]);
      if (clipRound !== round) return false;
    }
    return !terms.length || matchesClipSearch(c, terms);
  });
  if (collections) {
    const select = $('#selectCollection');
    select.disabled = !clips.length;
    const allSelected = clips.length > 0 && clips.every(clip => selectedForExport.has(clip.id));
    const scoped = Boolean(query || filter !== 'all');
    select.textContent = allSelected ? (scoped ? 'Clear these results' : 'Clear this collection') :
      (scoped ? 'Select these results' : 'Select this collection');
    select.setAttribute('aria-label', select.textContent + ' clips');
    select.onclick = () => selectCollectionClips(clips);
  }
  exportViewIds = new Set(selectionPage() ? clips.map(clip => clip.id) : []);
  $('#toggleClipSelection').hidden = !selectionPage() || !clips.length;
  const selectResults = $('#selectClipResults');
  selectResults.hidden = activePage !== 'clips' || !clips.length;
  selectResults.textContent = clips.length && clips.every(clip => selectedForExport.has(clip.id)) ? 'Clear results' : 'Select results';
  selectResults.onclick = () => selectCollectionClips(clips);
  renderBatchSelection();
  const sort = $('#clipSort').value;
  const view = JSON.stringify([activePage, query, filter, sort, chooser.value]);
  const viewChanged = view !== lastView;
  if (viewChanged) visibleCards = limit;
  lastView = view;
  if (!matches && sort === 'kills') clips.sort((a, b) => b.kills - a.kills);
  if (!matches && sort === 'oldest') clips.reverse();
  if (!matches && sort === 'largest') {
    clips.sort((a, b) => (b.size_bytes ?? -1) - (a.size_bytes ?? -1));
  }
  const count = $('#clipCount');
  const narrowed = clips.length < scope.length;
  $('#clearClipFilters').hidden = !clips.length || (!query && (exportsPage() || filter === 'all'));
  $('#clearClipFilters').textContent = exportsPage() || filter === 'all' ? 'Clear search' : 'Clear filters';
  const countText = clips.length + (narrowed ? ' of ' + scope.length + ' clips' : clips.length === 1 ? ' clip' : ' clips');
  if (count.textContent !== countText) count.textContent = countText;
  const g = $('#clipGrid');
  const more = $('#moreClips');
  function updateMore() {
    more.hidden = matches || clips.length <= visibleCards;
    if (!more.hidden) more.textContent = 'Show more clips (' + (clips.length - visibleCards) + ' remaining)';
  }
  updateMore();
  if (!clips.length) {
    const title = scope.length ? 'No matching clips' : collections ?
      (chooser.options.length ? 'No clips in this collection yet' : 'No collections yet') : matches ? 'No matches yet' :
      favorites ? 'No favorites yet' : 'Your clips will appear here';
    const detail = scope.length ? 'Clear the search and filters to see your clips.' :
      !library.length && (collections || favorites) ? 'Make a test replay first. You can organize clips once they appear in your library.' : collections ?
      (chooser.options.length ? 'Add clips to this collection from your clip library.' :
        'Start a collection with a clip from your library.') : matches ?
      'Automatic highlights from connected CS2 matches appear here by round. Start with a test replay if this is your first time.' :
      favorites ? 'Open Clip library and choose Add to Favorites on a clip.' :
      'Start CS2, then make a test replay to check video and sound. Eligible kills are saved automatically after a round.';
    const action = scope.length ? '<button type=button data-clear-filters>Clear filters</button>' :
      collections && !chooser.options.length && library.length ? '<button type=button data-create-collection>Create a collection</button>' :
      !library.length ? '<a href="/setup#capture-test">Test recording</a>' :
      '<button type=button data-open-library>Open clip library</button>';
    g.innerHTML = '<div class=empty><span class=empty-symbol>' + ic(favorites ? 'star' : 'film') + '</span><strong>' + title +
      '</strong><div class=sub>' + detail + '</div>' + action + '</div>';
    const clear = g.querySelector('[data-clear-filters]');
    if (clear) clear.onclick = clearClipFilters;
    const create = g.querySelector('[data-create-collection]');
    if (create) create.onclick = () => openCollections(library[0].id);
    const open = g.querySelector('[data-open-library]');
    if (open) open.onclick = () => {
      openTab('clips');
      $('.rail button[data-tab=clips]').focus();
    };
    return;
  }
  if (matches) {
    renderMatches(g, clips, more, expandedMatches ?? (viewChanged ? new Map() : matchExpansion()));
    return;
  }
  g.innerHTML = clips.slice(0, visibleCards).map(clipCard).join('');
  more.onclick = () => {
    const next = clips.slice(visibleCards, visibleCards + clipPageSize);
    const start = g.children.length;
    g.insertAdjacentHTML('beforeend', next.map(clipCard).join(''));
    for (let i = start; i < g.children.length; i++) bindCard(g.children[i]);
    visibleCards += clipPageSize;
    updateMore();
    g.children[start]?.querySelector('[data-play], .actions a')?.focus();
  };
  for (const card of $$('#clipGrid .card')) bindCard(card);
}

function bindRoundMerge(button, clipIds) {
  button.onclick = () => busy(button, 'Merging…', async () => {
    const page = activePage;
    const generation = playerGeneration;
    const result = await api('/api/merge-round', jsonPost({clip_ids:clipIds}), 180000);
    if (!result.ok) { toast(result.error || 'Could not merge these clips.'); return; }
    loadClips(true);
    if (activePage === page && playerGeneration === generation) playVideo(result.clip.id, result.clip);
    toast('Merged round clip saved. Original clips kept.');
  });
}

function matchExpansion() {
  return new Map($$('#clipGrid .match-group').map(group => [group.dataset.match, group.open]));
}

const roundExpansion = new Map();
function renderMatches(grid, clips, more, previous) {
  const groups = new Map();
  if (!roundMergeSources) {
    roundMergeSources = new Map();
    for (const clip of library) {
      if (!clip.match_id || !clip.round || !canMergeClip(clip)) continue;
      const key = JSON.stringify([clip.match_id, clip.round]);
      if (!roundMergeSources.has(key)) roundMergeSources.set(key, []);
      roundMergeSources.get(key).push(clip.id);
    }
  }
  const mergeSources = roundMergeSources;
  for (const clip of clips) {
    if (!groups.has(clip.match_id)) groups.set(clip.match_id, []);
    groups.get(clip.match_id).push(clip);
  }
  const matchTime = clip => clip.match_started || clip.created || 0;
  const ordered = [...groups.entries()].sort((a,b) => matchTime(b[1][0]) - matchTime(a[1][0]));
  const groupMarkup = ([id, clips], index) => {
      const first = clips[0];
      const time = matchTime(first);
      const date = time ? new Date(time * 1000).toLocaleString(undefined,
        {month:'short', day:'numeric', hour:'numeric', minute:'2-digit'}) : '';
      const mode = first.match_mode?.replaceAll('_', ' ');
      const map = mapLabel(first.map);
      const count = clips.length + (clips.length === 1 ? ' clip' : ' clips');
      const roundCount = new Set(clips.map(clip => Number(clip.round)).filter(round => round > 0)).size;
      const rounds = roundCount ? roundCount + (roundCount === 1 ? ' round' : ' rounds') : '';
      const label = [mode && mode[0].toUpperCase() + mode.slice(1), date].filter(Boolean).join(' · ');
      const accessibleLabel = [map, mode, date, count, rounds].filter(Boolean).join(', ');
      return '<details class=match-group data-match="' + escape(id) + '" data-clips="' + clips.length + '"' +
        ((previous.get(id) ?? index === 0) ? ' open' : '') + '><summary aria-label="' + escape(accessibleLabel) + '"><strong class=match-map>' + escape(map) +
        '</strong><span class=match-meta>' + escape(label) + '</span><span class=match-total>' + escape(count + (rounds ? ' · ' + rounds : '')) + '</span></summary></details>';
  };
  function bindGroup(group) {
    const expand = () => {
      if (!group.open || group.querySelector('.match-round')) return;
      const rounds = new Map();
      for (const clip of groups.get(group.dataset.match)) {
        const round = clip.round || 0;
        if (!rounds.has(round)) rounds.set(round, []);
        rounds.get(round).push(clip);
      }
      const orderedRounds = [...rounds].sort((a, b) => (a[0] || Infinity) - (b[0] || Infinity));
      const sections = orderedRounds.map(([round, entries], roundIndex) => {
        const sources = mergeSources.get(JSON.stringify([group.dataset.match, round])) || [];
        const count = sources.length;
        let merge = '';
        if (count > %MAX_EXPORT_CLIPS%) {
          merge = '<span class=sub>Round has ' + count + ' clips. Merge supports up to %MAX_EXPORT_CLIPS%.</span>';
        } else if (count >= 2) {
          const visible = entries.filter(canMergeClip).length;
          const hidden = count - visible;
          merge = '<button data-merge-round="' + round + '">Merge ' + count + ' clips into one round clip</button>';
          if (hidden > 0) merge += '<span class=sub> Includes ' + hidden +
            (hidden === 1 ? ' clip hidden by filters.' : ' clips hidden by filters.') + '</span>';
        }
        const key = JSON.stringify([group.dataset.match, round]);
        return '<details class=match-round data-round="' + round + '"' +
          ((roundExpansion.has(key) ? roundExpansion.get(key) :
            !(matchMedia('(max-width: 720px)').matches && orderedRounds.length >= 6 && roundIndex > 0))
          ? ' open' : '') + '><summary><h3 tabindex="-1">' +
          (round ? 'Round ' + round : 'Clips without a round') +
          ' <span class=round-count>' + entries.length + (entries.length === 1 ? ' clip' : ' clips') + '</span></h3></summary>' +
          '<div class=match-round-content>' + merge + '<div class=grid>' + entries.map(clipCard).join('') + '</div></div></details>';
      });
      const jump = orderedRounds.length >= 6 ? '<label class=match-round-nav>Jump to round <select aria-label="Jump to round">' +
        '<option value="">Choose round</option>' + orderedRounds.map(([round]) => '<option value="' + round + '">' +
        (round ? 'Round ' + round : 'Clips without a round') + '</option>').join('') + '</select></label>' : '';
      group.insertAdjacentHTML('beforeend', '<div class=match-rounds><div class=match-round-actions>' +
        '<button class=ghost type=button data-select-match>Select all clips in this match</button>' +
        '<button class=ghost type=button data-toggle-rounds>Collapse rounds</button></div>' + jump +
        sections.join('') + '</div>');
      const roundPanels = [...group.querySelectorAll('.match-round')];
      const toggleRounds = group.querySelector('[data-toggle-rounds]');
      const syncRoundAction = () => { toggleRounds.textContent = roundPanels.some(panel => panel.open) ? 'Collapse rounds' : 'Expand rounds'; };
      for (const panel of roundPanels) panel.addEventListener('toggle', () => {
        roundExpansion.set(JSON.stringify([group.dataset.match, Number(panel.dataset.round)]), panel.open);
        syncRoundAction();
      });
      toggleRounds.onclick = () => {
        const expandAll = !roundPanels.some(panel => panel.open);
        for (const panel of roundPanels) panel.open = expandAll;
        syncRoundAction();
      };
      syncRoundAction();
      const jumpSelect = group.querySelector('.match-round-nav select');
      if (jumpSelect) jumpSelect.onchange = () => {
        const section = [...group.querySelectorAll('.match-round')].find(item => item.dataset.round === jumpSelect.value);
        if (section) section.open = true;
        section?.scrollIntoView({block:'start', behavior:'auto'});
        section?.querySelector('h3')?.focus({preventScroll:true});
        jumpSelect.value = '';
      };
      for (const card of group.querySelectorAll('.card')) bindCard(card);
      const selectMatch = group.querySelector('[data-select-match]');
      const searching = Boolean($('#clipSearch').value.trim());
      const matchIds = (searching ? clips : library).filter(clip => clip.match_id === group.dataset.match).map(clip => clip.id);
      const updateMatchSelection = () => {
        selectMatch.textContent = matchIds.every(id => selectedForExport.has(id)) ?
          (searching ? 'Clear matching clips' : 'Clear this match') :
          (searching ? 'Select ' + matchIds.length + ' matching ' + (matchIds.length === 1 ? 'clip' : 'clips') : 'Select all clips in this match');
      };
      group.addEventListener('change', event => { if (event.target.matches('[data-batch-select]')) updateMatchSelection(); });
      updateMatchSelection();
      selectMatch.onclick = () => {
        const allSelected = matchIds.every(id => selectedForExport.has(id));
        for (const id of matchIds) {
          if (allSelected) selectedForExport.delete(id);
          else selectedForExport.add(id);
        }
        for (const box of group.querySelectorAll('[data-batch-select]')) box.checked = !allSelected;
        updateMatchSelection();
        renderBatchSelection();
      };
      for (const button of group.querySelectorAll('[data-merge-round]')) {
        const key = JSON.stringify([group.dataset.match, Number(button.dataset.mergeRound)]);
        bindRoundMerge(button, mergeSources.get(key));
      }
    };
    group.ontoggle = expand;
    expand();
  }
  function updateMoreMatches() {
    more.hidden = ordered.length <= visibleCards;
    if (!more.hidden) more.textContent = 'Show more matches (' + (ordered.length - visibleCards) + ' remaining)';
  }
  grid.innerHTML = ordered.slice(0, visibleCards).map(groupMarkup).join('');
  for (const group of grid.children) bindGroup(group);
  more.onclick = () => {
    const start = grid.children.length;
    const next = ordered.slice(visibleCards, visibleCards + cardPageSize);
    grid.insertAdjacentHTML('beforeend', next.map((entry, index) => groupMarkup(entry, start + index)).join(''));
    for (let i = start; i < grid.children.length; i++) bindGroup(grid.children[i]);
    visibleCards += cardPageSize;
    updateMoreMatches();
    grid.children[start]?.querySelector('summary')?.focus();
  };
  updateMoreMatches();
}

function canMergeClip(c) {
  return !c.missing && c.kills > 0 && c.title !== 'Manual replay' &&
    !c.tags?.some(t => ['round-merge','manual-replay','trimmed'].includes(t));
}

function reconnectClipsLink() {
  return '/setup?from=' + encodeURIComponent(activePage) + '#reconnect';
}

function clipCard(c) {
    const id = escape(c.id), title = escape(c.title || 'Untitled');
    const kill = c.kills === 5 ? 'ACE' : c.kills ? c.kills + 'K' : '';
    const statuses = Object.entries(c.uploads || {}).filter(([name]) => name !== 'gallery');
    const targets = statuses.map(([name, status]) =>
      '<span class="tg ' + (status === 'ok' ? 'ok' : 'err') + '" title="' + escape(status) + '">' + escape(name) + '</span>').join('');
    const preview = c.missing ? '<div class="thumb thumb-missing">Video file missing</div>' :
      '<button class="thumb' + (c.has_thumbnail ? '' : ' thumb-text') + '" data-play aria-label="Play ' + title + '">' +
      (c.has_thumbnail ? '<img src="' + clipMedia(c.id, 'thumb') + '" alt="" loading=lazy>' : fallbackPreview()) +
      (kill ? '<span class=badge>' + kill + '</span>' : '') +
      (c.duration ? '<span class="badge dur">' + Math.round(c.duration) + 's</span>' : '') +
      (c.has_thumbnail ? PLAY : '') + '</button>';
    return '<article class=card data-id="' + id + '"' + '>' +
      preview +
      '<div class=body><h2 class=title data-title="' +
      title + '">' + title + '</h2><div class=meta>' + escape(mapLabel(c.map)) +
      (c.missing ? '' : '<span class=sep></span>' + fileSize(c.size_bytes || 0)) +
      (!c.missing && c.has_audio === false ? '<span class=sep></span><span>No audio track</span>' : '') + '</div>' +
      (targets ? '<div class=targets>' + targets + '</div>' : '') +
      (selectionPage() ? '<label class=batch-picker><input type=checkbox data-batch-select' +
        (selectedForExport.has(c.id) ? ' checked' : '') +
        ' aria-label="Select ' + title + '">Select clip</label>' : '') +
      '<div class=actions>' + (c.missing
        ? '<a href="' + reconnectClipsLink() + '">Reconnect clips</a>'
        : '<button data-share aria-label="Share ' + title + '">Share</button>') +
      '<button class="fav ' + (c.favorite ? 'on' : '') +
      '" data-fav>' + (c.favorite ? 'Remove from Favorites' : 'Add to Favorites') +
      '</button><details class=card-more name=clip-actions><summary aria-label="More actions for ' +
      title + '">More</summary><div class=card-more-actions>' +
      '<button data-rename>Rename</button><button data-collection>Edit collections</button>' +
      '<button class=danger data-delete' + (c.favorite ? ' hidden' : '') +
      '>Move to trash</button></div></details></div></div></article>';
}

function bindCard(card) {
  const id = card.dataset.id;
  card.querySelector('[data-collection]').onclick = () => openCollections(id);
  const batchPick = card.querySelector('[data-batch-select]');
  if (batchPick) batchPick.onchange = () => {
    if (batchPick.checked) selectedForExport.add(id);
    else selectedForExport.delete(id);
    renderBatchSelection();
  };
  const title = card.querySelector('[data-title]');
  const rename = card.querySelector('[data-rename]');
  const more = card.querySelector('.card-more');
  const moreButton = more.querySelector('summary');
  const positionMore = () => {
    if (!more.open) return;
    const panel = more.querySelector('.card-more-actions');
    const anchor = moreButton.getBoundingClientRect();
    const width = Math.min(230, innerWidth - 16);
    panel.style.width = width + 'px';
    panel.style.left = Math.max(8, Math.min(anchor.left, innerWidth - width - 8)) + 'px';
    const height = panel.getBoundingClientRect().height;
    panel.style.top = (innerHeight - anchor.bottom >= height + 8 || anchor.top < height + 8 ?
      Math.min(anchor.bottom + 4, innerHeight - height - 8) : anchor.top - height - 4) + 'px';
  };
  more.addEventListener('toggle', positionMore);
  const play = card.querySelector('[data-play]');
  more.onkeydown = event => {
    if (event.key !== 'Escape' || !more.open) return;
    event.preventDefault();
    more.open = false;
    moreButton.focus();
  };
  rename.onclick = () => {
    more.open = false;
    title.contentEditable = 'plaintext-only';
    title.setAttribute('role', 'textbox');
    title.setAttribute('aria-label', 'Clip title');
    title.focus();
    const range = document.createRange();
    range.selectNodeContents(title);
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
  };
  if (play) {
    play.onclick = () => playVideo(id);
    const thumbnail = play.querySelector('img');
    if (thumbnail) {
      const showTextPreview = () => {
        // The thumbnail route returns a 1px placeholder for missing images.
        if (thumbnail.naturalWidth > 1) return;
        thumbnail.insertAdjacentHTML('beforebegin', fallbackPreview());
        thumbnail.remove();
        play.querySelector('.play')?.remove();
        play.classList.add('thumb-text');
      };
      thumbnail.onload = thumbnail.onerror = showTextPreview;
      if (thumbnail.complete) showTextPreview();
    }
  }
  title.onkeydown = event => {
    if (event.isComposing || !['Enter', 'Escape'].includes(event.key)) return;
    event.preventDefault();
    if (event.key === 'Escape') title.textContent = title.dataset.title;
    moreButton.focus();
  };
  title.onblur = async () => {
    if (rename.disabled) return;
    const text = title.textContent.trim();
    title.removeAttribute('contenteditable');
    title.removeAttribute('role');
    title.removeAttribute('aria-label');
    if (text === title.dataset.title) {
      title.textContent = title.dataset.title;
      return;
    }
    rename.disabled = true;
    try {
      const r = await api(clipApi(id), jsonPost({title: text}));
      if (r.error || typeof r.title !== 'string') {
        title.textContent = title.dataset.title;
        toast(r.error || 'Could not rename the clip.');
        return;
      }
      const clip = clipsById.get(id);
      if (clip) {
        if ((clip.title === 'Manual replay') !== (r.title === 'Manual replay')) roundMergeSources = undefined;
        clip.title = r.title;
        clipSearchText.delete(clip);
      }
      title.textContent = title.dataset.title = r.title || 'Untitled';
      play?.setAttribute('aria-label', 'Play ' + title.dataset.title);
      moreButton.setAttribute('aria-label', 'More actions for ' + title.dataset.title);
      share?.setAttribute('aria-label', 'Share ' + title.dataset.title);
      if (batchPick) batchPick.setAttribute('aria-label', 'Select ' + title.dataset.title);
      const search = $('#clipSearch');
      const filtered = search.value.trim() || $('#clipFilter').value === 'manual';
      const restoreFocus = document.activeElement === moreButton;
      if (filtered && card.isConnected && activePage !== 'logs' && (restoreFocus || !clipGridHasFocus())) {
        renderClips();
        if (restoreFocus) {
          const next = $('#clipGrid').querySelector('.card[data-id="' + CSS.escape(id) + '"] .card-more summary');
          (next || search).focus({preventScroll:true});
        }
      }
    } finally {
      rename.disabled = false;
    }
  };
  const favorite = card.querySelector('[data-fav]');
  const remove = card.querySelector('[data-delete]');
  favorite.onclick = () => {
    const restoreFavoriteFocus = card.contains(document.activeElement);
    return busy(favorite, '', async () => {
    const r = await api(clipApi(id), jsonPost({favorite: !clipsById.get(id)?.favorite}));
    if (r.error) { toast(r.error); return; }
    const clip = clipsById.get(id);
    if (clip) clip.favorite = r.favorite;
    favorite.classList.toggle('on', r.favorite);
    favorite.textContent = r.favorite ? 'Remove from Favorites' : 'Add to Favorites';
    remove.hidden = r.favorite;
    if (activePage === 'favorites') {
      const index = [...$('#clipGrid').children].indexOf(card);
      renderClips();
      if (restoreFavoriteFocus && index !== -1) {
        const grid = $('#clipGrid');
        const next = grid.children[Math.min(index, grid.children.length - 1)];
        (next?.querySelector('[data-fav]') || grid.querySelector('.empty button'))?.focus();
      }
      if (!r.favorite) toast('Removed from Favorites.');
    }
    });
  };
  const share = card.querySelector('[data-share]');
  if (share) share.onclick = () => openShare(id);
  remove.onclick = () => {
    busy(remove, '', async () => {
      const r = await changeDeletedClip(id, 'trash');
      if (r.error) { toast(r.error); return; }
      lastDeleted = id;
      const title = clipsById.get(id)?.title || 'Untitled clip';
      $('#undoDeleteBar').hidden = false;
      $('#undoDeleteMessage').textContent = 'Moved to Recently deleted: ' + title;
      await loadClips(true);
    });
  };
}

document.addEventListener('click', event => {
  for (const menu of $$('.card-more[open]')) if (!menu.contains(event.target)) menu.open = false;
});
function closeCardMenusForViewportChange() {
  for (const menu of $$('.card-more[open]')) {
    if (menu.contains(document.activeElement) && document.activeElement !== menu.querySelector('summary'))
      menu.querySelector('summary').focus({preventScroll:true});
    menu.open = false;
  }
}
window.addEventListener('scroll', closeCardMenusForViewportChange, {passive:true});
window.addEventListener('resize', closeCardMenusForViewportChange);
function allCollections() {
  collectionNames ??= [...new Set(library.flatMap(clip => clip.collections || []))].sort((a, b) => a.localeCompare(b));
  return collectionNames;
}
function openCollections(id) {
  const clip = clipsById.get(id);
  if (!clip) return;
  collectionClip = id;
  initialCollections = new Set(clip.collections);
  collectionGeneration++;
  $('#collectionClipTitle').textContent = clip.title || 'Untitled';
  $('#newCollection').value = '';
  $('#newCollection').disabled = false;
  $('#collectionStatus').textContent = '';
  const choices = $('#collectionChoices');
  choices.disabled = false;
  for (const label of choices.querySelectorAll('label')) label.remove();
  for (const name of allCollections()) {
    const label = document.createElement('label');
    label.className = 'batch-picker';
    const box = document.createElement('input');
    box.type = 'checkbox';
    box.value = name;
    box.checked = initialCollections.has(name);
    label.append(box, name);
    choices.append(label);
  }
  choices.hidden = !choices.querySelector('input');
  $('#collectionDialog').showModal();
}
$('#closeCollection').onclick = () => $('#collectionDialog').close();
$('#newCollection').onkeydown = event => {
  if (event.key !== 'Enter' || event.isComposing) return;
  event.preventDefault();
  $('#saveCollection').click();
};
$('#saveCollection').onclick = () => busy($('#saveCollection'), 'Saving…', async () => {
  const collections = new Set($$('#collectionChoices input:checked').map(box => box.value));
  const name = $('#newCollection').value.trim();
  if (name) collections.add(allCollections().find(existing => existing.toLowerCase() === name.toLowerCase()) || name);
  const dialog = $('#collectionDialog');
  if (collections.size === initialCollections.size && [...collections].every(name => initialCollections.has(name))) {
    dialog.close();
    return;
  }
  const generation = collectionGeneration;
  const id = collectionClip;
  const page = activePage;
  const fields = [$('#collectionChoices'), $('#newCollection')];
  for (const field of fields) field.disabled = true;
  $('#collectionStatus').textContent = '';
  let result;
  try {
    result = await api(clipApi(id), jsonPost({collections:[...collections]}));
  } finally {
    if (generation === collectionGeneration) {
      for (const field of fields) field.disabled = false;
    }
  }
  const sameDialog = dialog.open && generation === collectionGeneration;
  if (result.error || !Array.isArray(result.collections)) {
    const error = result.error || 'Could not update collections.';
    if (sameDialog) $('#collectionStatus').textContent = error;
    else toast(error);
    return;
  }
  if (sameDialog) dialog.close();
  toast('Collections updated.');
  await loadClips(true);
  if (sameDialog && !dialog.open && generation === collectionGeneration && activePage === page &&
      document.activeElement === document.body) {
    const grid = $('#clipGrid');
    const card = grid.querySelector('.card[data-id="' + CSS.escape(id) + '"] .card-more summary');
    const matchId = clipsById.get(id)?.match_id;
    const match = page === 'matches' && matchId &&
      grid.querySelector('.match-group[data-match="' + CSS.escape(matchId) + '"] > summary');
    const target = [card, match].find(element => element && element.getClientRects().length) ||
      $('.rail button[data-tab=' + page + ']');
    target?.focus({preventScroll:true});
  }
});
$('#collectionFilter').onchange = event => {
  try { sessionStorage.setItem('roundlatchCollection', event.target.value); } catch {}
  renderClips();
};
function selectCollectionClips(clips) {
  const ids = clips.map(clip => clip.id);
  const allSelected = ids.length > 0 && ids.every(id => selectedForExport.has(id));
  for (const id of ids) {
    if (allSelected) selectedForExport.delete(id);
    else selectedForExport.add(id);
  }
  showExportSelection(selectedForExport.size > 0);
  renderClips();
}

let lastDeleted;
function changeDeletedClip(id, action) {
  return api('/api/deleted-clips/' + encodeURIComponent(id), jsonPost({action}));
}
let deletedRequest = 0;
let deletedClips = [];
const selectedDeleted = new Set();
let deletedBusy = false;
function renderDeletedSelection() {
  const count = selectedDeleted.size;
  $('#deletedToolbarActions').hidden = deletedClips.length < 2;
  $('#deletedDialog').dataset.selecting = String(count > 0);
  $('#deletedBulk').hidden = !count;
  $('#deletedSelectedCount').textContent = count + (count === 1 ? ' clip selected' : ' clips selected');
  $('#selectAllDeleted').textContent = count === deletedClips.length && count ? 'Clear selection' : 'Select all';
  $('#selectAllDeleted').disabled = !deletedClips.length || deletedBusy;
  $('#emptyDeleted').disabled = !deletedClips.length || deletedBusy;
  for (const id of ['restoreSelected', 'deleteSelected']) $('#' + id).disabled = deletedBusy;
}
async function applyDeletedSelection(ids, action) {
  if (deletedBusy || !ids.length) return;
  if (action === 'delete' && !confirm('Permanently delete ' + ids.length +
      (ids.length === 1 ? ' clip' : ' clips') + '? This cannot be undone.')) return;
  deletedBusy = true;
  renderDeletedSelection();
  const failed = [];
  let completed = 0;
  try {
    for (const id of ids) {
      const response = await changeDeletedClip(id, action);
      if (response.error) failed.push(response.error);
      else {
        completed++;
        selectedDeleted.delete(id);
        if (id === lastDeleted) { lastDeleted = undefined; $('#undoDeleteBar').hidden = true; }
      }
    }
    const [refreshed] = await Promise.all([loadDeletedClips(), loadClips(true)]);
    if (!refreshed) return;
    $('#deletedStatus').textContent = failed.length
      ? completed + ' completed; ' + failed.length + ' failed. ' + failed[0]
      : completed + (completed === 1 ? ' clip ' : ' clips ') +
        (action === 'restore' ? 'restored.' : 'permanently deleted.');
  } finally {
    deletedBusy = false;
    renderDeletedSelection();
  }
}
async function loadDeletedClips() {
  const request = ++deletedRequest;
  const status = $('#deletedStatus');
  const retry = $('#retryDeleted');
  retry.hidden = true;
  status.textContent = 'Loading deleted clips…';
  const result = await api('/api/deleted-clips');
  if (request !== deletedRequest) return;
  if (result.error || !Array.isArray(result.clips)) {
    deletedClips = [];
    selectedDeleted.clear();
    $('#deletedList').replaceChildren();
    $('#deletedEmpty').hidden = true;
    $('#deletedSummary').textContent = '';
    renderDeletedSelection();
    status.textContent = result.error || 'Could not load deleted clips.';
    retry.hidden = false;
    return false;
  }
  const list = $('#deletedList');
  list.replaceChildren();
  deletedClips = result.clips;
  const currentIds = new Set(deletedClips.map(clip => clip.id));
  for (const id of selectedDeleted) if (!currentIds.has(id)) selectedDeleted.delete(id);
  const count = result.clips.length;
  $('#deletedEmpty').hidden = count !== 0;
  const bytes = result.reclaimable_bytes;
  $('#deletedSummary').textContent = count
    ? count + (count === 1 ? ' deleted clip' : ' deleted clips') + (bytes ? ' · Can free ' + fileSize(bytes) : '')
    : 'No deleted clips.';
  status.textContent = '';
  renderDeletedSelection();
  for (const clip of result.clips) {
    const item = document.createElement('li');
    const title = document.createElement('p');
    const clipTitle = clip.title || 'Untitled clip';
    title.textContent = clipTitle + (clip.missing ? ' · File missing' : ' · ' + fileSize(clip.size_bytes));
    if (!clip.missing && clip.shared_file) title.textContent += ' · Shared video';
    const picker = document.createElement('label');
    picker.className = 'batch-picker';
    const box = document.createElement('input');
    box.type = 'checkbox';
    box.checked = selectedDeleted.has(clip.id);
    box.setAttribute('aria-label', 'Select ' + clipTitle);
    box.onchange = () => { if (box.checked) selectedDeleted.add(clip.id); else selectedDeleted.delete(clip.id); renderDeletedSelection(); };
    picker.append(box, title);
    item.append(picker);
    const actions = document.createElement('div');
    actions.className = 'dialog-actions';
    for (const [action, label] of [['restore','Restore'], ['delete','Delete permanently']]) {
      const button = document.createElement('button');
      button.textContent = label;
      button.onclick = () => {
        if (action === 'delete') {
          const video = clip.missing || clip.shared_file ? '' : ' and its video';
          if (!confirm('Permanently delete “' + clipTitle + '”' + video + '?')) return;
        }
        busy(button, '', async () => {
          const response = await changeDeletedClip(clip.id, action);
          if (response.error) { $('#deletedStatus').textContent = response.error; return; }
          if (clip.id === lastDeleted) {
            lastDeleted = undefined;
            $('#undoDeleteBar').hidden = true;
          }
          const index = [...list.children].indexOf(item);
          const dialog = $('#deletedDialog');
          const focus = document.activeElement;
          const restoreFocus = index >= 0 && (focus === document.body || focus === dialog || item.contains(focus));
          item.remove();
          await Promise.all([loadDeletedClips(), loadClips(true)]);
          if (restoreFocus && dialog.open && (document.activeElement === document.body || document.activeElement === dialog)) {
            const next = list.children[Math.min(index, list.children.length - 1)];
            (next?.querySelector('button') || $('#closeDeleted')).focus({preventScroll:true});
          }
        });
      };
      actions.append(button);
    }
    item.append(actions);
    list.append(item);
  }
  return true;
}
$('#openDeleted').onclick = () => {
  $('#deletedDialog').showModal();
  loadDeletedClips();
};
$('#retryDeleted').onclick = loadDeletedClips;
$('#closeDeleted').onclick = () => $('#deletedDialog').close();
$('#selectAllDeleted').onclick = () => {
  const allSelected = selectedDeleted.size === deletedClips.length;
  selectedDeleted.clear();
  if (!allSelected) for (const clip of deletedClips) selectedDeleted.add(clip.id);
  for (const box of $$('#deletedList input[type=checkbox]')) box.checked = !allSelected;
  renderDeletedSelection();
};
$('#restoreSelected').onclick = () => applyDeletedSelection([...selectedDeleted], 'restore');
$('#deleteSelected').onclick = () => applyDeletedSelection([...selectedDeleted], 'delete');
$('#emptyDeleted').onclick = () => applyDeletedSelection(deletedClips.map(clip => clip.id), 'delete');
$('#undoDelete').onclick = () => busy($('#undoDelete'), '', async () => {
  const id = lastDeleted;
  if (!id) return;
  const response = await changeDeletedClip(id, 'restore');
  if (response.error) { toast(response.error); return; }
  if (lastDeleted === id) {
    lastDeleted = undefined;
    $('#undoDeleteBar').hidden = true;
  }
  await loadClips(true);
  toast('Clip restored.');
});

const toggleClipSelection = $('#toggleClipSelection');
function showExportSelection(show) {
  $('#clipGrid').toggleAttribute('data-export-selection', show);
  toggleClipSelection.setAttribute('aria-pressed', String(show));
  toggleClipSelection.textContent = show ? 'Hide checkboxes' : 'Select clips';
}
toggleClipSelection.onclick = () => showExportSelection(toggleClipSelection.getAttribute('aria-pressed') !== 'true');

function renderBatchSelection() {
  const count = selectedForExport.size;
  if (activePage === 'clips') $('#selectClipResults').textContent = exportViewIds.size &&
    [...exportViewIds].every(id => selectedForExport.has(id)) ? 'Clear results' : 'Select results';
  $('#batchSelection').hidden = !selectionPage() || count === 0;
  $('#batchExportOptions').hidden = !exportsPage();
  const exportable = [...selectedForExport].every(id => !clipsById.get(id)?.missing);
  const favoriteCount = [...selectedForExport].filter(id => clipsById.get(id)?.favorite).length;
  $('#trashSelected').disabled = count === favoriteCount;
  $('#trashSelected').textContent = favoriteCount && count > favoriteCount ?
    'Trash ' + (count - favoriteCount) + ' other ' + (count - favoriteCount === 1 ? 'clip' : 'clips') :
    favoriteCount ? 'Favorites stay protected' : 'Move to trash';
  $('#trashSelected').title = favoriteCount ? 'Selected favorites stay in your library.' : '';
  $('#queueBatch').disabled = count > %MAX_EXPORT_CLIPS% || !exportable;
  $('#queueBatch').title = count > %MAX_EXPORT_CLIPS% ? 'Select up to %MAX_EXPORT_CLIPS% clips to export.' :
    !exportable ? 'Missing videos cannot be exported.' : '';
  const status = $('#batchCount');
  let outsideView = 0;
  if (selectionPage()) {
    for (const id of selectedForExport) if (!exportViewIds.has(id)) outsideView++;
  }
  const text = count + (count === 1 ? ' clip selected' : ' clips selected') +
    (outsideView ? ' · ' + outsideView + ' outside this view' : '');
  if (status.textContent !== text) status.textContent = text;
}
$('#clearBatch').onclick = () => {
  selectedForExport.clear();
  for (const checkbox of $$('#clipGrid [data-batch-select]:checked')) checkbox.checked = false;
  for (const group of $$('#clipGrid .match-group')) {
    const button = group.querySelector('[data-select-match]');
    if (button) button.textContent = 'Select all clips in this match';
  }
  if (activePage === 'collections') renderClips();
  else renderBatchSelection();
  const search = $('#clipSearch');
  const target = search.getClientRects().length ? search : $('.rail button[data-tab=' + activePage + ']');
  target?.focus({preventScroll:true});
};

$('#trashSelected').onclick = () => busy($('#trashSelected'), 'Moving…', async () => {
  const ids = [...selectedForExport].filter(id => clipsById.has(id) && !clipsById.get(id)?.favorite);
  if (!ids.length) return;
  const protectedCount = selectedForExport.size - ids.length;
  if (!confirm('Move ' + ids.length + (ids.length === 1 ? ' selected clip' : ' selected clips') +
      ' to Recently deleted? ' + (protectedCount ? protectedCount + ' favorite ' +
      (protectedCount === 1 ? 'stays' : 'favorites stay') + ' in your library. ' : '') +
      'You can restore moved clips later.')) return;
  let moved = 0;
  let error = '';
  for (const id of ids) {
    const result = await changeDeletedClip(id, 'trash');
    if (result.error) { error = result.error; continue; }
    selectedForExport.delete(id);
    moved++;
  }
  if (moved) {
    for (const id of selectedForExport) if (clipsById.get(id)?.favorite) selectedForExport.delete(id);
    lastDeleted = undefined;
    $('#undoDeleteBar').hidden = true;
    await loadClips(true);
  }
  toast((moved ? moved + (moved === 1 ? ' clip moved to Recently deleted.' : ' clips moved to Recently deleted.') : '') +
    (error ? (moved ? ' ' : '') + error : ''));
});

$('#retryBatchLoad').onclick = () => busy($('#retryBatchLoad'), 'Checking…', () => loadBatchJobs(true));
async function loadBatchJobs(force = false) {
  if (!force && pendingBatchRequests) return;
  const seq = ++batchRequest;
  pendingBatchRequests++;
  let data;
  try {
    data = await api('/api/batch-exports?since=' + batchRevision);
  } finally {
    pendingBatchRequests--;
  }
  if (seq !== batchRequest) return;
  const status = $('#batchLoadMessage');
  const error = data.error || (!data.unchanged && !Array.isArray(data.jobs) ? 'Could not refresh exports.' : '');
  if (status.textContent !== error) status.textContent = error;
  $('#batchLoadError').hidden = !exportsPage() || !error;
  if (error) {
    $('#batchStatus').textContent = '';
    $('#batchStatus').hidden = true;
    return;
  }
  const panel = $('#batchJobs');
  panel.dataset.zipAvailable = data.zip_available;
  if (data.unchanged) {
    panel.hidden = !exportsPage() || !panel.childElementCount;
    return;
  }
  const items = data.jobs.flatMap(job => job.items);
  const progressLabels = {ready:'ready to download', working:'being prepared', queued:'waiting for a break in CS2', error:'failed'};
  const progress = ['ready', 'working', 'queued', 'error'].map(state =>
    [state, items.filter(item => item.state === state).length]).filter(([, count]) => count)
    .map(([state, count]) => count + ' ' + progressLabels[state]);
  const progressText = progress.length ? 'After-match exports: ' + progress.join(', ') + '.' : '';
  const batchStatus = $('#batchStatus');
  batchStatus.hidden = !exportsPage() || !progressText;
  if (batchStatus.textContent !== progressText) batchStatus.textContent = progressText;
  const focused = panel.contains(document.activeElement) ? document.activeElement : null;
  batchRevision = data.revision;
  panel.hidden = !exportsPage() || !data.jobs.length;
  const labels = {queued:'Waiting for a break in CS2', working:'Preparing…', error:'Export failed'};
  panel.innerHTML = data.jobs.length ? '<h2>After-match exports</h2>' + data.jobs.map(job => {
    const id = encodeURIComponent(job.id);
    const rows = job.items.map((item, index) => {
      const name = escape(item.title);
      if (item.state === 'ready') {
        return '<li><a download data-export-clip href="/exports/' + id + '/' + index + '">Download ' + name +
          '</a> <span>· ' + fileSize(item.bytes) + '</span></li>';
      }
      return '<li>' + name + ' <span>· ' + escape(item.error || labels[item.state]) + '</span></li>';
    }).join('');
    const ready = job.items.filter(item => item.state === 'ready').length;
    const failed = job.items.filter(item => item.state === 'error').length;
    const summary = ready + ' of ' + job.items.length + ' ready' + (failed ? ' · ' + failed + ' failed' : '');
    const zip = job.items.length > 1 && ready === job.items.length ?
      '<a class=settings-link download data-batch-zip href="/exports/' + id + '/zip">Download batch ZIP</a><span data-zip-wait>Batch ZIP available during a break in CS2.</span>' : '';
    return '<div class=batch-job id="export-' + id + '" tabindex="-1" role="group" aria-label="Export batch"><div><strong>' + summary + '</strong>' +
      '<span class=library-count> · ' + job.max_mb + ' MB limit</span><ul>' + rows + '</ul>' + zip +
      '</div><button data-remove-batch="' + id + '"' +
      (job.items.some(item => item.state === 'working') ? ' disabled' : '') + '>Remove batch</button></div>';
  }).join('') : '';
  if (focused) {
    const replacement = [...panel.querySelectorAll('a[href], button[data-remove-batch]')].find(control =>
      control.getClientRects().length && !control.disabled &&
      (focused.matches('a[href]') ? control.href === focused.href :
        focused.matches('button[data-remove-batch]') && control.dataset.removeBatch === focused.dataset.removeBatch));
    const previousBatch = focused.closest('.batch-job');
    const batch = previousBatch && document.getElementById(previousBatch.id);
    const target = replacement || (batch?.getClientRects().length ? batch : null) ||
      $('.rail button[data-tab=' + activePage + ']');
    target?.focus({preventScroll:true});
  }
  for (const link of panel.querySelectorAll('[data-export-clip]')) {
    link.onclick = async event => {
      event.preventDefault();
      if (link.getAttribute('aria-busy') === 'true') return;
      link.setAttribute('aria-busy', 'true');
      try {
        const response = await apiFetch(link.href, {method:'HEAD'}, 6000);
        if (response.ok) {
          const download = document.createElement('a');
          download.href = link.href;
          download.download = '';
          download.click();
        } else {
          toast('Export unavailable. Check the export queue for its latest status.');
          await loadBatchJobs(true);
        }
      } catch {
        toast('Could not reach RoundLatch. Try downloading again.');
      } finally {
        link.removeAttribute('aria-busy');
      }
    };
  }
  for (const button of panel.querySelectorAll('[data-remove-batch]')) {
    button.onclick = () => {
      if (!confirm('Remove this batch and its export copies?')) return;
      busy(button, '', async () => {
        const result = await api('/api/batch-exports/' + button.dataset.removeBatch, {method:'DELETE'});
        if (result.error) toast(result.error);
        else await loadBatchJobs(true);
      });
    };
  }
}

$('#queueBatch').onclick = () => busy($('#queueBatch'), 'Queuing…', async () => {
  const ids = [...selectedForExport];
  if (!ids.length || ids.length > %MAX_EXPORT_CLIPS% || ids.some(id => clipsById.get(id)?.missing)) return;
  const page = activePage;
  const result = await api('/api/batch-exports', jsonPost({clip_ids:ids, max_mb:Number($('#batchLimit').value)}));
  if (result.error || !result.job) { toast(result.error || 'Could not queue the export.'); return; }
  for (const id of ids) selectedForExport.delete(id);
  renderClips();
  toast(ids.length === 1 ? 'One clip queued for export.' : ids.length + ' clips queued for export.');
  await loadBatchJobs(true);
  if (activePage === page && (document.activeElement === document.body || document.activeElement === $('#queueBatch'))) {
    document.getElementById('export-' + encodeURIComponent(result.job.id))?.focus();
  }
});

function scheduleClipSearch(event) {
  clearTimeout(clipSearchTimer);
  if (activePage === 'collections') $('#selectCollection').disabled = true;
  if (event.isComposing) return;
  if (!event.target.value || library.length <= clipPageSize) renderClips();
  else clipSearchTimer = setTimeout(renderClips, 100);
}
$('#clipSearch').oninput = scheduleClipSearch;
$('#clipSearch').oncompositionend = scheduleClipSearch;
$('#clipSearch').onkeydown = event => {
  if (event.key === 'Enter' && !event.isComposing) renderClips();
  if (event.key === 'Escape' && !event.isComposing && event.target.value) {
    event.preventDefault();
    clearTimeout(clipSearchTimer);
    event.target.value = '';
    renderClips();
  }
};
$('#clipFilter').onchange = renderClips;
$('#clipSort').onchange = renderClips;
$('#closeShare').onclick = () => $('#shareDialog').close();
$('#downloadClip').onclick = () => $('#shareDialog').close();
function openShare(id, selection, clip = clipsById.get(id)) {
  if (!clip) return;
  shareClip = clip;
  shareWindow = selection;
  shareGeneration++;
  clearShareCopy();
  const size = selection && clip.size_bytes ?
    'about ' + fileSize(estimatedSelectionBytes(clip, selection, selection.duration)) + ' before compression' :
    fileSize(clip.size_bytes || 0);
  $('#shareName').textContent = (clip.title || 'Untitled') + ' · ' + size;
  $('#shareTitle').textContent = selection ? 'Share selection' : 'Share clip';
  $('#shareCopyOptions').open = Boolean(selection);
  $('#shareCopySummary').textContent = selection ? 'Export options' : 'Make a smaller copy';
  $('#downloadClip').hidden = Boolean(selection);
  $('#downloadClip').href = clipMedia(id, 'download');
  renderShareTargets();
  $('#shareDialog').showModal();
}
function renderShareTargets() {
  const destinationNames = shareTargetNames.map(name => ({telegram:'Telegram', discord:'Discord', youtube:'YouTube'}[name] || name));
  $('#sendClip').textContent = destinationNames.length
    ? 'Send to ' + destinationNames.join(', ')
    : 'Send to enabled destinations';
  $('#sendClip').hidden = Boolean(shareWindow) || !shareTargets;
  $('#setupShareDestinations').hidden = Boolean(shareWindow) || shareTargets;
}
function estimatedSelectionBytes(clip, selection, duration) {
  return Math.round(clip.size_bytes * (selection.end - selection.start) / duration);
}
function clearShareCopy() {
  if (shareUrl) URL.revokeObjectURL(shareUrl);
  shareUrl = undefined;
  $('#downloadCopy').hidden = true;
  $('#downloadCopy').removeAttribute('href');
  $('#shareStatus').textContent = '';
  $('#viewQueuedExports').hidden = true;
  delete $('#viewQueuedExports').dataset.job;
  $('#queueCopy').hidden = false;
  $('#prepareCopy').hidden = false;
}
$('#shareDialog').onclose = event => {
  if (!event.currentTarget.open) clearShareCopy();
};
$('#shareLimit').onchange = clearShareCopy;
function shareRequest(limit) {
  return shareWindow ? {max_mb:limit, start:shareWindow.start, end:shareWindow.end} : {max_mb:limit};
}
async function queueShare(clipId, payload, generation) {
  const result = await api('/api/batch-exports', jsonPost({clip_ids:[clipId], ...payload}));
  if (generation !== shareGeneration || !$('#shareDialog').open) return;
  if (result.error || !result.job) {
    $('#shareStatus').textContent = result.error || 'Could not queue the export.';
    return;
  }
  $('#shareStatus').textContent = 'Export queued. It will run between matches or when CS2 closes.';
  $('#viewQueuedExports').hidden = false;
  $('#viewQueuedExports').dataset.job = result.job.id;
  $('#queueCopy').hidden = true;
  $('#prepareCopy').hidden = true;
  $('#viewQueuedExports').focus();
}
$('#queueCopy').onclick = () => busy($('#queueCopy'), 'Queuing…', async () => {
  $('#prepareCopy').disabled = true;
  $('#shareLimit').disabled = true;
  try {
    await queueShare(shareClip.id, shareRequest(Number($('#shareLimit').value)), shareGeneration);
  } finally {
    $('#prepareCopy').disabled = false;
    $('#shareLimit').disabled = false;
  }
});
$('#viewQueuedExports').onclick = async () => {
  const id = $('#viewQueuedExports').dataset.job;
  $('#shareDialog').close();
  if (!exportsPage()) openTab('matches');
  const page = activePage;
  const focus = document.activeElement;
  await loadBatchJobs(true);
  if (activePage !== page || document.activeElement !== focus) return;
  const job = document.getElementById('export-' + encodeURIComponent(id));
  const target = job || (!$('#batchLoadError').hidden ? $('#retryBatchLoad') : null);
  target?.focus();
};
$('#prepareCopy').onclick = () => busy($('#prepareCopy'), 'Preparing…', async () => {
  clearShareCopy();
  const clip = shareClip;
  const generation = shareGeneration;
  const limit = Number($('#shareLimit').value);
  const payload = shareRequest(limit);
  $('#shareLimit').disabled = true;
  $('#queueCopy').disabled = true;
  $('#shareStatus').textContent = 'Preparing the copy locally…';
  try {
    const response = await apiFetch(clipApi(clip.id) + '/export', jsonPost(payload), 240000);
    if (!response.ok) {
      const result = await response.json().catch(() => ({}));
      if (result.queue_required && generation === shareGeneration && $('#shareDialog').open) {
        $('#shareStatus').textContent = 'CS2 is busy. Moving this export to the queue…';
        await queueShare(clip.id, payload, generation);
        return;
      }
      throw new Error(result.error || 'Could not prepare the copy.');
    }
    const video = await response.blob();
    if (!$('#shareDialog').open || generation !== shareGeneration) return;
    const original = response.headers.get('X-Aegis-Original') === '1';
    const name = (clip.title || 'RoundLatch clip').replace(/[<>:"/\\\\|?*]/g, '_').slice(0, 100);
    const extension = {'video/quicktime':'.mov', 'video/x-matroska':'.mkv'}[video.type] || '.mp4';
    shareUrl = URL.createObjectURL(video);
    const link = $('#downloadCopy');
    link.href = shareUrl;
    link.download = name + (original ? extension : '-share.mp4');
    link.textContent = original ? 'Download original' : 'Download smaller copy';
    link.hidden = false;
    $('#queueCopy').hidden = true;
    $('#prepareCopy').hidden = true;
    link.focus();
    $('#shareStatus').textContent = original ? 'Original already fits · ' + fileSize(video.size) :
      'Copy ready · ' + fileSize(video.size);
  } catch (error) {
    if ($('#shareDialog').open && generation === shareGeneration) {
      $('#shareStatus').textContent = error.name === 'TimeoutError'
        ? 'Preparing the copy took too long. Try a larger limit.' : error.message;
    }
  } finally {
    $('#shareLimit').disabled = false;
    $('#queueCopy').disabled = false;
  }
});
$('#sendClip').onclick = () => busy($('#sendClip'), 'Sending…', async () => {
  const id = shareClip.id;
  $('#shareDialog').close();
  const progress = $('#shareProgress');
  progress.hidden = false;
  let r;
  try {
    r = await api(clipApi(id) + '/share', {method:'POST'}, 320000);
  } finally {
    progress.hidden = true;
  }
  const statuses = Object.entries(r.results || {}).filter(([name]) => name !== 'gallery');
  toast(r.error || (statuses.length ? statuses.map(([name, status]) => name + ' · ' + status).join(' | ') : 'No sharing destinations are enabled.'));
  await loadClips();
});
let logsRequestPending = false;
let diagnosisRequestPending = false;
let diagnosisCheckedAt = 0;
function renderDiagnostics(report) {
    if (report.error || !Array.isArray(report.checks)) {
      $('.diagnosis').dataset.state = 'unavailable';
      $('#diagnosisKicker').textContent = 'Check unavailable';
      $('#diagnosisSummary').textContent = report.error || 'Could not check the recording setup.';
      $('#diagnosisList').replaceChildren();
      $('#diagnosisAction').textContent = '';
      $('#highlightSettingsLink').hidden = true;
      $('#showRecorderLog').hidden = false;
      return;
    }
    diagnosisCheckedAt = Date.now();
    const checks = report.checks;
    $('#highlightSettingsLink').hidden = !!checks.length || !report.cs2_running || !report.game_updates_connected || report.automatic_highlights !== false;
    $('#showRecorderLog').hidden = !checks.length;
    const captureState = report.capture?.state;
    const waitingForGame = !checks.length && !report.cs2_running;
    const pendingCapture = !checks.length && (captureState === 'starting' || captureState === 'paused_window');
    $('.diagnosis').dataset.state = checks.length ? 'attention' : waitingForGame || pendingCapture ? 'waiting' : 'ready';
    $('#diagnosisKicker').textContent = checks.length ? 'Needs attention' : waitingForGame ? 'Waiting for CS2' : captureState === 'starting' ? 'Starting' : captureState === 'paused_window' ? 'Paused' : 'Ready';
    if (!checks.some(check => check.code === 'connection_file' || check.code === 'game_updates')) {
      $('#diagnosisAction').textContent = '';
    }
    $('#diagnosisSummary').textContent = checks.length
      ? checks[0].title + (checks.length > 1 ? ` · ${checks.length - 1} more ${checks.length === 2 ? 'issue' : 'issues'}` : '')
      : waitingForGame ? 'Launch CS2 when you are ready to record.'
      : report.capture?.state === 'starting' ? 'Starting the replay buffer…'
      : report.capture?.state === 'paused_window' ? 'Capture is paused until you return to CS2.'
      : report.cs2_running && report.game_updates_connected && report.automatic_highlights === false
        ? 'All set for manual replays. Automatic highlights are off for this match or mode.'
      : report.cs2_running && report.game_updates_connected
        ? 'All set. CS2 is sending game updates.'
        : 'Recording status is available. Check your setup if clips do not save.';
    if (!checks.length && report.capture?.audio_source === 'off') {
      $('#diagnosisSummary').textContent += ' Recording audio is off in Settings.';
    }
    const list = $('#diagnosisList');
    list.replaceChildren();
    for (const check of checks) {
      const item = document.createElement('div');
      item.className = 'diagnosis-item';
      const next = document.createElement('span');
      next.className = 'diagnosis-next';
      next.textContent = 'What to do';
      const title = document.createElement('strong');
      title.textContent = check.title;
      const detail = document.createElement('p');
      detail.textContent = check.detail;
      const action = document.createElement('a');
      action.className = 'settings-link';
      const settingsUrl = new URL(check.href, location.href);
      settingsUrl.searchParams.set('from', 'logs');
      action.href = settingsUrl.pathname + settingsUrl.search + settingsUrl.hash;
      action.textContent = check.code === 'connection_file' && check.action === 'Repair connection'
        ? 'Connection settings' : check.action;
      action.addEventListener('click', rememberDashboardView);
      item.append(title, detail, next, action);
      if (check.code === 'connection_file' && check.action === 'Repair connection') {
        const repair = document.createElement('button');
        repair.type = 'button';
        repair.className = 'primary';
        repair.textContent = 'Repair connection';
        repair.onclick = async () => {
          repair.disabled = true;
          const result = await api('/api/install-gsi', jsonPost({cs2_cfg_dir:''}));
          const outcome = result.ok
            ? (result.restart_required && report.cs2_running
              ? 'Connection file repaired. Close CS2 completely and launch it again.'
              : 'Connection file is ready. Check again after CS2 sends game updates.')
            : (result.error || 'Could not repair the CS2 connection. Open Connection settings.');
          await loadDiagnostics(true);
          $('#diagnosisAction').textContent = outcome;
          repair.disabled = false;
        };
        item.append(repair);
      }
      list.append(item);
    }
}
async function loadDiagnostics(force = false) {
  if (diagnosisRequestPending || (!force && Date.now() - diagnosisCheckedAt < 20000)) return;
  diagnosisRequestPending = true;
  const button = $('#refreshDiagnosis');
  button.disabled = true;
  try {
    renderDiagnostics(await api('/api/diagnostics', {}, 8000));
  } finally {
    diagnosisRequestPending = false;
    button.disabled = false;
  }
}
$('#refreshDiagnosis').onclick = () => loadDiagnostics(true);
$('#highlightSettingsLink').addEventListener('click', rememberDashboardView);
$('#showRecorderLog').onclick = () => {
  const details = $('#activityLogDetails');
  details.open = true;
  details.scrollIntoView({block:'start',behavior:'smooth'});
  details.querySelector('summary').focus({preventScroll:true});
};
const logBox = $('#logBox');
const logStatus = $('#logStatus');
const retryLogs = $('#retryLogs');
const latestLog = $('#latestLog');
function atLatestLog() {
  return logBox.scrollHeight - logBox.clientHeight - logBox.scrollTop <= 8;
}
function updateLogPosition() {
  latestLog.disabled = atLatestLog();
}
latestLog.onclick = () => {
  logBox.scrollTop = logBox.scrollHeight;
  logBox.focus({preventScroll:true});
  updateLogPosition();
};
logBox.onscroll = updateLogPosition;
retryLogs.onclick = loadLogs;
async function loadLogs() {
  if (logsRequestPending) return;
  logsRequestPending = true;
  let r;
  try {
    r = await api('/api/logs', {}, 6000);
  } finally {
    logsRequestPending = false;
  }
  const error = r.error || (!Array.isArray(r.lines) ? 'Could not refresh the recorder log.' : '');
  if (logStatus.textContent !== error) logStatus.textContent = error;
  logStatus.hidden = !error;
  if (!error && document.activeElement === retryLogs) logBox.focus({preventScroll:true});
  retryLogs.hidden = !error;
  if (error) {
    if (logBox.textContent === 'Loading…') logBox.textContent = 'Recorder log unavailable.';
    return;
  }
  logLines = r.lines;
  logSearch.disabled = false;
  renderActivity();
}
const logSearch = $('#logSearch');
let logLines = [];
logSearch.oninput = () => renderActivity(true);
logSearch.onkeydown = event => {
  if (event.key === 'Escape' && !event.isComposing && logSearch.value) {
    event.preventDefault();
    logSearch.value = '';
    renderActivity(true);
  }
};
function renderActivity(reset = false) {
  const query = logSearch.value.trim().toLowerCase();
  const lines = query ? logLines.filter(line => line.toLowerCase().includes(query)) : logLines;
  const matches = $('#logMatches');
  matches.hidden = !query;
  matches.textContent = query ? lines.length + ' of ' + logLines.length + ' entries match' : '';
  const next = lines.join('\\n') || (query ? 'No matching activity. Clear the search to see all entries.' : 'No activity yet.');
  logBox.dataset.empty = String(!lines.length);
  if (logBox.textContent !== next) {
    const follow = reset || atLatestLog();
    const position = logBox.scrollTop;
    logBox.textContent = next;
    logBox.scrollTop = follow ? logBox.scrollHeight : position;
  }
  const returned = pendingReturnView;
  if (returned?.tab === 'logs') {
    pendingReturnView = null;
    logBox.scrollTop = returned.logFollow ? logBox.scrollHeight :
      Math.min(returned.logScroll, Math.max(0, logBox.scrollHeight - logBox.clientHeight));
    requestAnimationFrame(() => window.scrollTo(0, returned.scroll));
  }
  updateLogPosition();
}
let healthRequest = 0;
async function loadAppHealth(downloads = false) {
  const seq = ++healthRequest;
  const data = await api('/api/app-health' + (downloads ? '?downloads=1' : ''));
  if (seq !== healthRequest) return;
  if (data.error) {
    $('#healthMessage').textContent = data.error;
    return;
  }
  $('#healthEnabled').checked = data.enabled;
  $('#healthReport').hidden = !data.enabled;
  const total = data.latest_release_downloads;
  $('#downloadCount').textContent = total == null ? 'Not checked' : total.toLocaleString() + ' downloads';
  if (downloads) $('#healthMessage').textContent = data.download_error ?
    data.download_error + formatRetryTime(data.retry_at) :
    (total == null ? 'GitHub did not report a download count.' : 'Download count refreshed.');
  if (!data.enabled) {
    $('#healthCopy').value = '';
    $('#healthCopy').hidden = true;
    return;
  }
  const n = data.counts || {};
  const stats = [
    ['Built-in capture starts', n.capture_ready],
    ['Average capture start', n.capture_ready ? Math.round(n.capture_start_ms / n.capture_ready) + ' ms' : '—'],
    ['Capture errors', n.capture_errors],
    ['Clips saved to library', n.clips_saved],
    ['Clips missing enabled audio', n.saves_without_audio],
    ['Replay save errors', n.save_errors],
    ['Dropped capture frames', n.frames_output ? n.frames_dropped.toLocaleString() : '—'],
  ];
  $('#healthCounts').innerHTML = stats.map(([label, value]) =>
    '<div><dt>' + label + '</dt><dd>' + escape(value) + '</dd></div>').join('');
  return n;
}
$('#appHealth').ontoggle = () => {
  if ($('#appHealth').open) loadAppHealth();
};
$('#healthEnabled').onchange = async () => {
  const toggle = $('#healthEnabled');
  toggle.disabled = true;
  try {
    const result = await api('/api/config', jsonPost({metrics:{enabled:toggle.checked}}));
    if (result.error) {
      toggle.checked = !toggle.checked;
      toast(result.error);
    }
    $('#healthMessage').textContent = '';
    await loadAppHealth();
  } finally {
    toggle.disabled = false;
  }
};
$('#refreshDownloads').onclick = () => busy($('#refreshDownloads'), 'Checking…', () => loadAppHealth(true));
async function copyReport(report, fallback) {
  const text = JSON.stringify(report, null, 2);
  try {
    await navigator.clipboard.writeText(text);
    fallback.hidden = true;
    fallback.value = '';
    return true;
  } catch {
    fallback.value = text;
    fallback.hidden = false;
    if (fallback.getClientRects().length) {
      fallback.focus();
      fallback.select();
    }
    return false;
  }
}
$('#copyHealth').onclick = () => busy($('#copyHealth'), '', async () => {
  const counts = await loadAppHealth();
  if (!counts || !Object.keys(counts).length) return;
  const copied = await copyReport(counts, $('#healthCopy'));
  $('#healthMessage').textContent = copied ? 'App health report copied.' : 'Copy the report from the text box with Ctrl+C.';
});

$('#copyDiagnostics').onclick = () => busy($('#copyDiagnostics'), 'Copying…', async () => {
  const diagnostics = await api('/api/diagnostics');
  renderDiagnostics(diagnostics);
  if (diagnostics.error) { toast(diagnostics.error); return; }
  const copied = await copyReport(diagnostics, $('#diagnosticCopy'));
  toast(copied ? 'Recorder diagnostics copied.' : 'Copy the diagnostics from the text box with Ctrl+C.');
});

const player = $('#player');
const playerDialog = $('#modal');
const startSlider = $('#trimStart');
const endSlider = $('#trimEnd');

function playVideo(id, clip = clipsById.get(id)) {
  if (!playerDialog.open) {
    playerTrigger = document.activeElement;
    playerTriggerClip = playerTrigger?.closest('.card')?.dataset.id;
  }
  playerClipId = id;
  playerGeneration++;
  previewEnd = undefined;
  playerClip = clip;
  $('#playerTitle').textContent = clip?.title || 'Clip';
  $('#playerAudioNotice').hidden = clip?.has_audio !== false;
  $('#playerError').hidden = true;
  $('#trimEditor').hidden = true;
  $('#trimEditor').open = false;
  $('#trimStatus').textContent = '';
  $('#killTimeline').hidden = true;
  $('#killPosition').textContent = '';
  $('#killTrack').replaceChildren();
  player.src = clipMedia(id, 'video');
  if (!playerDialog.open) playerDialog.showModal();
  $('#modalClose').focus();
  player.play().catch(() => {});
}
player.onerror = async () => {
  const source = player.getAttribute('src');
  if (!source || !playerDialog.open) return;
  const generation = playerGeneration;
  const message = $('#playerErrorMessage');
  const download = $('#playerDownload');
  const retry = $('#playerRetry');
  retry.hidden = true;
  message.textContent = 'Could not play this clip.';
  download.hidden = true;
  $('#playerReconnect').hidden = true;
  $('#playerError').hidden = false;
  $('#trimEditor').hidden = true;
  $('#killTimeline').hidden = true;

  const response = await apiFetch(source, {method:'HEAD', cache:'no-store'}, 3000).catch(() => null);
  if (!playerDialog.open || generation !== playerGeneration) return;
  if (response?.ok) {
    message.textContent = 'The clip file is available. Try opening it in a desktop video player.';
    download.href = clipMedia(playerClipId, 'download');
    download.hidden = false;
  } else if (response?.status === 404) {
    message.textContent = 'The clip file is missing. If you moved it, reconnect its folder.';
    $('#playerReconnect').href = reconnectClipsLink();
    $('#playerReconnect').hidden = false;
  } else if (response?.status === 503) {
    message.textContent = 'The clip drive is unavailable. Reconnect it, then retry playback.';
    retry.hidden = false;
  } else if (!response) {
    message.textContent = 'RoundLatch could not check the clip file. Try playback again.';
    retry.hidden = false;
  }
};
$('#playerRetry').onclick = () => playVideo(playerClipId, playerClip);
function leavePlayerFor(action) {
  const id = playerClipId;
  player.pause();
  playerDialog.close();
  setTimeout(() => action(id), 0);
}
$('#playerShare').onclick = () => leavePlayerFor(id => openShare(id));
$('#playerOrganize').onclick = () => leavePlayerFor(id => openCollections(id));
$('#modalClose').onclick = () => playerDialog.close();
playerDialog.onclose = () => {
  if (playerDialog.open) return;
  playerGeneration++;
  previewEnd = undefined;
  player.pause();
  player.removeAttribute('src');
  player.load();
  const replacement = playerTriggerClip &&
    $('#clipGrid').querySelector('.card[data-id="' + CSS.escape(playerTriggerClip) + '"] [data-play]:enabled');
  const target = [playerTrigger, replacement].find(element => element?.getClientRects().length) ||
    $('.rail button[data-tab=' + activePage + ']');
  target?.focus();
};

function trimTime(seconds) {
  const centiseconds = Math.round(seconds * 100);
  const minutes = Math.floor(centiseconds / 6000);
  const remainder = (centiseconds % 6000 / 100).toFixed(2).padStart(5, '0');
  return minutes + ':' + remainder;
}
function updateTrimWindow() {
  const start = startSlider.valueAsNumber;
  const end = endSlider.valueAsNumber;
  $('#trimStartTime').textContent = trimTime(start);
  $('#trimEndTime').textContent = trimTime(end);
  startSlider.setAttribute('aria-valuetext', trimTime(start));
  endSlider.setAttribute('aria-valuetext', trimTime(end));
  const save = $('#saveTrim');
  const trimmed = start !== 0 || end !== Number(endSlider.max);
  save.disabled = !trimmed || save.getAttribute('aria-busy') === 'true';
  $('#shareTrim').disabled = !trimmed;
  $('#resetTrim').disabled = !trimmed;
  const clip = playerClip;
  const length = Number((end - start).toFixed(2));
  const estimate = trimmed && clip?.size_bytes
    ? ' · about ' + fileSize(estimatedSelectionBytes(clip, {start, end}, player.duration)) + ' at original bitrate'
    : '';
  $('#trimEstimate').textContent = 'Selection: ' + length + (length === 1 ? ' second' : ' seconds') + estimate;
  $('#trimWindow').style.left = (start / player.duration * 100) + '%';
  $('#trimWindow').style.width = ((end - start) / player.duration * 100) + '%';
}
player.onloadedmetadata = () => {
  if (!Number.isFinite(player.duration) || player.duration <= 0) return;
  const clip = playerClip;
  const markers = Array.isArray(clip?.kill_markers) ?
    clip.kill_markers.filter(m => m && Number.isFinite(m.time) && m.time >= 0 && m.time < player.duration) : [];
  const track = $('#killTrack');
  track.replaceChildren();
  for (const marker of markers) {
    const button = document.createElement('button');
    const label = (marker.kills === 1 ? 'Kill' : marker.kills + ' kills') + ' at ' + trimTime(marker.time);
    button.style.left = (marker.time / player.duration * 100) + '%';
    button.title = label;
    button.setAttribute('aria-label', 'Jump to ' + label.toLowerCase());
    button.onclick = () => {
      previewEnd = undefined;
      player.pause();
      player.currentTime = marker.time;
      $('#killPosition').textContent = label;
    };
    track.append(button);
  }
  $('#killTimeline').hidden = !markers.length;
  const max = Math.floor(player.duration * 100) / 100;
  if (max <= 0.25) {
    $('#trimEditor').hidden = true;
    return;
  }
  startSlider.max = endSlider.max = max;
  startSlider.value = 0;
  endSlider.value = max;
  updateTrimWindow();
  $('#trimEditor').hidden = false;
};
$('#trimEditor').ontoggle = () => {
  if ($('#trimEditor').open) player.pause();
};
function setTrimBoundary(slider, value, seek) {
  previewEnd = undefined;
  const lower = slider === startSlider ? 0 : startSlider.valueAsNumber + 0.25;
  const upper = slider === startSlider ? endSlider.valueAsNumber - 0.25 : Number(endSlider.max);
  slider.value = Math.min(upper, Math.max(lower, value)).toFixed(2);
  if (seek) {
    player.pause();
    player.currentTime = slider.valueAsNumber;
  }
  updateTrimWindow();
}
startSlider.oninput = () => setTrimBoundary(startSlider, startSlider.valueAsNumber, true);
endSlider.oninput = () => setTrimBoundary(endSlider, endSlider.valueAsNumber, true);
$('#markStart').onclick = () => setTrimBoundary(startSlider, player.currentTime, true);
$('#markEnd').onclick = () => setTrimBoundary(endSlider, player.currentTime, true);
$('#resetTrim').onclick = () => {
  if (previewEnd !== undefined) player.pause();
  previewEnd = undefined;
  startSlider.value = 0;
  endSlider.value = endSlider.max;
  updateTrimWindow();
  startSlider.focus({preventScroll:true});
};
$('#previewTrim').onclick = () => {
  previewEnd = endSlider.valueAsNumber;
  player.currentTime = startSlider.valueAsNumber;
  player.play().catch(() => {});
};
player.ontimeupdate = () => {
  if (playerDialog.open && !player.paused && playerClipId === shortcutClip && player.currentTime >= 0.5) {
    playedShortcut = shortcutClip;
    $('#verifyConfirm').hidden = false;
  }
  if (previewEnd !== undefined && player.currentTime >= previewEnd) {
    const stop = previewEnd;
    previewEnd = undefined;
    player.pause();
    player.currentTime = stop;
  }
};
$('#shareTrim').onclick = () => {
  const selection = {start:startSlider.valueAsNumber, end:endSlider.valueAsNumber, duration:player.duration};
  const id = playerClipId;
  playerDialog.close();
  openShare(id, selection, playerClip);
};
$('#saveTrim').onclick = () => busy($('#saveTrim'), 'Saving copy…', async () => {
  const generation = playerGeneration;
  previewEnd = undefined;
  player.pause();
  $('#trimStatus').textContent = 'Saving a separate clip to your library…';
  const result = await api(clipApi(playerClipId) + '/trim',
    jsonPost({start:startSlider.valueAsNumber, end:endSlider.valueAsNumber}), 170000);
  if (!result.ok) {
    const message = result.error || 'Could not trim this clip.';
    if (playerDialog.open && playerGeneration === generation) $('#trimStatus').textContent = message;
    else toast(message);
    return;
  }
  loadClips(true);
  if (playerDialog.open && playerGeneration === generation) playVideo(result.clip.id, result.clip);
  toast('Trimmed copy saved.');
}).finally(() => {
  if (playerDialog.open && !$('#trimEditor').hidden) updateTrimWindow();
});

let updatePolling = false;
function showUpdate(r) {
  $('#upVer').textContent = 'RoundLatch v' + r.update.version + ' is available';
  $('#upNotes').textContent = r.update.notes ? r.update.notes.split('\\n')[0].slice(0, 96) : '';
  $('#updateBanner').hidden = false;
}
function formatRetryTime(timestamp) {
  return timestamp ? ' Try after ' + new Date(timestamp * 1000).toLocaleString(
    [], {month:'short', day:'numeric', hour:'numeric', minute:'2-digit'}) + '.' : '';
}
let updateCheckRequest = 0;
async function checkUpdate(manual = false) {
  const request = ++updateCheckRequest;
  if (manual) $('#updStatus').textContent = 'Checking for updates…';
  const r = await api('/api/update/check' + (manual ? '?manual=1' : ''));
  if (request !== updateCheckRequest) return;
  if (r.update) showUpdate(r);
  if (manual) {
    const retry = formatRetryTime(r.retry_at);
    const status = r.error ? r.error + retry : (r.update ? 'Update available' : 'You’re on the latest version');
    $('#updStatus').textContent = status;
    if ($('#desktop').dataset.rail === 'compact') toast(status);
  }
  const p = await api('/api/update/progress');
  if (request !== updateCheckRequest) return;
  if (p.state === 'downloading' || p.state === 'installing') {
    pollUpdate();
  } else if (!p.error && !r.error && !r.update) {
    $('#updateBanner').hidden = true;
  }
}
function pollUpdate() {
  if (updatePolling) return;
  updatePolling = true;
  $('#updateBanner').hidden = false;
  const progress = $('#upBar');
  progress.hidden = false;
  progress.removeAttribute('value');
  $('#upDismiss').hidden = true;
  $('#upBtn').disabled = true;
  async function readProgress() {
    const p = await api('/api/update/progress', {}, 4000);
    if (p.error || !p.state) {
      updatePolling = false;
      $('#upBtn').disabled = false;
      $('#upBtn').textContent = 'Retry update';
      progress.hidden = true;
      $('#upDismiss').hidden = false;
      toast(p.error || 'Could not read update progress. Try again.');
      return;
    }
    if (p.state === 'downloading') {
      if (p.total) progress.value = p.pct || 0;
      else progress.removeAttribute('value');
      $('#upBtn').textContent = p.total ? 'Downloading ' + p.pct + '%' : 'Downloading…';
    } else if (p.state === 'installing') {
      progress.value = 100;
      $('#upBtn').textContent = 'Installing…';
    } else if (p.state) {
      updatePolling = false;
      $('#upBtn').disabled = false;
      $('#upBtn').textContent = 'Update now';
      progress.hidden = true;
      $('#upDismiss').hidden = false;
      if (p.detail) toast(p.detail);
      return;
    }
    setTimeout(readProgress, p.state ? 750 : 1500);
  }
  readProgress();
}
$('#upDismiss').onclick = () => { $('#updateBanner').hidden = true; };
$('#upBtn').onclick = async () => {
  let started = false;
  await busy($('#upBtn'), 'Starting update…', async () => {
    const r = await api('/api/update/apply', {method:'POST'});
    started = r.ok;
    if (!started) toast(r.detail || r.error || 'Could not start the update.');
  });
  if (started) pollUpdate();
};
$('#checkUpd').onclick = () => busy($('#checkUpd'), '', async () => {
  const button = $('#checkUpd');
  button.setAttribute('aria-label', 'Checking for updates');
  try {
    await checkUpdate(true);
  } finally {
    button.setAttribute('aria-label', 'Check for updates');
  }
});
const setupMessage = sessionStorage.getItem('aegisSetupMessage');
if (setupMessage) { toast(setupMessage); sessionStorage.removeItem('aegisSetupMessage'); }
let backgrounded = false;
function refreshVisibleDashboard() {
  if (document.hidden || backgrounded) return;
  loadStatus();
  if (activePage === 'logs') { loadLogs(); loadDiagnostics(); }
  else {
    loadClips();
    if (exportsPage()) loadBatchJobs();
  }
}
window.__roundLatchVisible = visible => {
  backgrounded = !visible;
  if (visible) refreshVisibleDashboard();
};
document.addEventListener('visibilitychange', refreshVisibleDashboard);
function syncDashboardLocation() {
  const tab = location.hash.slice(1) || 'clips';
  if (tab === 'deleted') {
    const hash = activePage === 'clips' ? '' : '#' + activePage;
    history.replaceState(history.state, '', location.pathname + location.search + hash);
    $('#openDeleted').click();
  } else if (Object.hasOwn(dashboardTabs, tab)) {
    let returned;
    try {
      const saved = JSON.parse(sessionStorage.getItem(returnViewKey) || 'null');
      sessionStorage.removeItem(returnViewKey);
      if (saved?.tab === tab && Array.isArray(saved.filters) && saved.filters.length === libraryFilters.length) {
        const defaults = ['', 'all', 'newest'];
        const filters = saved.filters.map((value, index) => typeof value === 'string' ? value : defaults[index]);
        const matches = Array.isArray(saved.matches) ? new Map(saved.matches.filter(entry =>
          Array.isArray(entry) && entry.length === 2 && typeof entry[0] === 'string' && typeof entry[1] === 'boolean')) : undefined;
        returned = {
          tab, filters,
          scroll:Number.isFinite(saved.scroll) ? Math.max(0, saved.scroll) : 0,
          limit:Number.isSafeInteger(saved.limit) ? Math.max(clipPageSize, saved.limit) : clipPageSize,
          logScroll:Number.isFinite(saved.logScroll) ? Math.max(0, saved.logScroll) : 0,
          logFollow:saved.logFollow === true,
          matches
        };
        libraryViews.set(tab, returned);
        pendingReturnView = returned;
        if (tab === activePage) libraryFilters.forEach((id, index) => { $(id).value = filters[index]; });
      }
    } catch {}
    if (tab !== activePage) openTab(tab);
    else if (returned && libraryRevision) {
      renderClips(returned);
      pendingReturnView = null;
      requestAnimationFrame(() => window.scrollTo(0, returned.scroll));
    }
  }
}
window.addEventListener('hashchange', syncDashboardLocation);
syncDashboardLocation();
refreshVisibleDashboard();
if (%AUTO_UPDATE%) checkUpdate();
setInterval(() => { if (!document.hidden && !backgrounded) loadStatus(); }, 3000);
setInterval(() => {
  if (document.hidden || backgrounded) return;
  if (activePage === 'logs') { loadLogs(); loadDiagnostics(); }
  else {
    loadClips();
    if (exportsPage()) loadBatchJobs();
  }
}, 5000);
</script></body></html>"""

SETUP_HTML = r"""<!doctype html><html lang=en><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>RoundLatch · Settings</title><style>%CSS%
.wizard{max-width:1010px;padding:clamp(12px,2.6vw,34px);padding-bottom:18px}
.settings-search{margin-bottom:20px;max-width:620px}
.settings-intro{max-width:65ch;margin:4px 0 24px;color:var(--muted);line-height:1.55}
.settings-search input{width:100%}
#settingResults{display:grid;gap:4px;margin-top:6px;max-height:min(260px,40vh);overflow:auto}
#settingResults button{text-align:left;white-space:normal}
#settingResults:empty{display:none}
.step :is(input,select,summary,button){scroll-margin-block:110px}
.settings-layout{display:grid;grid-template-columns:150px minmax(0,1fr);gap:16px;align-items:start}
.settings-nav{position:sticky;top:83px;display:grid;gap:5px;max-height:calc(100vh - 96px);overflow-y:auto;overscroll-behavior:contain;padding:8px;border:1px solid var(--line);border-radius:var(--r2);background:var(--panel)}
.settings-nav-label{margin:5px 9px 7px;color:var(--muted);font-size:11px;font-weight:700;letter-spacing:.07em;text-transform:uppercase}
.settings-section-picker label{display:block;margin-bottom:4px;color:var(--muted);font-size:12px;font-weight:600}
.setup-shell{min-height:100vh;display:grid;grid-template-columns:184px minmax(0,1fr)}
.setup-shell[data-rail=compact]{grid-template-columns:52px minmax(0,1fr)}
.setup-shell[data-rail=compact] .rail-foot{display:none}
.setup-shell .wizard{width:100%}
.setup-shell .settings-main{min-width:0}
.setup-shell[data-first-run=true]{display:block}
.setup-shell[data-first-run=true] .rail{display:none}
.setup-shell[data-first-run=true] .settings-section-picker{display:none}
.setup-shell[data-first-run=true] .project-card{display:none}
.setup-shell:not([data-first-run=true]) .topbar .brand{display:none}
@media(max-width:900px){.setup-shell{display:block}.setup-shell .rail{display:none}.setup-shell:not([data-first-run=true]) .topbar .brand{display:flex}}
.settings-section-picker{display:none}
.setup-steps{display:flex;align-items:center;gap:8px 14px;flex-wrap:wrap;margin-top:12px;font-size:13px;color:var(--muted)}
.setup-steps a{display:inline-flex;align-items:center;min-height:36px;font-weight:600;color:var(--txt)}
.setup-steps a:hover{text-decoration:underline}
#setupNext{margin-left:auto;padding:6px 12px;border-radius:var(--r);background:var(--accent-bg);color:var(--accent)}
.step{scroll-margin-top:200px}
.hint{color:var(--muted);margin:6px 0 16px}
.step{background:var(--panel);border:1px solid var(--line);border-radius:var(--r2);
  padding:clamp(12px,2.1vw,22px);min-width:0}
.step h2{margin:0 0 12px;font-size:22px;letter-spacing:-.02em}
.row{display:grid;grid-template-columns:minmax(120px,1.4fr) minmax(90px,1fr);
  gap:16px;align-items:center;padding:14px 0;border-top:1px solid var(--line)}
.row > *{min-width:0}
.row label{font-weight:600;overflow-wrap:anywhere}.row small{display:block;color:var(--muted);font-weight:400;margin-top:2px;overflow-wrap:anywhere}
#defaultClipsFolder{overflow-wrap:anywhere}
.input-with-action{display:flex;gap:6px;align-items:center}
.input-with-action input{flex:1;min-width:0}
.row input[type=checkbox]{appearance:none;width:38px;height:22px;padding:0;margin:0;justify-self:end;
  border-radius:99px;background:#333944;position:relative;cursor:pointer}
.row input[type=checkbox]::before{content:'';position:absolute;left:3px;top:3px;width:14px;height:14px;border-radius:50%;background:#c4cbd5}
.row input[type=checkbox]:checked{background:var(--accent);border-color:var(--accent)}
.row input[type=checkbox]:checked::before{left:19px;background:#18201a}
.row input[type=checkbox]:disabled{opacity:1;cursor:not-allowed}
.row input[type=checkbox]:checked:disabled{background:#414853;border-color:#414853}
.row input[type=checkbox]:checked:disabled::before{background:#aab3c0}
@media(forced-colors:active){
  .row input[type=checkbox]{appearance:auto;width:20px;height:20px;border-radius:0}
  .row input[type=checkbox]::before{content:none}
}
.row input:disabled,.row select:disabled{opacity:.55}
.statusline{font-size:13px;line-height:1.6;color:var(--muted);overflow-wrap:anywhere}
.statusline:empty{display:none}
.statusline.ok{color:var(--ok)}.statusline.err{color:var(--warn)}
.foot{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:10px 0}
.settings-actions{position:sticky;bottom:0;z-index:5;display:flex;align-items:center;gap:12px;justify-content:space-between;
  flex-wrap:wrap;padding:12px 14px;margin-top:20px;background:#20242c;border:1px solid var(--line2);border-radius:var(--r2)}
.settings-actions .foot{margin:0 0 0 auto}
.project-card{max-width:1010px;margin-top:14px;padding:16px 18px;border:1px solid var(--line);border-radius:var(--r2);background:var(--panel)}
.project-card h2{font-size:16px;margin:0 0 4px}
.project-card p{margin:0;color:var(--muted);max-width:75ch}
.project-links{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.project-links a{display:inline-flex;align-items:center;min-height:34px;padding:6px 11px;border:1px solid var(--line);
  border-radius:var(--r);color:var(--txt);font-size:13px}
.project-links a:hover{border-color:var(--line2);background:var(--panel2)}
details{margin-top:12px;border-top:1px solid var(--line)}summary{cursor:pointer;color:var(--txt);font-weight:600;padding:10px 0}
#testVideo{width:100%;margin-top:12px;border-radius:var(--r);background:#000}
@media(max-width:720px){
  .settings-layout{display:block}
  .settings-nav{display:none}
  .settings-section-picker select{min-width:0;padding:7px 9px}
  .settings-section-picker{display:block}
  .settings-actions{padding:8px;margin-top:10px}
}
@media(max-width:420px){.row{grid-template-columns:minmax(0,1fr);gap:6px}.row input[type=checkbox]{justify-self:start}}
</style></head><body>
<a class=skip-content href="#settingsTitle">Skip to content</a>
<div class="setup-shell desktop" id=setupShell data-rail=expanded data-first-run=%FIRST_RUN%>
<aside class=rail aria-label="App navigation">
  <button class=brand id=settingsRailToggle type=button aria-expanded=true aria-controls=settingsMainNav aria-label="Collapse navigation" title="Collapse navigation">
    %BRAND_LOGO% <span class=rail-label>RoundLatch</span>
    <svg class="ico rail-toggle-icon" viewBox="0 0 24 24" aria-hidden=true><path d="m14 6-6 6 6 6"/></svg>
  </button>
  <nav id=settingsMainNav aria-label="Main navigation">
    <a class=rail-item href="/" aria-label="Clip library" title="Clip library">%FILM_ICON% <span class=rail-label>Clip library</span></a>
    <a class=rail-item href="/#matches" aria-label=Matches title=Matches><svg class=ico viewBox="0 0 24 24" aria-hidden=true><path d="M4 6h16M4 12h16M4 18h10"/></svg> <span class=rail-label>Matches</span></a>
    <a class=rail-item href="/#collections" aria-label=Collections title=Collections><svg class=ico viewBox="0 0 24 24" aria-hidden=true><path d="M3 7h7l2 2h9v11H3z"/></svg> <span class=rail-label>Collections</span></a>
    <a class=rail-item href="/#favorites" aria-label=Favorites title=Favorites>%STAR_ICON% <span class=rail-label>Favorites</span></a>
    <a class=rail-item href="/#logs" aria-label=Activity title=Activity>%ACTIVITY_ICON% <span class=rail-label>Activity</span></a>
    <a class=rail-item href="/setup" aria-label=Settings title=Settings aria-current=page>%SETTINGS_ICON% <span class=rail-label>Settings</span></a>
  </nav>
  <div class=rail-foot><a class=rail-label href="https://github.com/thelifeofsuleyman/cs2-clipper/releases/latest" target=_blank rel=noopener>Version %VER%</a></div>
</aside>
<div class=settings-main>
<header class=topbar>
  <div class=brand>%BRAND_LOGO% <span>RoundLatch</span></div>
  <div class=settings-controls>
    <button class=ghost id=moreSetupSettings type=button aria-expanded=false aria-controls="settingsNav settingsSearch" hidden>More settings</button>
    <div class=settings-section-picker><label for=settingsSection>Section</label><select id=settingsSection aria-label="Settings section"></select></div>
    <a class=settings-link id=backToLibrary href="/" hidden>Back to library</a>
  </div>
</header>
<main class=wizard>
  <header class=page-heading><h1 id=settingsTitle tabindex="-1">Settings</h1></header>
  <p class=settings-intro id=setupIntro %SETUP_INTRO_HIDDEN%>Four short steps: connect CS2, choose your recording, review highlights, then check playback. You can change these choices later.</p>
  <p class=settings-intro id=settingsIntro %SETTINGS_INTRO_HIDDEN%>Choose how RoundLatch captures, saves, and shares your clips. Changes are saved when you select Save settings.</p>
  <div class=settings-search id=settingsSearch role=search>
    <input type=search id=findSetting placeholder="Find a setting"
           aria-label="Find a setting" aria-controls=settingResults autocomplete=off>
    <div id=settingResults aria-live=polite></div>
  </div>
  <div class=settings-layout>
  <nav class=settings-nav id=settingsNav aria-label="Settings sections">
    <span class=settings-nav-label aria-hidden=true>Settings sections</span>
    <a class=rail-item href="#connection">Connect CS2</a>
    <a class=rail-item href="#recording">Recording</a>
    <a class=rail-item href="#highlights">Highlights</a>
    <a class=rail-item href="#storage">Storage</a>
    <a class=rail-item href="#sharing">Sharing</a>
    <a class=rail-item href="#capture-test">Test recording</a>
  </nav>
  <div>
  <section class=step id=connection data-settings-panel hidden>
    <h2>Counter-Strike 2</h2>
    <p class=hint id=connectionHint>Connect CS2 so RoundLatch knows when to save your highlights.</p>
    <div class=statusline id=detectOut role=status>Checking your Steam libraries…</div>
    <div class=foot>
      <button class=primary id=connectBtn>Connect CS2</button>
      <button class=ghost id=scanBtn>Scan again</button>
    </div>
    <details><summary>Use a custom CS2 installation</summary>
      <div class=row><label for=cs2_cfg_dir>CS2 cfg folder</label><input id=cs2_cfg_dir placeholder="…\csgo\cfg"></div>
    </details>
    <div class=statusline id=gsiOut role=status></div>
  </section>
  <section class=step id=recording data-settings-panel hidden>
    <h2>Recording</h2>
    <div class=row><label for=rec_backend>Recorder<small>Built-in records directly in RoundLatch. Choose OBS Studio if you already use its Replay Buffer.</small></label><select id=rec_backend>
      <option value=builtin>Built-in</option><option value=obs>OBS Studio</option>
    </select></div>
    <div class=row><label for=enableReplayHotkey>Enable manual replay shortcut<small>Off by default. When enabled, uses the replay length configured for your recorder.</small></label>
      <input type=checkbox id=enableReplayHotkey>
    </div>
    <div class=row><label for=replay_hotkey>Shortcut combination<small>Works while RoundLatch runs in the background.</small></label>
      <div><div class=input-with-action><input id=replay_hotkey readonly disabled placeholder="Choose a shortcut">
      <button class=ghost id=clearHotkey>Clear</button></div>
      <p class=statusline id=hotkeyStatus role=status></p></div>
    </div>
    <div id=builtinFields>
    <div class=row><label for=rec_clip>Manual replay length<small>Seconds saved by the Save replay button or your shortcut.</small></label><input type=number id=rec_clip min=5 max=120 value=30></div>
    <div class=row><label for=rec_window>Capture only the CS2 window<small>Pauses when you switch away.</small></label>
      <input type=checkbox id=rec_window></div>
    <div class=row><label for=audio_source>Recording audio<small id=audioSourceHelp></small></label>
      <select id=audio_source><option value=off>Off</option><option value=cs2>CS2 only</option><option value=desktop>Desktop audio</option></select></div>
    <div class=row id=audioControls hidden>
      <div><label for=audioMeter>Live audio level</label><p class=hint id=audioStatus role=status></p></div>
      <div><meter id=audioMeter min=0 max=1 value=0></meter>
        <button id=previewAudio>Record audio preview</button>
        <audio id=audioPreviewPlayer controls hidden></audio>
        <p id=audioPreviewStatus role=status></p></div>
    </div>
    <div class=row><label for=rec_performance>Prioritize game FPS<small>Caps recording at 30 FPS and skips highlight effects.</small></label><input type=checkbox id=rec_performance checked></div>
    <details id=qualityDetails><summary>Advanced capture settings</summary>
    <div class=row><label for=rec_preset>Quality preset<small id=qualityHint></small></label><select id=rec_preset>
      <option value=light>Low impact · 540p at 24 fps</option>
      <option value=gpu_only>Direct GPU only · up to 30 fps</option>
      <option value=low>720p · 30 fps</option><option value=medium selected>900p · 30 fps</option>
      <option value=high>1080p · 60 fps</option><option value=source>Native · 60 fps</option>
    </select></div>
    <div class=row><label for=rec_compact>Compact recording<small>Smaller files with the same resolution and frame rate. Fine detail may change.</small></label><input type=checkbox id=rec_compact></div>
    <div class=row><label for=rec_gate>Capture only while CS2 is open</label><input type=checkbox id=rec_gate checked></div>
    </details>
    </div>
    <div id=obsFields hidden>
      <p class=hint>Enable Replay Buffer and its WebSocket server in OBS. Set replay length and quality in OBS.</p>
      <div class=row><label for=obs_replay_dir>Replay folder</label><input id=obs_replay_dir placeholder="C:\Users\you\Videos"></div>
      <div class=row><label for=obs_port>WebSocket port</label><input type=number id=obs_port min=1 max=65535 value=4455></div>
      <div class=row><label for=obs_password>Password</label><input id=obs_password type=password></div>
    </div>
  </section>
  <section class=step id=storage data-settings-panel hidden>
    <h2>Clip storage</h2>
    <p class=hint>Changing the folder applies to new clips.</p>
    <div class=row><label for=clips_dir>Save clips to<small id=defaultClipsFolder>Leave blank to use the default folder.</small>
      <small id=obsClipsFolder hidden>With this field blank, manual replays stay in the OBS replay folder.</small></label>
      <div class=input-with-action><input id=clips_dir placeholder="Default clips folder" spellcheck=false>
      <button class=ghost id=browseClips aria-label="Browse for clip folder" hidden>Browse</button></div>
    </div>
    <div class=row><label for=clipBudget>Storage limit (GiB)<small>0 means no limit. Recently deleted clips count toward the limit.</small></label>
      <input id=clipBudget type=number min=0 max=4096 step=1 value=0></div>
    <div class=foot>
      <span class=statusline id=budgetUsage role=status>Storage usage has not been checked.</span>
      <button class=ghost id=refreshBudget type=button>Refresh usage</button>
      <a class=settings-link id=reviewDeleted href="/#deleted" hidden>Review recently deleted</a>
    </div>
    <details>
      <summary>Back up or restore the library</summary>
      <p class=hint>Save titles, favorites, tags, and collections to a ZIP. Include videos if you want to move them to another PC.</p>
      <div class=row><label for=backupPath>Backup ZIP path</label><input id=backupPath spellcheck=false></div>
      <div class=dialog-actions><button id=chooseBackupOutput hidden>Choose backup location</button>
        <button id=chooseBackupInput hidden>Choose existing backup</button></div>
      <div class=row><label for=backupVideos>Include videos when creating a backup</label>
        <input id=backupVideos type=checkbox></div>
      <div class=row><label for=restoreFolder>Restore folder<small>Leave blank to use your clip folder. If the ZIP has no videos, enter the folder where they already live.</small></label>
        <input id=restoreFolder spellcheck=false></div>
      <div class=dialog-actions><button id=createBackup>Create backup</button><button id=restoreBackup>Restore backup</button></div>
      <p class=statusline id=backupStatus role=status></p>
    </details>
    <details id=reconnect>
      <summary>Find clips after moving folders</summary>
      <p class=hint>Choose the old folder and the folder where the videos are now. RoundLatch relinks clips when their filenames and subfolders match.</p>
      <form id=reconnectForm>
      <div class=row><label for=oldClipFolder>Original folder</label><div class=input-with-action>
        <input id=oldClipFolder spellcheck=false required><button class=ghost id=browseOldClipFolder type=button aria-label="Browse for original folder" hidden>Browse</button>
      </div></div>
      <div class=row><label for=newClipFolder>Moved folder</label><div class=input-with-action>
        <input id=newClipFolder spellcheck=false required><button class=ghost id=browseNewClipFolder type=button aria-label="Browse for moved folder" hidden>Browse</button>
      </div></div>
      <div class=dialog-actions>
        <button id=reconnectClips type=submit>Reconnect clips</button>
        <a class=settings-link id=returnAfterReconnect href="/" hidden>Return to library</a>
      </div>
      <p class=statusline id=reconnectStatus role=status></p>
      </form>
    </details>
  </section>
  <section class=step id=capture-test data-settings-panel hidden>
    <h2>Test recording</h2>
    <p class=hint id=testHelp>Test clips appear in your library.</p>
    <p class=statusline id=ffmpegNotice role=status>Checking FFmpeg before enabling recording tests…</p>
    <div class=foot>
      <button class=primary id=checkReplay disabled>Test a CS2 replay</button>
      <button class=ghost id=captureBtn disabled>Record 5 seconds of your screen</button>
      <button class=ghost id=previewBtn disabled>Play a sample clip</button>
    </div>
    <div class=statusline id=testOut role=status></div>
    <video id=testVideo controls playsinline aria-label="Test recording playback" hidden></video>
  </section>
  <section class=step id=highlights data-settings-panel hidden>
    <h2>Automatic highlights</h2>
    <p class=hint>RoundLatch joins short moments around kills and cuts longer gaps between them.</p>
    <div class=row><label for=highlight_modes>Record highlights in<small id=modeLimitsHint hidden></small></label><select id=highlight_modes>
      <option value=no_deathmatch>All modes except Deathmatch</option>
      <option value=competitive>Competitive, Premier, and Wingman</option>
      <option value=all>All modes</option>
      <option value=off>Off · manual replays only</option>
    </select></div>
    <details>
      <summary>Clip limits by match mode</summary>
      <p class=hint>−1 follows the setting above. 0 skips the mode. 1–20 enables it with a per-match limit. Favorites and clips in collections are kept.</p>
      <div class=row><label for=limit_premier>Premier clips per match<small id=limit_premier_summary></small></label>
        <input id=limit_premier type=number min=-1 max=20 step=1 value=-1></div>
      <div class=row><label for=limit_competitive>Competitive clips per match<small id=limit_competitive_summary></small></label>
        <input id=limit_competitive type=number min=-1 max=20 step=1 value=-1></div>
      <div class=row><label for=limit_deathmatch>Deathmatch clips per match<small id=limit_deathmatch_summary></small></label>
        <input id=limit_deathmatch type=number min=-1 max=20 step=1 value=-1></div>
    </details>
    <div class=row><label for=highlight_window>Footage around each kill<small id=highlightWindowHelp></small></label>
      <select id=highlight_window><option value=standard>Standard</option><option value=competitive>Competitive</option>
        <option value=custom>Custom</option></select></div>
    <div id=highlightCustom hidden>
      <div class=row><label for=highlight_before>Seconds before each kill</label>
        <input id=highlight_before type=number min=.5 max=10 step=.25 value=2></div>
      <div class=row><label for=highlight_after>Seconds after each kill</label>
        <input id=highlight_after type=number min=.5 max=10 step=.25 value=1></div>
    </div>
    <div class=row><label for=debounce>Time between kills<small>Start a new clip after this many seconds without a kill. Used in modes without rounds, like Deathmatch.</small></label><input id=debounce type=number min=1 max=30 step=.1 value=7></div>
    <div class=row><label for=minkills>Minimum kills<small>Required kills for each saved highlight. Set to 2 to skip solo kills.</small></label><input id=minkills type=number min=1 max=10 value=1></div>
    <div class=row><label for=polish_en>Add clip intro and fades<small id=effectsHint></small></label><input type=checkbox id=polish_en checked></div>
  </section>
  <section class=step id=sharing data-settings-panel hidden>
    <h2>Sharing destinations</h2>
    <p class=hint>Connection details are saved in RoundLatch settings on this PC.</p>
    <p class=hint id=sharingSummary role=status></p>
    <div class=row id=automaticShareRow hidden><label for=automatic_share>Send new highlights automatically<small>Highlights saved under a per-mode limit are shared manually.</small></label>
      <input id=automatic_share type=checkbox checked>
    </div>
      <details><summary>Telegram <span class=library-count id=tg_summary></span></summary>
        <div class=row><label for=tg_en>Send to Telegram</label><input type=checkbox id=tg_en></div>
        <div class=row><label for=tg_token>Bot token</label><input id=tg_token type=password></div>
        <div class=row><label for=tg_chat>Chat ID</label><input id=tg_chat placeholder="-100…"></div>
      </details>
      <details><summary>Discord <span class=library-count id=dc_summary></span></summary>
        <div class=row><label for=dc_en>Send to Discord</label><input type=checkbox id=dc_en></div>
        <div class=row><label for=dc_url>Webhook URL</label><input id=dc_url type=password></div>
      </details>
      <details><summary>YouTube <span class=library-count id=yt_summary></span></summary>
        <div class=row><label for=yt_en>Send to YouTube</label><input type=checkbox id=yt_en></div>
        <div class=row><label for=yt_secrets>OAuth credential file</label><input id=yt_secrets placeholder="client_secrets.json"></div>
        <div class=row><label for=yt_privacy>Privacy</label><select id=yt_privacy><option>unlisted</option><option>private</option><option>public</option></select></div>
      </details>
  </section>
  <nav class=setup-steps id=setupSteps aria-label="Setup steps" hidden>
    <a id=setupPrevious hidden>Back</a>
    <span id=setupProgress aria-live=polite></span>
    <a id=setupNext hidden></a>
  </nav>
  </div>
  </div>
  <div class=settings-actions id=settingsActions>
    <span class=statusline id=saveOut role=status>Loading settings…</span>
    <div class=foot><button class=ghost id=retrySettings type=button hidden>Retry loading</button>
      <button class=ghost id=discardBtn hidden>Discard changes</button>
      <button class=primary id=finishBtn disabled>Save settings</button></div>
  </div>
  <section class=project-card aria-labelledby=projectTitle>
    <h2 id=projectTitle>About RoundLatch</h2>
    <p>Open source CS2 capture, built for your PC. Clips stay on this computer unless you choose a sharing destination in Settings.</p>
    <div class=project-links>
      <a href="https://thelifeofsuleyman.github.io/cs2-clipper/" target=_blank rel=noopener>Project guide</a>
      <a href="https://github.com/thelifeofsuleyman/cs2-clipper/releases" target=_blank rel=noopener>Releases</a>
      <a href="https://github.com/thelifeofsuleyman/cs2-clipper/issues/new" target=_blank rel=noopener>Report a problem or suggest an idea</a>
    </div>
  </section>
</main>
</div></div>
%EXIT_DIALOG%
<div class=toast id=toast role=status></div>
<script>
const $ = selector => document.querySelector(selector);
%API_JS%
const settingsRailToggle = $('#settingsRailToggle');
let settingsRailPreference = 'expanded';
try { settingsRailPreference = localStorage.getItem('roundlatchRail') || 'expanded'; } catch {}
function updateSettingsRail() {
  const compact = settingsRailPreference === 'compact';
  $('#setupShell').dataset.rail = compact ? 'compact' : 'expanded';
  settingsRailToggle.setAttribute('aria-expanded', String(!compact));
  settingsRailToggle.title = compact ? 'Expand navigation' : 'Collapse navigation';
  settingsRailToggle.setAttribute('aria-label', settingsRailToggle.title);
}
settingsRailToggle.onclick = () => {
  settingsRailPreference = settingsRailPreference === 'compact' ? 'expanded' : 'compact';
  try { localStorage.setItem('roundlatchRail', settingsRailPreference); } catch {}
  updateSettingsRail();
};
updateSettingsRail();
$('.skip-content').onclick = event => {
  event.preventDefault();
  $('#settingsTitle').focus();
};
let savedSettings, firstRun = false, settingsBusy = false;
let detectedCfgDir = '', detectedGsiInstalled = false;
const visitedSetupSteps = new Set();
let allowSettingsLeave = false;
const links = [...document.querySelectorAll('.settings-nav a')];
// Keep search results in the same order as the visible Settings navigation.
const panels = links.map(link => document.querySelector(link.hash + '[data-settings-panel]'));
const settingAliases = {
  replay_hotkey:'hotkey key bind keyboard', clips_dir:'path location save folder videos',
  audio_source:'sound volume', rec_preset:'resolution bitrate fps', rec_performance:'performance lag',
  highlight_modes:'autoclip automatic disable ranked', highlight_window:'trim padding duration',
  rec_clip:'duration seconds', clipBudget:'disk space limit quota',
  rec_window:'windowed game only', rec_compact:'file size compression smaller',
  rec_backend:'OBS built in capture', cs2_cfg_dir:'Steam install game folder',
  connectBtn:'GSI game state integration', refreshBudget:'disk space usage refresh',
  reconnectClips:'missing videos moved folder relink', previewBtn:'sample playback sound',
  captureBtn:'test screen capture', checkReplay:'test shortcut audio hotkey'
};
const finder = $('#findSetting');
const results = $('#settingResults');
function openSetting(panel, target) {
  finder.value = '';
  results.replaceChildren();
  if (location.hash !== '#' + panel.id) history.pushState(null, '', '#' + panel.id);
  showSettingsSection(panel.id);
  // Conditional fields are controlled by another setting. Take the user there
  // without changing their recorder, audio source or highlight duration.
  if (target.closest('#obsFields[hidden], #builtinFields[hidden]')) {
    toast(target.closest('#obsFields') ? 'Choose OBS Studio to see this setting.' : 'Choose Built-in to see this setting.');
    target = $('#rec_backend');
  } else if (target.closest('#highlightCustom[hidden]')) {
    toast('Choose Custom to adjust the seconds before and after each kill.');
    target = $('#highlight_window');
  } else if (target.closest('#audioControls[hidden]')) {
    toast('Choose an audio source to enable the live meter and preview.');
    target = $('#audio_source');
  } else if (target.id === 'replay_hotkey' && target.disabled) {
    toast('Enable the manual replay shortcut before choosing a combination.');
    target = $('#enableReplayHotkey');
  } else if (['checkReplay', 'captureBtn', 'previewBtn'].includes(target.id) && target.disabled) {
    if (!$('#ffmpegNotice').hidden) {
      toast('Recording tests need FFmpeg. Check the status above before trying again.');
      target = $('#ffmpegNotice');
    } else {
      toast('This recording test is already running. Check its status below.');
      target = $('#testOut');
    }
    target.tabIndex = -1;
  } else if (target.id === 'rec_gate' && target.disabled) {
    toast('Window capture already pauses when CS2 loses focus.');
    target = $('#rec_window');
  } else if (target.id === 'polish_en' && target.disabled) {
    toast('Clip effects are paused by your recording performance settings.');
    target = $('#effectsHint');
    target.tabIndex = -1;
  }
  if (target.id === 'refreshBudget' && target.disabled) {
    target = $('#budgetUsage');
    target.tabIndex = -1;
  }
  revealSetting(target);
}
function revealSetting(target) {
  for (let details = target.closest('details'); details; details = details.parentElement.closest('details')) {
    details.open = true;
  }
  target.focus({preventScroll:true});
  target.scrollIntoView({block:'center'});
}
function renderSettingResults() {
  results.replaceChildren();
  const query = finder.value.trim().toLowerCase();
  if (!query) return;
  const terms = query.split(/[\s_-]+/).filter(Boolean);
  if (!terms.length) return;
  for (const panel of panels) {
    const section = panel.querySelector('h2').textContent;
    for (const label of panel.querySelectorAll('label[for], summary, #captureBtn, #previewBtn, #checkReplay, #connectBtn, #refreshBudget, #reconnectClips')) {
      const target = label.control || label;
      if (target.hidden || target.closest('#automaticShareRow[hidden]')) continue;
      const title = label.firstChild.textContent.trim();
      const options = target.tagName === 'SELECT' ? target.textContent : '';
      const group = label.closest('details')?.querySelector('summary')?.textContent;
      const text = [section, group, label.textContent, options, settingAliases[target.id]].join(' ').toLowerCase().replace(/[_-]+/g, ' ');
      if (!terms.every(term => text.includes(term))) continue;
      const button = document.createElement('button');
      button.textContent = section + ' · ' + title;
      button.onclick = () => openSetting(panel, target.id === 'audioMeter' ? $('#previewAudio') : target);
      results.append(button);
    }
  }
  if (!results.childElementCount) results.textContent = 'No settings found. Try a shorter search.';
}
finder.oninput = event => {
  if (!event.isComposing) renderSettingResults();
};
finder.oncompositionend = renderSettingResults;
finder.closest('[role="search"]').addEventListener('keydown', event => {
  if (event.isComposing) return;
  if (event.key === 'Escape' && finder.value) {
    event.preventDefault();
    finder.value = '';
    results.replaceChildren();
    finder.focus();
    return;
  }
  const buttons = [...results.querySelectorAll('button')];
  if (!buttons.length) return;
  if (event.key === 'Enter' && event.target === finder) {
    event.preventDefault();
    buttons[0].click();
  } else if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
    event.preventDefault();
    const index = buttons.indexOf(event.target);
    const next = event.key === 'ArrowDown' ? buttons[index + 1] :
      index < 0 ? buttons.at(-1) : buttons[index - 1];
    (next || finder).focus();
  }
});
const settingsSection = $('#settingsSection');
let advancedSetupVisible = false;
let lastGuidedSetupSection = 'connection';
function syncSetupSteps() {
  $('#setupSteps').hidden = !firstRun;
  if (!firstRun) return;
  const index = settingsSection.selectedIndex;
  const options = settingsSection.options;
  const section = settingsSection.value;
  if (section) visitedSetupSteps.add(section);
  const guidedSteps = ['connection', 'recording', 'highlights', 'capture-test'];
  const missing = guidedSteps.find(step => !visitedSetupSteps.has(step));
  $('#setupProgress').textContent = 'Step ' + (index + 1) + ' of ' + options.length +
    (section === 'connection' && !connectionReady() ? ' · Connect CS2 to continue' :
      section === 'capture-test' && !missing ? ' · Ready to start' : '');
  const previous = $('#setupPrevious'), next = $('#setupNext');
  previous.hidden = index <= 0;
  next.hidden = index >= options.length - 1 || (section === 'connection' && !connectionReady());
  if (!previous.hidden) {
    previous.href = '#' + options[index - 1].value;
    previous.setAttribute('aria-label', 'Back to ' + options[index - 1].text);
  }
  if (!next.hidden) {
    next.href = '#' + options[index + 1].value;
    next.textContent = 'Next · ' + options[index + 1].text;
  }
  if (section === 'capture-test' && missing) {
    next.hidden = false;
    next.href = '#' + missing;
    next.textContent = 'Review ' + (missing === 'connection' ? 'CS2 connection' : missing === 'highlights' ? 'Highlights' : 'Recording');
  }
  const finalStep = section === 'capture-test' && !missing;
  $('#finishBtn').hidden = !finalStep || !connectionReady();
  if (savedSettings) $('#settingsActions').hidden = $('#finishBtn').hidden && !$('#saveOut').classList.contains('err');
}
function syncSetupNavigation() {
  const guided = firstRun && !advancedSetupVisible;
  const currentSection = settingsSection.value;
  for (const link of links) {
    const advanced = ['storage', 'sharing'].includes(link.hash.slice(1));
    link.hidden = guided && advanced;
  }
  $('.settings-search').hidden = guided;
  $('#moreSetupSettings').hidden = !firstRun;
  $('#moreSetupSettings').setAttribute('aria-expanded', String(advancedSetupVisible));
  $('#moreSetupSettings').textContent = advancedSetupVisible ? 'Fewer settings' : 'More settings';
  const options = links.filter(link => !link.hidden)
    .map(link => new Option(link.textContent, link.hash.slice(1)));
  settingsSection.replaceChildren(...options);
  if (options.some(option => option.value === currentSection)) settingsSection.value = currentSection;
  else settingsSection.selectedIndex = 0;
  syncSetupSteps();
}
syncSetupNavigation();
$('#moreSetupSettings').onclick = () => {
  const activeSection = panels.find(panel => !panel.hidden)?.id || settingsSection.value;
  advancedSetupVisible = !advancedSetupVisible;
  syncSetupNavigation();
  if (!advancedSetupVisible && ['storage', 'sharing'].includes(activeSection)) {
    history.replaceState(null, '', '#' + lastGuidedSetupSection);
    showSettingsSection(lastGuidedSetupSection);
  }
};
settingsSection.onchange = () => { location.hash = settingsSection.value; };
function showSettingsSection(section) {
  const reconnect = section === 'reconnect';
  if (reconnect) section = 'storage';
  if (!panels.some(panel => panel.id === section)) section = firstRun ? 'connection' : 'recording';
  if (firstRun && !['storage', 'sharing'].includes(section)) lastGuidedSetupSection = section;
  if (firstRun && ['storage', 'sharing'].includes(section) && !advancedSetupVisible) {
    advancedSetupVisible = true;
    syncSetupNavigation();
  }
  settingsSection.value = section;
  syncSetupSteps();
  for (const panel of panels) panel.hidden = panel.id !== section;
  for (const link of links) {
    if (link.hash === '#' + section) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  }
  if (section === 'storage') refreshClipBudget();
  if (reconnect) {
    $('#reconnect').open = true;
    if (savedSettings) requestAnimationFrame(() => {
      if (location.hash === '#reconnect') revealSetting($('#oldClipFolder'));
    });
  }
  refreshAudio();
}
window.addEventListener('hashchange', () => {
  const section = location.hash.slice(1);
  showSettingsSection(section);
  if (firstRun && section !== 'reconnect') {
    const heading = $('[data-settings-panel]:not([hidden]) h2');
    heading.tabIndex = -1;
    heading.focus({preventScroll:true});
  }
  if (section !== 'reconnect') window.scrollTo(0, 0);
});
function message(id, text, type = '') {
  const el = $(id);
  el.textContent = text;
  el.className = 'statusline ' + type;
}
let detectionRequest = 0;
function updateConnectButton() {
  $('#connectBtn').hidden = connectionReady();
  syncSetupSteps();
}
function connectionReady() {
  const clean = path => path.trim().replace(/[\\/]+$/, '').toLowerCase();
  const selected = clean($('#cs2_cfg_dir').value);
  const detected = clean(detectedCfgDir);
  return detectedGsiInstalled && (!selected || selected === detected);
}
async function detect() {
  const request = ++detectionRequest;
  message('#detectOut', 'Checking your Steam libraries…');
  const d = await api('/api/detect');
  if (request !== detectionRequest) return;
  if (d.error) {
    message('#detectOut', d.error, 'err');
    message('#ffmpegNotice', 'Could not confirm FFmpeg availability. Retry the scan before testing.', 'err');
    return;
  }
  detectedCfgDir = d.cs2_cfg_dir || '';
  detectedGsiInstalled = Boolean(d.gsi_installed);
  $('#cs2_cfg_dir').placeholder = d.cs2_cfg_dir || '…\\csgo\\cfg';
  if (d.obs_replay_dir && !$('#obs_replay_dir').value) $('#obs_replay_dir').placeholder = d.obs_replay_dir;
  const canRunTests = Boolean(d.ffmpeg);
  $('#ffmpegNotice').hidden = canRunTests;
  if (!canRunTests) message('#ffmpegNotice', 'FFmpeg is missing. Install RoundLatch with the Windows installer to use recording tests.', 'err');
  for (const id of ['checkReplay', 'captureBtn', 'previewBtn']) $('#' + id).disabled = !canRunTests;
  updateConnectButton();
  const game = d.gsi_installed ? 'CS2 integration is installed.' : d.cs2_cfg_dir
    ? 'CS2 found. Select Connect CS2 to enable automatic highlights.'
    : 'CS2 folder not found. Open the custom installation section to enter the path.';
  $('#connectionHint').textContent = d.gsi_installed
    ? 'Launch CS2 to start sending game updates to RoundLatch.'
    : !d.cs2_cfg_dir
    ? 'Choose a custom CS2 cfg folder to set up the connection.'
    : 'Connect CS2 to install the game update file.';
  message('#detectOut', game, d.gsi_installed ? 'ok' : '');
}
async function loadExisting() {
  const c = await api('/api/config');
  if (c.error || typeof c.first_run !== 'boolean' || !c.recording) {
    message('#saveOut', c.error || 'Could not load settings.', 'err');
    $('#retrySettings').hidden = false;
    $('#settingsActions').hidden = false;
    return false;
  }
  $('#retrySettings').hidden = true;
  const r = c.recording || {}, o = c.obs || {}, e = c.engine || {}, u = c.uploads || {};
  const tg = u.telegram || {}, dc = u.discord || {}, yt = u.youtube || {};
  firstRun = c.first_run;
  $('#setupShell').dataset.firstRun = String(firstRun);
  advancedSetupVisible = !firstRun;
  syncSetupNavigation();
  $('#settingsTitle').textContent = firstRun ? 'Set up RoundLatch' : 'RoundLatch settings';
  $('#setupIntro').hidden = !firstRun;
  $('#settingsIntro').hidden = firstRun;
  $('#backToLibrary').hidden = firstRun;
  $('#reviewDeleted').hidden = firstRun;
  $('#finishBtn').textContent = firstRun ? 'Start RoundLatch' : 'Save settings';
  $('#rec_backend').value = r.backend === 'obs' ? 'obs' : 'builtin';
  $('#rec_preset').value = r.preset || 'medium';
  $('#rec_performance').checked = r.prioritize_game_fps !== false;
  $('#audio_source').value = r.audio_source || (r.speaker_audio ? 'desktop' : 'off');
  $('#rec_window').checked = r.window_only === true;
  $('#rec_compact').checked = Boolean(r.compact_video);
  $('#clips_dir').value = (c.storage || {}).clips_dir || '';
  if (c.default_clips_dir) {
    $('#defaultClipsFolder').textContent = 'Default if blank: ' + c.default_clips_dir;
  }
  $('#clipBudget').value = c.storage?.budget_gib ?? 0;
  $('#replay_hotkey').value = (c.hotkeys || {}).replay || '';
  $('#enableReplayHotkey').checked = Boolean($('#replay_hotkey').value);
  $('#rec_clip').value = r.clip_seconds ?? 30;
  $('#rec_gate').checked = r.only_when_game_running !== false;
  $('#polish_en').checked = (c.polish || {}).enabled !== false;
  $('#obs_replay_dir').value = o.replay_dir || '';
  $('#obs_port').value = o.port || 4455;
  $('#obs_password').value = o.password || '';
  $('#debounce').value = e.debounce_sec ?? 7;
  $('#minkills').value = e.min_kills ?? 1;
  $('#highlight_modes').value = e.highlight_modes || 'no_deathmatch';
  for (const mode of ['premier', 'competitive', 'deathmatch']) {
    $('#limit_' + mode).value = e[mode + '_clip_limit'] ?? -1;
  }
  $('#highlight_window').value = e.highlight_window || 'standard';
  $('#highlight_before').value = e.highlight_before ?? 2;
  $('#highlight_after').value = e.highlight_after ?? 1;
  $('#cs2_cfg_dir').value = e.cs2_cfg_dir || '';
  $('#tg_en').checked = !!tg.enabled;
  $('#tg_token').value = tg.bot_token || '';
  $('#tg_chat').value = tg.chat_id || '';
  $('#dc_en').checked = !!dc.enabled;
  $('#dc_url').value = dc.webhook_url || '';
  $('#yt_en').checked = !!yt.enabled;
  $('#automatic_share').checked = u.automatic !== false;
  $('#yt_secrets').value = yt.client_secrets || '';
  $('#yt_privacy').value = yt.privacy || 'unlisted';
  savedSettings = readSettings();
  renderSettings();
  showSettingsSection(location.hash.slice(1));
  refreshShortcutStatus();
  return true;
}
function readSettings() {
  const backend = $('#rec_backend').value;
  const clip = $('#rec_clip');
  const port = $('#obs_port');
  const custom = $('#highlight_window').value === 'custom';
  const before = $('#highlight_before');
  const after = $('#highlight_after');
  return {
    storage:{clips_dir:$('#clips_dir').value.trim(), budget_gib:$('#clipBudget').valueAsNumber},
    hotkeys:{replay:$('#enableReplayHotkey').checked ? $('#replay_hotkey').value : ''},
    engine:{debounce_sec:$('#debounce').valueAsNumber, min_kills:$('#minkills').valueAsNumber,
      highlight_modes:$('#highlight_modes').value,
      premier_clip_limit:$('#limit_premier').valueAsNumber,
      competitive_clip_limit:$('#limit_competitive').valueAsNumber,
      deathmatch_clip_limit:$('#limit_deathmatch').valueAsNumber,
      highlight_window:$('#highlight_window').value,
      highlight_before:custom || before.value && before.checkValidity() ? before.valueAsNumber : savedSettings?.engine.highlight_before ?? 2,
      highlight_after:custom || after.value && after.checkValidity() ? after.valueAsNumber : savedSettings?.engine.highlight_after ?? 1,
      cs2_cfg_dir:$('#cs2_cfg_dir').value.trim()},
    recording:{backend, preset:$('#rec_preset').value,
      window_only:$('#rec_window').checked,
      prioritize_game_fps:$('#rec_performance').checked,
      audio_source:$('#audio_source').value,
      compact_video:$('#rec_compact').checked,
      clip_seconds:backend === 'obs' && (!clip.value || !clip.checkValidity()) ? savedSettings?.recording.clip_seconds : clip.valueAsNumber,
      only_when_game_running:$('#rec_gate').checked},
    polish:{enabled:$('#polish_en').checked},
    obs:{replay_dir:$('#obs_replay_dir').value.trim(), password:$('#obs_password').value,
      port:backend === 'builtin' && (!port.value || !port.checkValidity()) ? savedSettings?.obs.port : port.valueAsNumber},
    uploads:{
      automatic:$('#automatic_share').checked,
      telegram:{enabled:$('#tg_en').checked, bot_token:$('#tg_token').value.trim(), chat_id:$('#tg_chat').value.trim()},
      discord:{enabled:$('#dc_en').checked, webhook_url:$('#dc_url').value.trim()},
      youtube:{enabled:$('#yt_en').checked, client_secrets:$('#yt_secrets').value.trim(), privacy:$('#yt_privacy').value}
    }
  };
}
function hasChanges() {
  return Boolean(savedSettings) && (missingReplayShortcut() ||
    JSON.stringify(readSettings()) !== JSON.stringify(savedSettings));
}
function missingReplayShortcut() {
  return $('#enableReplayHotkey').checked && !$('#replay_hotkey').value;
}
function renderSettings(status, type) {
  const obs = $('#rec_backend').value === 'obs';
  const replayShortcutEnabled = $('#enableReplayHotkey').checked;
  const replayShortcutMissing = missingReplayShortcut();
  $('#replay_hotkey').disabled = !replayShortcutEnabled;
  $('#clearHotkey').hidden = !replayShortcutEnabled || !$('#replay_hotkey').value;
  updateConnectButton();
  $('#obsClipsFolder').hidden = !obs || Boolean($('#clips_dir').value.trim());
  const gpuOnly = $('#rec_preset').value === 'gpu_only';
  const light = $('#rec_preset').value === 'light';
  const prioritize = ($('#rec_performance').checked || gpuOnly || light) && !obs;
  $('#builtinFields').hidden = obs;
  $('#obsFields').hidden = !obs;
  const windowOnly = !obs && $('#rec_window').checked;
  $('#captureBtn').hidden = obs || windowOnly;
  $('#rec_gate').disabled = windowOnly;
  const audioSource = $('#audio_source');
  const desktopAudio = audioSource.querySelector('option[value="desktop"]');
  desktopAudio.disabled = windowOnly;
  desktopAudio.textContent = windowOnly ? 'Desktop audio (paused)' : 'Desktop audio';
  $('#audioSourceHelp').textContent = audioSource.value === 'off'
    ? (windowOnly ? 'Off saves clips without sound. Choose CS2 only, or turn off window capture to use Desktop audio.' :
      'Off saves clips without sound. Choose CS2 only or Desktop audio to record sound.')
    : windowOnly
      ? 'Window capture supports CS2-only audio on Windows 11. Desktop audio resumes when window capture is off.'
      : 'CS2 only captures the game on Windows 11. Desktop audio captures the default playback device.';
  $('#audioControls').hidden = obs || audioSource.value === 'off' || (windowOnly && audioSource.value === 'desktop');
  if (!audioMeterVisible() || audioTimer === undefined) refreshAudio();
  $('#qualityHint').textContent = light ? 'Caps capture at 540p and 24 FPS and skips highlight effects.' :
    gpuOnly ? 'Uses native resolution and requires direct GPU capture.' :
    prioritize ? 'Direct GPU capture uses desktop resolution and runs at up to 30 FPS.' : '';
  const replayHelp = obs ? 'Start Replay Buffer in OBS before testing a CS2 replay.' :
    'Check your replay shortcut, video, and game audio.';
  $('#testHelp').textContent = firstRun ? 'Finish setup to test a CS2 replay. You can play a sample now.' :
    replayHelp + ' The sample checks playback only.';
  $('#checkReplay').hidden = firstRun;
  $('#polish_en').disabled = prioritize;
  $('#effectsHint').textContent = prioritize ? 'Turn off Prioritize game FPS to enable intros and fades.' : '';
  const highlightMode = $('#highlight_modes').value;
  const modeOverrides = [];
  for (const mode of ['premier', 'competitive', 'deathmatch']) {
    const limit = $('#limit_' + mode).valueAsNumber;
    const excluded = mode === 'deathmatch' && highlightMode !== 'all';
    if (Number.isInteger(limit) && limit >= 0 && limit <= 20) {
      modeOverrides.push(mode[0].toUpperCase() + mode.slice(1) + (limit ? ' (' + limit + '/match)' : ' (off)'));
    }
    const summary = highlightMode === 'off' ? 'Automatic highlights are off.' :
      !Number.isInteger(limit) || limit < -1 || limit > 20 ? 'Enter a whole number from −1 to 20.' :
      limit === 0 || (limit === -1 && excluded) ? 'Skipped.' :
      limit === -1 ? 'Enabled · no match limit.' :
      'Keep up to ' + limit + (limit === 1 ? ' highlight' : ' highlights') + ' per match.';
    const text = $('#limit_' + mode + '_summary');
    if (text.textContent !== summary) text.textContent = summary;
  }
  const limitsHint = $('#modeLimitsHint');
  limitsHint.hidden = highlightMode === 'off' || !modeOverrides.length;
  limitsHint.textContent = limitsHint.hidden ? '' : 'Custom limits: ' + modeOverrides.join(', ');
  const highlightWindow = $('#highlight_window').value;
  $('#highlightCustom').hidden = highlightWindow !== 'custom';
  const padding = {standard:'2 seconds before and 1 after.', competitive:'1 second before and 0.75 after.', custom:''};
  $('#highlightWindowHelp').textContent = [padding[highlightWindow],
    obs ? '' : 'Built-in clips can include extra footage at segment boundaries.'].filter(Boolean).join(' ');
  let enabledTargets = 0;
  let readyTargets = 0;
  for (const [target, fields] of [['tg', ['tg_token', 'tg_chat']], ['dc', ['dc_url']], ['yt', ['yt_secrets']]]) {
    const enabled = $('#' + target + '_en').checked;
    const ready = enabled && fields.every(id => $('#' + id).value.trim());
    if (enabled) enabledTargets++;
    if (ready) readyTargets++;
    const status = $('#' + target + '_summary');
    const summary = enabled ? (ready ? '· Configured' : '· Details needed') : '· Off';
    if (status.textContent !== summary) status.textContent = summary;
  }
  const sharing = $('#sharingSummary');
  $('#automaticShareRow').hidden = !enabledTargets;
  const sharingText = !enabledTargets ? 'Clips stay on this PC. Enable a destination to send clips from RoundLatch.' :
    !readyTargets ? 'Add the missing details to start sharing.' :
    [$('#automatic_share').checked ? 'New highlights can be sent automatically.' :
      'Clips are sent only when you choose Share.', readyTargets < enabledTargets ?
      'Some destinations still need details.' : ''].filter(Boolean).join(' ');
  if (sharing.textContent !== sharingText) sharing.textContent = sharingText;
  if (!savedSettings) return;
  const dirty = hasChanges();
  $('#settingsActions').hidden = firstRun
    ? savedSettings && $('#finishBtn').hidden && type !== 'err'
    : !dirty && status === undefined;
  $('#finishBtn').disabled = settingsBusy || replayShortcutMissing || (!firstRun && !dirty);
  $('#discardBtn').hidden = !dirty;
  $('#discardBtn').disabled = settingsBusy;
  if (status !== undefined) message('#saveOut', status, type);
  else if (replayShortcutMissing) message('#saveOut', 'Choose a shortcut in Recording or turn it off.', 'err');
  else if (dirty) message('#saveOut', 'Unsaved changes');
  else message('#saveOut', firstRun ? (connectionReady() ? 'Continue through the setup steps.' :
    'Connect CS2 to enable automatic round highlights.') : '');
}
function showInvalidSetting(input, detail) {
  const section = input.closest('[data-settings-panel]').id;
  history.replaceState(null, '', '#' + section);
  showSettingsSection(section);
  revealSetting(input);
  message('#saveOut', detail, 'err');
  return false;
}
async function save() {
  if (!savedSettings) {
    message('#saveOut', 'Load settings before saving changes.', 'err');
    return false;
  }
  if (missingReplayShortcut()) {
    return showInvalidSetting($('#replay_hotkey'), 'Choose a shortcut or turn manual replay shortcuts off.');
  }
  const snapshot = readSettings();
  const obs = snapshot.recording.backend === 'obs';
  const budget = $('#clipBudget');
  if (!budget.checkValidity() || !Number.isInteger(snapshot.storage.budget_gib)) {
    return showInvalidSetting(budget, 'Enter a whole-number storage budget between 0 and 4096 GiB.');
  }
  const required = [obs ? '#obs_port' : '#rec_clip', '#debounce', '#minkills',
    '#limit_premier', '#limit_competitive', '#limit_deathmatch'];
  if (snapshot.engine.highlight_window === 'custom') required.push('#highlight_before', '#highlight_after');
  for (const field of required) {
    const input = $(field);
    if (!input.value || !input.checkValidity()) {
      const label = input.labels[0].childNodes[0].textContent.trim().toLowerCase();
      return showInvalidSetting(input, 'Check ' + label + ' (' + input.min + '–' + input.max + ').');
    }
  }
  const patch = {};
  for (const [group, values] of Object.entries(snapshot)) {
    if (JSON.stringify(values) !== JSON.stringify(savedSettings[group])) patch[group] = values;
  }
  if (!Object.keys(patch).length) return true;
  const r = await api('/api/config', jsonPost(patch));
  if (!r.ok) {
    message('#saveOut', r.error || 'Could not save settings.', 'err');
    toast(r.error || 'Could not save settings.');
  } else {
    savedSettings = snapshot;
    renderSettings();
    if (!hasChanges() && !firstRun) toast('Settings saved.');
    if (patch.storage) refreshClipBudget();
    setTimeout(refreshShortcutStatus, 600);
  }
  return r.ok;
}
function runSettings(button, label, action) {
  if (settingsBusy) { toast('A settings action is still running.'); return; }
  settingsBusy = true;
  return busy(button, label, action).finally(() => {
    settingsBusy = false;
    $('#finishBtn').disabled = !savedSettings || missingReplayShortcut() ||
      (!firstRun && !hasChanges());
    $('#discardBtn').disabled = false;
  });
}
document.querySelector('.settings-layout').addEventListener('input', () => renderSettings());
async function refreshShortcutStatus() {
  if (!savedSettings || $('#replay_hotkey').value !== savedSettings.hotkeys.replay) return;
  const state = await api('/api/status');
  const text = {active:'Shortcut active', unavailable:'Windows could not register this shortcut. Try another.'};
  if ($('#replay_hotkey').value === savedSettings.hotkeys.replay) {
    message('#hotkeyStatus', text[state.replay_hotkey] || '', state.replay_hotkey === 'unavailable' ? 'err' : '');
  }
}
$('#enableReplayHotkey').onchange = () => {
  const input = $('#replay_hotkey');
  message('#hotkeyStatus', $('#enableReplayHotkey').checked
    ? (input.value ? 'Shortcut will be enabled when you save.' : 'Press a shortcut now to turn manual replay on.')
    : (input.value ? 'Shortcut will turn off when you save.' : 'Manual replay shortcut is off.'));
  renderSettings();
  if ($('#enableReplayHotkey').checked && !input.value) input.focus();
};
$('#replay_hotkey').onkeydown = event => {
  const key = /^Digit([0-9])$/.exec(event.code)?.[1] || event.key.toUpperCase();
  if (key === 'TAB' || key === 'ESCAPE') return;
  event.preventDefault();
  if (['CONTROL', 'ALT', 'SHIFT', 'META'].includes(key)) return;
  if (event.metaKey || !(event.ctrlKey || event.altKey) || !/^(?:[A-Z0-9]|F(?:[1-9]|1[01]))$/.test(key)) {
    message('#hotkeyStatus', 'Use Ctrl or Alt with a letter, number, or F1–F11.', 'err');
    return;
  }
  const keys = [event.ctrlKey && 'Ctrl', event.altKey && 'Alt', event.shiftKey && 'Shift', key];
  $('#replay_hotkey').value = keys.filter(Boolean).join('+');
  message('#hotkeyStatus', '');
  renderSettings();
};
$('#clearHotkey').onclick = () => {
  $('#replay_hotkey').value = '';
  $('#enableReplayHotkey').checked = false;
  message('#hotkeyStatus', 'Manual replay shortcut is off.');
  renderSettings();
};
const clipFolderPickers = [['#browseClips', '#clips_dir'], ['#browseOldClipFolder', '#oldClipFolder'],
  ['#browseNewClipFolder', '#newClipFolder']];
function enableFolderPicker() {
  for (const [button] of clipFolderPickers) {
    $(button).hidden = !window.pywebview?.api?.choose_clips_folder;
  }
  $('#chooseBackupOutput').hidden = $('#chooseBackupInput').hidden = !window.pywebview?.api?.choose_library_backup;
}
let audioPreviewUrl, audioTimer, settingsBackgrounded = false, audioRequestPending = false;
window.__roundLatchVisible = visible => {
  settingsBackgrounded = !visible;
  refreshAudio();
};
document.addEventListener('visibilitychange', refreshAudio);
function clearAudioPreview() {
  const player = $('#audioPreviewPlayer');
  player.pause();
  player.removeAttribute('src');
  player.hidden = true;
  $('#audioPreviewStatus').textContent = '';
  if (audioPreviewUrl) URL.revokeObjectURL(audioPreviewUrl);
  audioPreviewUrl = undefined;
}
function audioMeterVisible() {
  return !document.hidden && !settingsBackgrounded && !$('#recording').hidden && !$('#audioControls').hidden;
}
async function refreshAudio() {
  clearTimeout(audioTimer);
  audioTimer = undefined;
  if (!audioMeterVisible()) return;
  if (audioRequestPending) return;
  audioRequestPending = true;
  let result;
  try {
    result = await api('/api/audio-status', {}, 3000);
  } finally {
    audioRequestPending = false;
  }
  if (!audioMeterVisible()) return;
  const delay = result.error ? 3000 : result.state === 'capturing' ? 500 : 2000;
  audioTimer = setTimeout(refreshAudio, delay);
  if (result.error) {
    $('#audioMeter').value = 0;
    $('#audioStatus').textContent = 'Audio meter unavailable. Reconnecting…';
    return;
  }
  const matching = result.source === $('#audio_source').value;
  $('#audioMeter').value = matching ? result.level : 0;
  const text = !matching ? 'Save this audio source to see its live level. You can preview it now.' :
    result.warning || (result.state === 'capturing' ? 'Listening to the selected audio source.' :
    'The live meter starts with the recorder. Use the preview to check sound now.');
  if ($('#audioStatus').textContent !== text) $('#audioStatus').textContent = text;
}
$('#audio_source').onchange = () => { clearAudioPreview(); refreshAudio(); };
$('#previewAudio').onclick = () => busy($('#previewAudio'), 'Recording three seconds…', async () => {
  clearAudioPreview();
  const source = $('#audio_source').value;
  $('#audioPreviewStatus').textContent = 'Play sound in the selected source now.';
  try {
    const response = await apiFetch('/api/audio-preview', jsonPost({source}), 16000);
    if (!response.ok) {
      const failure = await response.json();
      $('#audioPreviewStatus').textContent = failure.error || 'Could not record an audio preview.';
      return;
    }
    const sound = await response.blob();
    if (source !== $('#audio_source').value) return;
    audioPreviewUrl = URL.createObjectURL(sound);
    const player = $('#audioPreviewPlayer');
    player.src = audioPreviewUrl;
    player.hidden = false;
    $('#audioPreviewStatus').textContent = 'Play the preview to check the sound.';
  } catch {
    $('#audioPreviewStatus').textContent = 'Could not record an audio preview.';
  }
});
let budgetRequest = 0;
async function refreshClipBudget() {
  const request = ++budgetRequest;
  $('#refreshBudget').disabled = true;
  message('#budgetUsage', 'Checking storage usage…');
  const data = await api('/api/clip-storage');
  if (request !== budgetRequest) return;
  $('#refreshBudget').disabled = false;
  if (data.error || !Number.isFinite(data.used_bytes) || !Number.isFinite(data.budget_bytes)) {
    message('#budgetUsage', data.error || 'Could not check storage usage.', 'err');
    return;
  }
  const formatBytes = bytes => {
    const [scale, unit] = bytes >= 1024 ** 3 ? [1024 ** 3, 'GiB'] :
      bytes >= 1024 ** 2 ? [1024 ** 2, 'MiB'] : bytes >= 1024 ? [1024, 'KiB'] : [1, 'B'];
    return (bytes / scale).toLocaleString([], {maximumFractionDigits:2}) + ' ' + unit;
  };
  const budget = data.budget_bytes ? ' of ' + formatBytes(data.budget_bytes) : ' · no limit set';
  const full = data.budget_bytes > 0 && data.used_bytes >= data.budget_bytes;
  const usage = formatBytes(data.used_bytes) + ' used' + budget;
  message('#budgetUsage', full ? usage + '. Clip storage is full. Free up space or raise the limit to save new clips.' : usage,
    full ? 'err' : '');
}
$('#refreshBudget').onclick = refreshClipBudget;
$('#reconnectForm').onsubmit = event => {
  event.preventDefault();
  return busy($('#reconnectClips'), 'Checking…', async () => {
    $('#returnAfterReconnect').hidden = true;
    message('#reconnectStatus', '');
    const result = await api('/api/clip-storage/relink',
      jsonPost({old:$('#oldClipFolder').value.trim(), new:$('#newClipFolder').value.trim()}));
    message('#reconnectStatus', result.error ||
      (result.count ? 'Reconnected ' + result.count + (result.count === 1 ? ' clip.' : ' clips.') : 'No matching clips found.'),
      result.error ? 'err' : result.count ? 'ok' : '');
    $('#returnAfterReconnect').hidden = !result.count || firstRun;
    if (result.ok) refreshClipBudget();
  });
};
for (const [id, create] of [['chooseBackupOutput', true], ['chooseBackupInput', false]]) {
  $('#' + id).onclick = () => busy($('#' + id), '', async () => {
    const path = await window.pywebview.api.choose_library_backup(create);
    if (path) $('#backupPath').value = path;
  });
}
for (const [id, action] of [['createBackup', 'create'], ['restoreBackup', 'restore']]) {
  $('#' + id).onclick = () => busy($('#' + id), action === 'create' ? 'Backing up…' : 'Restoring…', async () => {
    const other = $(action === 'create' ? '#restoreBackup' : '#createBackup');
    other.disabled = true;
    message('#backupStatus', action === 'create' ? 'Writing the ZIP backup…' : 'Reading the ZIP backup…');
    let result;
    try {
      result = await api('/api/library-backup',
        jsonPost({action, path:$('#backupPath').value.trim(), videos:$('#backupVideos').checked,
          folder:$('#restoreFolder').value.trim()}), 900000);
    } finally {
      other.disabled = false;
    }
    if (!result.ok) { message('#backupStatus', result.error || 'Could not complete the backup action.', 'err'); return; }
    const count = result.clips + (result.clips === 1 ? ' clip' : ' clips');
    message('#backupStatus', (action === 'create' ? 'Backed up ' : 'Restored ') + count +
      ' · ' + result.videos + (result.videos === 1 ? ' video' : ' videos') +
      (result.missing ? ' · ' + result.missing + (result.missing === 1 ? ' missing video' : ' missing videos') : ''), 'ok');
    if (action === 'restore') refreshClipBudget();
  });
}
window.addEventListener('pywebviewready', enableFolderPicker);
enableFolderPicker();
for (const [button, input] of clipFolderPickers) {
  $(button).onclick = () => runSettings($(button), 'Choosing…', async () => {
    const chosen = await window.pywebview.api.choose_clips_folder();
    if (chosen) {
      $(input).value = chosen;
      $(input).dispatchEvent(new Event('input', {bubbles:true}));
    }
  });
}
$('#retrySettings').onclick = () => runSettings($('#retrySettings'), 'Loading…', loadExisting);
$('#discardBtn').onclick = () => runSettings($('#discardBtn'), 'Restoring…', async () => {
  if (!await loadExisting()) return;
  renderSettings();
  toast('Changes discarded.');
  const heading = document.querySelector('[data-settings-panel]:not([hidden]) h2');
  if (heading) { heading.tabIndex = -1; heading.focus(); }
});
const returnTab = new URLSearchParams(location.search).get('from');
const returnTitles = {matches:'Matches', collections:'Collections', favorites:'Favorites', logs:'Activity'};
if (Object.hasOwn(returnTitles, returnTab)) {
  $('#backToLibrary').href = '/#' + returnTab;
  $('#backToLibrary').textContent = 'Back to ' + returnTitles[returnTab];
}
$('#returnAfterReconnect').href = $('#backToLibrary').href;
$('#returnAfterReconnect').textContent = $('#backToLibrary').textContent.replace(/^Back/, 'Return');
for (const link of [$('#backToLibrary'), $('#reviewDeleted'), $('#returnAfterReconnect'),
  ...document.querySelectorAll('#settingsMainNav a:not([aria-current=page])')]) {
  link.onclick = event => {
    if (!(hasChanges() || settingsBusy)) return;
    if (!confirm('Leave settings? Any unsaved changes will be lost.')) event.preventDefault();
    else allowSettingsLeave = true;
  };
}
window.addEventListener('beforeunload', event => {
  if (allowSettingsLeave || !(hasChanges() || settingsBusy)) return;
  event.preventDefault();
  event.returnValue = '';
});
$('#scanBtn').onclick = () => runSettings($('#scanBtn'), 'Scanning…', detect);
$('#connectBtn').onclick = () => runSettings($('#connectBtn'), 'Connecting…', async () => {
  message('#gsiOut', '');
  const path = $('#cs2_cfg_dir').value.trim();
  const r = await api('/api/install-gsi', jsonPost({cs2_cfg_dir: path}));
  if (!r.ok) { message('#gsiOut', r.error || 'Could not install the CS2 integration.', 'err'); return; }
  if (path && savedSettings) {
    savedSettings.engine.cs2_cfg_dir = path;
    renderSettings();
  }
  message('#gsiOut', r.restart_required
    ? 'CS2 connection file installed. If CS2 is open, close it completely and launch it again before expecting automatic highlights.'
    : 'CS2 connection file is ready.', r.restart_required ? 'err' : 'ok');
  await detect();
});
function testClip(button, capture) {
  return runSettings(button, capture ? 'Recording…' : 'Building sample…', async () => {
    if (!savedSettings) { message('#testOut', 'Reload this page to load your settings.', 'err'); return; }
    if (hasChanges() && (!confirm('Save these settings and run the test?') || !(await save()) || hasChanges())) return;
    const video = $('#testVideo');
    video.pause();
    message('#testOut', capture ? 'Recording five seconds of your screen…' : 'Creating a sample with a test pattern and tone…');
    const r = await api(capture ? '/api/capture-test' : '/api/test-clip', {method:'POST'}, 100000);
    if (!r.ok || !r.clip_id) {
      const detail = r.detail || r.error || 'Could not create the clip.';
      message('#testOut', detail + (video.hidden ? '' : ' You can still play the previous test below.'), 'err');
      return;
    }
    video.src = '/clip/' + encodeURIComponent(r.clip_id) + '/video';
    video.hidden = false;
    const success = capture ? 'Screen test saved. Play it to check the image.' : 'Sample saved. Play it to check the test pattern and tone.';
    message('#testOut', r.warning || success, r.warning ? 'err' : 'ok');
  });
}
$('#captureBtn').onclick = () => testClip($('#captureBtn'), true);
$('#checkReplay').onclick = () => runSettings($('#checkReplay'), 'Starting…', async () => {
  if (!savedSettings) {
    message('#testOut', 'Load settings before starting the replay check.', 'err');
    return;
  }
  if (firstRun) {
    message('#testOut', 'Finish setup to start the live replay check.');
    return;
  }
  if (!(await save())) return;
  if (hasChanges()) {
    message('#testOut', 'Settings changed while saving. Start the replay check again to use the latest changes.', 'err');
    return;
  }
  const result = await api('/api/verify-replay', jsonPost({action:'start'}));
  if (!result.ok) {
    message('#testOut', result.error || 'Could not start the replay check.', 'err');
  } else if (hasChanges()) {
    message('#testOut', 'Replay check is ready. Save any edits you want to keep, then return to the library.', 'ok');
  } else {
    location.assign('/');
  }
});
$('#previewBtn').onclick = () => testClip($('#previewBtn'), false);
$('#testVideo').onerror = () => message('#testOut', 'The test was saved but video playback failed.', 'err');
$('#finishBtn').onclick = () => runSettings($('#finishBtn'), 'Saving…', async () => {
  if (firstRun && !connectionReady()) {
    showSettingsSection('connection');
    message('#saveOut', 'Connect CS2 before starting RoundLatch.', 'err');
    return;
  }
  if (!(await save()) || !firstRun || hasChanges()) return;
  const r = await api('/api/finish-setup', {method:'POST'});
  if (!r.ok) { message('#saveOut', r.error || 'Could not finish setup.', 'err'); return; }
  if (r.warning || r.restart_required) sessionStorage.setItem('aegisSetupMessage',
    r.warning || 'CS2 integration installed. Restart CS2 if it was already open.');
  location.href = '/';
});
showSettingsSection(location.hash.slice(1));
loadExisting().then(detect);
</script></body></html>"""

_API_JS = r"""
let toastTimer;
function toast(text) {
  const el = document.querySelector('#toast');
  el.textContent = text;
  el.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('show'), 4200);
}
const jsonPost = body => ({method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)});
function apiFetch(url, options, timeout) {
  const headers = new Headers(options?.headers);
  headers.set('X-Aegis-Session', '%SESSION%');
  return fetch(url, {...options, headers, signal:AbortSignal.timeout(timeout)});
}
async function api(url, options, timeout = 15000) {
  try {
    const res = await apiFetch(url, options, timeout);
    const payload = await res.json().catch(() => ({}));
    if (!res.ok) return {...payload, ok:false, error:payload.error || payload.detail || 'Request failed (' + res.status + ').'};
    return payload;
  } catch (error) {
    return {ok:false, error:error.name === 'TimeoutError' ? 'RoundLatch took too long to respond.' : 'Could not connect to RoundLatch. Check that the app is running.'};
  }
}
async function busy(button, label, action) {
  if (button.getAttribute('aria-busy') === 'true') return;
  const text = button.textContent;
  button.disabled = true;
  button.setAttribute('aria-busy', 'true');
  if (label) button.textContent = label;
  try {
    return await action();
  } catch (error) {
    console.error(error);
    toast('Something went wrong. Check Activity for details.');
  } finally {
    if (label) button.textContent = text;
    button.disabled = false;
    button.removeAttribute('aria-busy');
  }
}
"""

_EXIT_DIALOG = r"""
<dialog class="dialog exit-dialog" id=exitDialog aria-labelledby=exitTitle>
  <h3 id=exitTitle>Close RoundLatch?</h3>
  <p>Run RoundLatch in the background to keep saving highlights while you play.</p>
  <div class=dialog-actions>
    <button class=primary id=bgBtn>Run in background</button>
    <button class=ghost id=quitBtn>Quit</button>
    <button class=ghost id=exitCancel>Cancel</button>
  </div>
</dialog>
<script>
{
  const dialog = document.querySelector('#exitDialog');
  const background = document.querySelector('#bgBtn');
  const cancel = document.querySelector('#exitCancel');
  const quit = document.querySelector('#quitBtn');
  let previous;
  function closeChoice() {
    if (dialog.open) dialog.close();
  }
  dialog.addEventListener('close', () => {
    if (previous?.isConnected) previous.focus();
  });
  window.__exitChoice = (trayAvailable = true) => {
    previous = document.activeElement;
    background.hidden = !trayAvailable;
    dialog.showModal();
    (trayAvailable ? background : cancel).focus();
    return true;
  };
  dialog.addEventListener('click', e => { if (e.target === dialog) closeChoice(); });
  cancel.onclick = closeChoice;
  background.onclick = () => {
    closeChoice();
    window.__roundLatchVisible?.(false);
    window.pywebview?.api?.background();
  };
  quit.onclick = () => {
    quit.disabled = true;
    quit.textContent = 'Quitting…';
    window.pywebview?.api?.quit();
  };
}
</script>
"""

def _shared(page: str) -> str:
    return (page.replace("%CSS%", _BASE_CSS).replace("%API_JS%", _API_JS)
            .replace("%EXIT_DIALOG%", _EXIT_DIALOG).replace("%BRAND_LOGO%", logo_svg()))


DASHBOARD_HTML = _shared(DASHBOARD_HTML)
SETUP_HTML = _shared(SETUP_HTML)
for _name, _path in {
    "FILM": '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="m10 9 5 3-5 3z"/>',
    "STAR": '<path d="m12 3 2.8 5.7 6.2.9-4.5 4.4 1 6.2-5.5-3-5.5 3 1-6.2L3 9.6l6.2-.9z"/>',
    "ACTIVITY": '<path d="M3 12h4l3-7 4 14 3-7h4"/>',
    "SETTINGS": '<path d="M4 7h16M4 17h16"/><circle cx="9" cy="7" r="2.5" fill="#14171c"/><circle cx="15" cy="17" r="2.5" fill="#14171c"/>',
    "SEARCH": '<circle cx="10.5" cy="10.5" r="5.5"/><path d="m15 15 4 4"/>',
}.items():
    _icon = f'<svg class=ico viewBox="0 0 24 24" aria-hidden=true>{_path}</svg>'
    DASHBOARD_HTML = DASHBOARD_HTML.replace(f"%{_name}_ICON%", _icon)
    SETUP_HTML = SETUP_HTML.replace(f"%{_name}_ICON%", _icon)
