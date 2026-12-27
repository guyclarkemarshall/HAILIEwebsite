"""Builds the two data demos under demos/ from the CSV files in demos/data/.

    python3 tools/build_demo_pages.py                     build demos/*.html
    python3 tools/build_demo_pages.py --check             fail if the committed pages differ from the data
    python3 tools/build_demo_pages.py --forecast <clone>  also refresh the copies of Jack Hogan's dashboard and report

The header and footer come from demos.html, so rerun this after changing the site navigation.
"""
import csv, html, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEMOS = ROOT / 'demos'
e = lambda s: html.escape(str(s), quote=True)
ext = lambda url, text: f'<a href="{e(url)}" target="_blank" rel="noopener">{text}</a>'
rows = list(csv.DictReader(open(DEMOS / 'data/housing-datasets-england.csv', encoding='utf-8')))
BY = {r['dataset']: r for r in rows}
REPO = 'https://github.com/jack-hogan-work/hailie-waiting-list-forecast'
TABLE600 = 'https://www.gov.uk/government/statistical-data-sets/live-tables-on-rents-lettings-and-tenancies'
CHEV = '<svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M8.25 4.5l7.5 7.5-7.5 7.5"/></svg>'


def shell(name, title, desc, main, script=''):
    """Wrap `main` in the header and footer of demos.html, with paths moved down one folder."""
    src = (ROOT / 'demos.html').read_text(encoding='utf-8')
    top, rest = src.split('  <main id="main">', 1)
    bottom = rest.split('  </main>', 1)[1]
    fix = lambda s: re.sub(r'(href|src)="(?!https?:|mailto:|#|/)', r'\1="../', s)
    top, bottom = fix(top), fix(bottom)
    top = re.sub(r'<title>.*?</title>', lambda m: f'<title>{e(title)} | HAILIE</title>', top)
    top = re.sub(r'(<meta (?:name|property)="(?:og:|twitter:)?title" content=")[^"]*', lambda m: m[1] + e(title) + ' | HAILIE', top)
    top = re.sub(r'(<meta (?:name|property)="(?:og:|twitter:)?description" content=")[^"]*', lambda m: m[1] + e(desc), top)
    top = top.replace('https://hailienetwork.org/demos.html', f'https://hailienetwork.org/demos/{name}.html')
    top = top.replace('<link rel="stylesheet" href="../css/style.css">', '<link rel="stylesheet" href="../css/style.css">\n  <link rel="stylesheet" href="../css/demos-data.css">')
    if script:
        bottom = bottom.replace('</body>', f'  <script src="../js/{script}"></script>\n</body>')
    return top + '  <main id="main">\n' + main + '\n  </main>' + bottom


def header(crumb, overline, h1, lede, buttons):
    return f'''    <div class="resource-page-header">
      <div class="container">
        <nav class="breadcrumb" aria-label="Breadcrumb"><a href="../index.html">Home</a>{CHEV}<a href="../demos.html">Demos</a>{CHEV}<span aria-current="page">{crumb}</span></nav>
        <span class="overline">{overline}</span>
        <h1>{h1}</h1>
        <p class="dd-lede">{lede}</p>
        <div class="btn-group" style="margin-top:var(--space-6);">{buttons}</div>
      </div>
    </div>'''


