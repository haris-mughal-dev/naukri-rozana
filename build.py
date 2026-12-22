#!/usr/bin/env python3
"""Naukri Rozana static site builder. No external dependencies.

Usage:
  python3 build.py
  SITE_URL=https://your-domain.example python3 build.py

Reads jobs.json in this folder and regenerates the whole site:
index.html, jobs/<slug>/, category/<slug>/, city/<slug>/,
sitemap.xml, robots.txt, styles.css, app.js
"""
import html
import json
import os
import re
import shutil
from collections import defaultdict
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE_NAME = "Naukri Rozana"
TAGLINE = "Pakistan ki nayi jobs, rozana update"
SITE_URL = os.environ.get("SITE_URL", "https://example.com").rstrip("/")


def slugify(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "job"


def esc(text):
    return html.escape(str(text or ""), quote=True)


def job_slug(job):
    return slugify(job["title"] + " " + job["company"] + " " + job["city"])


def fmt_date(iso):
    if not iso:
        return ""
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    y, m, d = iso.split("-")
    return f"{int(d)} {months[int(m) - 1]} {y}"


CSS = """
:root{--green:#0b6b3a;--green-dark:#074d29;--ink:#17211b;--muted:#5b6b60;--line:#dce5de;--bg:#f6f8f6;--card:#fff;--amber:#fff4d6}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;background:var(--bg);color:var(--ink);line-height:1.55}
a{color:var(--green);text-decoration:none}a:hover{text-decoration:underline}
header{background:linear-gradient(90deg,#053d21,var(--green-dark) 55%,#0b6b3a);color:#fff;padding:16px;border-bottom:4px solid #ffd94d;position:sticky;top:0;z-index:10}
.wrap{max-width:980px;margin:0 auto;padding:0 16px}
.logo{font-size:26px;font-weight:800;color:#fff}.logo span{color:#ffd94d}
.tag{color:#d7ecdd;font-size:14px}
nav{margin-top:8px;display:flex;gap:14px;flex-wrap:wrap}nav a{color:#fff;font-size:14px}
.hero{background:linear-gradient(135deg,#0e8a47,var(--green-dark));color:#fff;padding:36px 0 38px}
.hero h1{margin:0 0 8px;font-size:30px;line-height:1.2}.hero p{margin:0;color:#e2f2e7}
.search{display:grid;gap:10px;margin-top:18px}
.search input,.search select{width:100%;padding:13px 14px;border:0;border-radius:10px;font-size:16px;background:#fff;color:var(--ink)}
@media(min-width:720px){.search{grid-template-columns:2fr 1fr 1fr}}
main{padding:22px 0 40px}
h2{font-size:22px;margin:26px 0 12px}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}
.chip{background:#e7f2ea;border:1px solid #cfe3d5;color:var(--green-dark);padding:6px 12px;border-radius:999px;font-size:14px}
.grid{display:grid;gap:14px}@media(min-width:720px){.grid{grid-template-columns:1fr 1fr}}
.card{background:var(--card);border:1px solid var(--line);border-top:4px solid var(--green);border-radius:14px;padding:18px;box-shadow:0 2px 10px rgba(16,35,26,.06)}
.card h3{margin:0 0 4px;font-size:18px;line-height:1.35}
.company{color:var(--muted);font-size:14px}
.meta{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}
.badge{background:#eef5f0;border-radius:999px;padding:3px 10px;font-size:13px}
.badge.deadline{background:var(--amber)}
.salary{font-weight:700;color:var(--green-dark)}
.card p{margin:8px 0;color:#33413a;font-size:15px}
.actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:12px}
.btn{display:inline-block;background:linear-gradient(135deg,#0e8a47,var(--green));color:#fff!important;padding:13px 22px;border-radius:10px;font-weight:800;font-size:16px;box-shadow:0 4px 14px rgba(11,107,58,.28)}
.btn.wa{background:#128c4b}.btn.ghost{background:#fff;color:var(--green)!important;border:1px solid var(--green)}
.note{background:var(--amber);border:1px solid #ecd27a;border-radius:12px;padding:14px 16px;margin:20px 0}
.detail{background:#fff;border:1px solid var(--line);border-radius:14px;padding:20px}
.detail h1{font-size:26px;line-height:1.3;margin:0 0 6px}
table.facts{width:100%;border-collapse:collapse;margin:16px 0}
table.facts td{border-top:1px solid var(--line);padding:9px 6px;vertical-align:top}
table.facts td:first-child{width:150px;color:var(--muted)}
footer{background:#10231a;color:#cfe0d5;padding:24px 0;font-size:14px}
.small{font-size:13px;color:var(--muted)}
"""

JS = """
(function(){
  var q=document.getElementById('q'),cat=document.getElementById('fcat'),city=document.getElementById('fcity');
  if(!q)return;
  function run(){
    var text=q.value.toLowerCase(),c=cat.value,ci=city.value,shown=0;
    document.querySelectorAll('#alljobs .card').forEach(function(card){
      var ok=(!text||card.dataset.search.indexOf(text)>-1)&&(!c||card.dataset.category===c)&&(!ci||card.dataset.city===ci);
      card.style.display=ok?'':'none'; if(ok)shown++;
    });
    var n=document.getElementById('count'); if(n)n.textContent=shown+' jobs mil gayin';
  }
  [q,cat,city].forEach(function(el){el.addEventListener('input',run);el.addEventListener('change',run);});
})();
"""


def page(title, description, body, path="/", extra_head=""):
    url = SITE_URL + path
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(url)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(url)}">
<link rel="stylesheet" href="/styles.css">
{extra_head}
</head>
<body>
<header><div class="wrap">
<a class="logo" href="/">{SITE_NAME.split()[0]} <span>{SITE_NAME.split()[1]}</span></a>
<div class="tag">{TAGLINE}. Apply karna bilkul free hai.</div>
<nav><a href="/">Home</a><a href="/#categories">Categories</a><a href="/#cities">Sheher</a><a href="/#alljobs">Sab Jobs</a></nav>
</div></header>
{body}
<footer><div class="wrap">
<p><strong>{SITE_NAME}</strong> par Pakistan ki nayi jobs rozana lagti hain. Har job ka apply link asal source par jata hai.</p>
<p>Apply karna free hai. Fee mangne wali job fake hoti hai, paisay kabhi na dein. Apply se pehle deadline aur details asal source par dobara check kar lein.</p>
<p class="small">Disclaimer: Ye ek private jobs website hai, Government of Pakistan ki official website nahi hai. Har job ka apply link asal employer ya job source par jata hai.</p>
</div></footer>
<script src="/app.js"></script>
</body>
</html>
"""


def card(job):
    slug = job_slug(job)
    search = esc((job["title"] + " " + job["company"] + " " + job["city"] + " " + job["category"]).lower())
    salary = f'<div class="salary">{esc(job["salary"])}</div>' if job.get("salary") else ""
    deadline = f'<span class="badge deadline">Last date: {fmt_date(job["deadline"])}</span>' if job.get("deadline") else ""
    wa_text = quote(f"{job['title']} - {job['company']}, {job['city']}\n{SITE_URL}/jobs/{slug}/")
    return f"""<article class="card" data-category="{esc(job['category'])}" data-city="{esc(job['city'])}" data-search="{search}">
