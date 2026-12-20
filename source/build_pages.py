"""Build the GitHub Pages version of the invitation.

Reads  claude-artifact/index.html  (the claude.ai artifact version)
Writes index.html                  (standalone page for GitHub Pages)

Run from the project folder:   python source/build_pages.py
Edit SITE_URL below if your GitHub username or repository name differs.
"""
import hashlib
import pathlib
import re

SITE_URL = "https://sagarchopda757.github.io/wedding-invite/"   # <- your GitHub Pages address (keep the trailing /)

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / "claude-artifact" / "index.html").read_text(encoding="utf-8")

# Groom key: kept in HOST-LINK.txt (git-ignored); only its SHA-256 goes into the public page.
host_file = ROOT / "HOST-LINK.txt"
token = re.search(r"#host-([A-Za-z0-9]+)", host_file.read_text(encoding="utf-8")).group(1)
host_sha = hashlib.sha256(token.encode()).hexdigest()


def swap(s, old, new):
    assert old in s, "build_pages: source text not found -> " + old[:70]
    return s.replace(old, new)


# ---- split artifact into head (title, fonts, style) and body ----
head_part, body_part = src.split("</style>", 1)
head_part += "</style>"
head_part = re.sub(r"<title>.*?</title>\s*", "", head_part, flags=re.S)
head_part = re.sub(r'<meta name="claude:viewport-fit-sides"[^>]*>\s*', "", head_part)
head_part = re.sub(r'<link rel="artifact-thumbnail"[^>]*>\s*', "", head_part)

desc = ("ચિ. દ્રષ્ટિ – ચિ. ભવ્ય (૧૧ ફેબ્રુઆરી) અને ચિ. સાગર – ચિ. રિંકલ (૧૨ ફેબ્રુઆરી) ના શુભલગ્ન · "
        "Shri Ramji Mandir, Sundarpura · 10–12 Feb 2027")
meta = f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Chopda Parivar · Shubh Vivah 2027</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#6A1B2B">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Chopda Parivar">
<meta property="og:title" content="ચોપડા પરિવાર · શુભ વિવાહ ૨૦૨૭">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE_URL}">
<meta property="og:image" content="{SITE_URL}thumb.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Drashti weds Bhavya, 11 Feb 2027 · Sagar weds Rinkal, 12 Feb 2027">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE_URL}thumb.png">
<link rel="icon" type="image/png" href="favicon.png">
<link rel="apple-touch-icon" href="favicon.png">
<style>:root{{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}}body{{margin:0}}img{{max-width:100%}}[hidden]{{display:none!important}}</style>
"""

body = body_part

# ---- links point at wherever the page is hosted ----
body = re.sub(r'const BASE_URL = "[^"]*";', 'const BASE_URL = location.origin + location.pathname;', body)

# ---- invite list: this device's storage instead of the claude.ai database ----
local_db = '''function localDb(){
  const K = "chopda-invites", subs = [];
  const read = () => { try { return JSON.parse(localStorage.getItem(K) || "{}"); } catch { return {}; } };
  const emit = () => { const o = read();
    const docs = Object.entries(o).sort((a, b) => b[1].sentAt - a[1].sentAt).map(([id, d]) => ({id, data: () => d}));
    subs.forEach(f => f({docs, metadata: {fromCache: false}})); };
  const write = o => { localStorage.setItem(K, JSON.stringify(o)); emit(); };
  const col = {
    doc: id => ({ set: async d => { const o = read(); o[id] = d; write(o); }, delete: async () => { const o = read(); delete o[id]; write(o); } }),
    orderBy: () => ({ onSnapshot: f => { subs.push(f); emit(); return () => {}; } })
  };
  return {collection: () => col};
}
async function enableHost(){'''
body = swap(body, "async function enableHost(){", local_db)
body = swap(body, 'const db = await window.claude?.use?.("db");', "const db = localDb();")

# ---- save image: plain download link on a normal website ----
body = swap(body, 'const dl = await window.claude?.use?.("downloads"); if (!dl) return;',
            'const dl = {save: async ({filename}) => { const a = document.createElement("a"); a.href = "thumb.png"; a.download = filename; document.body.appendChild(a); a.click(); a.remove(); }};')

body = swap(body, "<p>Only you (the groom) can see this panel.</p>",
            "<p>Only you see this panel. Your sent list is saved on this device.</p>")

# ---- live Google Map (a normal website may embed it; claude.ai can't) ----
body, n = re.subn(r'<a class="map" id="mapLink".*?</a>',
    '<div class="map live"><iframe src="https://maps.google.com/maps?q=23.2487737,73.2450271&amp;t=h&amp;z=17&amp;hl=gu&amp;output=embed" '
    'title="Live map: Shri Ramji Mandir, Sundarpura" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div>',
    body, count=1, flags=re.S)
assert n == 1, "build_pages: map block not found"
body = swap(body, '$("#mapLink").href = $("#mapLink2").href = VENUE_PIN;', '$("#mapLink2").href = VENUE_PIN;')
head_part = swap(head_part, ".map .bg{", ".map.live{aspect-ratio:4/3;background:#e9e2d2}\n.map.live iframe{position:absolute;inset:0;width:100%;height:100%;border:0}\n.map .bg{")

# ---- groom access: secret host link instead of the claude.ai owner check ----
old_gate = re.search(r"\(async \(\) => \{\n  let owner = false;.*?\n\}\)\(\);", body, flags=re.S)
assert old_gate, "build_pages: owner gate not found"
new_gate = f'''const HOST_KEY_SHA256 = "{host_sha}";
async function sha256hex(s){{ const b = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)); return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, "0")).join(""); }}
(async () => {{
  let owner = false;
  try {{ owner = localStorage.getItem("chopda-host") === HOST_KEY_SHA256; }} catch {{}}
  const m = /^host-([A-Za-z0-9]{{8,64}})$/.exec(location.hash.slice(1));
  if (m && window.crypto?.subtle && await sha256hex(m[1]) === HOST_KEY_SHA256){{
    owner = true; try {{ localStorage.setItem("chopda-host", HOST_KEY_SHA256); }} catch {{}}
    history.replaceState(null, "", location.pathname);
  }}
  if (owner) enableHost();
}})();'''
body = body[:old_gate.start()] + new_gate + body[old_gate.end():]

out = "<!doctype html>\n<html lang=\"gu\">\n<head>\n" + meta + head_part.strip() + "\n</head>\n<body>\n" + body.strip() + "\n</body>\n</html>\n"
(ROOT / "index.html").write_text(out, encoding="utf-8")
print("Wrote index.html for", SITE_URL)
