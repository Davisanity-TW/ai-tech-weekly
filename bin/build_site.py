#!/usr/bin/env python3
"""Build a dependency-free static AI weekly digest site."""
from pathlib import Path
from html import escape
import re

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
SITE = ROOT / "site"

CSS = """
:root{--bg:#f6f8fb;--panel:#fff;--ink:#172033;--muted:#667085;--line:#e5e9f0;--accent:#635bff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.75 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
.layout{display:grid;grid-template-columns:280px minmax(0,1fr);min-height:100vh}.sidebar{background:#111827;color:#dbe4f0;padding:28px 20px;position:sticky;top:0;height:100vh;overflow:auto}.brand{font-size:22px;font-weight:800;color:#fff;margin-bottom:26px}.brand small{display:block;color:#9aa7b8;font-size:12px;font-weight:500;margin-top:2px}.year{font-weight:800;color:#fff;margin:22px 0 6px}.nav a{display:block;color:#aebbd0;text-decoration:none;padding:5px 0;font-size:14px}.nav a:hover,.nav a.active{color:#fff}.main{max-width:1000px;width:100%;padding:56px clamp(24px,6vw,88px)}.eyebrow{color:var(--accent);font-weight:800;letter-spacing:.08em;text-transform:uppercase;font-size:12px}.hero h1{font-size:clamp(32px,5vw,58px);line-height:1.1;margin:10px 0 18px}.hero p{color:var(--muted);font-size:18px;max-width:700px}.card{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:28px;margin-top:30px;box-shadow:0 10px 35px #1d2a4a0b}.card h2{margin-top:0}.meta{color:var(--muted);font-size:14px}.content h1{font-size:32px;line-height:1.25}.content h2{font-size:23px;border-bottom:1px solid var(--line);padding-bottom:7px;margin-top:34px}.content h3{font-size:18px}.content a{color:var(--accent)}.content blockquote{border-left:4px solid var(--accent);margin-left:0;padding-left:18px;color:var(--muted)}.content code{background:#eef1f7;padding:2px 5px;border-radius:4px}.content pre{overflow:auto;background:#111827;color:#e5e7eb;padding:16px;border-radius:10px}.source{background:#f3f5ff;border-left:4px solid var(--accent);padding:12px 15px;margin:15px 0}.empty{color:var(--muted)}@media(max-width:760px){.layout{display:block}.sidebar{position:relative;height:auto}.main{padding:34px 20px}}
"""

def inline(text):
    text = escape(text, quote=False)
    text = re.sub(r'\[([^]]+)\]\((https?://[^)]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', text)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
    return text

def markdown(md):
    out=[]; in_code=False
    for raw in md.splitlines():
        line=raw.rstrip()
        if line.startswith('```'):
            out.append('</pre>' if in_code else '<pre>'); in_code=not in_code; continue
        if in_code: out.append(escape(line)); continue
        if not line: continue
        m=re.match(r'^(#{1,3})\s+(.*)$',line)
        if m: out.append(f'<h{len(m.group(1))}>{inline(m.group(2))}</h{len(m.group(1))}>'); continue
        if line.startswith('> '): out.append(f'<blockquote>{inline(line[2:])}</blockquote>'); continue
        if re.match(r'^[-*]\s+',line):
            item = re.sub(r'^[-*]\s+', '', line)
            out.append(f'<li>{inline(item)}</li>'); continue
        if re.match(r'^\d+\.\s+',line): out.append(f'<p><strong>{inline(line.split(".",1)[0])}.</strong>{inline(line.split(".",1)[1])}</p>'); continue
        out.append(f'<p>{inline(line)}</p>')
    return '\n'.join(out)

def reports():
    rows=[]
    for p in sorted(REPORTS.glob('*/*.md'), reverse=True):
        text=p.read_text(encoding='utf-8')
        title=re.search(r'^#\s+(.+)$',text,re.M)
        date=re.search(r'(20\d{2}-\d{2}-\d{2})',text)
        label=date.group(1) if date else p.stem
        rows.append((p,label,title.group(1) if title else 'AI 技術週報'))
    return rows

def page(title, body, nav):
    return f'''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}｜AI 技術週報</title><style>{CSS}</style></head><body><div class="layout"><aside class="sidebar"><div class="brand"><a href="index.html" style="color:#fff;text-decoration:none">AI 技術週報</a><small>AI Engineering & Research</small></div><nav class="nav">{nav}</nav></aside><main class="main">{body}</main></div></body></html>'''

def main():
    SITE.mkdir(exist_ok=True)
    rs=reports(); grouped={}
    for p,label,title in rs: grouped.setdefault(p.parent.name,[]).append((p,label,title))
    nav=''.join(f'<div class="year">{y}</div>'+''.join(f'<a href="{p.stem}.html">{label[5:7]}月{label[8:10]}日週｜{escape(title)}</a>' for p,label,title in items) for y,items in sorted(grouped.items(),reverse=True))
    if not nav: nav='<p class="empty">尚無週報</p>'
    links=''.join(f'<div class="card"><p class="meta">{label}</p><h2><a href="{p.stem}.html">{escape(title)}</a></h2><p>查看本週 AI 軟體開發、技術發表、研究與作者文章整理。</p></div>' for p,label,title in rs)
    body='<section class="hero"><div class="eyebrow">Weekly AI Digest</div><h1>AI 技術週報</h1><p>每週追蹤 AI 軟體開發、新技術發表、工程文章、研究論文與 AI 領域作者的新內容。</p></section>'+ (links or '<div class="card empty">第一期週報將於本週五發布。</div>')
    (SITE/'index.html').write_text(page('首頁',body,nav),encoding='utf-8')
    for p,label,title in rs:
        body=f'<div class="eyebrow">WEEKLY DIGEST</div><section class="content"><div class="card"><p class="meta">{label}</p>{markdown(p.read_text(encoding="utf-8"))}</div></section>'
        (SITE/f'{p.stem}.html').write_text(page(title,body,nav),encoding='utf-8')

if __name__ == '__main__': main()