<h3><a href="/jobs/{slug}/">{esc(job['title'])}</a></h3>
<div class="company">{esc(job['company'])} - {esc(job['city'])}</div>
<div class="meta"><span class="badge">{esc(job['category'])}</span><span class="badge">{esc(job['type'])}</span>{deadline}</div>
{salary}
<p>{esc(job['summary'])}</p>
<div class="actions"><a class="btn" href="{esc(job['url'])}" target="_blank" rel="noopener nofollow">Apply Now</a>
<a class="btn ghost" href="/jobs/{slug}/">Details</a>
<a class="btn wa" href="https://wa.me/?text={wa_text}" target="_blank" rel="noopener">WhatsApp share</a></div>
</article>"""


def listing_page(title, heading, intro, jobs, path):
    cards = "\n".join(card(j) for j in jobs) or "<p>Abhi is me koi job nahi hai. Kal dobara check karein, nayi jobs roz lagti hain.</p>"
    body = f"""<main><div class="wrap">
<h2>{esc(heading)}</h2><p>{esc(intro)}</p>
<div class="grid">{cards}</div>
<div class="note"><strong>Yaad rakhein:</strong> Apply karna free hai. Fee mangne wali job fake hoti hai.</div>
</div></main>"""
    return page(title, intro, body, path)


def job_page(job):
    slug = job_slug(job)
    path = f"/jobs/{slug}/"
    title = f"{job['title']} Jobs in {job['city']} - {job['company']} | {SITE_NAME}"
    desc = f"{job['title']} at {job['company']}, {job['city']}. {job['summary']}"[:300]
    wa_text = quote(f"{job['title']} - {job['company']}, {job['city']}\n{SITE_URL}{path}")
    rows = [
        ("Company", job["company"]), ("Sheher", job["city"]),
        ("Category", job["category"]), ("Job type", job["type"]),
        ("Salary", job.get("salary") or "Source par nahi di gayi"),
        ("Posted", fmt_date(job.get("posted")) or "Source par nahi di gayi"),
        ("Last date", fmt_date(job.get("deadline")) or "Source par nahi di gayi"),
        ("Source", job.get("source", "")),
    ]
    facts = "\n".join(f"<tr><td>{esc(k)}</td><td>{esc(v)}</td></tr>" for k, v in rows)
    schema = {
        "@context": "https://schema.org", "@type": "JobPosting",
        "title": job["title"], "description": job["summary"],
        "hiringOrganization": {"@type": "Organization", "name": job["company"]},
        "jobLocation": {"@type": "Place", "address": {
            "@type": "PostalAddress", "addressLocality": job["city"],
            "addressCountry": "PK"}},
        "url": SITE_URL + path,
    }
    if job.get("posted"):
        schema["datePosted"] = job["posted"]
    if job.get("deadline"):
        schema["validThrough"] = job["deadline"]
    emp = job["type"].lower()
    schema["employmentType"] = ("INTERN" if "intern" in emp else
                                "CONTRACTOR" if "contract" in emp else "FULL_TIME")
    if job["city"] == "Remote":
        schema["jobLocationType"] = "TELECOMMUTE"
        schema["applicantLocationRequirements"] = {"@type": "Country", "name": "Pakistan"}
    if job.get("salary_min"):
        schema["baseSalary"] = {"@type": "MonetaryAmount", "currency": "PKR",
            "value": {"@type": "QuantitativeValue", "minValue": job["salary_min"],
                      "maxValue": job.get("salary_max", job["salary_min"]),
                      "unitText": "MONTH"}}
    extra = '<script type="application/ld+json">' + json.dumps(schema, ensure_ascii=False) + "</script>"
    body = f"""<main><div class="wrap"><article class="detail">