# ---------------------------------------------------------------- housing datasets
IDEAS = [
    ('Does the way you ask change the answer?', 'Spreadsheet or statistics', 'Landlords choose how to survey their tenants. Compare satisfaction scores by survey method, allowing for the size and type of landlord.', 'Landlords choose their own method, so a gap between methods isn’t proof that the method caused it.', ['Tenant Satisfaction Measures', 'Registered providers list']),
    ('Where does housing support fall short of rent?', 'Spreadsheet or mapping', 'Compare Local Housing Allowance with average private rents, and map where the gap is widest.', 'The two use different areas, so you’ll need to decide how to match them. Average rents also include existing tenancies.', ['Local Housing Allowance rates', 'Price Index of Private Rents']),
    ('Which count of new homes should you trust?', 'Spreadsheet', 'The quarterly figures come out sooner but miss some homes. Work out how far they fall short of the annual count, and whether that varies by council.', 'The annual figure is a net change. It includes conversions and takes off demolitions.', ['Net additional dwellings', 'House building / indicators of new supply']),
    ('What goes with high use of temporary accommodation?', 'Statistics', 'Look at rents, deprivation and temporary accommodation by council. Do places with similar rents have similar pressures?', 'Council averages can’t tell you about individual households.', ['Statutory homelessness (H-CLIC)', 'Price Index of Private Rents', 'Index of Multiple Deprivation']),
    ('Do short lets go with higher rents?', 'Statistics or mapping', 'See whether areas with more short-let stays also have higher or faster-rising private rents.', 'Tourist areas differ in other ways too. This can show a pattern, not a cause.', ['Short-term lets statistics', 'Price Index of Private Rents']),
    ('How do evictions differ between social and private landlords?', 'Spreadsheet or statistics', 'Follow possession claims through to repossession for each type of landlord, and see how the pattern has changed.', 'Claims, orders and repossessions happen months apart, so one quarter’s figures don’t follow the same cases.', ['Mortgage and landlord possession']),
    ('Do buyers pay more for efficient homes?', 'Coding', 'Join energy certificates to sale prices for one town, and compare similar homes with different ratings.', 'Matching addresses is most of the work. Homes without a certificate are missing, and certificates can be years old.', ['Energy performance certificates: bulk data', 'Price Paid Data']),
    ('Can AI read tribunal decisions reliably?', 'Coding and AI', 'Ask a language model to pull the same facts out of a sample of decisions, then check it against your own reading.', 'Read the reuse terms first. Decisions can name people, so don’t publish personal details.', ['Property tribunal decisions']),
    ('Can you beat a waiting list forecast?', 'Statistics or coding', 'Start from Jack Hogan’s HAILIE forecast. A new year of data has come out since he made it, so you can test your method against his.', 'Lists change when councils change their rules or review who’s on them, not only when need changes.', ['Local authority housing data (LAHS)']),
]
GAPS = [
    ('Overlap between waiting lists', 'The same household can be on several registers, so national totals may overstate need', 'Local authority housing data, by council'),
    ('A property-level register of social homes', 'It would let landlords, councils and government join data on one key', 'Counts by council from the regulator; company-owned titles from HM Land Registry'),
    ('Damp, mould and Awaab’s Law cases by landlord', 'It would show whether the new duties are working', 'Tenant Satisfaction Measures, Ombudsman decisions and modelled decency'),
    ('Repairs backlog and cost by landlord', 'The published measures cover timeliness, not the size of the queue', 'Tenant Satisfaction Measures on repairs; repairs spend in the Global Accounts'),
    ('Disrepair claims', 'They’re a cost to landlords and can be an early sign of poor service', 'Some landlords’ accounts; freedom of information requests'),
    ('Who lives in social housing now, by landlord', 'The lettings data covers new lettings only', 'Lettings data (CORE), Census 2021 and the English Housing Survey'),
    ('Supported housing: homes, providers and quality', 'There’s no single picture of who provides what', 'Supported units in the Statistical Data Return; CQC for regulated care'),
    ('Section 106 obligations and delivery', 'It’s hard to compare what was agreed with what was built', 'Each council’s Infrastructure Funding Statement'),
    ('Private rented homes and licences', 'Enforcement depends on knowing who lets what', 'The new landlord registration service (not public yet); council licence registers'),
]


def dataset_item(r):
    name = ext(r['link'], e(r['dataset'])) if r['link'] else e(r['dataset'])
    note = r['notes'] or ''
    if r['link_check_2026_12_27'] != 'Opens' and r['link']:
        note = (note + '. ' if note else '').replace('.. ', '. ') + 'We couldn’t test this link automatically'
    facts = ''.join(f'<div><dt>{k}:</dt><dd>{e(v)}</dd></div>' for k, v in (('From', r['owner']), ('Access', r['access']), ('Smallest area or unit', r['smallest_scale']), ('Updated', r['frequency'])) if v)
    return (f'<div class="dd-item" data-access="{e(r["access_group"])}"><h3>{name}</h3><p>{e(r["covers"])}</p><dl class="dd-facts">{facts}</dl>'
            + (f'<p class="dd-note">{e(note)}.</p>' if note else '') + '</div>')


