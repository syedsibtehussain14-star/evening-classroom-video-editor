import os
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

import html
import json
import os

EDL_PATH = os.path.join(PROJECT_ROOT, ".cache", "edl_cultures.json")
OUT_HTML = os.path.join(PROJECT_ROOT, "Storyboards", "Cultures_Subcultures_Storyboard.html")

with open(EDL_PATH, "r", encoding="utf-8") as f:
    edl = json.load(f)


def fmt_tc(sec: float) -> str:
    m = int(sec // 60)
    s = sec - m * 60
    return f"{m:02d}:{s:05.2f}"


cards_html = []
for b in edl["beats"]:
    bid = html.escape(b["beat_id"])
    section = html.escape(b["section"])
    title = html.escape(b["title"])
    clip = html.escape(b["clip"])
    tc_range = f"{fmt_tc(b['out_start'])} → {fmt_tc(b['out_end'])}"
    dur_str = f"{b['duration']:.2f}s"
    spoken = html.escape(b["spoken_roman"])
    dropped = html.escape(b["dropped_notes"])
    zoom = html.escape(b["zoom_tier"])
    graphic = html.escape(b["graphic_cue"])
    trans = html.escape(b["transition_out"])
    sfx = html.escape(b["sfx_cue"])

    cuts_pills = " ".join(
        f'<span class="cut-pill">{m["start"]:.2f}–{m["end"]:.2f}s</span>'
        for m in b["merged_clips"]
    )

    is_wipe = "Diagonal Stripe Wipe" in b["transition_out"]
    trans_badge_cls = "badge-coral" if is_wipe else "badge-slate"

    cards_html.append(f"""
    <article class="beat-card" data-beat="{bid}" data-status="pending">
      <div class="beat-media">
        <img src="thumbs/{bid}.jpg" alt="{bid} preview frame" loading="lazy" />
        <div class="media-overlay-top">
          <span class="beat-id">{bid}</span>
          <span class="tc-pill">{tc_range} ({dur_str})</span>
        </div>
        <div class="media-overlay-bottom">
          <span class="clip-pill">{clip}.MOV · {b['cut_count']} cuts</span>
        </div>
      </div>

      <div class="beat-body">
        <div class="beat-header">
          <div>
            <div class="section-label">{section}</div>
            <h2 class="beat-title">{title}</h2>
          </div>
          <div class="status-badge" data-status-label>PENDING</div>
        </div>

        <div class="spoken-box">
          <div class="box-label">Spoken Lines (Clean Take)</div>
          <p class="spoken-text">{spoken}</p>
          <p class="dropped-note">✂ <strong>Trimmed:</strong> {dropped}</p>
        </div>

        <div class="cues-grid">
          <div class="cue-item">
            <span class="cue-label">Punch-In Zoom</span>
            <span class="cue-val">{zoom}</span>
          </div>
          <div class="cue-item">
            <span class="cue-label">Transition Out</span>
            <span class="cue-val"><span class="badge {trans_badge_cls}">{trans}</span></span>
          </div>
          <div class="cue-item cue-wide">
            <span class="cue-label">Motion Graphic / Concept Card (Crash Course Style)</span>
            <span class="cue-val graphic-cue">{graphic}</span>
          </div>
          <div class="cue-item cue-wide">
            <span class="cue-label">Audio &amp; SFX (-14.0 LUFS Dialogue)</span>
            <span class="cue-val">{sfx}</span>
          </div>
        </div>

        <details class="cuts-details">
          <summary>Exact Source Cut Intervals ({b['cut_count']} segments · {html.escape(b['src_span'])})</summary>
          <div class="cuts-list">{cuts_pills}</div>
        </details>

        <div class="review-bar">
          <div class="btn-group">
            <button type="button" class="btn btn-approve" onclick="setStatus('{bid}', 'approved')">✓ Approve</button>
            <button type="button" class="btn btn-reject" onclick="setStatus('{bid}', 'rejected')">✕ Reject</button>
            <button type="button" class="btn btn-reset" onclick="setStatus('{bid}', 'pending')">↺ Reset</button>
          </div>
          <div class="notes-wrap">
            <textarea class="notes-input" placeholder="Add revision notes for {bid} (e.g., tweak card wording, keep/cut a line, change zoom)..." oninput="setNote('{bid}', this.value)"></textarea>
          </div>
        </div>
      </div>
    </article>
    """)

html_doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Storyboard Review — {html.escape(edl['title'])}</title>
  <style>
    :root {{
      --navy: #16324F;
      --surface: #0F172A;
      --bg: #080E1A;
      --card: #111C33;
      --border: rgba(248, 250, 252, 0.12);
      --ink: #F8FAFC;
      --slate: #CBD5E1;
      --muted: #94A3B8;
      --coral: #E6483C;
      --cyan: #38BDF8;
      --amber: #FACC15;
      --lime: #A3E635;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif;
      background: radial-gradient(circle at top right, #16324F 0%, var(--bg) 52%);
      color: var(--ink);
      line-height: 1.5;
      padding: 28px 24px 80px;
    }}
    .container {{ max-width: 1240px; margin: 0 auto; }}

    .hero {{
      background: rgba(15, 23, 42, 0.9);
      border: 1px solid var(--border);
      border-top: 4px solid var(--coral);
      border-radius: 18px;
      padding: 24px 28px;
      margin-bottom: 20px;
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45);
    }}
    .hero-top {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-start;
      gap: 16px;
      margin-bottom: 18px;
    }}
    .eyebrow {{
      display: inline-block;
      background: var(--coral);
      color: var(--ink);
      font-size: 11px;
      font-weight: 800;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      padding: 4px 10px;
      border-radius: 6px;
      margin-bottom: 8px;
    }}
    h1 {{ font-size: 26px; font-weight: 800; letter-spacing: -0.02em; }}
    .sub {{ color: var(--slate); font-size: 14px; margin-top: 4px; }}

    .stats-row {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 12px;
      margin-bottom: 16px;
    }}
    .stat-box {{
      background: rgba(22, 50, 79, 0.45);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 12px 14px;
    }}
    .stat-k {{ font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.06em; }}
    .stat-v {{ font-size: 18px; font-weight: 800; color: var(--cyan); margin-top: 2px; }}
    .stat-v.amber {{ color: var(--amber); }}
    .stat-v.lime {{ color: var(--lime); }}

    .swatches {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; font-size: 12px; color: var(--slate); }}
    .swatch {{ display: inline-flex; align-items: center; gap: 6px; background: rgba(255,255,255,0.05); padding: 4px 10px; border-radius: 999px; border: 1px solid var(--border); }}
    .dot {{ width: 10px; height: 10px; border-radius: 50%; display: inline-block; }}

    .toolbar {{
      position: sticky;
      top: 10px;
      z-index: 20;
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      justify-content: space-between;
      background: rgba(15, 23, 42, 0.94);
      backdrop-filter: blur(12px);
      border: 1px solid rgba(56, 189, 248, 0.3);
      border-radius: 14px;
      padding: 12px 16px;
      margin-bottom: 20px;
    }}
    .toolbar-group {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
    .filter-btn, .action-btn {{
      border: 1px solid var(--border);
      background: rgba(255, 255, 255, 0.05);
      color: var(--ink);
      font-size: 12px;
      font-weight: 600;
      padding: 7px 12px;
      border-radius: 8px;
      cursor: pointer;
    }}
    .filter-btn.active {{ background: var(--cyan); color: #081221; border-color: var(--cyan); }}
    .action-btn.primary {{ background: var(--lime); color: #0b1605; border-color: var(--lime); }}
    .action-btn.export {{ background: var(--amber); color: #1f1702; border-color: var(--amber); }}
    .search-box {{
      background: rgba(0, 0, 0, 0.3);
      border: 1px solid var(--border);
      color: var(--ink);
      padding: 7px 12px;
      border-radius: 8px;
      font-size: 13px;
      min-width: 220px;
    }}

    .outtakes-panel {{
      background: rgba(230, 72, 60, 0.08);
      border: 1px solid rgba(230, 72, 60, 0.35);
      border-radius: 14px;
      padding: 14px 18px;
      margin-bottom: 22px;
    }}
    .outtakes-panel summary {{ cursor: pointer; font-weight: 700; color: #FCA5A5; font-size: 14px; }}
    .outtakes-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); gap: 10px; margin-top: 12px; font-size: 13px; color: var(--slate); }}
    .outtake-item {{ background: rgba(15, 23, 42, 0.7); border: 1px solid var(--border); border-radius: 10px; padding: 10px 12px; }}

    .beats-list {{ display: flex; flex-direction: column; gap: 18px; }}
    .beat-card {{
      display: grid;
      grid-template-columns: 320px 1fr;
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      overflow: hidden;
      transition: border-color 0.2s ease;
    }}
    .beat-card[data-status="approved"] {{ border-color: rgba(163, 230, 53, 0.55); }}
    .beat-card[data-status="rejected"] {{ border-color: rgba(230, 72, 60, 0.65); opacity: 0.85; }}

    .beat-media {{ position: relative; background: #000; min-height: 200px; display: flex; align-items: stretch; }}
    .beat-media img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
    .media-overlay-top {{
      position: absolute; top: 10px; left: 10px; right: 10px;
      display: flex; justify-content: space-between; align-items: center; gap: 6px;
    }}
    .media-overlay-bottom {{ position: absolute; bottom: 10px; left: 10px; }}
    .beat-id {{
      background: var(--coral); color: var(--ink); font-weight: 800; font-size: 12px;
      padding: 4px 9px; border-radius: 6px;
    }}
    .tc-pill, .clip-pill {{
      background: rgba(15, 23, 42, 0.86); color: var(--ink); font-size: 11px; font-weight: 600;
      padding: 4px 8px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.16);
    }}

    .beat-body {{ padding: 18px 20px; display: flex; flex-direction: column; gap: 12px; }}
    .beat-header {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }}
    .section-label {{ font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: var(--cyan); }}
    .beat-title {{ font-size: 18px; font-weight: 800; margin-top: 2px; }}

    .status-badge {{
      font-size: 11px; font-weight: 800; letter-spacing: 0.06em; padding: 4px 10px; border-radius: 999px;
      background: rgba(148, 163, 184, 0.2); color: var(--slate); border: 1px solid var(--border);
    }}
    .beat-card[data-status="approved"] .status-badge {{ background: rgba(163, 230, 53, 0.18); color: var(--lime); border-color: rgba(163, 230, 53, 0.5); }}
    .beat-card[data-status="rejected"] .status-badge {{ background: rgba(230, 72, 60, 0.2); color: #FCA5A5; border-color: rgba(230, 72, 60, 0.55); }}

    .spoken-box {{
      background: rgba(15, 23, 42, 0.65); border: 1px solid var(--border); border-left: 3px solid var(--cyan);
      border-radius: 10px; padding: 12px 14px;
    }}
    .box-label {{ font-size: 11px; font-weight: 700; color: var(--muted); text-transform: uppercase; margin-bottom: 4px; }}
    .spoken-text {{ font-size: 14px; color: var(--ink); }}
    .dropped-note {{ font-size: 12px; color: var(--muted); margin-top: 6px; }}

    .cues-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
    .cue-item {{ background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: 8px; padding: 8px 10px; }}
    .cue-wide {{ grid-column: 1 / -1; }}
    .cue-label {{ display: block; font-size: 10px; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); font-weight: 700; }}
    .cue-val {{ display: block; font-size: 13px; color: var(--slate); margin-top: 2px; }}
    .graphic-cue {{ color: var(--amber); font-weight: 500; }}

    .badge {{ display: inline-block; padding: 2px 8px; border-radius: 6px; font-size: 11px; font-weight: 700; }}
    .badge-coral {{ background: rgba(230, 72, 60, 0.22); color: #FCA5A5; border: 1px solid rgba(230, 72, 60, 0.5); }}
    .badge-slate {{ background: rgba(148, 163, 184, 0.16); color: var(--slate); }}

    .cuts-details {{ font-size: 12px; color: var(--muted); }}
    .cuts-details summary {{ cursor: pointer; font-weight: 600; }}
    .cuts-list {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }}
    .cut-pill {{ background: rgba(56, 189, 248, 0.12); color: var(--cyan); border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 6px; padding: 2px 7px; font-family: monospace; font-size: 11px; }}

    .review-bar {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: stretch; border-top: 1px solid var(--border); padding-top: 12px; }}
    .btn-group {{ display: flex; gap: 6px; align-items: center; }}
    .btn {{ border: 1px solid var(--border); background: rgba(255,255,255,0.06); color: var(--ink); padding: 7px 12px; border-radius: 8px; font-size: 12px; font-weight: 700; cursor: pointer; }}
    .btn-approve:hover, .beat-card[data-status="approved"] .btn-approve {{ background: var(--lime); color: #091303; border-color: var(--lime); }}
    .btn-reject:hover, .beat-card[data-status="rejected"] .btn-reject {{ background: var(--coral); color: #fff; border-color: var(--coral); }}
    .notes-wrap {{ flex: 1; min-width: 240px; }}
    .notes-input {{
      width: 100%; min-height: 36px; resize: vertical; background: rgba(0, 0, 0, 0.3);
      border: 1px solid var(--border); border-radius: 8px; color: var(--ink);
      padding: 7px 10px; font-size: 12px; font-family: inherit;
    }}

    .toast {{
      position: fixed; bottom: 20px; right: 20px; background: var(--surface); border: 1px solid var(--cyan);
      color: var(--ink); padding: 10px 16px; border-radius: 10px; font-size: 13px; font-weight: 600;
      display: none; z-index: 50; box-shadow: 0 12px 30px rgba(0,0,0,0.5);
    }}

    @media (max-width: 900px) {{
      .beat-card {{ grid-template-columns: 1fr; }}
      .beat-media {{ height: 220px; }}
    }}
  </style>
</head>
<body>
  <div class="container">
    <header class="hero">
      <div class="hero-top">
        <div>
          <span class="eyebrow">Storyboard Review Dashboard</span>
          <h1>{html.escape(edl['title'])}</h1>
          <p class="sub">Derived from <code>Brand Kit/brand-kit.md</code> · Crash Course Style Concept Cards &amp; Callouts (No Full Subtitles) · Clean A-Roll + SFX (No Music)</p>
        </div>
      </div>

      <div class="stats-row">
        <div class="stat-box">
          <div class="stat-k">Raw Footage (3 Clips)</div>
          <div class="stat-v amber">{edl['raw_total_sec']/60:.1f} min ({edl['raw_total_sec']:.0f}s)</div>
        </div>
        <div class="stat-box">
          <div class="stat-k">Planned Tight Edit</div>
          <div class="stat-v lime">{int(edl['edited_total_sec']//60)}m {int(edl['edited_total_sec']%60):02d}s ({edl['total_cuts']} cuts)</div>
        </div>
        <div class="stat-box">
          <div class="stat-k">Delivery Spec</div>
          <div class="stat-v">1920×1080 · 30 fps</div>
        </div>
        <div class="stat-box">
          <div class="stat-k">Audio Target</div>
          <div class="stat-v">-14.0 LUFS · HP 80Hz</div>
        </div>
        <div class="stat-box">
          <div class="stat-k">Review Progress</div>
          <div class="stat-v" id="progressStat">0 / {len(edl['beats'])} Approved</div>
        </div>
      </div>

      <div class="swatches">
        <span>Brand Kit Palette:</span>
        <span class="swatch"><i class="dot" style="background:#16324F"></i>Navy #16324F</span>
        <span class="swatch"><i class="dot" style="background:#0F172A"></i>Surface #0F172A</span>
        <span class="swatch"><i class="dot" style="background:#E6483C"></i>Coral #E6483C</span>
        <span class="swatch"><i class="dot" style="background:#38BDF8"></i>Cyan #38BDF8</span>
        <span class="swatch"><i class="dot" style="background:#FACC15"></i>Amber #FACC15</span>
        <span class="swatch"><i class="dot" style="background:#A3E635"></i>Lime #A3E635</span>
      </div>
    </header>

    <div class="toolbar">
      <div class="toolbar-group">
        <button class="filter-btn active" onclick="setFilter('all', this)">All ({len(edl['beats'])})</button>
        <button class="filter-btn" onclick="setFilter('pending', this)">Pending</button>
        <button class="filter-btn" onclick="setFilter('approved', this)">Approved</button>
        <button class="filter-btn" onclick="setFilter('rejected', this)">Rejected</button>
        <input class="search-box" type="search" id="searchInput" placeholder="Search beats, keywords, quotes..." oninput="applyFilters()" />
      </div>
      <div class="toolbar-group">
        <button class="action-btn primary" onclick="approveAll()">✓ Approve All Remaining</button>
        <button class="action-btn export" onclick="exportFeedback()">📋 Copy Review JSON</button>
      </div>
    </div>

    <details class="outtakes-panel">
      <summary>✂ Removed Dead Air, Retakes &amp; Off-Camera Interruptions Log (~30m 09s removed)</summary>
      <div class="outtakes-grid">
        <div class="outtake-item"><strong>IMG_6799.MOV (344.0s → 89.2s kept)</strong><br/>Removed 0.00–1.18s ("Action"), ~237s reading pauses, #003/#007/#009 false starts, #027-028 duplicate take, #048 alternate sponsor joke.</div>
        <div class="outtake-item"><strong>IMG_6800.MOV (943.0s → 273.6s kept)</strong><br/>Removed ~629s reading pauses, incomplete High Culture false start (102–107s), duplicate Maula Jatt take (238–244s), and 928.6–942.7s BTS banter ("Ye thoda ghatiya bolna padega / Clap cut hua").</div>
        <div class="outtake-item"><strong>IMG_6801.MOV (1219.0s → 329.4s kept)</strong><br/>Removed ~817s pauses, 112.1–121.8s ("Mehdi darwaza band kar do"), 492.4–525.0s ("Aap ne light change toh nahi ki thi?"), 566.5–570.6s ("Band karo! Maine kaha band karo!"), 1035–1052s &amp; 1130–1132s ("Aakhri line"), 1218s ("Shukriya bhai").</div>
      </div>
    </details>

    <main class="beats-list" id="beatsList">
      {"".join(cards_html)}
    </main>
  </div>

  <div class="toast" id="toast"></div>

  <script>
    const STORAGE_KEY = 'storyboard_review_cultures_v1';
    let state = JSON.parse(localStorage.getItem(STORAGE_KEY) || '{{}}');
    let activeFilter = 'all';

    function saveState() {{
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
      updateStats();
      applyFilters();
    }}

    function ensureBeat(bid) {{
      if (!state[bid]) state[bid] = {{ status: 'pending', note: '' }};
    }}

    function setStatus(bid, status) {{
      ensureBeat(bid);
      state[bid].status = status;
      renderCard(bid);
      saveState();
    }}

    function setNote(bid, val) {{
      ensureBeat(bid);
      state[bid].note = val;
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    }}

    function renderCard(bid) {{
      const card = document.querySelector(`.beat-card[data-beat="${{bid}}"]`);
      if (!card) return;
      const st = (state[bid] && state[bid].status) || 'pending';
      card.setAttribute('data-status', st);
      card.querySelector('[data-status-label]').textContent = st.toUpperCase();
      const ta = card.querySelector('.notes-input');
      if (state[bid] && state[bid].note && ta.value !== state[bid].note) {{
        ta.value = state[bid].note;
      }}
    }}

    function updateStats() {{
      const cards = document.querySelectorAll('.beat-card');
      let approved = 0, rejected = 0;
      cards.forEach(c => {{
        const st = c.getAttribute('data-status');
        if (st === 'approved') approved++;
        if (st === 'rejected') rejected++;
      }});
      document.getElementById('progressStat').textContent =
        `${{approved}} / ${{cards.length}} Approved` + (rejected ? ` · ${{rejected}} Rejected` : '');
    }}

    function setFilter(filter, btn) {{
      activeFilter = filter;
      document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      applyFilters();
    }}

    function applyFilters() {{
      const q = document.getElementById('searchInput').value.trim().toLowerCase();
      document.querySelectorAll('.beat-card').forEach(c => {{
        const st = c.getAttribute('data-status');
        const text = c.innerText.toLowerCase();
        const matchFilter = activeFilter === 'all' || st === activeFilter;
        const matchQuery = !q || text.includes(q);
        c.style.display = (matchFilter && matchQuery) ? 'grid' : 'none';
      }});
    }}

    function approveAll() {{
      document.querySelectorAll('.beat-card').forEach(c => {{
        const bid = c.getAttribute('data-beat');
        ensureBeat(bid);
        if (state[bid].status === 'pending') state[bid].status = 'approved';
        renderCard(bid);
      }});
      saveState();
      showToast('All pending beats marked Approved!');
    }}

    function exportFeedback() {{
      const payload = {{ project: '{html.escape(edl['project'])}', reviewed_at: new Date().toISOString(), beats: state }};
      const jsonStr = JSON.stringify(payload, null, 2);
      if (navigator.clipboard) {{
        navigator.clipboard.writeText(jsonStr).then(() => showToast('Review JSON copied to clipboard!'));
      }} else {{
        prompt('Copy Review JSON:', jsonStr);
      }}
    }}

    function showToast(msg) {{
      const t = document.getElementById('toast');
      t.textContent = msg;
      t.style.display = 'block';
      setTimeout(() => t.style.display = 'none', 2600);
    }}

    document.querySelectorAll('.beat-card').forEach(c => renderCard(c.getAttribute('data-beat')));
    updateStats();
  </script>
</body>
</html>
"""

os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(html_doc)

print("Generated Storyboard Dashboard:", OUT_HTML)
