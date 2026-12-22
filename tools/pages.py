"""Generate the SEO landing pages, privacy policy, 404, sitemap and hosting files for the ShipItToSpace site.
Run from the tools folder:  python3 pages.py  (writes into the site folder one level up)."""
import json, html, os, datetime

OUT = os.environ.get('SITE_DIR', '..')
DOMAIN = 'https://shipitto.space'
TODAY = datetime.date(2026, 12, 11)
E = html.escape
TICK = '<svg width="18" height="18" viewBox="0 0 16 16" fill="none" stroke="#1F7A44" stroke-width="2" aria-hidden="true"><path d="M3 8.5l3 3 7-7"/></svg>'
LOGO = '<svg width="26" height="26" viewBox="0 0 26 26" aria-hidden="true"><circle cx="13" cy="13" r="12" fill="#FF5B1F"/><circle cx="13" cy="13" r="4.2" fill="#fff"/><ellipse cx="13" cy="13" rx="10" ry="3.8" fill="none" stroke="#fff" stroke-width="1.4" transform="rotate(-28 13 13)"/></svg>'

CSS = '''
:root{--ink:#0E1116;--mut:#525866;--dim:#6B7180;--line:#E7E8EC;--soft:#F5F6F8;--night:#090B10;--acc:#FF5B1F;--acc2:#D9470F}
*{box-sizing:border-box;min-width:0}html{scroll-behavior:smooth}
body{margin:0;background:#fff;color:var(--ink);font:16px/1.65 Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased;overflow-x:clip}
h1,h2,h3{margin:0;letter-spacing:-.025em;text-wrap:balance;font-weight:600}a{color:inherit}img{display:block;max-width:100%;height:auto}
.wrap{max-width:1140px;margin:0 auto;padding:0 32px}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 22px;border-radius:999px;font:600 15px Inter,sans-serif;text-decoration:none;background:var(--acc);color:#fff}.btn:hover{background:var(--acc2)}
.btn.ln{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.28)}
:focus-visible{outline:2px solid var(--acc);outline-offset:3px}
.nav{position:sticky;top:0;z-index:10;background:rgba(255,255,255,.92);backdrop-filter:blur(14px);box-shadow:0 1px 0 var(--line)}
.nav .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px;height:68px}
.logo{display:flex;align-items:center;gap:10px;font-weight:700;font-size:18px;text-decoration:none}
.links{display:flex;align-items:center;gap:24px;font-size:15px}.links a:not(.btn){color:var(--mut);text-decoration:none}.links a:not(.btn):hover{color:var(--ink)}
@media(max-width:800px){.links a:not(.btn){display:none}}
.hero{position:relative;color:#fff;background:var(--night) center/cover;padding:clamp(80px,12vw,150px) 0 clamp(56px,8vw,96px)}
.hero::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(9,11,16,.92),rgba(9,11,16,.55) 60%,rgba(9,11,16,.25))}
.hero .wrap{position:relative;z-index:1}
.crumb{font-size:14px;color:rgba(255,255,255,.65);margin-bottom:18px}.crumb a{color:rgba(255,255,255,.85);text-decoration:none}
.hero h1{font-size:clamp(38px,5.4vw,64px);line-height:1.04;letter-spacing:-.04em;max-width:820px}
.hero p{font-size:clamp(17px,1.6vw,20px);color:rgba(255,255,255,.8);max-width:620px;margin:22px 0 32px}
.cta{display:flex;flex-wrap:wrap;gap:12px}
.band{padding:clamp(56px,8vw,96px) 0}.soft{background:var(--soft)}
.eyebrow{font-size:14px;font-weight:600;color:var(--acc2);margin-bottom:12px}
.h2{font-size:clamp(28px,3.4vw,40px);line-height:1.1}
.lead{font-size:18px;color:var(--mut);max-width:680px;margin:16px 0 0}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:40px}
.grid div{border:1px solid var(--line);border-radius:18px;padding:22px;background:#fff}.grid h3{font-size:18px;margin-bottom:6px}.grid p{margin:0;color:var(--mut);font-size:15px}
@media(max-width:900px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:560px){.grid{grid-template-columns:minmax(0,1fr)}}
.split{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:48px;align-items:center}
.split img{border-radius:20px;width:100%}
.ticks{list-style:none;margin:20px 0 0;padding:0;display:grid;gap:12px}.ticks li{display:flex;gap:12px;align-items:flex-start}.ticks svg{flex:none;margin-top:4px}
@media(max-width:860px){.split{grid-template-columns:minmax(0,1fr)}}
.qs{display:flex;flex-wrap:wrap;gap:10px;margin-top:28px}.qs span{border:1px solid var(--line);border-radius:999px;padding:10px 16px;font-size:15px;background:#fff}
.faq{max-width:820px}.faq details{border-bottom:1px solid var(--line);padding:20px 0}.faq details:first-of-type{border-top:1px solid var(--line);margin-top:28px}
.faq summary{cursor:pointer;font-size:18px;font-weight:600}.faq p{margin:10px 0 0;color:var(--mut)}
.end{background:var(--night);color:#fff;border-radius:28px;padding:clamp(32px,5vw,64px);display:flex;flex-wrap:wrap;gap:28px;align-items:center;justify-content:space-between}
.end p{color:rgba(255,255,255,.72);margin:10px 0 0;max-width:560px}
.prose{max-width:760px}.prose h2{font-size:24px;margin:40px 0 10px}.prose p,.prose li{color:#33373F}.prose ul{padding-left:20px}
.foot{border-top:1px solid var(--line);margin-top:clamp(56px,8vw,96px)}
.fg{display:flex;flex-wrap:wrap;justify-content:space-between;gap:24px;padding-top:36px;padding-bottom:36px;font-size:14px;color:var(--dim)}
.fg nav{display:flex;flex-wrap:wrap;gap:8px 20px}.fg a{color:var(--mut);text-decoration:none}.fg a:hover{color:var(--ink)}
@media(max-width:600px){.wrap{padding:0 20px}}
'''


