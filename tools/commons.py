# -*- coding: utf-8 -*-
"""Helpers API Wikimedia Commons (recherche, metadonnees, licences)."""
import re, time, html, json, sys, requests

API = "https://commons.wikimedia.org/w/api.php"
S = requests.Session()
S.headers["User-Agent"] = "RadiologyStudyApp/1.0 (educational; python-requests)"
PAUSE = 3.0

def _get(params):
    params = dict(params, format="json", formatversion="2")
    for attempt in range(8):
        r = S.get(API, params=params, timeout=40)
        d = None
        if r.status_code == 200:
            try: d = r.json()
            except ValueError: d = None
        if d is not None and "error" not in d:
            time.sleep(PAUSE)
            return d
        code = d["error"].get("code") if d else r.status_code
        print("  [api]", code, file=sys.stderr)
        if code == "cirrussearch-too-busy-error": raise Busy(str(params.get("srsearch") or params.get("gsrsearch")))
        try: wait = int(r.headers.get("Retry-After", 0))
        except ValueError: wait = 0
        time.sleep(max(wait, 20 * (attempt + 1)))
    raise RuntimeError("API indisponible")

class Busy(Exception): pass

def allcats(prefix):
    out, cont = [], {}
    while True:
        d = _get(dict(action="query", list="allcategories", acprefix=prefix, aclimit=500, acprop="size", **cont))
        out += [(c["category"], c.get("files", 0)) for c in d["query"]["allcategories"]]
        cont = d.get("continue")
        if not cont: return out

def allimages(prefix, limit=200):
    d = _get(dict(action="query", list="allimages", aiprefix=prefix, ailimit=limit))
    return [x["name"] for x in d["query"]["allimages"]]

def strip(s):
    if not s: return ""
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()

def license_ok(short, usage=""):
    s = (short or "").lower().strip()
    if not s: return False
    if re.search(r"\bnc\b|\bnd\b|-nc|-nd|fair use|non-free|copyrighted", s): return False
    if s.startswith("cc0") or "public domain" in s or s == "pd" or s.startswith("pd-") or s.startswith("pd "): return True
    if re.match(r"cc[ -]by([ -]sa)?([ -]\d|$)", s): return True
    return False

def info(pages):
    out = []
    for p in pages:
        ii = (p.get("imageinfo") or [None])[0]
        if not ii: continue
        em = ii.get("extmetadata", {})
        g = lambda k: strip(em.get(k, {}).get("value", ""))
        out.append({
            "title": p["title"], "w": ii.get("width"), "h": ii.get("height"), "mime": ii.get("mime"),
            "thumb": ii.get("thumburl") or ii.get("url"), "url": ii.get("url"),
            "page": ii.get("descriptionurl"),
            "license": g("LicenseShortName"), "licenseUrl": g("LicenseUrl"),
            "author": g("Artist"), "credit": g("Credit"), "desc": g("ImageDescription"),
            "restrictions": g("Restrictions"), "usage": g("UsageTerms"),
            "cats": g("Categories"),
        })
    return out

IIPROP = {"prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 1400}

def search(q, limit=20, tries=4):
    """list=search (leger) puis imageinfo par titres. Leve Busy si le moteur reste sature."""
    for attempt in range(tries):
        try:
            d = _get(dict(action="query", list="search", srsearch=q, srnamespace=6, srlimit=limit))
        except Busy:
            time.sleep(8 + 6 * attempt); continue
        ts = [x["title"] for x in d["query"]["search"]]
        got = {it["title"]: it for it in titles(ts)} if ts else {}
        return [got[t] for t in ts if t in got]
    raise Busy(q)

def category(cat, limit=50, maxpages=3):
    if not cat.startswith("Category:"): cat = "Category:" + cat
    out, cont = [], {}
    for _ in range(maxpages):
        d = _get(dict(IIPROP, action="query", generator="categorymembers", gcmtitle=cat, gcmtype="file", gcmlimit=limit, **cont))
        out += info(d.get("query", {}).get("pages", []))
        cont = d.get("continue")
        if not cont: break
    return out

def subcats(cat):
    if not cat.startswith("Category:"): cat = "Category:" + cat
    d = _get(dict(action="query", list="categorymembers", cmtitle=cat, cmtype="subcat", cmlimit=200))
    return [m["title"] for m in d.get("query", {}).get("categorymembers", [])]

def titles(ts):
    out = []
    for i in range(0, len(ts), 20):
        d = _get(dict(IIPROP, action="query", titles="|".join(ts[i:i+20])))
        out += info(d.get("query", {}).get("pages", []))
    return out

def show(items, desc=70, only_ok=True):
    for it in items:
        ok = license_ok(it["license"])
        if only_ok and not ok: continue
        if it["mime"] not in ("image/jpeg", "image/png", "image/gif", "image/tiff"): continue
        print(f'{it["title"][5:]} | {it["w"]}x{it["h"]} | {it["license"]} | {it["author"][:25]} | {it["desc"][:desc]}')

if __name__ == "__main__":
    # usage: commons.py s "query" ["query2"...]  |  c "Category" ... | sc "Category"
    sys.stdout.reconfigure(encoding="utf-8")
    mode = sys.argv[1]
    for a in sys.argv[2:]:
        print("##", a)
        if mode == "s": show(search(a))
        elif mode == "c": show(category(a))
        elif mode == "sc": print("\n".join(subcats(a)))
