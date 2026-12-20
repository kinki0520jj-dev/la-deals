# 洛杉矶羊毛地图

每天自动核对洛杉矶博物馆和景点的免费规则，收集免费活动、抽奖和连锁店福利，生成一张手机可用的地图。

- 遵守各网站的 robots.txt；活动只保存标题、日期和原文链接。
- 官网上找不到原来的免费说明时，标为“待确认”，不再算作免费。
- 抽奖只列出，不自动参加。

`places.json` 是场馆规则，`collect.py` 负责收集，`template.html` 是页面。测试：`python -m unittest test_collect`

邮编坐标来自 GeoNames（CC BY 4.0）。信息仅供参考，出发前请以官网为准。

## Map drawings

- `icons.py` draws the place icons; run it after editing, it writes `icons.svg`. A new place in `places.json` needs an icon with the same id.
- `map/ink` is drawn from OpenStreetMap data (ODbL). `map/wash` is a cut-out of Stamen Design's Watercolor tiles (CC BY 3.0, data by OpenStreetMap).
- To redraw them: `cd tools && mkdir mvt && python dl.py && python render.py ../map` (needs Pillow).
- The pixel map is drawn on GitHub by `.github/workflows/pixel-map.yml` with [tinyworlds](https://github.com/nihey/tinyworlds) (MIT) from OpenStreetMap, Overture Maps and LA County data. Push the branch `pixel-build` to redraw it; the tiles land on the branch `pixel-map` and the daily job copies them into the site. To see them locally, copy that branch's `pix` folder to `map/pix`.
