"""离线测试：python -m unittest -v test_collect"""
import copy, datetime as dt, json, unittest
import collect as c
CFG = json.loads((c.HERE / "places.json").read_text("utf8"))
IT = {"id": "x", "must": ["Admission is free", r"\$9 flat"]}
GOOD = "<p>Admission is <b>free</b>. Parking &#36;9 flat.</p>"
T = "2026-12-19"
def rss(title, body, pub="Fri, 18 Dec 2026 20:00:00 +0000", link="https://e.com/a"):
    return f"<item><title>{title}</title><link>{link}</link><pubDate>{pub}</pubDate><content:encoded><![CDATA[{body}]]></content:encoded></item>"
W = "Things To Do This Weekend [12-18-2026 to 12-20-2026]"
def ev(body, today=T, title=W): return c.parse_events(rss(title, f"<p>{body}</p>"), today)
class Rules(unittest.TestCase):
    def s(self, page, prev={}, it=IT, today=T, err="x"): return c.check(it, (page, err), prev, today)
    def test_ok(self): self.assertEqual(self.s(GOOD)["status"], "ok")
    def test_price_changed(self):
        r = self.s(GOOD.replace("&#36;9", "&#36;12")); self.assertEqual((r["status"], r["gone"]), ("pending", [r"\$9 flat"]))
    def test_free_removed(self): self.assertEqual(self.s("<p>Admission $15. $9 flat</p>")["status"], "pending")
    def test_closure(self): self.assertEqual(self.s(GOOD + "<p>The Museum is temporarily closed for repairs</p>")["status"], "pending")
    def test_other_closed_ignored(self): self.assertEqual(self.s(GOOD + "<p>The bridge is currently closed. Train is currently closed for repairs</p>")["status"], "ok")
    def test_script_text_ignored(self): self.assertEqual(self.s("<script>Admission is free $9 flat</script>")["status"], "pending")
    def test_recovers(self): self.assertEqual(self.s(GOOD, {"status": "pending"})["status"], "ok")
    def test_unreachable_keeps_then_expires(self):
        p = {"status": "ok", "seen_on": "2026-12-10", "ok_on": "2026-12-10"}
        self.assertEqual(self.s(None, p)["status"], "ok"); self.assertEqual(self.s(None, p, today="2026-12-25")["status"], "pending")
    def test_unreachable_first_time(self): self.assertEqual(self.s(None)["status"], "pending")
    def test_closed_place(self):
        it = {"id": "x", "must": [], "closed": "temporarily closed"}
        self.assertEqual(self.s("Museum temporarily closed", it=it)["status"], "closed"); self.assertEqual(self.s("Welcome back", it=it)["status"], "pending")
class Feeds(unittest.TestCase):
    def test_event(self):
        r = ev('<strong>Show</strong> This <strong>Saturday</strong> fun. Admission is free with an RSVP required. Runs 10 to 11 a.m. <a href="https://v.org/x?a=1&amp;b=2">here</a>')
        self.assertEqual(r, [{"n": "Show", "days": [T], "h": "10 to 11 a.m.", "u": "https://v.org/x?a=1&b=2", "via": "https://e.com/a", "rsvp": True}])
    def test_range(self): self.assertEqual(ev("<strong>S</strong> Friday to Sunday. Admission is free.")[0]["days"], [T, "2026-12-20"])
    def test_paid(self): self.assertEqual(ev("<strong>S</strong> Saturday. Tickets are $20, children get in free. Free admission for members."), [])
    def test_not_free(self): self.assertEqual(ev("<strong>S</strong> Saturday. Starts at 7 p.m."), [])
    def test_no_day(self): self.assertEqual(ev("<strong>S</strong> soon. Admission is free."), [])
    def test_past(self): self.assertEqual(ev("<strong>S</strong> Friday. Admission is free."), [])
    def test_old_article(self): self.assertEqual(ev("<strong>S</strong> Saturday. Admission is free.", today="2026-12-21"), [])
    def test_bad_link(self): self.assertEqual(c.parse_feed("contests", rss("You could win X", "", link="javascript:alert(1)"), T), [])
    def test_chains(self):
        n = lambda t: len(c.parse_feed("chains1", rss(t, ""), T))
        self.assertEqual([n("12 Days of Denny&#8217;s Deals"), n("FREE Donut at Krispy Kreme"), n("FREE 2 Donuts at Shipley"), n("Starbucks Instant Win Game FREE"), n("LEGO Store: FREE Event"), n("Home Depot FREE shipping"), n("KFC Candle Just $7.85 on NordstromRack.com")], [1, 1, 0, 0, 1, 0, 0])
    def test_contest_age(self): self.assertEqual(c.parse_feed("contests", rss("You could win X", "", pub="Tue, 01 Dec 2026 20:00:00 +0000"), T), [])
    def test_la_time(self):
        f = lambda *a: c.to_la(dt.datetime(*a, tzinfo=dt.timezone.utc)).isoformat()[:16]
        self.assertEqual([f(2026,12,20,7,59), f(2026,3,8,9,59), f(2026,3,8,10,0), f(2026,11,1,8,59), f(2026,11,1,9,0)],
                         ["2026-12-19T23:59", "2026-03-08T01:59", "2026-03-08T03:00", "2026-11-01T01:59", "2026-11-01T01:00"])
