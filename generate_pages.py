#!/usr/bin/env python3
"""Generate static SEO parish pages + sitemap from parishes.geojson."""
import json, os, re, html

SITE   = "https://orthodoxviewer.com"   # your production URL
SRC    = "parishes.geojson"
OUTDIR = "p"                            # short dir: /p/<fid>/ keeps URLs tidy

def esc(v):
    return html.escape(str(v)) if v not in (None, "") else ""

def slug(text):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-",
             (text or "").lower())).strip("-")

HEAD = """<!DOCTYPE html><html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<style>body{{font-family:system-ui,sans-serif;max-width:46rem;margin:2rem auto;
padding:0 1rem;line-height:1.5;color:#222}}.meta{{color:#444}}.btn{{display:inline-block;
padding:.6rem 1rem;background:#6d4aff;color:#fff;border-radius:6px;text-decoration:none}}
footer{{margin-top:2rem;color:#777;font-size:.85rem}}</style>
{jsonld}</head><body>"""

def jsonld(p):
    addr = {k: v for k, v in {
            "@type":"PostalAddress",
            "streetAddress":p.get("address"),
            "addressLocality":p.get("city"),
            "addressRegion":p.get("state"),
            "postalCode":p.get("zip"),
            "addressCountry": "BS" if p.get("state") == "Bahamas" else ("CA" if p.get("state") in
                ("BC","AB","SK","MB","ON","QC","NB","NS","PE","NL","YT","NT","NU") else "US")
            }.items() if v not in (None, "")}
    obj = {"@context":"https://schema.org","@type":"Church",
           "name":p.get("title")}
    for k, v in (("address",addr),("url",p.get("website")),
                 ("telephone",p.get("phone"))):
        if v: obj[k] = v
    return ('<script type="application/ld+json">' +
            json.dumps(obj) + "</script>")

def parish_page(feat):
    p  = feat["properties"]
    lon, lat = feat["geometry"]["coordinates"]
    fid = p["fid"]
    title = esc(p["title"])
    place = ", ".join(esc(x) for x in (p.get("city"), p.get("state")) if x)
    desc  = f"{p['title']} — {p.get('jurisdiction')} parish in {place}. " \
            f"View drivetime coverage and nearby Orthodox churches."
    hdr = HEAD.format(title=f"{title} | Orthodox Parish",
                      desc=esc(desc), canonical=f"{SITE}/{OUTDIR}/{fid}/",
                      jsonld=jsonld(p))
    closed = ("<p><strong>Note:</strong> this parish is marked as closed "
              "in our records.</p>" if p.get("status") == "closed" else "")
    rows = "".join(
        f"<dt>{k.title()}</dt><dd>{esc(p[k]) or '—'}</dd>"
        for k in ("jurisdiction","address","city","state","zip","phone") )
    site_link = (f'<dt>Website</dt><dd><a href="{html.escape(p["website"])}">'
                 f'{esc(p["website"])}</a></dd>') if p.get("website") else ""
    map_url = f"../../index.html#fid={fid}@{lon:.6f},{lat:.6f}"
    return f"""{hdr}
<h1>{title}</h1>
<p class="meta">Orthodox church in {place or 'North America'}</p>
<p>{title} is a parish of the {esc(p.get('jurisdiction'))} in {place}.
See how far you can drive and still reach it, and find other Orthodox
churches nearby, on the interactive map.</p>{closed}
<p><a class="btn" href="{map_url}">View {title} on the map</a></p>
<dl>{rows}{site_link}</dl>
<footer>Data: community-submitted and Assembly of Canonical Orthodox Bishops.
<a href="../../index.html">Orthodox Parish Viewer</a></footer>
</body></html>"""

STATE_DISPLAY = {"Bahamas": "The Bahamas"}

def state_index(name, feats):
    disp = STATE_DISPLAY.get(name, name)
    pgs = sorted(feats, key=lambda f: (f["properties"].get("city") or "",
                                       f["properties"]["title"]))
    items = "".join(
        f'<li><a href="../{OUTDIR}/{f["properties"]["fid"]}/">'
        f'{esc(f["properties"]["title"])}</a> — {esc(f["properties"].get("city"))}</li>'
        for f in pgs)
    hdr = HEAD.format(
        title=f"Orthodox Churches in {esc(disp)}",
        desc=f"Directory of {len(feats)} Orthodox Christian parishes in {esc(disp)}, "
             "with drivetime accessibility on an interactive map.",
        canonical=f"{SITE}/orthodox-churches-{slug(name)}/", jsonld="")
    return f"""{hdr}<h1>Orthodox Churches in {esc(disp)}</h1>
<p>{len(feats)} parishes listed. <a href="../index.html">Open the full map</a>.</p>
<ul>{items}</ul>
<footer><a href="../index.html">Orthodox Parish Viewer</a></footer></body></html>"""

def main():
    data = json.load(open(SRC))
    feats = data["features"] if isinstance(data, dict) else data
    sitemap = [f"{SITE}/"]
    by_state = {}

    for f in feats:
        fid = f["properties"]["fid"]
        path = os.path.join(OUTDIR, str(fid))
        os.makedirs(path, exist_ok=True)
        open(os.path.join(path, "index.html"), "w").write(parish_page(f))
        sitemap.append(f"{SITE}/{OUTDIR}/{fid}/")
        st = f["properties"].get("state")
        if st: by_state.setdefault(st, []).append(f)

    for st, fl in by_state.items():
        d = f"orthodox-churches-{slug(st)}"
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w").write(state_index(st, fl))
        sitemap.append(f"{SITE}/{d}/")

    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    xml += [f"<url><loc>{u}</loc></url>" for u in sorted(sitemap)]
    xml.append("</urlset>")
    open("sitemap.xml", "w").write("\n".join(xml))
    print(f"generated {len(feats)} parish pages, "
          f"{len(by_state)} state indexes, sitemap with {len(sitemap)} urls")

if __name__ == "__main__":
    main()
