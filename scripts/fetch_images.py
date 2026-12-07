"""
Copy every photo the site still loads from the old Hostinger (Zyro) storage into images/,
so the website no longer depends on the old site. Runs in GitHub Actions; files already
downloaded are skipped, so later runs only fetch new photos.

src/build.py then points the pages at the local copies (see localize() there).
"""
import os, re, sys, time, urllib.request, urllib.parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
from images_map import PATTERNS, local_name  # noqa: E402

UA = "Mozilla/5.0 (FindSGProperties image copier)"


def scan():
    found = {}
    for base, _, files in os.walk(ROOT):
        if "/.git" in base or "/images" in base:
            continue
        for f in files:
            if not f.endswith((".html", ".js")):
                continue
            text = open(os.path.join(base, f), encoding="utf-8", errors="ignore").read()
            for kind, (rx, src) in PATTERNS.items():
                for m in rx.finditer(text):
                    name = m.group("file")
                    found[(kind, name)] = src.format(file=name)
    return found


def main():
    found = scan()
    print(f"{len(found)} remote images referenced")
    got = skipped = failed = 0
    for (kind, name), url in sorted(found.items()):
        dest = os.path.join(ROOT, local_name(kind, name))
        if os.path.exists(dest) and os.path.getsize(dest) > 0:
            skipped += 1
            continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "image/jpeg,image/png,image/*"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            if len(data) < 200:
                raise ValueError("empty response")
            with open(dest, "wb") as f:
                f.write(data)
            got += 1
            time.sleep(0.2)
        except Exception as e:
            failed += 1
            print(f"  could not copy {name}: {e}")
    print(f"copied {got}, already had {skipped}, failed {failed}")


if __name__ == "__main__":
    main()
