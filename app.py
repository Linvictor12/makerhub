import sqlite3
from flask import Flask, render_template_string, request, redirect, g

app = Flask(__name__)
DATABASE = 'makerhub.db'
ACTIVE_CHALLENGE = {
  'name': 'Spring Build-Off 2025',
  'deadline': 'May 15, 2025',
  'prize': 'Top 3 win supply packages up to $2,000.'
}
PAST_CHALLENGES = [
  {
    'key': 'Fall-2022',
    'label': 'Fall 2022',
    'season': 'Fall 2022',
    'summary': 'Rapid fabrication pilots for student-led campus upgrades.',
    'challenges': [
      {
        'title': 'Campus Utility Sprint',
        'deadline': 'November 2, 2022',
        'theme': 'Rapid campus fixes',
        'entries': [
          {
            'rank': 1,
            'club': 'Engineering Society',
            'project': 'Portable Rainwater Bench',
            'result': 'Installed outside athletics storage with 28% water savings.',
            'details': 'Prototype used low-cost cistern sensors, sheet stock brackets, and quick-release filters for custodial maintenance.'
          },
          {
            'rank': 2,
            'club': 'Eco Innovators',
            'project': 'Garden Drip Timer',
            'result': 'Reduced volunteer hours by 6 per week.',
            'details': 'Club built a timer-controlled drip rig with off-the-shelf tubing, 3D printed mounts, and weatherproof enclosures.'
          },
          {
            'rank': 3,
            'club': 'Shop Guild',
            'project': 'Tool Shadow Wall',
            'result': 'Cut tool loss incidents by half.',
            'details': 'Submission focused on laser-cut layout boards, durable labels, and inventory check-out prompts.'
          }
        ]
      },
      {
        'title': 'Assistive Build Week',
        'deadline': 'December 10, 2022',
        'theme': 'Accessibility prototypes',
        'entries': [
          {
            'rank': 1,
            'club': 'Robotics Club',
            'project': 'Adaptive Locker Opener',
            'result': 'Piloted with 4 students needing one-handed access.',
            'details': 'Winning design used servo-assisted pull tabs, magnetic guides, and a simple replacement bracket for standard lockers.'
          },
          {
            'rank': 2,
            'club': 'Design Lab',
            'project': 'Braille Room Tags',
            'result': 'Expanded to the media center wing.',
            'details': 'Used embossed acrylic blanks, tactile icons, and installation instructions for facilities staff.'
          }
        ]
      }
    ]
  },
  {
    'key': 'Spring-2023',
    'label': 'Spring 2023',
    'season': 'Spring 2023',
    'summary': 'Supplier-backed prototype rounds for resilient campus systems.',
    'challenges': [
      {
        'title': 'Micro-Manufacturing Challenge',
        'deadline': 'April 18, 2023',
        'theme': 'Small-batch production',
        'entries': [
          {
            'rank': 1,
            'club': 'Maker Guild',
            'project': 'Modular Event Sign Frames',
            'result': 'Produced 40 reusable frames for student events.',
            'details': 'The team validated laser-cut corner blocks, repeatable tube cuts, and packaging for club-to-club handoff.'
          },
          {
            'rank': 2,
            'club': 'Business + Build',
            'project': 'Pop-Up Market Booth Kit',
            'result': 'Used by 6 school groups in the first semester.',
            'details': 'Submission emphasized manufacturable joints, low replacement cost, and sponsor branding surfaces.'
          },
          {
            'rank': 3,
            'club': 'STEM Ambassadors',
            'project': 'Portable Demo Cart',
            'result': 'Rolled out for outreach nights and recruiting visits.',
            'details': 'Project included fold-flat side panels, rechargeable power storage, and standardized parts bins.'
          }
        ]
      }
    ]
  },
  {
    'key': 'Fall-2023',
    'label': 'Fall 2023',
    'season': 'Fall 2023',
    'summary': 'Community-use manufacturing ideas with stronger supplier review.',
    'challenges': [
      {
        'title': 'Neighborhood Fabrication Grant',
        'deadline': 'October 21, 2023',
        'theme': 'Community infrastructure',
        'entries': [
          {
            'rank': 1,
            'club': 'Civic Tech Club',
            'project': 'Bus Stop Repair Kit',
            'result': 'Partnered with transit volunteers for a field pilot.',
            'details': 'Kit included labeled hardware packs, modular bench slats, and weather-resistant sign inserts.'
          },
          {
            'rank': 2,
            'club': 'Construction Skills',
            'project': 'Outdoor Classroom Crate',
            'result': 'Deployed to the science courtyard.',
            'details': 'Project balanced rugged joinery, quick assembly, and teacher-requested storage dividers.'
          }
        ]
      },
      {
        'title': 'Energy Saver Showcase',
        'deadline': 'December 1, 2023',
        'theme': 'Energy systems',
        'entries': [
          {
            'rank': 1,
            'club': 'Green Circuit',
            'project': 'Classroom Power Monitor',
            'result': 'Logged baseline consumption for 12 rooms.',
            'details': 'Team built sensor housings, dashboard displays, and a reusable install kit for facilities staff.'
          },
          {
            'rank': 2,
            'club': 'Physics Society',
            'project': 'Window Shade Servo Retrofit',
            'result': 'Reduced glare complaints in two labs.',
            'details': 'Entry focused on retrofit compatibility, low-voltage safety, and replacement servo modules.'
          }
        ]
      }
    ]
  },
  {
    'key': 'Spring-2024',
    'label': 'Spring 2024',
    'season': 'Spring 2024',
    'summary': 'Recent challenge cycle with prototyping, repairability, and reuse as top priorities.',
    'challenges': [
      {
        'title': 'Repair-First Prototype Cup',
        'deadline': 'March 28, 2024',
        'theme': 'Repairable prototypes',
        'entries': [
          {
            'rank': 1,
            'club': 'Tech Repair Team',
            'project': 'Chromebook Triage Station',
            'result': 'Turnaround time improved from 9 days to 4 days.',
            'details': 'Winning box featured ESD-safe mats, labeled screws inventory, and modular replacement trays.'
          },
          {
            'rank': 2,
            'club': 'Girls Who Build',
            'project': 'Wheelchair Tray Adapter',
            'result': 'Expanded to district OT review.',
            'details': 'Project emphasized user testing, quick attachment points, and replaceable printed brackets.'
          },
          {
            'rank': 3,
            'club': 'Innovation Council',
            'project': 'Reusable Exhibit Plinths',
            'result': 'Now used by art, science, and history showcases.',
            'details': 'Submission documented flat-pack storage, durable panels, and repeatable assembly steps.'
          }
        ]
      }
    ]
  }
]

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
.mini-btns{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.btn-s{padding:6px 12px;font-size:12px;border-radius:20px}
.btn-n{background:var(--surface2);color:var(--text);border:1px solid var(--border)}
.btn-n:hover{border-color:var(--accent);text-decoration:none}
.btn-d{background:#2e1010;color:#ff9b9b;border:1px solid #5a2222}
.btn-d:hover{border-color:#ff9b9b}
.entry-tools{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap}
.hscroll{display:flex;gap:10px;overflow-x:auto;padding-bottom:8px;margin-bottom:16px;scrollbar-width:thin}
.hscroll a{white-space:nowrap;padding:10px 16px;border-radius:999px;background:var(--surface2);border:1px solid var(--border);color:var(--muted)}
.hscroll a:hover,.hscroll a.on{border-color:var(--accent);color:var(--accent);text-decoration:none}
.sticky-season{position:sticky;top:69px;z-index:90;background:rgba(14,15,14,.96);border:1px solid var(--border);border-radius:var(--radius);padding:14px 18px;margin-bottom:18px;backdrop-filter:blur(8px)}
.past-feed{display:flex;flex-direction:column;gap:12px}
.past-card summary{list-style:none;cursor:pointer}
.past-card summary::-webkit-details-marker{display:none}
.rank-list{display:grid;gap:8px;margin-top:10px}
.rank-row{display:flex;justify-content:space-between;align-items:flex-start;gap:10px;padding:10px 12px;background:var(--surface2);border:1px solid var(--border);border-radius:8px}
.rank-num{font-family:var(--head);font-size:18px;color:var(--accent);min-width:28px}
.detail-pane{margin-top:14px;padding-top:14px;border-top:1px solid var(--border)}
.detail-block{background:var(--surface2);border:1px solid var(--border);border-radius:8px;padding:12px 14px;margin-bottom:10px}
.roi-box{margin:8px 0 10px 0;padding:18px 16px;border-radius:var(--radius);border:1px solid var(--accent);background:linear-gradient(135deg,#172610,#0f1f22);text-align:center}
.roi-kicker{font-size:11px;letter-spacing:.7px;text-transform:uppercase;color:var(--muted);margin-bottom:4px}
.roi-score{font-family:var(--head);font-size:34px;font-weight:800;color:var(--accent);line-height:1}
.roi-meta{margin-top:8px;font-size:12px;color:var(--muted);line-height:1.5}
.roi-meta strong{color:var(--text)}
"""

HEAD = """<!DOCTYPE html><html lang="en"><head>
<meta charset="UTF-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>MakerHub</title>
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Syne:wght@600;800&display=swap" rel="stylesheet"/>
<style>""" + CSS + """</style>
<script>
document.addEventListener('DOMContentLoaded', function () {
  const form = document.querySelector('[data-roi-form]');
  if (!form) return;

  const scoreEl = document.getElementById('predicted-roi-score');
  const metaEl = document.getElementById('predicted-roi-meta');
  const getValue = (name) => (form.querySelector(`[name="${name}"]`) || {}).value || '';
  const getChecked = (name) => !!(form.querySelector(`[name="${name}"]`) || {}).checked;
  const toNumber = (value) => {
    const parsed = parseFloat(value);
    return Number.isFinite(parsed) ? parsed : 0;
  };

  const keywordWeights = [
    ['prototype', 0.35], ['prototyping', 0.35], ['manufacturing', 0.75], ['small-batch', 0.7],
    ['repair', 0.5], ['reusable', 0.45], ['energy', 0.7], ['solar', 0.8], ['accessibility', 1.0],
    ['assistive', 1.0], ['community', 0.65], ['campus', 0.45], ['infrastructure', 0.75],
    ['sensor', 0.4], ['dashboard', 0.35], ['automation', 0.55], ['safety', 0.4],
    ['tool', 0.2], ['classroom', 0.25], ['monitor', 0.3], ['charging', 0.45]
  ];
  const toolWeights = [
    ['3d', 0.35], ['printer', 0.25], ['laser', 0.45], ['cnc', 0.55], ['solder', 0.25],
    ['microcontroller', 0.4], ['arduino', 0.35], ['raspberry pi', 0.4], ['sheet', 0.2],
    ['sensor', 0.25], ['filament', 0.2], ['panel', 0.3], ['battery', 0.25], ['aluminum', 0.2],
    ['acrylic', 0.18], ['wood', 0.15], ['motor', 0.3], ['servo', 0.28], ['enclosure', 0.18]
  ];

  function computePrediction() {
    const title = getValue('project_title').toLowerCase();
    const description = getValue('description').toLowerCase();
    const tools = getValue('tools_materials').toLowerCase();
    const cost = toNumber(getValue('estimated_cost'));
    const statedReturn = toNumber(getValue('estimated_return'));
    const safety = getChecked('safety_badge');
    const combined = `${title} ${description} ${tools}`;

    let demandBoost = 1.0;
    let feasibilityBoost = 1.0;
    let matchedSignals = 0;

    keywordWeights.forEach(([term, weight]) => {
      if (combined.includes(term)) {
        demandBoost += weight * 0.22;
        feasibilityBoost += weight * 0.12;
        matchedSignals += 1;
      }
    });

    toolWeights.forEach(([term, weight]) => {
      if (tools.includes(term) || description.includes(term)) {
        feasibilityBoost += weight * 0.18;
        matchedSignals += 1;
      }
    });

    const materialsCount = tools.split(',').map(item => item.trim()).filter(Boolean).length;
    feasibilityBoost += Math.min(materialsCount, 6) * 0.04;
    if (safety) feasibilityBoost += 0.15;

    const heuristicMultiplier = Math.max(0.8, Math.min(demandBoost + feasibilityBoost - 1.0, 4.5));
    const predictedReturn = statedReturn > 0
      ? statedReturn * (0.7 + Math.min(matchedSignals, 8) * 0.03)
      : Math.max(cost * heuristicMultiplier, 100 * heuristicMultiplier);
    const predictedCost = cost > 0 ? cost : Math.max(75 + materialsCount * 18, 50);
    const predictedRoi = Math.max(0.1, predictedReturn / Math.max(predictedCost, 1));

    scoreEl.textContent = `${predictedRoi.toFixed(2)}x`;
    metaEl.innerHTML = `<strong>Predicted return:</strong> $${predictedReturn.toFixed(0)} &middot; <strong>Estimated cost basis:</strong> $${predictedCost.toFixed(0)} &middot; <strong>Signals used:</strong> ${matchedSignals}${safety ? ' + safety badge' : ''}`;
  }

  form.addEventListener('input', computePrediction);
  form.addEventListener('change', computePrediction);
  computePrediction();
});
</script></head><body>"""

def nav(active):
    links = {
        'index': 'Leaderboard',
        'challenge': 'Challenge',
    'past_challenges': 'Past Challenges',
        'submit': 'Submit Idea',
        'safety_info': 'Safety Badge Info'
    }
    urls  = {
        'index': '/',
        'challenge': '/challenge',
    'past_challenges': '/past-challenges',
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


def actions_html(idea_id):
    return f"""
<div class="mini-btns">
  <a href="/edit/{idea_id}" class="btn btn-s btn-n">Edit</a>
  <form method="POST" action="/remove/{idea_id}" onsubmit="return confirm('Remove this project?');">
    <button class="btn btn-s btn-d" type="submit">Remove</button>
  </form>
</div>"""


def form_body(mode, values, errors, action, button_text):
    ehtml = ''
    if errors:
        items = ''.join(f'<div>&#9888; {e}</div>' for e in errors)
        ehtml = f'<div class="flash err">{items}</div>'

    v = lambda key: values.get(key, '')
    chk = 'checked' if values.get('safety_badge') else ''
    title = 'Edit Project Idea' if mode == 'edit' else 'Submit a Project Idea'
    sub = 'Update your challenge submission. ROI (return &divide; cost) refreshes from the new values.' if mode == 'edit' else "Enter your club's project. ROI (return &divide; cost) is calculated automatically."
    return f"""<h1>{title}</h1>
<p class="sub">{sub}</p>
{ehtml}
<div class="card">
  <form method="POST" action="{action}" data-roi-form>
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
      <div class="fg full">
        <div class="roi-box">
          <div class="roi-kicker">Predicted ROI Score</div>
          <div class="roi-score" id="predicted-roi-score">0.00x</div>
          <div class="roi-meta" id="predicted-roi-meta">Add your project use case and tools/materials to generate a stronger prediction.</div>
        </div>
      </div>
      <div class="fg full" style="margin-top:6px">
        <button type="submit" class="btn btn-p">{button_text}</button>
      </div>
    </div>
  </form>
</div>
<div style="margin-top:16px;font-size:12px;color:var(--muted)">
  ROI = estimated return &divide; estimated cost. Higher scores rank better on the Challenge page.
</div>"""


def parse_project_form(form):
    errors = []
    values = form.to_dict()
    club = values.get('club_name', '').strip()
    school = values.get('school', '').strip()
    title = values.get('project_title', '').strip()
    desc = values.get('description', '').strip()
    tools = values.get('tools_materials', '').strip()
    safety = 1 if values.get('safety_badge') else 0
    try:
        cost = float(values.get('estimated_cost', 0))
    except Exception:
        cost = 0
        errors.append('Cost must be a number.')
    try:
        ret = float(values.get('estimated_return', 0))
    except Exception:
        ret = 0
        errors.append('Return must be a number.')
    if not club:
        errors.append('Club name required.')
    if not school:
        errors.append('School required.')
    if not title:
        errors.append('Project title required.')
    if not desc:
        errors.append('Description required.')
    if cost <= 0 and not any('Cost' in e for e in errors):
        errors.append('Cost must be > 0.')
    if ret <= 0 and not any('Return' in e for e in errors):
        errors.append('Return must be > 0.')
    clean = {
        'club_name': club,
        'school': school,
        'project_title': title,
        'description': desc,
        'estimated_cost': values.get('estimated_cost', ''),
        'estimated_return': values.get('estimated_return', ''),
        'tools_materials': tools,
        'safety_badge': safety
    }
    payload = (club, school, title, desc, cost, ret, tools, safety)
    return errors, clean, payload


def get_past_season(selected_key):
    for season in PAST_CHALLENGES:
        if season['key'] == selected_key:
            return season
    return PAST_CHALLENGES[-1]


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
            trophy = '<span class="badge bb">&#127942; Trophy</span>' if i <= 3 else ''
            rows += f"""
<div class="card {tc}">
  <div class="ch">
    <div style="display:flex;gap:12px;align-items:flex-start">
      <div class="rk {rc}">#{i}</div>
      <div><div class="ct">{r['project_title']}</div><div class="cm">{r['club_name']} &middot; {r['school']}</div></div>
    </div>
    <div class="entry-tools">{trophy}{sfty}{actions_html(r['id'])}</div>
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
  <div><h2>&#127942; {ACTIVE_CHALLENGE['name']}</h2><p>{ACTIVE_CHALLENGE['prize']}</p></div>
  <div style="text-align:right">
    <div style="font-size:12px;color:var(--muted)">Deadline</div>
    <div style="font-size:18px;font-weight:500;color:var(--warn)">{ACTIVE_CHALLENGE['deadline']}</div>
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
    <div class="entry-tools"><span class="badge ba" style="font-size:14px;padding:5px 12px">{r['roi']}x ROI</span>{actions_html(r['id'])}</div>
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
      <h2>&#127942; {ACTIVE_CHALLENGE['name']}</h2>
      <p>Open to all school-based clubs &amp; orgs. Click to view supplier details.</p>
    </div>
    <span class="badge bw" style="font-size:13px;padding:6px 14px">Deadline: {ACTIVE_CHALLENGE['deadline']}</span>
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


@app.route('/past-challenges')
def past_challenges():
    selected = get_past_season(request.args.get('season', PAST_CHALLENGES[-1]['key']))
    season_links = ''.join(
        f'<a href="/past-challenges?season={season["key"]}" class="{"on" if season["key"] == selected["key"] else ""}">{season["label"]}</a>'
        for season in PAST_CHALLENGES
    )
    boxes = ''
    for challenge_data in selected['challenges']:
        preview = ''.join(
            f'''<div class="rank-row">
  <div style="display:flex;gap:10px;align-items:flex-start">
    <div class="rank-num">#{entry["rank"]}</div>
    <div>
      <div style="font-weight:600">{entry["project"]}</div>
      <div class="cm">{entry["club"]}</div>
    </div>
  </div>
  <div class="cm">{entry["result"]}</div>
</div>'''
            for entry in challenge_data['entries']
        )
        detail_blocks = ''.join(
            f'''<div class="detail-block">
  <div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap">
    <div>
      <div style="font-weight:600">#{entry["rank"]} {entry["project"]}</div>
      <div class="cm">{entry["club"]}</div>
    </div>
    <span class="badge bb">Rank #{entry["rank"]}</span>
  </div>
  <div class="desc">{entry["details"]}</div>
  <div class="desc" style="margin-bottom:0"><strong style="color:var(--text)">Outcome:</strong> {entry["result"]}</div>
</div>'''
            for entry in challenge_data['entries']
        )
        boxes += f"""
<details class="card past-card">
  <summary>
    <div class="ch" style="margin-bottom:0">
      <div>
        <div class="ct">{challenge_data['title']}</div>
        <div class="cm">Theme: {challenge_data['theme']} &middot; Deadline: {challenge_data['deadline']}</div>
      </div>
      <span class="badge bw">Click for submission details</span>
    </div>
    <div class="rank-list">{preview}</div>
  </summary>
  <div class="detail-pane">{detail_blocks}</div>
</details>"""

    body = f"""<h1>Past Challenges</h1>
<p class="sub">Browse previous seasons from oldest on the left to most recent on the right, then open a challenge to inspect its ranked submissions.</p>
<div class="hscroll">{season_links}</div>
<div class="sticky-season">
  <div style="font-family:var(--head);font-size:18px;font-weight:800">{selected['season']}</div>
  <div class="desc" style="margin:6px 0 0 0">{selected['summary']}</div>
</div>
<div class="past-feed">{boxes}</div>"""
    return page('past_challenges', body)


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
    if request.method == 'POST':
        errors, values, payload = parse_project_form(request.form)
        if not errors:
            db = get_db()
            db.execute('''INSERT INTO project_ideas
                (club_name,school,project_title,description,estimated_cost,
                 estimated_return,tools_materials,safety_badge)
                VALUES (?,?,?,?,?,?,?,?)''',
                payload)
            db.commit()
            return redirect('/?flash=Project+submitted+successfully!')
        body = form_body('submit', values, errors, '/submit', 'Submit to Challenge &rarr;')
        return page('submit', body)

    body = form_body('submit', {}, [], '/submit', 'Submit to Challenge &rarr;')
    return page('submit', body)


@app.route('/edit/<int:idea_id>', methods=['GET', 'POST'])
def edit_idea(idea_id):
    db = get_db()
    idea = db.execute('SELECT * FROM project_ideas WHERE id=?', (idea_id,)).fetchone()
    if idea is None:
        return redirect('/?flash=Project+not+found.')

    if request.method == 'POST':
        errors, values, payload = parse_project_form(request.form)
        if not errors:
            db.execute('''UPDATE project_ideas
                SET club_name=?, school=?, project_title=?, description=?, estimated_cost=?,
                    estimated_return=?, tools_materials=?, safety_badge=?
                WHERE id=?''', payload + (idea_id,))
            db.commit()
            return redirect('/?flash=Project+updated+successfully!')
        body = form_body('edit', values, errors, f'/edit/{idea_id}', 'Save Changes')
        return page('submit', body)

    seed = {
        'club_name': idea['club_name'],
        'school': idea['school'],
        'project_title': idea['project_title'],
        'description': idea['description'],
        'estimated_cost': idea['estimated_cost'],
        'estimated_return': idea['estimated_return'],
        'tools_materials': idea['tools_materials'] or '',
        'safety_badge': idea['safety_badge']
    }
    body = form_body('edit', seed, [], f'/edit/{idea_id}', 'Save Changes')
    return page('submit', body)


@app.route('/remove/<int:idea_id>', methods=['POST'])
def remove_idea(idea_id):
    db = get_db()
    db.execute('DELETE FROM project_ideas WHERE id=?', (idea_id,))
    db.commit()
    return redirect('/?flash=Project+removed.')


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