<p class="small"><a href="/">Home</a> / <a href="/category/{slugify(job['category'])}/">{esc(job['category'])}</a> / <a href="/city/{slugify(job['city'])}/">{esc(job['city'])}</a></p>
<h1>{esc(job['title'])}</h1>
<div class="company">{esc(job['company'])} - {esc(job['city'])}</div>
<table class="facts">{facts}</table>
<h2>Job ki tafseel</h2><p>{esc(job['summary'])}</p>
<p>Poori details aur apply karne ke liye asal source par jayein. Apply se pehle deadline dobara check kar lein.</p>
<div class="actions"><a class="btn" href="{esc(job['url'])}" target="_blank" rel="noopener nofollow">Apply Now</a>
<a class="btn wa" href="https://wa.me/?text={wa_text}" target="_blank" rel="noopener">WhatsApp share</a></div>
<div class="note"><strong>Apply karna free hai.</strong> Fee mangne wali job fake hoti hai, paisay kabhi na dein.</div>
</article></div></main>"""
    return page(title, desc, body, path, extra)


def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)


def main():
    with open(os.path.join(ROOT, "jobs.json"), encoding="utf-8") as f:
        jobs = json.load(f)
    jobs.sort(key=lambda j: (j.get("added_on", ""), j.get("posted", "")), reverse=True)
    # clear generated folders so removed jobs disappear
    for folder in ("jobs", "category", "city"):
        shutil.rmtree(os.path.join(ROOT, folder), ignore_errors=True)

    categories = defaultdict(list)
    cities = defaultdict(list)
    for job in jobs:
        categories[job["category"]].append(job)
        cities[job["city"]].append(job)

    urls = ["/"]
    for job in jobs:
        slug = job_slug(job)
        write(f"jobs/{slug}/index.html", job_page(job))
        urls.append(f"/jobs/{slug}/")
    for name, items in sorted(categories.items()):
        slug = slugify(name)
        write(f"category/{slug}/index.html", listing_page(
            f"{name} Jobs in Pakistan | {SITE_NAME}",
            f"{name} Jobs in Pakistan",
            f"Pakistan me {name} ki nayi jobs. Har job par Apply Now dabayein aur asal source se free apply karein.",
            items, f"/category/{slug}/"))
        urls.append(f"/category/{slug}/")
    for name, items in sorted(cities.items()):
        slug = slugify(name)
        write(f"city/{slug}/index.html", listing_page(
            f"Jobs in {name}, Pakistan | {SITE_NAME}",
            f"Jobs in {name}",
            f"{name} me nayi jobs, government, bank, IT, sales, teaching aur internship. Apply karna free hai.",
            items, f"/city/{slug}/"))
        urls.append(f"/city/{slug}/")

    newest = jobs[:6]
    cat_options = "".join(f'<option value="{esc(c)}">{esc(c)}</option>' for c in sorted(categories))
    city_options = "".join(f'<option value="{esc(c)}">{esc(c)}</option>' for c in sorted(cities))
    cat_chips = "".join(f'<a class="chip" href="/category/{slugify(c)}/">{esc(c)} ({len(categories[c])})</a>' for c in sorted(categories))
    city_chips = "".join(f'<a class="chip" href="/city/{slugify(c)}/">{esc(c)} ({len(cities[c])})</a>' for c in sorted(cities))
    body = f"""<section class="hero"><div class="wrap">
