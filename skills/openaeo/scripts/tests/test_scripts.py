"""Fixture checks for the three scripts. Run: python3 -I tests/test_scripts.py"""
import http.server
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import site_check as sc  # noqa: E402

# 5. crawl order: key pages first, boilerplate last, one per section in turn
urls = ["https://x.io/terms", "https://x.io/privacy", "https://x.io/legal/dpa", "https://x.io/careers",
        "https://x.io/our-team", "https://x.io/about", "https://x.io/security", "https://x.io/cookies",
        "https://x.io/customers/acme", "https://x.io/blog/a-long-post", "https://x.io/blog/b",
        "https://x.io/docs/start", "https://x.io/pricing", "https://x.io/x-vs-y", "https://x.io/alternatives/foo",
        "https://x.io/product/sso", "https://x.io/changelog"]
order = sc.crawl_order(urls)
print("crawl order:", [u.removeprefix("https://x.io") for u in order])
assert order.index("https://x.io/pricing") < order.index("https://x.io/terms")
assert all(order.index(k) < 9 for k in ["https://x.io/pricing", "https://x.io/blog/b", "https://x.io/docs/start",
                                        "https://x.io/x-vs-y", "https://x.io/product/sso"])
assert set(order[-8:]) == {u for u in urls if sc.BOILERPLATE.search(u.removeprefix("https://x.io"))}

# 6. key paths and subdomains
robots = "User-agent: *\nDisallow: /docs\n\nUser-agent: GPTBot\nDisallow: /\n"
b = sc.check_robots(sc.robots_rules(robots), ["/", "/blog/", "/docs/", "/pricing"])
print("blocked:", {k: v for k, v in b.items() if v})
assert b["OAI-SearchBot"] == ["/docs/"] and b["GPTBot"] == ["/", "/blog/", "/docs/", "/pricing"]
probs = sc.robots_problems("The site's", b)
assert any("Googlebot" in p and "/docs/" in p for p in probs) and not any(p.startswith("The site's robots.txt blocks GPTBot") for p in probs)
assert any("Google-Extended" in p and "Gemini" in p for p in probs)
hosts = sc.related_hosts("www.x.io", ["https://docs.x.io/a", "https://blog.x.io/", "https://docs.other.io/", "https://app.x.io/"])
print("subdomains:", hosts)
assert hosts == ["blog.x.io", "docs.x.io"]

# 7. new user agents
for t in ["Googlebot", "Bingbot", "ChatGPT-User", "Claude-User", "Perplexity-User", "Meta-ExternalAgent",
          "Amazonbot", "DuckAssistBot", "MistralAI-User"]:
    assert t in sc.ROBOTS_TOKENS and t in sc.CRAWLER_UAS, t

# 4. relative canonical resolved before comparing (served locally)
os.chdir(os.path.join(HERE, "fixture", "site"))


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Quiet)
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_address[1]}"
rows, problems, _ = sc.crawl([base + "/pricing/"], 1)
print("crawl problems:", problems)
assert rows[0]["canonical"] == "/pricing" and not problems

# Git Bash can rewrite a leading slash before Python ever sees it.
for invalid in ("C:/Program Files/Git/pricing/", r"C:\pricing", "plans page", "https://other.test/plans"):
    with patch.object(sys, "argv", ["site_check.py", "example.test", "--pricing", invalid]), \
            patch.object(sc, "fetch", side_effect=AssertionError("unexpected fetch")), \
            redirect_stderr(io.StringIO()) as err:
        try:
            sc.main()
        except SystemExit as exc:
            assert exc.code == 2 and "--pricing" in err.getvalue()
            if invalid.startswith("C:"):
                assert "--pricing pricing/" in err.getvalue()
        else:
            raise AssertionError(f"unexpected pricing value accepted: {invalid}")

real_fetch = sc.fetch