def page(slug, title, desc, body, ld=None, robots='index,follow', canonical=True):
    url = f'{DOMAIN}/' + ('' if slug == 'index' else slug)
    ld_json = json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c") if ld else ''
    head_ld = '<script type="application/ld+json">' + ld_json + '</script>' if ld else ''
    return f'''<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
{f'<link rel="canonical" href="{url}">' if canonical else ''}
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#090B10">
<meta property="og:type" content="website"><meta property="og:site_name" content="ShipItToSpace"><meta property="og:locale" content="en_GB">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMAIN}/media/og-image.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.ico" sizes="48x48"><link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="apple-touch-icon.png"><link rel="manifest" href="site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>{CSS}</style>
{head_ld}
</head>
<body>
<header class="nav"><nav class="wrap" aria-label="Main">
<a class="logo" href="index.html">{LOGO}ShipItToSpace</a>
<div class="links"><a href="index.html#services">Services</a><a href="index.html#industries">Industries</a><a href="index.html#pricing">Pricing</a><a href="index.html#launch">Launch</a><a href="index.html#f-017">Live demo</a><a class="btn" href="index.html#snapshot">Free snapshot</a></div>
</nav></header>
<main>
{body}
</main>
<footer class="foot"><div class="wrap fg">
<span>© {TODAY.year} ShipItToSpace · Earth observation and satellite data analysis, Guernsey, Channel Islands</span>
<nav aria-label="Footer"><a href="index.html">Home</a><a href="agriculture.html">Agriculture</a><a href="coasts-and-water.html">Coasts and water</a><a href="planning-and-property.html">Planning and property</a><a href="insurance-and-esg.html">Insurance and ESG</a><a href="privacy.html">Privacy</a><a href="index.html#contact">Contact</a></nav>
</div></footer>
</body>
</html>
'''