class Build(unittest.TestCase):
    def test_feed_failure_keeps_old_and_logs_change(self):
        now = dt.datetime(2026, 12, 19, 8); old = {"status": {"broad": {"status": "ok"}}, "changes": [], "feeds": {"contests": [{"n": "a"}], "events": [{"n": "e", "days": ["2026-12-18", T]}, {"n": "past", "days": ["2026-12-18"]}]}}
        r = c.build(CFG, {CFG["places"][0]["u"]: ("<p>$25</p>", ""), c.FEEDS["contests"]: ("<html>blocked</html>", "")}, copy.deepcopy(old), now)
        self.assertEqual(r["feeds"]["contests"], [{"n": "a"}]); self.assertEqual(r["feeds"]["events"], [{"n": "e", "days": [T]}])
        self.assertEqual((r["changes"][0]["id"], r["changes"][0]["to"]), ("broad", "pending"))
    def test_backup_source(self):
        s = next(i for i in CFG["places"] if i["id"] == "simon"); now = dt.datetime(2026, 12, 19, 8)
        good = "Norton Simon Museum Students, Mon First Friday of the month from 4\u20137 pm"
        def run(main, backup, was):
            pg = {s["u"]: (main, "403" if main is None else ""), s["alt"]["u"]: (backup, "")}
            return c.build(CFG, pg, {"status": {"simon": was}}, now)["status"]["simon"]
        ok = {"status": "ok", "seen_on": "2026-12-01", "ok_on": "2026-12-01"}
        r = run(None, good, ok); self.assertEqual((r["status"], r["via"], r["ok_on"]), ("ok", "博物馆联盟日历", T))
        self.assertEqual(run(None, "Norton Simon Museum $20", ok)["status"], "pending")     # 备用也找不到，且官网超过 14 天没读到
        self.assertEqual(run(None, good, {"status": "pending", "why": "x"})["status"], "pending")
        self.assertEqual(run("<p>Admission $25</p>", good, ok)["status"], "pending")
    def test_every_item_has_a_check(self):
        for it in CFG["places"] + CFG["passes"]: self.assertTrue(it["must"] or it.get("closed"), it["id"])
class Version(unittest.TestCase):
    def test_page_and_version_file_match_and_follow_the_content(self):
        import json, pathlib
        from unittest import mock
        data = json.loads((c.DATA / "latest.json").read_text("utf8"))
        def made(d):
            out = {}
            with mock.patch.object(c, "save", lambda p, t: out.__setitem__(pathlib.Path(p).name, t)): c.render(CFG, d)
            self.assertIn(f"const VER='{out['version.txt']}'", out["index.html"])
            self.assertNotIn("__V__", out["index.html"])
            return out["version.txt"]
        self.assertRegex(made(data), r"^[0-9a-f]{12}$")
        self.assertEqual(made(data), made(data))
        self.assertNotEqual(made(data), made({**data, "at": "2026-01-01T00:00-08:00"}))


class MapFiles(unittest.TestCase):
    def test_every_place_has_an_icon(self):
        import json, pathlib
        here = pathlib.Path(__file__).parent
        places = json.loads((here / "places.json").read_text("utf8"))["places"]
        self.assertGreater(len(places), 10)
        art = (here / "art.svg").read_text("utf8")
        self.assertEqual([p["id"] for p in places if f'id="w-{p["id"]}"' not in art], [])

    def test_every_decoration_on_the_page_is_drawn(self):
        import pathlib, re
        here = pathlib.Path(__file__).parent
        page, art = ((here / f).read_text("utf8") for f in ("template.html", "art.svg"))
        row = lambda n: set(re.findall(r"\['([a-z]+)',", page.split(f"const {n}=[", 1)[1].split("]];", 1)[0]))
        want = (row("ART") | row("ROAD")) - {"title"}
        self.assertGreater(len(want), 20)
        self.assertEqual([k for k in want if f'id="w-d-{k}"' not in art], [])

    def test_base_maps_are_complete(self):
        import pathlib
        m = pathlib.Path(__file__).parent / "map"
        for look, z, xs, ys in (("wash", 10, range(171, 179), range(406, 412)), ("wash", 11, range(343, 358), range(813, 823))):
            self.assertEqual([(look, z, x, y) for x in xs for y in ys if not (m / look / str(z) / str(x) / f"{y}.webp").exists()], [])


if __name__ == "__main__": unittest.main()
