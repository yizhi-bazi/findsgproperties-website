"""Shared rules for turning old Hostinger (Zyro) image addresses into local files in images/."""
import os, re, urllib.parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# kind -> (regex finding the file name in any resized address, address to download a large copy)
PATTERNS = {
    "l": (  # listing photos (Zyro store)
        re.compile(r"https://cdn\.zyrosite\.com/(?:cdn-cgi/image/[^/\"' ]*/)?cdn-ecommerce/store_01J6GXYCS8ARC3AHWWG0GW87JZ%2Fassets%2F(?P<file>[^\"'\s?)]+)"),
        "https://cdn.zyrosite.com/cdn-cgi/image/w=1600,q=82/cdn-ecommerce/store_01J6GXYCS8ARC3AHWWG0GW87JZ%2Fassets%2F{file}",
    ),
    "a": (  # site images (logo, projects, promotions)
        re.compile(r"https://assets\.zyrosite\.com/(?:cdn-cgi/image/[^/\"' ]*/)?AGB4W899NVTZpZX7/(?P<file>[^\"'\s?)]+)"),
        "https://assets.zyrosite.com/cdn-cgi/image/w=1400,q=82/AGB4W899NVTZpZX7/{file}",
    ),
}


def local_name(kind, file):
    name = urllib.parse.unquote(file)
    name = re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-")
    return f"images/{kind}/{name}"


def localize(text, root="", absolute_base=""):
    """Swap remote image addresses for local copies that exist.
    Social-share tags and structured data need full addresses, so those get absolute_base."""
    for kind, (rx, _) in PATTERNS.items():
        def repl(m, kind=kind):
            path = local_name(kind, m.group("file"))
            if not os.path.exists(os.path.join(ROOT, path)):
                return m.group(0)  # not copied yet: keep the remote address
            before = m.string[max(0, m.start() - 12):m.start()]
            absolute = before.endswith('content="') or before.endswith('["') or before.endswith(', "')
            return (absolute_base + "/" if absolute and absolute_base else root) + path
        text = rx.sub(repl, text)
    return text