INDUSTRIES = [
 dict(slug='agriculture', name='Agriculture', img='use-crops.jpg', img2='svc-dashboards.jpg',
  title='Satellite Crop Monitoring for Farms | ShipItToSpace',
  desc='Field-by-field crop health from satellite data. NDVI dashboards, stress alerts and season comparisons for farms, estates, agronomists and food buyers.',
  h1='Satellite crop monitoring, field by field.',
  intro='See which fields are thriving and which need attention, every few days, without walking every acre. We turn free Sentinel-2 imagery into crop-health dashboards and alerts your team can act on.',
  measure=[('Crop health (NDVI)','A vegetation index for every field, refreshed with each satellite pass.'),('Stress hotspots','Fields or zones growing below what their crop normally manages.'),('Green-up and harvest timing','When each field greened up, peaked and was cut.'),('Waterlogging and soil moisture','Radar sees wet ground through cloud, day or night.'),('Grass and grazing cover','How much grass is available across paddocks and estates.'),('Season on season','This year against previous years, back to 2015 or earlier.')],
  who=['Farms, estates and land managers','Agronomists and farm advisers','Food buyers, co-ops and processors','Agricultural lenders and insurers'],
  get=['Live dashboard with a map, field list and alerts','Weekly “needs attention” list by email','Field-level history you can export to farm software','A method you own and can repeat'],
  qs=['Which fields are struggling this week?','Did the new drilling date pay off?','How does this season compare to last year?','Where should the agronomist walk first?'],
  faq=[('How accurate is satellite crop monitoring?','Sentinel-2 measures every 10 m, which is enough to see differences within a field. It shows where to look, not what is wrong, so it works best alongside a visit or your own field records.'),('Do we need to install anything?','No. The data comes from satellites, so there is no hardware. You share field boundaries, or we draw them from the imagery.'),('What about cloudy weeks?','Cloudy areas are masked out and filled from the next clear pass. Radar from Sentinel-1 keeps working through cloud for moisture and some crop measures.')]),
 dict(slug='coasts-and-water', name='Coasts and water', img='use-coast.jpg', img2='svc-apps.jpg',
  title='Coastal & Flood Monitoring from Satellite | ShipItToSpace',
  desc='Track shoreline change, flood extent, reservoir levels and water quality from satellite data. Maps, dashboards and alerts for coastal and water teams.',
  h1='Coasts and water, measured from orbit.',
  intro='Water is easy to see from space and hard to keep track of on the ground. We map shorelines, floods, reservoirs and water quality over time, so you can show what changed and where to act.',
  measure=[('Shoreline position','Where the coastline sits each year, and how fast it moves.'),('Flood extent','Radar maps floodwater through cloud, during and after an event.'),('Reservoir and lake area','How much open water you have, pass by pass.'),('Water quality signals','Turbidity, sediment plumes and algal bloom indicators.'),('Intertidal change','Sandbanks, mudflats and saltmarsh, mapped over seasons.'),('Long-term trends','Decades of Landsat archive for the bigger picture.')],
  who=['Harbours and coastal authorities','Water utilities and reservoir owners','Environmental agencies and NGOs','Insurers and property owners near water'],
  get=['Shoreline and flood maps for reports and planning','Dashboards with alerts when water levels change','GIS-ready data: GeoTIFF and GeoJSON','Before-and-after evidence after storms'],
  qs=['How much has this beach moved since 2015?','How far did the flood actually reach?','Is the reservoir lower than this time last year?','Where are the sediment plumes coming from?'],
  faq=[('Can satellites see floods through cloud?','Yes. Radar satellites such as Sentinel-1 see through cloud and at night, which is when most floods happen.'),('How precise is shoreline mapping?','With free 10 m imagery, trends over several years are reliable. For precise surveys we combine it with very-high-resolution commercial imagery or your own survey data.'),('Can you monitor water quality?','We map indicators such as turbidity and chlorophyll. They show where and when to sample, and work best alongside lab testing.')]),
 dict(slug='planning-and-property', name='Planning and property', img='use-urban.jpg', img2='svc-analysis.jpg',
  title='Land-Use & Construction Monitoring | ShipItToSpace',
  desc='Detect new construction, land-use change, green space loss and urban heat from satellite imagery, for planners, developers and property teams.',
  h1='See what changed on the ground, without a site visit.',
  intro='Satellites revisit every place on Earth every few days. We turn that record into clear evidence of new building, cleared land, green space and heat, across one site or a whole portfolio.',
  measure=[('New construction','Ground cleared, foundations laid and buildings appearing.'),('Land-use change','Fields to housing, green space to hard standing.'),('Trees and green space','Canopy and green cover, tracked over time.'),('Urban heat','Surface temperature from Landsat thermal bands.'),('Hard surfaces','Impermeable area for drainage and flood planning.'),('Portfolio watch','Every site you own, checked on every pass.')],
  who=['Planning and enforcement teams','Developers and land promoters','Property and infrastructure owners','Consultants who need independent evidence'],
  get=['Dated before-and-after imagery for each change','Change maps and area figures you can quote','Alerts when activity starts on a watched site','Exports for GIS and planning systems'],
  qs=['When did work start on this site?','How much green space has the town lost?','Which of our sites have changed this quarter?','Where are the hottest streets in summer?'],
  faq=[('Can you see individual buildings?','Free 10 m data shows new building and cleared land clearly at site scale. For detail on individual structures we add very-high-resolution commercial imagery.'),('Is satellite evidence admissible?','Dated imagery is widely used as supporting evidence. We document sources, dates and methods so it can be checked.'),('How far back can you look?','Sentinel-2 goes back to 2015, and Landsat to 1972 at coarser detail.')]),
 dict(slug='insurance-and-esg', name='Insurance and ESG', img='use-risk.jpg', img2='cmp-change.jpg',
  title='Satellite Evidence for Insurance & ESG | ShipItToSpace',
  desc='Independent satellite evidence for claims, flood and wildfire footprints, deforestation checks and ESG reporting, across one site or a portfolio.',
  h1='Independent evidence, from above.',
  intro='When you need to know what happened, where and when, satellites have usually already looked. We turn that archive into clear before-and-after evidence for claims, due diligence and sustainability reporting.',
  measure=[('Flood and wildfire footprints','The extent of an event, mapped from radar and optical data.'),('Before-and-after evidence','Dated imagery either side of a claimed event.'),('Deforestation checks','Land conversion since a cut-off date, for supply-chain due diligence.'),('Asset exposure','Which sites sit in areas that flood, burn or subside.'),('Vegetation and biodiversity proxies','Habitat cover and condition over time.'),('Portfolio monitoring','Every insured or financed site, watched automatically.')],
  who=['Insurers, brokers and loss adjusters','Lenders and investors','Sustainability and ESG teams','Supply-chain and procurement teams'],
  get=['Evidence packs with dated imagery and maps','Exposure scores across a portfolio','Deforestation-free checks with documented method','APIs to feed your own risk models'],
  qs=['Was this field really flooded on that date?','Has any of our supply chain cleared forest since 2020?','Which properties sit in last winter’s flood extent?','How has habitat cover changed on our land?'],
  faq=[('Can satellite data support a claim?','Dated, independent imagery is strong supporting evidence for what happened on the ground. We document sources and methods so it stands up to review.'),('Can you help with deforestation due diligence?','Yes. We check land conversion against a cut-off date for each plot and document how it was done, for regulations such as the EU Deforestation Regulation.'),('Does it work across many sites?','That is where satellites shine. The same check runs across hundreds or thousands of locations.')]),
]


