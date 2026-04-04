import sqlite3
from flask import Flask, render_template_string, request, redirect, g

app = Flask(__name__)
DATABASE = 'makerhub.db'

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        db.execute('''CREATE TABLE IF NOT EXISTS project_ideas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            club_name TEXT NOT NULL,
            school TEXT NOT NULL,
            project_title TEXT NOT NULL,
            description TEXT NOT NULL,
            estimated_cost REAL NOT NULL,
            estimated_return REAL NOT NULL,
            tools_materials TEXT,
            safety_badge INTEGER DEFAULT 0,
            upvotes INTEGER DEFAULT 0,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        db.commit()

CSS = """
:root{--bg:#0e0f0e;--surface:#161714;--surface2:#1d1e1b;--border:#2a2c28;
  --accent:#b6f060;--accent2:#60d4f0;--warn:#f0b060;--text:#e8eae3;
  --muted:#888a82;--danger:#f06060;--radius:10px;
  --mono:"DM Mono",monospace;--head:"Syne",sans-serif}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--text);font-family:var(--mono);font-size:14px;min-height:100vh}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
nav{display:flex;align-items:center;justify-content:space-between;padding:14px 24px;
  border-bottom:1px solid var(--border);background:var(--surface);position:sticky;top:0;z-index:100}
.logo{font-family:var(--head);font-size:20px;font-weight:800;color:var(--accent)}
.logo span{color:var(--text)}
.nav-links{display:flex;gap:6px;flex-wrap:wrap}
.nav-links a{padding:6px 14px;border-radius:20px;font-size:13px;color:var(--muted);
  border:1px solid transparent;transition:all .15s}
.nav-links a:hover,.nav-links a.on{color:var(--accent);border-color:var(--accent);text-decoration:none}
.wrap{max-width:860px;margin:0 auto;padding:32px 20px}
h1{font-family:var(--head);font-size:28px;font-weight:800;margin-bottom:6px}
.sub{color:var(--muted);line-height:1.6;margin-bottom:28px}
.card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);
  padding:18px 20px;margin-bottom:12px;transition:border-color .15s}
.card:hover{border-color:#3a3c38}
.t1{border-color:var(--accent)}.t2{border-color:var(--accent2)}.t3{border-color:var(--warn)}
.ch{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:10px;flex-wrap:wrap}
.ct{font-family:var(--head);font-size:17px;font-weight:600}
.cm{font-size:12px;color:var(--muted);margin-top:2px}
.badge{display:inline-flex;align-items:center;font-size:11px;padding:3px 9px;
  border-radius:20px;white-space:nowrap}
.ba{background:#1e2e10;color:var(--accent);border:1px solid #2e4a18}
.bb{background:#0e2430;color:var(--accent2);border:1px solid #1a3a50}
.bw{background:#2e2010;color:var(--warn);border:1px solid #4a3818}
.stats{display:flex;gap:16px;flex-wrap:wrap;margin-top:10px}
.st{display:flex;flex-direction:column;gap:2px}
.sl{font-size:10px;color:var(--muted);text-transform:uppercase;letter-spacing:.5px}
.sv{font-size:16px;font-weight:500}
.rk{width:32px;height:32px;border-radius:8px;display:flex;align-items:center;
  justify-content:center;font-family:var(--head);font-size:14px;font-weight:800;flex-shrink:0}
.r1{background:#1e2e10;color:var(--accent)}.r2{background:#0e2430;color:var(--accent2)}
.r3{background:#2e2010;color:var(--warn)}.rn{background:var(--surface2);color:var(--muted)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}
@media(max-width:600px){.grid{grid-template-columns:1fr}}
.fg{display:flex;flex-direction:column;gap:5px}
.full{grid-column:1/-1}
label{font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.5px}
input[type=text],input[type=number],textarea{background:var(--surface2);border:1px solid var(--border);
  border-radius:var(--radius);padding:10px 12px;color:var(--text);font-family:var(--mono);
  font-size:14px;width:100%;transition:border-color .15s}
input:focus,textarea:focus{outline:none;border-color:var(--accent)}
textarea{resize:vertical;min-height:80px}
.cbrow{display:flex;align-items:center;gap:10px;padding:10px 0}
.cbrow input{width:auto}
.cbrow label{text-transform:none;font-size:13px;color:var(--text);cursor:pointer}
.btn{display:inline-block;padding:10px 22px;border-radius:var(--radius);font-family:var(--mono);
  font-size:14px;font-weight:500;cursor:pointer;border:none;transition:all .15s}
.btn-p{background:var(--accent);color:#0a0f04}.btn-p:hover{background:#c8f87a;text-decoration:none}
.upvote{background:var(--surface2);color:var(--muted);border:1px solid var(--border);
  padding:5px 12px;font-size:12px;border-radius:20px;cursor:pointer;font-family:var(--mono)}
.upvote:hover{border-color:var(--accent);color:var(--accent)}
.banner{background:linear-gradient(135deg,#1a2b0c,#0e1e28);border:1px solid var(--accent);
  border-radius:var(--radius);padding:20px 22px;margin-bottom:24px;
  display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px}
.banner h2{font-family:var(--head);font-size:18px;font-weight:800;color:var(--accent);margin-bottom:4px}
.banner p{font-size:12px;color:var(--muted)}
.flash{padding:12px 16px;border-radius:var(--radius);margin-bottom:20px;font-size:13px}
.ok{background:#1a2b0c;border:1px solid var(--accent);color:var(--accent)}
.err{background:#2e1010;border:1px solid var(--danger);color:var(--danger)}
.empty{text-align:center;padding:60px 20px;color:var(--muted)}
.empty h3{font-family:var(--head);font-size:20px;color:var(--text);margin-bottom:8px}
.hr{height:1px;background:var(--border);margin:20px 0}
.desc{color:var(--muted);font-size:13px;line-height:1.6;margin:6px 0 10px}
.pgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin-bottom:20px}
"""

HEAD = """<!DOCTYPE html><html lang="en"><head>
<meta charset="UTF-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>MakerHub</title>
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Syne:wght@600;800&display=swap" rel="stylesheet"/>
<style>""" + CSS + """</style></head><body>"""

def nav(active):
    links = {
        'index': 'Leaderboard',
        'challenge': 'Challenge',
        'submit': 'Submit Idea',
        'safety_info': 'Safety Badge Info'
    }
    urls  = {
        'index': '/',
        'challenge': '/challenge',
        'submit': '/submit',
        'safety_info': '/safety-requirements'
    }
    parts = ''.join(
        f'<a href="{urls[k]}" class="{"on" if k==active else ""}">{v}</a>'
        for k, v in links.items()
    )
    return f'<nav><div class="logo">Maker<span>Hub</span></div><div class="nav-links">{parts}</div></nav>'

def page(active, body):
    return HEAD + nav(active) + f'<div class="wrap">{body}</div></body></html>'


@app.route('/')
def index():
    db = get_db()
    ideas = db.execute('''
        SELECT *, ROUND(estimated_return/MAX(estimated_cost,0.01),2) AS roi
        FROM project_ideas ORDER BY upvotes DESC, roi DESC
    ''').fetchall()
    flash = request.args.get('flash','')
    fhtml = f'<div class="flash ok">&#10003; {flash}</div>' if flash else ''

    if not ideas:
        rows = '<div class="empty"><h3>No entries yet</h3><p>Be first to submit.</p><br><a href="/submit" class="btn btn-p">Submit Idea</a></div>'
    else:
        rows = ''
        for i, r in enumerate(ideas, 1):
            tc = {1:'t1',2:'t2',3:'t3'}.get(i,'')
            rc = {1:'r1',2:'r2',3:'r3'}.get(i,'rn')
            sfty = '<span class="badge ba">&#9673; Safety Badge</span>' if r['safety_badge'] else ''
            tools = f'<div class="desc" style="margin-top:0">&rarr; {r["tools_materials"]}</div>' if r['tools_materials'] else ''
            rows += f"""
<div class="card {tc}">
  <div class="ch">
    <div style="display:flex;gap:12px;align-items:flex-start">
      <div class="rk {rc}">#{i}</div>
      <div><div class="ct">{r['project_title']}</div><div class="cm">{r['club_name']} &middot; {r['school']}</div></div>
    </div>
    <div>{sfty}</div>
  </div>
  <div class="desc">{r['description']}</div>{tools}
  <div style="display:flex;justify-content:space-between;align-items:flex-end;flex-wrap:wrap;gap:10px;margin-top:12px">
    <div class="stats">
      <div class="st"><span class="sl">Cost</span><span class="sv">${r['estimated_cost']:.0f}</span></div>
      <div class="st"><span class="sl">Return</span><span class="sv" style="color:var(--accent2)">${r['estimated_return']:.0f}</span></div>
      <div class="st"><span class="sl">ROI</span><span class="sv" style="color:var(--accent)">{r['roi']}x</span></div>
      <div class="st"><span class="sl">Upvotes</span><span class="sv" style="color:var(--warn)">{r['upvotes']}</span></div>
    </div>
    <form method="POST" action="/upvote/{r['id']}"><button class="upvote" type="submit">&#9650; Upvote</button></form>
  </div>
</div>"""

    body = f"""<h1>Challenge Leaderboard</h1>
<p class="sub">School clubs competing for grants &amp; supply packages &mdash; ranked by upvotes.</p>
{fhtml}
<div class="banner">
  <div><h2>&#127942; Spring Build-Off 2025</h2><p>Top 3 win supply packages up to $2,000.</p></div>
  <div style="text-align:right">
    <div style="font-size:12px;color:var(--muted)">Deadline</div>
    <div style="font-size:18px;font-weight:500;color:var(--warn)">May 15, 2025</div>
    <div style="font-size:11px;color:var(--muted)">{len(ideas)} entries</div>
  </div>
</div>
{rows}"""
    return page('index', body)


@app.route('/challenge')
def challenge():
    db = get_db()
    top = db.execute('''
        SELECT *, ROUND(estimated_return/MAX(estimated_cost,0.01),2) AS roi
        FROM project_ideas ORDER BY roi DESC LIMIT 10
    ''').fetchall()

    if not top:
        rows = '<div class="empty"><h3>No entries yet</h3><p>Submit your club\'s project.</p><br><a href="/submit" class="btn btn-p">Submit Idea</a></div>'
    else:
        rows = ''
        for r in top:
            sfty = '<div class="st"><span class="sl">Safety</span><span class="sv" style="color:var(--accent)">&#10003; Badged</span></div>' if r['safety_badge'] else ''
            rows += f"""
<div class="card">
  <div class="ch">
    <div><div class="ct">{r['project_title']}</div><div class="cm">{r['club_name']} &middot; {r['school']}</div></div>
    <span class="badge ba" style="font-size:14px;padding:5px 12px">{r['roi']}x ROI</span>
  </div>
  <div class="desc">{r['description']}</div>
  <div class="stats">
    <div class="st"><span class="sl">Cost</span><span class="sv">${r['estimated_cost']:.0f}</span></div>
    <div class="st"><span class="sl">Return</span><span class="sv" style="color:var(--accent2)">${r['estimated_return']:.0f}</span></div>
    <div class="st"><span class="sl">Upvotes</span><span class="sv" style="color:var(--warn)">{r['upvotes']}</span></div>
    {sfty}
  </div>
</div>"""

    body = f"""<h1>Active Challenge</h1>
<p class="sub">Entries ranked by ROI score &mdash; estimated return &divide; estimated cost.</p>
<details style="margin-bottom:18px">
  <summary class="banner" style="cursor:pointer;list-style:none">
    <div>
      <h2>&#127942; Spring Build-Off 2025</h2>
      <p>Open to all school-based clubs &amp; orgs. Click to view supplier details.</p>
    </div>
    <span class="badge bw" style="font-size:13px;padding:6px 14px">Deadline: May 15</span>
  </summary>
  <div class="card" style="margin-top:10px">
    <div style="font-family:var(--head);font-size:15px;font-weight:600;margin-bottom:10px">Prepared Supply Packages</div>
    <div class="pgrid" style="margin-bottom:14px">
      <div style="background:var(--surface2);border:1px solid var(--border);border-radius:8px;padding:12px">
        <div style="font-weight:500;color:var(--accent)">Prototyping Kit</div>
        <div style="font-size:12px;color:var(--muted);margin-top:6px">PLA filament, breadboards, sensors, soldering tools, hand tools.</div>
      </div>
      <div style="background:var(--surface2);border:1px solid var(--border);border-radius:8px;padding:12px">
        <div style="font-weight:500;color:var(--accent2)">Manufacturing Starter Pack</div>
        <div style="font-size:12px;color:var(--muted);margin-top:6px">Sheet stock, fasteners, safety consumables, jigs, drill/cut accessories.</div>
      </div>
      <div style="background:var(--surface2);border:1px solid var(--border);border-radius:8px;padding:12px">
        <div style="font-weight:500;color:var(--warn)">Electronics Build Pack</div>
        <div style="font-size:12px;color:var(--muted);margin-top:6px">Microcontrollers, power modules, wiring sets, test probes, enclosures.</div>
      </div>
    </div>
    <div style="font-family:var(--head);font-size:15px;font-weight:600;margin-bottom:8px">Supplier Interest Areas</div>
    <div class="desc" style="margin-top:0">
      Suppliers are prioritizing ideas with clear community use, strong prototyping plans,
      realistic paths to small-batch manufacturing, repairability, and measurable student impact.
      They are especially interested in energy, accessibility, assistive devices, campus infrastructure,
      and reusable systems that can scale to multiple clubs.
    </div>
  </div>
</details>
<div class="card" style="margin-bottom:20px">
  <div style="font-family:var(--head);font-size:15px;font-weight:600;margin-bottom:12px">Prize Structure</div>
  <div class="pgrid">
    <div style="background:var(--surface2);border:1px solid #2e4a18;border-radius:8px;padding:14px;text-align:center">
      <div style="font-size:22px;margin-bottom:4px">&#127942;</div>
      <div style="color:var(--accent);font-weight:500">1st Place</div>
      <div style="font-size:18px">$2,000</div>
      <div style="font-size:11px;color:var(--muted)">supply package</div>
    </div>
    <div style="background:var(--surface2);border:1px solid #1a3a50;border-radius:8px;padding:14px;text-align:center">
      <div style="font-size:22px;margin-bottom:4px">&#129352;</div>
      <div style="color:var(--accent2);font-weight:500">2nd Place</div>
      <div style="font-size:18px">$1,200</div>
      <div style="font-size:11px;color:var(--muted)">supply package</div>
    </div>
    <div style="background:var(--surface2);border:1px solid #4a3818;border-radius:8px;padding:14px;text-align:center">
      <div style="font-size:22px;margin-bottom:4px">&#129353;</div>
      <div style="color:var(--warn);font-weight:500">3rd Place</div>
      <div style="font-size:18px">$600</div>
      <div style="font-size:11px;color:var(--muted)">supply package</div>
    </div>
  </div>
</div>
<div class="hr"></div>
<div style="font-family:var(--head);font-size:16px;font-weight:600;margin-bottom:14px">Top Entries by ROI</div>
{rows}"""
    return page('challenge', body)


@app.route('/safety-requirements')
def safety_requirements():
    body = """<h1>Safety Badge Requirements</h1>
<p class="sub">Guidelines for earning the MakerHub Safety Badge before submitting a challenge idea.</p>
<div class="card" style="margin-bottom:14px">
  <div style="font-family:var(--head);font-size:16px;font-weight:700;margin-bottom:10px">Minimum Requirements</div>
  <div class="desc" style="margin:0 0 10px 0">1. Complete tool orientation for all members on the project team.</div>
  <div class="desc" style="margin:0 0 10px 0">2. Submit a hazard checklist covering electrical, mechanical, and workspace risks.</div>
  <div class="desc" style="margin:0 0 10px 0">3. Identify required PPE and include safe-use steps in your project plan.</div>
  <div class="desc" style="margin:0">4. Pass a quick advisor review and post emergency contacts in the build area.</div>
</div>
<div class="card" style="margin-bottom:14px">
  <div style="font-family:var(--head);font-size:16px;font-weight:700;margin-bottom:10px">Evidence To Prepare</div>
  <div class="desc" style="margin:0 0 10px 0">Training attendance list (names + date), completed risk checklist, and advisor sign-off.</div>
  <div class="desc" style="margin:0">If your project uses power tools or chemicals, include equipment-specific procedures and supervision notes.</div>
</div>
<div class="card">
  <div style="font-family:var(--head);font-size:16px;font-weight:700;margin-bottom:10px">How Badge Status Is Used</div>
  <div class="desc" style="margin:0">Projects with the badge display a challenge-eligible safety marker on leaderboard and challenge views.</div>
</div>"""
    return page('safety_info', body)


@app.route('/submit', methods=['GET', 'POST'])
def submit():
    errors = []
    f = {}
    if request.method == 'POST':
        f = request.form.to_dict()
        club   = f.get('club_name','').strip()
        school = f.get('school','').strip()
        title  = f.get('project_title','').strip()
        desc   = f.get('description','').strip()
        tools  = f.get('tools_materials','').strip()
        safety = 1 if f.get('safety_badge') else 0
        try:    cost = float(f.get('estimated_cost',0))
        except: cost = 0; errors.append('Cost must be a number.')
        try:    ret  = float(f.get('estimated_return',0))
        except: ret  = 0; errors.append('Return must be a number.')
        if not club:   errors.append('Club name required.')
        if not school: errors.append('School required.')
        if not title:  errors.append('Project title required.')
        if not desc:   errors.append('Description required.')
        if cost <= 0 and not any('Cost' in e for e in errors): errors.append('Cost must be > 0.')
        if ret  <= 0 and not any('Return' in e for e in errors): errors.append('Return must be > 0.')
        if not errors:
            db = get_db()
            db.execute('''INSERT INTO project_ideas
                (club_name,school,project_title,description,estimated_cost,
                 estimated_return,tools_materials,safety_badge)
                VALUES (?,?,?,?,?,?,?,?)''',
                (club,school,title,desc,cost,ret,tools,safety))
            db.commit()
            return redirect('/?flash=Project+submitted+successfully!')

    ehtml = ''
    if errors:
        items = ''.join(f'<div>&#9888; {e}</div>' for e in errors)
        ehtml = f'<div class="flash err">{items}</div>'

    v   = lambda k: f.get(k,'')
    chk = 'checked' if f.get('safety_badge') else ''

    body = f"""<h1>Submit a Project Idea</h1>
<p class="sub">Enter your club's project. ROI (return &divide; cost) is calculated automatically.</p>
{ehtml}
<div class="card">
  <form method="POST" action="/submit">
    <div class="grid">
      <div class="fg"><label>Club / Org Name *</label>
        <input type="text" name="club_name" value="{v('club_name')}" placeholder="e.g. Robotics Club"/></div>
      <div class="fg"><label>School *</label>
        <input type="text" name="school" value="{v('school')}" placeholder="e.g. Jefferson High School"/></div>
      <div class="fg full"><label>Project Title *</label>
        <input type="text" name="project_title" value="{v('project_title')}" placeholder="e.g. Solar tool charging station"/></div>
      <div class="fg full"><label>Description *</label>
        <textarea name="description" placeholder="Describe the project and its impact...">{v('description')}</textarea></div>
      <div class="fg"><label>Estimated Cost ($) *</label>
        <input type="number" name="estimated_cost" value="{v('estimated_cost')}" placeholder="120" min="0.01" step="0.01"/></div>
      <div class="fg"><label>Estimated Return / Impact ($) *</label>
        <input type="number" name="estimated_return" value="{v('estimated_return')}" placeholder="800" min="0.01" step="0.01"/></div>
      <div class="fg full"><label>Tools &amp; Materials Needed</label>
        <input type="text" name="tools_materials" value="{v('tools_materials')}" placeholder="e.g. CNC router, PVC pipe, solar panels"/></div>
      <div class="fg full">
        <div class="cbrow">
          <input type="checkbox" name="safety_badge" id="sb" {chk}/>
          <label for="sb">Universal safety badge achieved</label>
        </div>
      </div>
      <div class="fg full" style="margin-top:6px">
        <button type="submit" class="btn btn-p">Submit to Challenge &rarr;</button>
      </div>
    </div>
  </form>
</div>
<div style="margin-top:16px;font-size:12px;color:var(--muted)">
  ROI = estimated return &divide; estimated cost. Higher scores rank better on the Challenge page.
</div>"""
    return page('submit', body)


@app.route('/upvote/<int:idea_id>', methods=['POST'])
def upvote(idea_id):
    db = get_db()
    db.execute('UPDATE project_ideas SET upvotes=upvotes+1 WHERE id=?', (idea_id,))
    db.commit()
    return redirect('/')


if __name__ == '__main__':
    init_db()
    print('\n  MakerHub running at http://127.0.0.1:5000\n')
    app.run(debug=True)