def fixture_fetch(url, **kwargs):
    if url == "https://example.test/pricing/":
        return real_fetch(base + "/pricing/")
    if url == "https://example.test/":
        schema = '<script type="application/ld+json">{"@type":"Organization"}</script>'
        return 200, {}, '<link rel="canonical" href="/">' + schema + 'text ' * 120, url
    if url == "https://example.test/sitemap.xml":
        return 200, {}, "<urlset><url><loc>https://example.test/</loc><lastmod>2026-01-01</lastmod></url></urlset>", url
    if url == "https://example.test/missing":
        return None, {}, "ERROR: timeout", url
    return 404, {}, "", url


for path in ("pricing/", "/pricing/", "https://example.test/pricing/"):
    with patch.object(sys, "argv", ["site_check.py", "example.test", "--pricing", path]), \
            patch.object(sc, "fetch", fixture_fetch), redirect_stdout(io.StringIO()) as out:
        assert sc.main() in (None, 0)
    report = json.JSONDecoder().raw_decode(out.getvalue())[0]
    assert report["pricing_page"]["status"] == 200 and "/pricing/" in report["robots_txt"]["paths_checked"]

with patch.object(sys, "argv", ["site_check.py", "example.test", "--pricing", "/missing"]), \
        patch.object(sc, "fetch", fixture_fetch), redirect_stdout(io.StringIO()) as out:
    assert sc.main() == 1
assert "No problems found by the automatic checks." not in out.getvalue()
assert "1 check" in out.getvalue()
assert not json.JSONDecoder().raw_decode(out.getvalue())[0]["problems"]

srv.shutdown()
print("site_check fixture checks passed")

SCRIPTS = os.path.dirname(HERE)
AEO = os.path.join(HERE, "fixture", "audit")


def run(*args):
    return subprocess.run([sys.executable, "-I", *args], capture_output=True, text=True, check=True)


# score_answers.py: 1 (scheme + subdomains), 3 (not_confused_with, citation labels), 2 (recommended matching)
with tempfile.TemporaryDirectory() as tmp:
    out = os.path.join(tmp, "results.json")
    run(os.path.join(SCRIPTS, "score_answers.py"), AEO, "--out", out)
    d = json.load(open(out))
    rows = {r["id"]: r for r in d["answers"]}
    assert rows["p01"]["own_site_cited"] and rows["b01"]["own_site_cited"]
    assert d["summary"]["top_cited_third_party_domains"] == [["g2.com", 2]], d["summary"]["top_cited_third_party_domains"]
    assert rows["p02"]["named_in_order"] == ["Gatehouse"]  # "[docs.keystone.io/sso]" is a citation, "Lumen ... telecom" is the other Lumen
    assert len(rows["p01"]["mentions_skipped_as_other_product"]) == 1 and rows["p01"]["brand_named"]
    rows["p01"]["recommended"] = ["keystone auth", "lumen", "GATEHOUSE"]
    rows["p02"]["recommended"] = ["gatehouse.co.uk", "Okta"]
    json.dump(d, open(out, "w"))
    res = run(os.path.join(SCRIPTS, "score_answers.py"), AEO, "--out", out)
    d = json.load(open(out))
    s = d["summary"]
    assert s["brand_recommended"] == "1/2" and s["share_of_voice"]["Gatehouse"] == "40.0%", s
    assert s["recommended_names_matching_no_tracked_brand"] == {"Okta": 1} and "WARNING" in res.stdout
    assert [r["recommended"] for r in d["answers"] if r["id"] == "p01"] == [["keystone auth", "lumen", "GATEHOUSE"]]
print("score_answers fixture checks passed")

# jam_handoff.py: 8
assert "usage" in run(os.path.join(SCRIPTS, "jam_handoff.py"), "--help").stdout
res = run(os.path.join(SCRIPTS, "jam_handoff.py"), AEO)
onb = json.loads(res.stdout)["onboarding"]
assert onb["locale"] == "uk-en"
assert onb["competitors"][0] == {"name": "Keystone", "domain": "keystone.io", "aliases": ["Keystone Auth"]}
assert onb["notConfusedWith"][0]["domain"] == "lumen.com"
assert "bigger site" not in res.stderr  # gatehouse.co.uk is not a subdomain
assert "unscored" in res.stderr and "alternatives to Keystone" in res.stderr
print("jam_handoff fixture checks passed")