def industry(d):
    url = f'{DOMAIN}/{d["slug"]}'
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Service", "name": d['h1'].rstrip('.'), "serviceType": f"Satellite data analysis for {d['name'].lower()}", "description": d['desc'], "url": url,
         "provider": {"@type": "Organization", "@id": DOMAIN + "/#org", "name": "ShipItToSpace", "url": DOMAIN + "/"}, "areaServed": "Europe"},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"}, {"@type": "ListItem", "position": 2, "name": d['name'], "item": url}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d['faq']]}]}
    body = f'''<section class="hero" style="background-image:url(media/{d["img"]})"><div class="wrap">
<div class="crumb"><a href="index.html">Home</a> / {E(d["name"])}</div>
<h1>{E(d["h1"])}</h1><p>{E(d["intro"])}</p>
<div class="cta"><a class="btn" href="index.html#snapshot">Get a free satellite snapshot</a><a class="btn ln" href="index.html#f-017">See a live dashboard</a></div>
</div></section>
<section class="band"><div class="wrap">
<div class="eyebrow">What we measure</div><h2 class="h2">What satellites can tell you about {E(d["name"].lower())}.</h2>
<div class="grid">{"".join(f'<div><h3>{E(a)}</h3><p>{E(b)}</p></div>' for a, b in d["measure"])}</div>
</div></section>
<section class="band soft"><div class="wrap split">
<div><div class="eyebrow">Who it's for</div><h2 class="h2">Built for teams who need answers, not raw imagery.</h2>
<ul class="ticks">{"".join(f'<li>{TICK}{E(x)}</li>' for x in d["who"])}</ul>
<h3 style="font-size:20px;margin-top:32px">What you get</h3><ul class="ticks">{"".join(f'<li>{TICK}{E(x)}</li>' for x in d["get"])}</ul></div>
<img src="media/{d["img2"]}" alt="Example {E(d["name"].lower())} analysis from satellite imagery" loading="lazy" width="1200" height="800">
</div></section>
<section class="band"><div class="wrap">
<div class="eyebrow">Questions we answer</div><h2 class="h2">Bring us the question. We'll find the data.</h2>
<div class="qs">{"".join(f'<span>{E(q)}</span>' for q in d["qs"])}</div>
<div class="faq"><h2 class="h2" style="margin-top:72px">Frequently asked</h2>{"".join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in d["faq"])}</div>
</div></section>
<section class="wrap"><div class="end"><div><h2 class="h2">Start with a free satellite snapshot.</h2><p>Send us a location. We'll send back a one-page snapshot of what the data already shows, with no obligation.</p></div>
<div class="cta"><a class="btn" href="index.html#snapshot">Request my snapshot</a><a class="btn ln" href="index.html#pricing">See pricing</a></div></div></section>'''
    return page(d['slug'], d['title'], d['desc'], body, ld)


