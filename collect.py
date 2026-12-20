"""每天读官网和公开订阅源，生成 data/latest.json 和 index.html。只用 Python 标准库。
规则：守 robots.txt；被网站拒绝就停，不换身份、不重试；活动只存标题、日期、链接，不抄正文。
用法：python collect.py            正常运行
      python collect.py --rebuild  不联网，用上次数据重新生成网页"""
import concurrent.futures as cf, datetime as dt, email.utils, hashlib, html, json, os, re, subprocess, sys
import urllib.error, urllib.parse, urllib.request, urllib.robotparser
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
UA = "la-deals-checker/0.1 (daily personal reader)"
STALE_DAYS = 14            # 连续这么多天读不到，就不再当作有效
FEEDS = {
    "events": "https://www.welikela.com/feed/",
    "contests": "https://ktla.com/contests/feed/",
    "metro": "https://thesource.metro.net/feed/",
    "chains1": "https://hunt4freebies.com/feed/",
    "chains2": "https://hip2save.com/feed/",
    "chains3": "https://www.freebieshark.com/feed",
}
# 洛杉矶有门店的连锁；不在名单上的不收，避免推荐本地没有的店
EAT = ["Krispy Kreme", "McDonald's", "Starbucks", "Denny's", "Del Taco", "Jack in the Box", "Taco Bell", "Chipotle", "Chick-fil-A",
       "In-N-Out", "Carl's Jr", "Wingstop", "IHOP", "Panda Express", "Yoshinoya", "El Pollo Loco", "Panera", "Subway", "Wendy's",
       "Burger King", "Domino's", "Pizza Hut", "Papa Johns", "Little Caesars", "7-Eleven", "Dunkin", "Jamba", "Popeyes", "KFC",
       "Habit Burger", "Shake Shack", "Auntie Anne's", "Baskin-Robbins", "Cold Stone", "Dairy Queen", "Raising Cane's", "Peet's",
       "Wetzel's", "BJ's Restaurant", "Buffalo Wild Wings", "Applebee's", "Chili's", "Olive Garden", "Red Robin", "Five Guys",
       "Einstein Bros", "Crumbl", "Insomnia Cookies", "Cinnabon", "Round Table", "Blaze Pizza", "Arby's"]
SHOP = ["LEGO Store", "Home Depot", "Lowe's", "Michaels", "Bass Pro", "Sephora", "Ulta", "Barnes & Noble", "Petco", "PetSmart"]
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def to_la(t):
    """换成洛杉矶时间。Windows 的 Python 不带时区库，这里按美国夏令时规则自己算。"""
    u = t.astimezone(dt.timezone.utc)
    sun = lambda m, n: dt.datetime(u.year, m, 1 + (6 - dt.date(u.year, m, 1).weekday()) % 7 + 7 * (n - 1), tzinfo=dt.timezone.utc)
    summer = sun(3, 2) + dt.timedelta(hours=10) <= u < sun(11, 1) + dt.timedelta(hours=9)
    return u.astimezone(dt.timezone(dt.timedelta(hours=-7 if summer else -8)))


# ---------- 读取 ----------
def raw_get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.read(8_000_000).decode("utf8", "replace")
    except urllib.error.HTTPError:
        raise
    except urllib.error.URLError as e:
        if "CERTIFICATE_VERIFY_FAILED" not in str(e) or os.name != "nt":
            raise
        # 有的网站漏发中间证书；Windows 自带 curl 会补齐，证书照样验证
        curl = Path(os.environ["SystemRoot"]) / "System32" / "curl.exe"
        p = subprocess.run([str(curl), "-fsSL", "--max-time", "40", "-A", UA, "--", url],
                           capture_output=True, creationflags=0x08000000)
        if p.returncode:
            raise OSError("curl: " + p.stderr.decode("utf8", "replace").strip()[:120])
        return p.stdout.decode("utf8", "replace")


