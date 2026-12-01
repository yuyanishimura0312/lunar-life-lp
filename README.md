# Space Life on the Moon — 月面生活ツールキット（LP）

2026-12-01 に、ガイドブック『Space Life on the Moon』の視覚言語で作り直した版。**この版は公開していない**（GitHub Pages・/toolkit/ とも旧版のまま）。

- `index.html` は生成物。`python3 -I build.py`（`--db` で lunar-life-db の場所）で作る。件数・領域・ロードマップ・確認日はデータベースの書き出しから読む。
- 文言は `content/copy.json`、月面についての事実は `content/claims.json`（2026-12-01 に照合した主張のうち、根拠の一文が機械照合できたものだけ）。
- 版面の根拠は lunar-life-db の `deliverables/2026-12-01/reports/research-report-v2/DESIGN.md`。
- 画像（`images/cg-*.webp`・`moon.webp`）は権利確認待ち。確認が取れるまで公開しない。`images/*.jpg` は旧版の画像で、新版は使っていない。
- 配信の前提: /toolkit/ のヘッダ（インラインの style、Google Fonts、img は同一オリジンのみ）。外部のスクリプトと画像は読まない。
