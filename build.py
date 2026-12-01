#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build index.html of the toolkit LP from the verified export of lunar-life-db.

Counts, area names, the roadmap and the verification date are read from the database export at build time;
nothing of that is typed into this file. Facts about the Moon are limited to content/claims.json
(the statements checked on 2026-12-01; see lp_claims_checked.json in lunar-life-db).

  python3 build.py [--db ~/projects/research/lunar-life-db]     -> index.html
The page is served under /toolkit/ with a relaxed header policy (inline style/script, Google Fonts,
img-src 'self' data:). It loads nothing else: no external script, no external image.
"""
import argparse, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
E = html.escape
AREA_ORDER = ["food", "water", "hygiene", "medical", "exercise", "clothing", "communication", "entertainment", "sleep_habitat", "work_environment"]


def host(u):
    m = re.match(r"https?://(?:www\.)?([^/]+)", u or "")
    return m.group(1) if m else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=os.path.expanduser("~/projects/research/lunar-life-db"))
    a = ap.parse_args()
    d = os.path.join(a.db, "web2", "src", "data")
    method = json.load(open(os.path.join(d, "method.json"), encoding="utf-8"))
    road = json.load(open(os.path.join(d, "roadmap.json"), encoding="utf-8"))
    entries = json.load(open(os.path.join(d, "entries.json"), encoding="utf-8"))
    lab = open(os.path.join(a.db, "web2", "src", "lib", "labels.ts"), encoding="utf-8").read()
    areas = {m.group(1): {"slug": m.group(2), "ja": m.group(3), "en": m.group(4), "scope": m.group(5)}
             for m in re.finditer(r'(\w+): \{ slug: "([^"]+)", ja: "([^"]+)", en: "([^"]+)", scope: "([^"]+)" \}', lab)}
    if set(areas) != set(AREA_ORDER):
        sys.exit("area list differs from labels.ts")
    C = json.load(open(os.path.join(HERE, "content", "claims.json"), encoding="utf-8"))
    T = json.load(open(os.path.join(HERE, "content", "copy.json"), encoding="utf-8"))
    n_c, n_p = method["confirmed"], method["partially_confirmed"]
    n = n_c + n_p
    if n != len(entries):
        sys.exit("entries.json and method.json disagree")
    by = {k: [0, 0] for k in AREA_ORDER}
    for x in entries:
        by[x["category"]][0 if x["status"] == "confirmed" else 1] += 1
    mx = max(sum(v) for v in by.values())
    DB = T["db_url"]
    f = lambda s: s.format(n=n, total=method["total_reviewed"], date=method["verified_on"], n_c=n_c, n_p=n_p)  # noqa: E731

    area_rows = "".join(
        f'<a class="ar" href="{DB}areas/{areas[k]["slug"]}/"><span class="no en">{i + 1:02d}</span><span class="nm">{E(areas[k]["ja"])}<small class="en">{E(areas[k]["en"])}</small></span>'
        f'<span class="sc">{E(areas[k]["scope"])}</span><span class="tr" aria-hidden="true"><i class="fc" style="width:{by[k][0] * 100 / mx:.2f}%"></i><i class="fp" style="width:{by[k][1] * 100 / mx:.2f}%"></i></span>'
        f'<span class="ct"><b class="en">{sum(by[k])}</b> 件<small>確認済み {by[k][0]}・一部確認 {by[k][1]}</small></span></a>' for i, k in enumerate(AREA_ORDER))
    facts = "".join(
        f'<li class="fact"><p class="fv en">{E(c["value"])}</p><h3>{E(c["label"])}</h3><p>{E(c["text"])}</p><p class="src">出典：<a href="{E(c["url"])}" rel="noopener">{E(c["source"])}</a></p></li>' for c in C["facts"])
    rooms = "".join(
        f'<figure class="room{" wide" if r.get("wide") else ""}"><img src="images/cg-{r["img"]}.webp" alt="月面の居住モジュールの CG：{E(r["ja"])}" width="1600" height="900" loading="lazy">'
        f'<figcaption><span class="rn en">{i + 1:02d}</span><h3>{E(r["ja"])}<small class="en">{E(r["en"])}</small></h3><p>{E(r["text"])}</p></figcaption></figure>' for i, r in enumerate(T["rooms"]))
    rd = "".join(
        f'<li><span class="yr en">{r["target_year"]}</span><div><h3>{E(r["milestone"])}</h3><p>{E(r["status"])}</p><p class="src">根拠のページ：<a href="{E(r["evidence_url"])}" rel="noopener">{E(host(r["evidence_url"]))}</a></p></div></li>'
        for r in sorted(road, key=lambda r: (r["target_year"], r["milestone"])))
    chapters = "".join(f'<li><span class="en">{E(c["no"])}</span><b>{E(c["ja"])}</b><small>{E(c["text"])}</small></li>' for c in T["guidebook"]["chapters"])
    css = open(os.path.join(HERE, "src", "lp.css"), encoding="utf-8").read()
    body = f'''
<a class="skip" href="#main">本文へ移動</a>
<header class="hero">
  <img class="hero-bg" src="images/cg-persp-closed.webp" alt="月面に置かれた居住モジュールの CG（外観）" width="1600" height="900" fetchpriority="high">
  <p class="series en">{E(T["series"])}</p>
  <div class="hero-t">
    <p class="big en">{E(T["title_en"])}</p>
    <h1>{E(T["title_ja"])}</h1>
    <p class="hero-lead">{E(f(T["hero_lead"]))}</p>
    <p class="cta"><a class="btn solid" href="{DB}">データベースを開く</a><a class="btn" href="#about">ツールキットを知る</a></p>
  </div>
</header>
<nav class="nav" aria-label="ページ内"><a href="#about">ツールキット</a><a href="#moon">月面という環境</a><a href="#areas">10の領域</a><a href="#base">月面基地を歩く</a><a href="#roadmap">ロードマップ</a><a href="#credit">発行</a></nav>
<main id="main">
<section class="sec intro" id="about">
  <div class="in">
    <header class="sh"><h2>{E(T["about"]["title"])}</h2><p class="en">{E(T["about"]["en"])}</p></header>
    <div class="prose">{"".join(f"<p>{E(f(p))}</p>" for p in T["about"]["body"])}</div>
    <dl class="nums"><div><dd class="en">{n}</dd><dt>出典の原文と照合した記述</dt></div><div><dd class="en">{len(AREA_ORDER)}</dd><dt>暮らしの領域</dt></div><div><dd class="en">{method["total_reviewed"]}</dd><dt>確かめ直した記述</dt></div><div><dd class="en date">{method["verified_on"]}</dd><dt>最終確認日</dt></div></dl>
  </div>
</section>
<section class="sec kit" id="kit">
  <div class="in two">
    <article class="frame"><p class="lab"><span class="en">Guidebook</span>ガイドブック</p><h3>{E(T["guidebook"]["title"])}</h3><p>{E(T["guidebook"]["text"])}</p><ol class="chap">{chapters}</ol><p class="cta"><a class="btn solid" href="{E(T["guidebook"]["download_url"])}" rel="noopener">{E(T["guidebook"]["download_label"])}</a></p></article>
    <article class="frame"><p class="lab"><span class="en">Database</span>リサーチデータベース</p><h3>{E(T["database"]["title"])}</h3><p>{E(f(T["database"]["text"]))}</p>
      <ul class="marks"><li><span class="mk c"></span><b>確認済み</b>{n_c} 件<small>題と要旨のすべてを、出典の一文が支えていると判定した記述</small></li><li><span class="mk p"></span><b>一部確認</b>{n_p} 件<small>組織名や年など一部が、出典の一文では確かめられていない記述</small></li></ul>
      <p class="cta"><a class="btn solid" href="{DB}">データベースを開く</a><a class="btn" href="{DB}method/">確かめ方と限界</a></p></article>
  </div>
</section>
<section class="sec moon" id="moon">
  <div class="in"><header class="sh"><h2>{E(T["moon"]["title"])}</h2><p class="en">{E(T["moon"]["en"])}</p></header><p class="lead">{E(T["moon"]["lead"])}</p><ul class="facts">{facts}</ul>
  <p class="plan">{E(C["plan"]["text"])}<span class="src">出典：<a href="{E(C["plan"]["url"])}" rel="noopener">{E(C["plan"]["source"])}</a></span></p></div>
</section>
<section class="sec" id="areas">
  <div class="in"><header class="sh"><h2>{E(T["areas"]["title"])}</h2><p class="en">{E(T["areas"]["en"])}</p></header><p class="lead">{E(f(T["areas"]["lead"]))}</p>
  <p class="legend"><span><i class="fc"></i>確認済み</span><span><i class="fp"></i>一部確認</span></p><div class="arl">{area_rows}</div><p class="note">{E(T["areas"]["note"])}</p></div>
</section>
<section class="door" id="base"><img src="images/cg-persp-open.webp" alt="月面の居住モジュールの CG（屋根を外した俯瞰）" width="1600" height="900" loading="lazy"><div class="door-in"><p class="ch">{E(T["base"]["ch"])}<span class="en">{E(T["base"]["part"])}</span></p><h2>{E(T["base"]["title"])}</h2><p class="en ttl-en">{E(T["base"]["en"])}</p><p class="lead">{E(T["base"]["lead"])}</p></div></section>
<section class="sec rooms-sec"><div class="in"><div class="rooms">{rooms}</div><p class="note">{E(T["base"]["note"])}</p></div></section>
<section class="sec" id="roadmap">
  <div class="in"><header class="sh"><h2>{E(T["roadmap"]["title"])}</h2><p class="en">{E(T["roadmap"]["en"])}</p></header><p class="lead">{E(f(T["roadmap"]["lead"]))}</p><ol class="road">{rd}</ol></div>
</section>
<section class="sec close">
  <div class="in"><h2>{E(T["close"]["title"])}</h2><p>{E(f(T["close"]["text"]))}</p><p class="cta"><a class="btn solid" href="{DB}">データベースを開く</a></p></div>
</section>
</main>
<footer class="foot" id="credit"><div class="in"><h2 class="en">CREDIT</h2>{"".join(f"<p>{E(x)}</p>" for x in T["credit"]["lines"])}<p class="note">{E(T["credit"]["note"])}</p><p class="copy">&copy; {method["verified_on"][:4]} NPO法人ミラツク</p></div></footer>
'''
    out = f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(T["title_en"])} — {E(T["title_ja"])}</title>
<meta name="description" content="{E(f(T["description"]))}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Jost:wght@400;500;600&family=Noto+Sans+JP:wght@500;700&display=swap" rel="stylesheet">
<style>{css}</style></head><body>{body}</body></html>'''
    open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(out)
    print("wrote index.html", len(out), "bytes; entries", n, "areas", len(AREA_ORDER), "roadmap", len(road))


if __name__ == "__main__":
    main()
