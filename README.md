# 洛杉矶羊毛地图

每天自动核对洛杉矶博物馆和景点的免费规则，收集免费活动、抽奖和连锁店福利，生成一张手机可用的地图。

- 遵守各网站的 robots.txt；活动只保存标题、日期和原文链接。
- 官网上找不到原来的免费说明时，标为“待确认”，不再算作免费。
- 抽奖只列出，不自动参加。

`places.json` 是场馆规则，`collect.py` 负责收集，`template.html` 是页面。测试：`python -m unittest test_collect`

邮编坐标来自 GeoNames（CC BY 4.0）。信息仅供参考，出发前请以官网为准。

## Map drawings

- `art.py` draws the icons; run it after editing, it writes `art.svg`. A new place in `places.json` needs a drawing there with the id `w-<place id>` (key `<place id>` in `art.py`).
- `map/wash` (the painted map) is drawn from OpenStreetMap data (ODbL).
- To redraw it: `cd tools && python dl.py && python paint.py ../map` (needs Pillow and opencv-python).