def datasets_page():
    n, themes, acc = len(rows), list(dict.fromkeys(r['theme'] for r in rows)), Counter(r['access_group'] for r in rows)
    links = [r for r in rows if r['link']]
    opened = sum(r['link_check_2026_12_27'] == 'Opens' for r in rows)
    groups = '\n'.join(
        f'<details class="dd-theme" data-theme="{e(t)}"><summary>{e(t)} <span class="dd-count">({sum(r["theme"] == t for r in rows)})</span></summary>\n'
        + '\n'.join(dataset_item(r) for r in rows if r['theme'] == t) + '\n</details>' for t in themes)
    ideas = '\n'.join(
        f'<article class="dd-idea"><span class="dd-skill">{e(s)}</span><h3>{e(t)}</h3><p>{e(d)}</p><p><strong>Watch out for:</strong> {e(w)}</p><ul>'
        + ''.join(f'<li>{ext(BY[x]["link"], e(x))}</li>' for x in ds)
        + ('<li><a href="waiting-list-forecast.html">Jack’s forecast</a></li>' if 'forecast' in t else '') + '</ul></article>' for t, s, d, w, ds in IDEAS)
    gaps = ''.join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td><td>{e(c)}</td></tr>' for a, b, c in GAPS)
    opt = lambda vals: '<option value="">All</option>' + ''.join(f'<option value="{e(v)}">{e(v)}</option>' for v in vals)
    main = header('Housing data for England', 'Open data', 'Housing data for England',
        f'{n} sources of data about homes, landlords, rents, planning and need, nearly all with a link to the publisher. {acc["Open"]} are open or mostly open. We’d love students to use them.',
        '<a href="#datasets" class="btn btn-primary">Browse the data</a><a href="#projects" class="btn btn-secondary">Student project ideas</a><a href="data/housing-datasets-england.csv" class="btn btn-secondary" download>Download the list (CSV)</a>') + f'''

    <section class="section" id="datasets" aria-labelledby="datasets-h">
      <div class="container">
        <div class="section-header"><h2 id="datasets-h">Browse the data</h2>
          <p>Each name links to the publisher’s own page, so you should find the latest release there.</p></div>
        <div class="resource-filter-panel" id="dd-controls" hidden>
          <div class="dd-controls">
            <div><label for="dd-search">Search</label><input type="search" id="dd-search" placeholder="For example: rents, council, EPC" autocomplete="off"></div>
            <div><label for="dd-theme">Theme</label><select id="dd-theme">{opt(themes)}</select></div>
            <div><label for="dd-access">Access</label><select id="dd-access">{opt(['Open', 'Free with registration or licence', 'Paid or members only', 'Restricted or not public'])}</select></div>
          </div>
          <p class="dd-status" id="dd-status" role="status"></p>
        </div>
{groups}
      </div>
    </section>

    <section class="section section--soft" id="projects" aria-labelledby="projects-h">
      <div class="container">
        <div class="section-header"><h2 id="projects-h">Student project ideas</h2>
          <p>Nine questions you could start on with published data. They’re starting points and we haven’t tested them, so change them as you like.</p></div>
        <div class="dd-ideas">
{ideas}
        </div>
        <div class="dd-prose dd-after">
          <p><strong>Before you start,</strong> read the publisher’s notes on how the data was collected, check the licence, and credit the source. If you join datasets about homes or people, take care not to identify anyone. Your university may need to approve the project first.</p>
          <p><strong>Tell us what you’re doing.</strong> If you’re a student, or you supervise them, email <a href="mailto:hello@hailienetwork.org?subject=Student%20project%20on%20housing%20data">hello@hailienetwork.org</a>. We’d like to hear about your project, and to show finished work here if you’re happy to share it.</p>
        </div>
      </div>
    </section>

    <section class="section" id="gaps" aria-labelledby="gaps-h">
      <div class="container">
        <div class="section-header"><h2 id="gaps-h">What we couldn’t find</h2>
          <p>We didn’t find a complete national dataset for any of these. That’s our reading, not an official finding, and a dissertation could make a start on several.</p></div>
        <div class="events-table-wrap" tabindex="0" role="region" aria-labelledby="gaps-h"><table class="dd-table dd-left"><thead><tr><th scope="col">Missing</th><th scope="col">Why it matters</th><th scope="col">Closest thing available</th></tr></thead><tbody>{gaps}</tbody></table></div>
      </div>
    </section>

    <section class="section section--soft" id="how" aria-labelledby="how-h">
      <div class="container"><div class="dd-prose">
        <h2 id="how-h">How this was made</h2>
        <ol>
          <li><strong>We borrowed the idea.</strong> Maynooth University’s {ext('https://mural.maynoothuniversity.ie/id/eprint/20558/', 'Property and Planning Data Ecosystem')} lists the data available for Ireland. We wanted the same for England.</li>
          <li><strong>AI drafted the list.</strong> Guy Marshall, HAILIE’s chair, asked Claude, an AI assistant, to find the datasets and describe them. It worked from what it already knew and from publishers’ websites, on 26 December 2026. It built this page too, and suggested the project ideas and the gaps.</li>
          <li><strong>A script tested the links.</strong> On 27 December 2026 it tried all {len(links)} links and {opened} opened. The other {len(links) - opened} couldn’t be tested that way, often because the site blocks automated visits. {n - len(links)} entries have no link because there’s no single national page.</li>
          <li><strong>The page is built from one file.</strong> The {n} entries come straight from the CSV you can download above.</li>
        </ol>
        <p style="margin-top:var(--space-5);"><strong>What hasn’t been checked.</strong> Nobody has checked every entry by hand. Access, area and update details come partly from the AI’s general knowledge, so confirm them with the publisher before you rely on them. The list isn’t complete, and one entry can cover a whole series of releases.</p>
        <p>Spotted a mistake or something missing? Email <a href="mailto:hello@hailienetwork.org?subject=Housing%20data%20list">hello@hailienetwork.org</a>.</p>
        <p>You can reuse this list under {ext('https://creativecommons.org/licenses/by-sa/4.0/', 'CC BY-SA 4.0')}. Each dataset has its own licence. The code is in our {ext('https://github.com/guyclarkemarshall/HAILIEwebsite', 'public website repository')}.</p>
      </div></div>
    </section>'''
    return shell('housing-datasets', 'Housing data for England', f'{n} sources of housing data for England with links to each publisher, student project ideas, and how the list was made.', main, 'housing-datasets.js')


