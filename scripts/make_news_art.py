"""Draws the topic illustrations used beside news stories (images/news/*.svg)."""
import os
OUT = os.path.join(os.path.dirname(__file__), "..", "images", "news")
INK = "#1F2A33"
S = f'stroke="{INK}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"'

def wrap(body, c1, c2, glow):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" role="img">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>
<pattern id="d" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{INK}" opacity=".07"/></pattern></defs>
<rect width="320" height="200" fill="url(#g)"/><rect width="320" height="200" fill="url(#d)"/>
<circle cx="250" cy="52" r="38" fill="{glow}" opacity=".55"/>
<rect x="0" y="176" width="320" height="24" fill="#fff" opacity=".55"/>
{body}</svg>'''

def block(x, y, w, h, fill, cols=3, rows=6, win="#fff"):
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{fill}" {S}/>'
    gw, gh = w / (cols * 2 + 1), (h - 10) / (rows * 2 + 1)
    for r in range(rows):
        for c in range(cols):
            out += f'<rect x="{x + gw * (1 + 2 * c):.1f}" y="{y + 6 + gh * (1 + 2 * r):.1f}" width="{gw:.1f}" height="{gh:.1f}" rx="1" fill="{win}" opacity=".9"/>'
    return out

art = {}
# HDB policy: a row of HDB blocks, one with a red badge
art["hdb"] = wrap(block(40, 70, 56, 106, "#F6D7A7", 3, 7) + block(108, 46, 64, 130, "#FFFFFF", 3, 9, "#BFD9F2") + block(184, 82, 56, 94, "#CDE7DA", 3, 6)
    + f'<rect x="252" y="104" width="34" height="72" rx="3" fill="#F4C4C0" {S}/>'
    + f'<circle cx="172" cy="46" r="15" fill="#D7262B" {S}/><path d="M165 46l5 5 9-10" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>', "#EAF2FB", "#D7E7F7", "#FFFFFF")
# schools: school building with flag and a backpack
art["school"] = wrap(f'<path d="M70 96 L150 60 L230 96" fill="#FFE29A" {S}/><rect x="80" y="96" width="140" height="80" fill="#fff" {S}/>'
    + "".join(f'<rect x="{92 + i * 30}" y="110" width="18" height="18" rx="2" fill="#BFD9F2" {S}/>' for i in range(4))
    + f'<rect x="138" y="140" width="24" height="36" fill="#F6D7A7" {S}/><path d="M150 60V34" {S}/><path d="M150 34h22l-5 7 5 7h-22" fill="#D7262B" {S}/>'
    + f'<rect x="244" y="130" width="34" height="44" rx="10" fill="#7FB3E6" {S}/><path d="M252 130v-8a9 9 0 0118 0v8M252 150h18" fill="none" {S}/>', "#FFF6DC", "#FDE7C6", "#FFFFFF")
# land sales / supply: skyline with crane and site plot
art["land"] = wrap(block(36, 92, 40, 84, "#fff", 2, 6, "#C9D6E3") + block(84, 60, 46, 116, "#DCE6F2", 2, 9) + block(138, 104, 38, 72, "#fff", 2, 5, "#C9D6E3")
    + f'<path d="M206 176V44M206 44h86M206 56l14-12M282 44v28" fill="none" {S}/><rect x="270" y="72" width="22" height="14" fill="#FFE29A" {S}/>'
    + f'<rect x="188" y="148" width="104" height="28" fill="#E7F4EC" stroke="{INK}" stroke-width="2" stroke-dasharray="5 4"/>', "#EEF3F8", "#DDE7F1", "#FFE9B3")
# record sale: tall block with rising chart and price tag
art["record"] = wrap(block(56, 56, 62, 120, "#fff", 3, 9, "#F6D7A7")
    + f'<path d="M140 160 L180 132 L208 144 L262 82" fill="none" stroke="#D7262B" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/><path d="M246 80h18v18" fill="none" stroke="#D7262B" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
    + f'<path d="M150 70h50l14 14-14 14h-50z" fill="#FFE29A" {S}/><circle cx="160" cy="84" r="4" fill="{INK}"/><path d="M174 80h24M174 88h16" {S}/>', "#FDEEE6", "#F9DCCB", "#FFFFFF")
# towns: estate map with pins
art["town"] = wrap(f'<path d="M30 160 C90 120 130 170 190 130 S280 120 300 100" fill="none" stroke="#8FC1E8" stroke-width="10" stroke-linecap="round" opacity=".8"/>'
    + block(48, 100, 34, 76, "#fff", 2, 5, "#CDE7DA") + block(92, 84, 38, 92, "#F6D7A7", 2, 6) + block(206, 96, 36, 80, "#fff", 2, 5, "#CDE7DA") + block(250, 112, 32, 64, "#BFD9F2", 2, 4)
    + f'<path d="M160 120c-14-16-20-26-20-36a20 20 0 0140 0c0 10-6 20-20 36z" fill="#D7262B" {S}/><circle cx="160" cy="84" r="7" fill="#fff"/>', "#E9F6EF", "#D3EDE0", "#FFFFFF")
# condo / new launch: towers with pool and palm
art["condo"] = wrap(block(70, 40, 50, 136, "#fff", 3, 10, "#BFD9F2") + block(130, 62, 50, 114, "#E7DCF8", 3, 8)
    + f'<rect x="190" y="150" width="96" height="16" rx="8" fill="#8FD3E8" {S}/><path d="M246 150V104" {S}/><path d="M246 104c-18-4-26 4-30 12M246 104c16-8 26-2 30 8M246 104c-6-12-2-22 8-26" fill="none" stroke="#2F7D5B" stroke-width="4" stroke-linecap="round"/>', "#F1ECFA", "#E1D7F5", "#FFFFFF")
# money / loans / tax
art["money"] = wrap(f'<rect x="54" y="70" width="120" height="78" rx="10" fill="#fff" {S}/><circle cx="114" cy="109" r="20" fill="#CDE7DA" {S}/><text x="114" y="118" text-anchor="middle" font-family="Arial, sans-serif" font-size="26" font-weight="700" fill="{INK}">$</text>'
    + "".join(f'<ellipse cx="236" cy="{166 - i * 12}" rx="34" ry="9" fill="{c}" {S}/>' for i, c in enumerate(["#FFE29A", "#FFE9B3", "#FFF1CC", "#FFE29A"]))
    + f'<text x="226" y="70" font-family="Arial, sans-serif" font-size="30" font-weight="700" fill="#D7262B">%</text>', "#E6F5EE", "#CFEBDD", "#FFFFFF")
# general news
art["general"] = wrap(f'<rect x="64" y="48" width="150" height="116" rx="8" fill="#fff" {S}/><rect x="80" y="64" width="54" height="40" rx="4" fill="#BFD9F2" {S}/>'
    + f'<path d="M146 68h52M146 80h52M146 92h36M80 118h118M80 130h118M80 142h84" {S}/>' + block(228, 90, 40, 86, "#F6D7A7", 2, 6), "#EEF3F8", "#DDE7F1", "#FFFFFF")

os.makedirs(OUT, exist_ok=True)
for k, v in art.items():
    with open(os.path.join(OUT, k + ".svg"), "w") as f:
        f.write(v)
print("wrote", ", ".join(art))
