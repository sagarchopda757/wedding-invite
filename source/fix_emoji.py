"""Restore emoji in the WhatsApp message and send via api.whatsapp.com (wa.me garbles emoji)."""
import pathlib
p = pathlib.Path(__file__).resolve().parent.parent / "claude-artifact" / "index.html"
s = p.read_text(encoding="utf-8")

PRAY, RING, PIN, LOVE = "\U0001F64F", "\U0001F48D", "\U0001F4CD", "\U0001F48C"
rep = [
    ("`\u0965 Jai Shri Krishna \u0965\\n", f"`{PRAY} Jai Shri Krishna {PRAY}\\n"),
    ("`\u0965 \u0a9c\u0aaf \u0ab6\u0acd\u0ab0\u0ac0 \u0a95\u0ac3\u0ab7\u0acd\u0aa3 \u0965\\n", f"`{PRAY} \u0a9c\u0aaf \u0ab6\u0acd\u0ab0\u0ac0 \u0a95\u0ac3\u0ab7\u0acd\u0aa3 {PRAY}\\n"),
    ("\u25c6 ", f"{RING} "),
    ("\\n\\nCelebrations begin", f"\\n\\n{PIN} Celebrations begin"),
    ("\\n\\nYour invitation, with", f"\\n\\n{LOVE} Your invitation, with"),
    ("\\n\u0ab6\u0ac1\u0aad \u0aaa\u0acd\u0ab0\u0ab8\u0a82\u0a97\u0aa8\u0ac0 \u0ab6\u0ab0\u0ac2\u0a86\u0aa4:", f"\\n{PIN} \u0ab6\u0ac1\u0aad \u0aaa\u0acd\u0ab0\u0ab8\u0a82\u0a97\u0aa8\u0ac0 \u0ab6\u0ab0\u0ac2\u0a86\u0aa4:"),
    ("\\n\\n\u0a86\u0aaa\u0aa8\u0ac1\u0a82 \u0a86\u0aae\u0a82\u0aa4\u0acd\u0ab0\u0aa3 \u0aaa\u0aa4\u0acd\u0ab0", f"\\n\\n{LOVE} \u0a86\u0aaa\u0aa8\u0ac1\u0a82 \u0a86\u0aae\u0a82\u0aa4\u0acd\u0ab0\u0aa3 \u0aaa\u0aa4\u0acd\u0ab0"),
    ('const waUrl = (name, l, phone) => "https://wa.me/" + (phone && phone.length === 10 ? "91" + phone : "") + "?text=" + encodeURIComponent(message(name, l));',
     'const waUrl = (name, l, phone) => "https://api.whatsapp.com/send?" + (phone && phone.length === 10 ? "phone=91" + phone + "&" : "") + "text=" + encodeURIComponent(message(name, l));'),
]
for a, b in rep:
    n = s.count(a)
    assert n >= 1, "fix_emoji: not found -> " + a.encode("unicode_escape").decode()[:80]
    s = s.replace(a, b)
assert s.count(RING) == 4 and s.count(PRAY) == 4 and s.count(PIN) == 2 and s.count(LOVE) == 2, (s.count(RING), s.count(PRAY), s.count(PIN), s.count(LOVE))
p.write_text(s, encoding="utf-8")
print("ok")