def fetch_host(urls):
    """同一网站的网址依次读，robots.txt 只读一次。"""
    out, p = {}, urllib.parse.urlsplit(urls[0])
    rp = urllib.robotparser.RobotFileParser()
    try:
        rp.parse(raw_get(f"{p.scheme}://{p.netloc}/robots.txt").splitlines())
    except urllib.error.HTTPError as e:
        rp.parse([] if e.code in (404, 410) else ["User-agent: *", "Disallow: /"])
    except Exception as e:
        return {u: (None, f"读不到：{e}"[:160]) for u in urls}
    for u in urls:
        if not rp.can_fetch(UA, u):
            out[u] = (None, "网站不允许程序读取")
            continue
        try:
            out[u] = (raw_get(u), "")
        except Exception as e:
            out[u] = (None, f"读不到：{e}"[:160])
    return out


def fetch_all(urls):
    hosts = {}
    for u in dict.fromkeys(urls):
        hosts.setdefault(urllib.parse.urlsplit(u).netloc, []).append(u)
    out = {}
    with cf.ThreadPoolExecutor(6) as ex:
        for part in ex.map(fetch_host, hosts.values()):
            out.update(part)
    return out


def text_of(h):
    h = re.sub(r"<!--[\s\S]*?-->", "", h)
    h = re.sub(r"<(script|style|noscript)\b[\s\S]*?</\1>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


# ---------- 规则核对 ----------
CLOSED = re.compile(r"\b(museum|building|gardens?|observatory|galleries)\b[^.|]{0,60}"
                    r"\b(temporarily closed|currently closed to the public|closed until further notice)", re.I)


def check(item, page, prev, today):
    """status：ok 有效 / pending 待确认 / closed 关闭。page = (网页或 None, 出错原因)"""
    body, err = page
    last_ok = prev.get("ok_on")
    if body is None:
        if prev.get("status") in (None, "pending"):
            return {"status": "pending", "why": prev.get("why") or err, "ok_on": last_ok, "err": err}
        seen = prev.get("seen_on") or today
        old = (dt.date.fromisoformat(today) - dt.date.fromisoformat(seen)).days
        if old > STALE_DAYS:
            return {"status": "pending", "why": f"已经 {old} 天读不到官网", "ok_on": last_ok, "err": err}
        return {**prev, "err": err}
    txt = text_of(body)
    if item.get("closed"):
        if re.search(item["closed"], txt, re.I):
            return {"status": "closed", "why": "官网写明暂时关闭", "seen_on": today, "ok_on": last_ok}
        return {"status": "pending", "why": "关闭公告不见了，可能已重开", "seen_on": today, "ok_on": last_ok}
    m = CLOSED.search(txt)
    if m:
        return {"status": "pending", "why": "官网出现关闭公告", "seen_on": today, "ok_on": last_ok, "quote": m[0][:160]}
    gone = [p for p in item["must"] if not re.search(p, txt, re.I)]
    if gone:
        return {"status": "pending", "why": "官网上找不到原来的免费或价格说明", "seen_on": today, "ok_on": last_ok, "gone": gone}
    return {"status": "ok", "seen_on": today, "ok_on": today}


# ---------- 订阅源 ----------
def items(xml):
    for it in re.findall(r"<item\b[\s\S]*?</item>", xml or ""):
        def tag(n):
            m = re.search(rf"<{n}\b[^>]*>([\s\S]*?)</{n}>", it)
            return re.sub(r"^\s*<!\[CDATA\[|\]\]>\s*$", "", m[1]).strip() if m else ""
        try:
            pub = to_la(email.utils.parsedate_to_datetime(tag("pubDate"))).date()
        except Exception:
            pub = None
        cats = [html.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", c)) for c in re.findall(r"<category[^>]*>([\s\S]*?)</category>", it)]
        yield {"n": text_of(tag("title")), "u": html.unescape(tag("link")), "pub": pub, "cats": cats,
               "body": tag("content:encoded") or tag("description")}


def web(u):
    return u if re.match(r"https?://", u or "") else ""


def days_in(txt, a, b):
    """文中星期几对应到文章覆盖的日期；支持 Friday to Sunday。"""
    span = {(a + dt.timedelta(i)).weekday(): a + dt.timedelta(i) for i in range(min((b - a).days, 6) + 1)}
    got, low = set(), txt.lower()
    dn = "|".join(DAYS)
    for x, y in re.findall(rf"\b({dn})s?\s*(?:to|through|thru|–|-)\s*(?:this\s+)?({dn})\b", low):
        i, j = DAYS.index(x), DAYS.index(y)
        got |= {(i + k) % 7 for k in range((j - i) % 7 + 1)}
    got |= {DAYS.index(x) for x in re.findall(rf"\b({dn})s?\b", low)}
    return sorted(span[w].isoformat() for w in got if w in span)


FREE = re.compile(r"\b(admission is free|free admission|free to attend|free and open|free entry|free with (an )?rsvp|entry is free)\b", re.I)
PAID = re.compile(r"\b(tickets?|admission|passes|entry)\b[^.]{0,40}\$\s?\d", re.I)


def parse_events(xml, today):
    out = {}
    for it in items(xml):
        ds = [dt.date(int(y), int(m), int(d)) for m, d, y in re.findall(r"(\d{1,2})-(\d{1,2})-(20\d\d)", it["n"])]
        if not ds or ds[-1].isoformat() < today:
            continue
        for p in re.findall(r"<p\b[^>]*>([\s\S]*?)</p>", it["body"]):
            txt = text_of(p)
            t = re.match(r"\s*<strong>([\s\S]*?)</strong>", p)
            name = text_of(t[1]) if t else ""
            if not name or name.lower() in DAYS or not FREE.search(txt) or PAID.search(txt):
                continue
            days = [d for d in days_in(txt, ds[0], ds[-1]) if d >= today]
            if not days:
                continue
            links = [html.unescape(u) for u in re.findall(r'href="(https?://[^"]+)"', p)]
            hm = re.search(r"\b(?:runs?|starts?|doors?|from|hours)\b[^.]{0,20}?(\d{1,2}(?::\d\d)?\s*(?:[ap]\.m\.)?\s*(?:(?:to|–|-)\s*\d{1,2}(?::\d\d)?\s*)?(?:[ap]\.m\.|noon|midnight))", txt, re.I)
            e = {"n": name, "days": days, "h": hm[1].strip() if hm else "", "u": web(links[-1] if links else it["u"]),
                 "via": it["u"], "rsvp": bool(re.search(r"rsvp|reserv|registration", txt, re.I))}
            k = e["u"].split("?")[0] + name.lower()
            if k in out:
                e["days"] = sorted(set(e["days"]) | set(out[k]["days"]))
            out[k] = e
    return sorted(out.values(), key=lambda e: (e["days"][0], e["n"]))


def recent(it, today, n):
    return it["pub"] and 0 <= (dt.date.fromisoformat(today) - it["pub"]).days <= n


def parse_feed(kind, xml, today):
    out = []
    for it in items(xml):
        n = it["n"]
        if kind == "contests":
            keep = recent(it, today, 10) and re.search(r"\bwin\b", n, re.I)
        elif kind == "metro":
            keep = recent(it, today, 21) and re.search(r"\bfree\b", n, re.I) and re.search(r"\b(ride|rides|fare|metro)\b", n, re.I)
        else:
            low = n.lower().replace("\u2019", "'")
            has = lambda L: any(re.search(rf"(?<!\w){re.escape(x.lower())}", low) for x in L)
            keep = recent(it, today, 10) and not re.search(r"sweepstakes|giveaway|possible|instant win|roundup|top freebies|amazon|nordstrom|walmart|target\b|gift cards?\b", low) and (
                has(EAT) and re.search(r"\bfree\b|\$\s?\d|bogo|% off|\bdeals?\b", low) or has(SHOP) and re.search(r"\bfree\b(?! ship)", low))
        if keep and web(it["u"]):
            out.append({"n": n, "u": it["u"], "pub": it["pub"].isoformat()})
    return out[:20]


# ---------- 主流程 ----------
def build(cfg, pages, prev, now):
    today = now.date().isoformat()
    ps, log = prev.get("status", {}), list(prev.get("changes", []))
    status = {}
    for it in cfg["places"] + cfg["passes"]:
        old = ps.get(it["id"], {})
        page = pages.get(it["u"], (None, "没有读取"))
        new = check(it, page, old, today)
        alt = it.get("alt")
        if alt and page[0] is None and old.get("status") in (None, "ok"):   # 官网读不到才用备用来源；不推翻官网发现的变化
            second = check(alt, pages.get(alt["u"], (None, "没有读取")), {}, today)
            if second["status"] == "ok":
                new = {**second, "via": alt["src"], "via_u": alt["u"], "err": page[1]}
        status[it["id"]] = new
        if old and old.get("status") != new["status"]:
            log.insert(0, {"on": today, "id": it["id"], "n": it["n"], "from": old["status"], "to": new["status"], "why": new.get("why", "核对通过")})
    feeds, errs = {}, {}
    for k, u in FEEDS.items():
        xml, err = pages.get(u, (None, "没有读取"))
        if xml is not None and "<item" not in xml:
            xml, err = None, "返回的不是订阅内容"
        if xml is None:
            errs[k] = err
            feeds[k] = prev.get("feeds", {}).get(k, [])
            if k == "events":
                feeds[k] = [{**e, "days": d} for e in feeds[k] if (d := [x for x in e["days"] if x >= today])]
        else:
            feeds[k] = parse_events(xml, today) if k == "events" else parse_feed(k, xml, today)
    return {"at": now.isoformat(timespec="minutes"), "status": status, "feeds": feeds, "feed_errors": errs, "changes": log[:60]}


def save(path, text):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf8")
    os.replace(tmp, path)


def render(cfg, data):
    zips = (HERE / "zips.json").read_text("utf8")
    strip = lambda L: [{k: v for k, v in i.items() if k not in ("must", "closed", "alt")} for i in L]
    blob = json.dumps({"places": strip(cfg["places"]), "passes": strip(cfg["passes"]), "combos": cfg["combos"], **data},
                      ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    page = (HERE / "template.html").read_text("utf8").replace("__Z__", zips).replace("__ICONS__", (HERE / "art.svg").read_text("utf8")).replace("__DATA__", blob)
    ver = hashlib.sha256(page.encode("utf8")).hexdigest()[:12]
    save(HERE / "index.html", page.replace("__V__", ver))
    save(HERE / "version.txt", ver)      # an open or cached page compares itself with this and reloads when it is old


def main():
    sys.stdout and sys.stdout.reconfigure(encoding="utf8")
    DATA.mkdir(exist_ok=True)
    cfg = json.loads((HERE / "places.json").read_text("utf8"))
    latest = DATA / "latest.json"
    prev = json.loads(latest.read_text("utf8")) if latest.exists() else {}
    if "--rebuild" in sys.argv:
        return render(cfg, prev)
    now = to_la(dt.datetime.now(dt.timezone.utc))
    every = cfg["places"] + cfg["passes"]
    urls = [i["u"] for i in every] + [i["alt"]["u"] for i in every if i.get("alt")] + list(FEEDS.values())
    pages = fetch_all(urls)
    bad = {u: e for u, (b, e) in pages.items() if b is None}
    line = f"{now:%Y-%m-%d %H:%M} 读到 {len(pages) - len(bad)}/{len(pages)}"
    if len(bad) * 2 > len(pages):          # 多半是断网：保留旧数据
        line += "，失败过半，保留上次数据"
        code = 1
    else:
        data = build(cfg, pages, prev, now)
        save(latest, json.dumps(data, ensure_ascii=False, indent=1))
        render(cfg, data)
        c = [s["status"] for s in data["status"].values()]
        line += f"；有效 {c.count('ok')} 待确认 {c.count('pending')} 关闭 {c.count('closed')}；" + \
                " ".join(f"{k}={len(v)}" for k, v in data["feeds"].items())
        code = 0
    line += "".join(f"\n  {u} {e}" for u, e in bad.items())
    with open(DATA / "log.txt", "a", encoding="utf8") as f:
        f.write(line + "\n")
    if sys.stdout:
        print(line)
    return code


if __name__ == "__main__":
    sys.exit(main())