PRIVACY = f'''<section class="band"><div class="wrap prose">
<div class="eyebrow">Legal</div><h1 style="font-size:clamp(34px,4.6vw,52px);letter-spacing:-.04em">Privacy policy</h1>
<p>Last updated {f"{TODAY.day} {TODAY.strftime('%B %Y')}"}</p>
<p>This policy explains what personal data ShipItToSpace collects through this website, why, and what rights you have. We keep it short because we collect very little.</p>
<h2>Who we are</h2>
<p>ShipItToSpace is run by Yuri Murray-Alves in Guernsey, Channel Islands. We are the controller of the personal data described here, under the Data Protection (Bailiwick of Guernsey) Law, 2017. You can reach us at <a href="mailto:hello@shipitto.space">hello@shipitto.space</a>.</p>
<h2>What we collect</h2>
<ul><li><b>Project enquiries.</b> When you use the enquiry form we collect your name, work email, organisation (if given) and your answers about your project.</li>
<li><b>The EO briefing.</b> If you subscribe, we collect your email address.</li>
<li><b>Emails you send us</b>, and our replies.</li></ul>
<p>We do not use advertising or tracking cookies. If we use website analytics, it is a cookieless service that counts visits without identifying you.</p>
<p>The enquiry form saves your answers in your own browser while you fill it in, so a refresh doesn't lose them. That copy stays on your device and is deleted when you send the form.</p>
<h2>Why we use it</h2>
<ul><li>To reply to your enquiry and prepare a quote. Our lawful basis is our legitimate interest in responding to people who contact us, and steps you ask us to take before a contract.</li>
<li>To send the EO briefing. Our lawful basis is your consent, which you can withdraw at any time with the unsubscribe link or by emailing us.</li></ul>
<p>We never sell your data or share it for marketing.</p>
<h2>Who can see it</h2>
<p>Only ShipItToSpace, plus the providers that host this website and our email, acting on our instructions. Some providers may store data outside the Bailiwick of Guernsey; where they do, we rely on adequacy decisions or appropriate safeguards.</p>
<h2>How long we keep it</h2>
<p>Enquiries that don't become projects are deleted after 24 months. Newsletter emails are kept until you unsubscribe. Client records are kept as long as the law requires.</p>
<h2>Your rights</h2>
<p>You can ask to see, correct or delete your data, object to how we use it, or ask us to stop processing it. Email <a href="mailto:hello@shipitto.space">hello@shipitto.space</a> and we'll respond within a month. If you're unhappy with how we handle your data, you can complain to the Office of the Data Protection Authority in Guernsey (<a href="https://www.odpa.gg">odpa.gg</a>).</p>
<h2>Changes</h2>
<p>If we change this policy we'll update the date at the top of this page.</p>
</div></section>'''

NOTFOUND = '''<section class="band"><div class="wrap" style="text-align:center;padding:40px 0 20px">
<div class="eyebrow">404</div><h1 style="font-size:clamp(36px,5vw,60px);letter-spacing:-.04em">Lost in orbit.</h1>
<p class="lead" style="margin:18px auto 32px">That page isn't here. It may have moved, or the link may be wrong.</p>
<div class="cta" style="justify-content:center"><a class="btn" href="index.html">Back to the home page</a><a class="btn" style="background:var(--ink)" href="index.html#contact">Contact us</a></div>
</div></section>'''

files = {}
for d in INDUSTRIES:
    files[d['slug'] + '.html'] = industry(d)
files['privacy.html'] = page('privacy', 'Privacy policy | ShipItToSpace', 'How ShipItToSpace collects and uses personal data from its website, and your rights under Guernsey data protection law.', PRIVACY)
files['404.html'] = page('404', 'Page not found | ShipItToSpace', 'This page could not be found.', NOTFOUND, robots='noindex', canonical=False)

urls = [('', '1.0', 'monthly')] + [(d['slug'], '0.8', 'monthly') for d in INDUSTRIES] + [('privacy', '0.3', 'yearly')]
files['sitemap.xml'] = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
    f'  <url><loc>{DOMAIN}/{u}</loc><lastmod>{TODAY.isoformat()}</lastmod><changefreq>{c}</changefreq><priority>{p}</priority></url>\n' for u, p, c in urls) + '</urlset>\n'
files['robots.txt'] = f'User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n'
files['_redirects'] = '/f/*  /  200\n'
files['_headers'] = '''/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()

/media/*
  Cache-Control: public, max-age=604800
'''
for name, text in files.items():
    with open(os.path.join(OUT, name), 'w') as f:
        f.write(text)
print('wrote', len(files), 'files')