# ---------------------------------------------------------------- waiting list forecast
def forecast_page():
    chk = list(csv.DictReader(open(DEMOS / 'data/waiting-list-forecast-check-2026.csv')))
    num = lambda v: f'{int(v):,}'
    eng = next(r for r in chk if r['area'] == 'England')
    regions = [r for r in chk if r['area'] != 'England']
    inside = sum(r['inside_80_range'] == 'yes' for r in regions)
    out = [r['area'] for r in regions if r['inside_80_range'] == 'no']
    assert sum(int(r['published_2026']) for r in regions) == int(eng['published_2026'])
    assert eng['inside_80_range'] == 'no' and int(eng['published_2026']) < int(eng['forecast_low_80'])
    missing = (', '.join(out[:-1]) + ' and ' + out[-1]) if len(out) > 1 else ''.join(out)
    body = ''.join(f'<tr><th scope="row">{e(r["area"])}</th><td>{num(r["forecast_central"])}</td><td>{num(r["forecast_low_80"])} to {num(r["forecast_high_80"])}</td><td>{num(r["published_2026"])}</td><td>{"Yes" if r["inside_80_range"] == "yes" else "No"}</td></tr>' for r in chk)
    main = header('Waiting list forecast', 'Draft · Student project', 'Social housing waiting list forecast',
        'How many households could be on England’s council waiting lists by 2028? Jack Hogan built this forecast on a HAILIE internship in summer 2026, using published data from 1987 to 2025.',
        f'<a href="waiting-list-forecast/HAILIE_dashboard.html" class="btn btn-primary">Open the dashboard</a><a href="waiting-list-forecast/HAILIE_final_report.html" class="btn btn-secondary">Read the full report</a><a href="{REPO}" class="btn btn-secondary" target="_blank" rel="noopener">Data and code</a>') + f'''

    <section class="section" aria-labelledby="new-h">
      <div class="container">
        <div class="dd-prose">
          <h2 id="new-h">New figures have come out since</h2>
          <p>The forecast uses counts up to 2025. On 26 November 2026 the housing ministry (MHCLG) published the count for March 2026: <strong>{num(eng["published_2026"])} households</strong>. Jack’s central forecast for 2026 was {num(eng["forecast_central"])}, with an 80% range of {num(eng["forecast_low_80"])} to {num(eng["forecast_high_80"])}. The published figure is below that range.</p>
          <p>An 80% range should miss about one time in five, so one miss doesn’t show that the method is wrong. For the regions, {inside} of the 9 published counts fell inside their range. The exception{"s were" if len(out) > 1 else " was"} {e(missing)}.</p>
        </div>
        <div class="events-table-wrap dd-after" tabindex="0" role="region" aria-label="Forecasts for 2026 compared with the published counts"><table class="dd-table"><thead><tr><th scope="col">Area</th><th scope="col">Central forecast, 2026</th><th scope="col">80% range</th><th scope="col">Published count, 2026</th><th scope="col">Inside the range?</th></tr></thead><tbody>{body}</tbody></table></div>
        <p class="dd-status">Households on council housing registers. Sources: Jack Hogan’s forecast, 5 September 2026; {ext(TABLE600, 'MHCLG Live Table 600')}, updated 26 November 2026. <a href="data/waiting-list-forecast-check-2026.csv" download>Download this table (CSV)</a></p>
      </div>
    </section>

    <section class="section section--soft" aria-labelledby="made-h">
      <div class="container"><div class="dd-prose">
        <h2 id="made-h">How it was made</h2>
        <ul>
          <li><strong>One published source.</strong> MHCLG Live Table 600 counts the households on council housing registers each year.</li>
          <li><strong>Seven methods, tested on the past.</strong> Jack hid later years from each method, forecast them, and compared the results with what happened. He then picked the method with the smallest average error, separately for England and for each region.</li>
          <li><strong>Doubt is part of the answer.</strong> He found no clear evidence that the national list would rise or fall. For five years ahead, assuming no change did best.</li>
        </ul>
        <p style="margin-top:var(--space-5);"><strong>Read it with care.</strong> This is a draft and hasn’t been updated with the 2026 count. A waiting list isn’t a full measure of need: some households are on more than one list, and lists shrink when councils review them.</p>
        <p>The dashboard and report are Jack’s own files. We’ve only added a strip at the top of each, with a link back here. There’s also a {ext(REPO + '/blob/main/outputs/pdf/HAILIE_social_housing_waiting_list_briefing.pdf', 'five-page briefing (PDF)')}.</p>
        <p>Want to take it further, or try your own project? See the <a href="housing-datasets.html#projects">student project ideas</a>.</p>
      </div></div>
    </section>'''
    return shell('waiting-list-forecast', 'Social housing waiting list forecast', 'A draft forecast of England’s social housing waiting lists by Jack Hogan, built on a HAILIE internship, compared with the count published since.', main)


