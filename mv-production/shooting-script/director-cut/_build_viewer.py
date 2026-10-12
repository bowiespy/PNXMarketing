#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 director-cut/ 的 SEQ01–08 白話導演稿 + 六格分鏡 SVG 串成一頁自帶樣式的 HTML 檢視器。
用法：python3 _build_viewer.py   →  產出 index.html（同目錄，雙擊即可開、離線可看）。
"""
import os, re, glob
import markdown

HERE = os.path.dirname(os.path.abspath(__file__))

SEQS = [
    ("01", "火種",        "0–16s",    "開場"),
    ("02", "留下來的人",   "16–30s",   "Verse 1a"),
    ("03", "沒人看好",     "30–44s",   "Verse 1b"),
    ("04", "不停前進·蛻變", "44–75s",   "Chorus 1 ★"),
    ("05", "建立",        "75–106s",  "Verse 2"),
    ("06", "家·傳承",      "106–117s", "Bridge"),
    ("07", "遍佈全馬·燈海", "117–145s", "Chorus 2 ★"),
    ("08", "願景·北極星",  "145–153s", "Outro"),
]

def find(patterns):
    for p in patterns:
        hits = glob.glob(os.path.join(HERE, p))
        if hits:
            return hits[0]
    return None

def md_to_html(md_text):
    # 讓 <details> 內的 markdown（清單/表格）也被處理
    md_text = md_text.replace("<details>", '<details markdown="1">')
    return markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "attr_list", "md_in_html", "sane_lists"],
    )

def main():
    sections = []
    toc = []
    for num, name, sec, part in SEQS:
        md_path = find([f"SEQ{num}_*_DIRECTOR.md"])
        if not md_path:
            print(f"  ! 找不到 SEQ{num} 的 DIRECTOR.md，跳過")
            continue
        with open(md_path, encoding="utf-8") as f:
            body_html = md_to_html(f.read())

        svg_path = find([f"SEQ{num}_*_storyboard.svg"])
        svg_inline = ""
        if svg_path:
            with open(svg_path, encoding="utf-8") as f:
                svg_inline = f.read()
            svg_block = f'<div class="board">{svg_inline}</div>'
        else:
            svg_block = '<div class="board board--todo">（這一段的分鏡圖還沒畫）</div>'

        anchor = f"seq{num}"
        toc.append(f'<a href="#{anchor}"><b>{num}</b><span>{name}</span><em>{sec}</em></a>')
        sections.append(f'''
<section id="{anchor}" class="seq">
  <div class="seq-tag">第 {int(num)} 環節 · {part} · {sec}</div>
  {svg_block}
  <article class="script">{body_html}</article>
</section>''')

    html = TEMPLATE.format(toc="\n".join(toc), body="\n".join(sections))
    out = os.path.join(HERE, "index.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✓ 產出 {out}（{len(sections)} 段）")

TEMPLATE = """<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PropNex《Sharpen the Wing》MV · 導演講戲稿（白話版）</title>
<style>
  :root {{
    --navy:#0A2540; --bg:#0b1622; --bg2:#0e1d2d; --card:#0f2032;
    --blue:#0070E0; --sky:#00AEEF; --amber:#E9A23B; --gold:#FFF4D6;
    --ink:#e6eef6; --mut:#8aa0b4; --line:#1b2f44;
  }}
  * {{ box-sizing:border-box; }}
  html {{ scroll-behavior:smooth; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
    font-family:-apple-system,"Segoe UI",Roboto,"PingFang TC","Microsoft JhengHei",sans-serif;
    line-height:1.85; font-size:16.5px; }}
  a {{ color:var(--sky); text-decoration:none; }}
  .wrap {{ display:flex; max-width:1280px; margin:0 auto; }}

  /* 側邊目錄 */
  nav.toc {{ position:sticky; top:0; align-self:flex-start; height:100vh; overflow:auto;
    width:210px; flex:0 0 210px; padding:22px 14px; border-right:1px solid var(--line);
    background:linear-gradient(180deg,#0b1622,#0a1320); }}
  nav.toc .brand {{ font-weight:800; color:var(--gold); font-size:15px; letter-spacing:.5px; }}
  nav.toc .brand small {{ display:block; color:var(--mut); font-weight:500; font-size:11.5px; margin-top:4px; line-height:1.5;}}
  nav.toc a {{ display:flex; align-items:baseline; gap:8px; padding:9px 10px; margin-top:6px;
    border-radius:8px; color:var(--ink); border:1px solid transparent; }}
  nav.toc a:hover {{ background:#11253a; border-color:var(--line); }}
  nav.toc a b {{ color:var(--sky); font-size:13px; width:18px; }}
  nav.toc a span {{ flex:1; font-size:13.5px; }}
  nav.toc a em {{ color:var(--mut); font-style:normal; font-size:11px; }}

  main {{ flex:1; min-width:0; padding:34px 40px 120px; }}
  header.hero {{ border-bottom:1px solid var(--line); padding-bottom:22px; margin-bottom:30px; }}
  header.hero h1 {{ margin:0 0 8px; font-size:27px; color:var(--gold); }}
  header.hero p {{ margin:0; color:var(--mut); font-size:14.5px; }}
  header.hero .arc {{ margin-top:14px; color:#bcd0e2; font-size:14px; }}

  section.seq {{ padding-top:18px; margin-bottom:46px; border-top:1px dashed var(--line); }}
  .seq-tag {{ display:inline-block; background:#11253a; color:var(--sky); font-size:12.5px;
    padding:4px 12px; border-radius:99px; border:1px solid var(--line); margin-bottom:16px; }}
  .board {{ background:#0d1b2a; border:1px solid var(--line); border-radius:12px; padding:10px;
    margin-bottom:24px; box-shadow:0 6px 24px rgba(0,0,0,.3); }}
  .board svg {{ display:block; width:100%; height:auto; border-radius:6px; }}
  .board--todo {{ color:var(--mut); text-align:center; padding:40px; font-size:14px; }}

  article.script {{ max-width:820px; }}
  article.script h1 {{ font-size:23px; color:var(--gold); margin:.2em 0 .5em; }}
  article.script h2 {{ font-size:18px; color:var(--sky); margin:1.7em 0 .5em;
    padding-bottom:6px; border-bottom:1px solid var(--line); }}
  article.script blockquote {{ margin:1em 0; padding:12px 16px; background:#10202f;
    border-left:3px solid var(--amber); border-radius:0 8px 8px 0; color:#cfe0ee; font-size:15px; }}
  article.script blockquote p {{ margin:.3em 0; }}
  article.script strong {{ color:#fff; }}
  article.script hr {{ border:none; border-top:1px dashed var(--line); margin:1.8em 0; }}
  article.script table {{ border-collapse:collapse; width:100%; margin:1em 0; font-size:14px; }}
  article.script th, article.script td {{ border:1px solid var(--line); padding:7px 10px; text-align:left; }}
  article.script th {{ background:#11253a; color:var(--sky); }}
  article.script tr:nth-child(even) td {{ background:#0e1d2d; }}

  details {{ margin:.6em 0 1.2em; background:#0c1928; border:1px solid var(--line);
    border-radius:8px; padding:0 14px; }}
  details[open] {{ padding-bottom:10px; }}
  summary {{ cursor:pointer; padding:11px 4px; color:var(--amber); font-size:13.5px;
    font-weight:600; list-style:none; user-select:none; }}
  summary::-webkit-details-marker {{ display:none; }}
  summary:hover {{ color:var(--gold); }}
  details ul {{ margin:.3em 0 .6em; padding-left:20px; }}
  details li {{ font-size:13.5px; color:#b9ccdd; margin:.25em 0; }}
  details code {{ background:#14283c; padding:1px 6px; border-radius:4px; font-size:12.5px; color:#ffd9a0; }}

  @media (max-width:820px) {{
    nav.toc {{ display:none; }}
    main {{ padding:20px 16px 80px; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <nav class="toc">
    <div class="brand">Sharpen the Wing<small>PropNex 主題曲 MV · 導演講戲稿（白話版）</small></div>
    {toc}
  </nav>
  <main>
    <header class="hero">
      <h1>《Sharpen the Wing》動畫 MV · 導演講戲稿</h1>
      <p>白話版 ｜ 2:33 ｜ 8 環節 ｜ 一鏡接一鏡，順順一場戲 ｜ 技術細節摺在每段「▸」裡，給做動畫的人</p>
      <div class="arc">色彩走向：灰冷質疑 → 藍色精進 → 藍金交融 → 暖金家園　·　兩個爆點：0:44 雲開神光、1:57 穿雲燈海</div>
    </header>
    {body}
  </main>
</div>
</body>
</html>"""

if __name__ == "__main__":
    main()