<h1>Pakistan ki nayi jobs, ek hi jagah</h1>
<p>Government, bank, IT, sales, teaching, healthcare, remote aur internship jobs. Roz nayi jobs lagti hain, apply karna bilkul free hai.</p>
<div class="search">
<input id="q" type="search" placeholder="Job, company ya sheher likhein, jaise bank Lahore">
<select id="fcat"><option value="">Sab categories</option>{cat_options}</select>
<select id="fcity"><option value="">Sab sheher</option>{city_options}</select>
</div></div></section>
<main><div class="wrap">
<div class="note"><strong>Apply karna free hai.</strong> Fee mangne wali job fake hoti hai, paisay kabhi na dein.</div>
<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(150px,1fr));margin:18px 0">
<div class="card"><strong style="font-size:26px;color:var(--green-dark)">{len(jobs)}</strong><div class="company">Jobs abhi live hain</div></div>
<div class="card"><strong style="font-size:26px;color:var(--green-dark)">{len(categories)}</strong><div class="company">Categories</div></div>
<div class="card"><strong style="font-size:26px;color:var(--green-dark)">{len(cities)}</strong><div class="company">Sheher aur Remote</div></div>
<div class="card"><strong style="font-size:26px;color:var(--green-dark)">Free</strong><div class="company">Apply karna bilkul free</div></div>
</div>
<h2>Aaj ki nayi jobs</h2>
<p class="small">Ye jobs aaj page par add hui hain. Last date se pehle apply kar dein.</p>
<div class="grid">{''.join(card(j) for j in newest)}</div>
<h2 id="categories">Category se jobs dekhein</h2>
<div class="chips">{cat_chips}</div>
<h2 id="cities">Sheher se jobs dekhein</h2>
<div class="chips">{city_chips}</div>
<h2 id="alljobs">Sab jobs</h2>
<p class="small" id="count"></p>
<div class="grid">{''.join(card(j) for j in jobs)}</div>
</div></main>"""
    write("index.html", page(
        f"Jobs in Pakistan - Government, Bank, IT, Internship | {SITE_NAME}",
        "Pakistan ki nayi jobs rozana update. Government, bank, IT, sales, teaching, healthcare, remote aur internship jobs Lahore, Karachi, Islamabad aur pure Pakistan me. Apply karna free hai.",
        body, "/"))
    write("styles.css", CSS)
    write("app.js", JS)
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sitemap.append(f"<url><loc>{esc(SITE_URL + u)}</loc></url>")
    sitemap.append("</urlset>")
    write("sitemap.xml", "\n".join(sitemap) + "\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    print(f"Built {len(jobs)} jobs, {len(categories)} categories, {len(cities)} cities, {len(urls)} sitemap URLs")
    print(f"SITE_URL={SITE_URL}")


if __name__ == "__main__":
    main()