STRIP = ('<div style="background:#FDF6E3;border-bottom:2px solid #D8A62A;color:#1F2933;font:15px/1.5 system-ui,sans-serif;padding:12px 20px">'
         '<nav aria-label="Breadcrumb" style="all:unset;display:block"><a style="color:#0B5C70" href="/">HAILIE</a> › <a style="color:#0B5C70" href="/demos.html">Demos</a> › <a style="color:#0B5C70" href="../waiting-list-forecast.html">Waiting list forecast</a></nav>'
         'Draft by Jack Hogan, 5 September 2026, using data to 2025. The count for March 2026 has since been published: 1,261,237 households, below this forecast’s 80% range. '
         '<a style="color:#0B5C70" href="../waiting-list-forecast.html">See how the forecast compares</a>.</div>\n')


def copy_forecast(clone):
    for f in ('HAILIE_dashboard.html', 'HAILIE_final_report.html'):
        t = (Path(clone) / 'outputs' / f).read_text(encoding='utf-8')
        new, k = re.subn(r'(<body[^>]*>)', lambda m: m[1] + '\n' + STRIP, t, count=1)
        assert k == 1 and new.replace('\n' + STRIP, '', 1) == t
        (DEMOS / 'waiting-list-forecast' / f).write_text(new, encoding='utf-8')


if __name__ == '__main__':
    if '--forecast' in sys.argv:
        copy_forecast(sys.argv[sys.argv.index('--forecast') + 1])
    stale = []
    for name, page in (('housing-datasets', datasets_page()), ('waiting-list-forecast', forecast_page())):
        p = DEMOS / f'{name}.html'
        if '--check' in sys.argv:
            if not p.exists() or p.read_text(encoding='utf-8') != page: stale.append(p.name)
        else:
            p.write_text(page, encoding='utf-8')
    if stale: sys.exit('Out of date: ' + ', '.join(stale))
    print(len(rows), 'datasets; pages', 'match the data' if '--check' in sys.argv else 'built')
