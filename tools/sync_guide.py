#!/usr/bin/env python3
"""Copy the user guide from the Cynthology repository (frontend/help/**.md) into guide/<lang>/ with front matter
for the site's layout, and write _data/guide.json (page order and titles per language) for the sidebar.

    python3 tools/sync_guide.py /path/to/cynthology
"""
import json
import os
import re
import sys

LANGS = {"en": "English", "de": "Deutsch", "fr": "Français", "es": "Español", "nl": "Nederlands"}
ORDER = ["index", "getting-started", "files", "apps", "migrate", "backup", "drives", "updates", "security", "troubleshooting"]
GUIDE_NAME = {"en": "User guide", "de": "Benutzerhandbuch", "fr": "Guide de l'utilisateur", "es": "Guía del usuario", "nl": "Gebruikershandleiding"}


def plain(md: str) -> str:
    md = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", md)
    md = re.sub(r"[*`>#]", "", md)
    return re.sub(r"\s+", " ", md).strip()


def describe(text: str) -> tuple[str, str]:
    lines = text.splitlines()
    title = next((l[2:].strip() for l in lines if l.startswith("# ")), "")
    body, para = [], []
    for l in lines:
        if l.startswith("#"):
            if para:
                break
            continue
        if not l.strip():
            if para:
                break
            continue
        para.append(l)
    desc = plain(" ".join(para))
    if len(desc) > 158:
        desc = desc[:155].rsplit(" ", 1)[0] + "…"
    return title, desc


def main(src_repo: str, site: str) -> None:
    help_dir = os.path.join(src_repo, "frontend", "help")
    data = {}
    for lang in LANGS:
        src = help_dir if lang == "en" else os.path.join(help_dir, lang)
        dst = os.path.join(site, "guide") if lang == "en" else os.path.join(site, "guide", lang)
        os.makedirs(dst, exist_ok=True)
        pages = []
        for name in ORDER:
            p = os.path.join(src, f"{name}.md")
            if not os.path.exists(p):
                continue
            text = open(p, encoding="utf-8").read()
            title, desc = describe(text)
            pages.append({"page": name, "title": title})
            front = {"layout": "guide", "lang": lang, "page_id": name, "title": title, "description": desc}
            fm = "---\n" + "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k, v in front.items()) + "---\n"
            with open(os.path.join(dst, f"{name}.md"), "w", encoding="utf-8") as f:
                f.write(fm + "<!-- generated from frontend/help by tools/sync_guide.py - edit it there -->\n\n" + text)
        data[lang] = {"name": LANGS[lang], "guide": GUIDE_NAME[lang], "base": "/guide/" if lang == "en" else f"/guide/{lang}/", "pages": pages}
    os.makedirs(os.path.join(site, "_data"), exist_ok=True)
    with open(os.path.join(site, "_data", "guide.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("guide pages:", sum(len(v["pages"]) for v in data.values()))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "../cynthology", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
