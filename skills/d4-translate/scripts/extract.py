#!/usr/bin/env python3
"""
Extract clean English guide content + exact Blizzard official enUS->koKR glossary
from a Maxroll .webarchive, .html, .md, or .txt file for direct agent translation.
"""

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from core.glossary import get_glossary
from core.parser import load_webarchive_html, parse_maxroll_html
from scripts.build_glossary import build_glossary


def safe_slug(name: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9가-힣_-]+", "_", name).strip("_")
    return s[:64] or "guide"


def main():
    parser = argparse.ArgumentParser(description="Extract D4 guide source & official glossary for agent translation")
    parser.add_argument("input", help="Input .webarchive, .html, .md, or .txt file")
    parser.add_argument("--out-dir", default="output", help="Directory to write extracted files")
    parser.add_argument("--refresh", action="store_true", help="Refresh official glossary from Maxroll CDN first")
    args = parser.parse_args()

    if args.refresh or not (ROOT / "data" / "glossary.json").exists():
        build_glossary(refresh=args.refresh)

    in_path = Path(args.input)
    if not in_path.exists():
        raise SystemExit(f"Input file not found: {in_path}")

    g = get_glossary()
    suffix = in_path.suffix.lower()
    url = ""
    title = in_path.stem
    id_terms = {}

    if suffix == ".webarchive":
        url, html_str = load_webarchive_html(in_path.read_bytes())
        doc = parse_maxroll_html(html_str, g, url=url)
        title = doc.title
        url = doc.url
        md_text = doc.markdown_text
        id_terms = doc.id_terms
    elif suffix in (".html", ".htm"):
        doc = parse_maxroll_html(in_path.read_text(encoding="utf-8", errors="replace"), g)
        title = doc.title
        md_text = doc.markdown_text
        id_terms = doc.id_terms
    else:
        md_text = in_path.read_text(encoding="utf-8")

    md_text = g.preprocess_text(md_text)
    all_terms = g.extract_terms(md_text, extra_id_terms=id_terms)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    slug = safe_slug(in_path.stem)

    src_path = out_dir / f"{slug}_source.md"
    gloss_path = out_dir / f"{slug}_glossary.md"

    src_header = f"<!-- TITLE: {title} -->\n<!-- URL: {url} -->\n\n"
    src_path.write_text(src_header + md_text + "\n", encoding="utf-8")

    # Group glossary by category for crystal-clear agent reading
    by_cat = {}
    for en_t, info in all_terms.items():
        cat = info.get("cat", "other")
        by_cat.setdefault(cat, []).append((en_t, info["ko"]))

    gloss_lines = [
        f"# 공식 블리자드 enUS ↔ koKR 용어 매핑표 ({len(all_terms)}개)",
        f"- 문서 제목: {title}",
        f"- 원본 URL: {url or '(없음)'}",
        f"- 사전 버전: {g.meta.get('version', 'unknown')}",
        "",
    ]
    cat_order = [
        "skill_mod", "skill", "aspect", "unique", "rune", "set",
        "glyph", "paragon_board", "paragon_node", "mercenary",
        "class", "difficulty", "activity", "system", "temper", "keyword",
    ]
    ordered_cats = [c for c in cat_order if c in by_cat] + [c for c in by_cat if c not in cat_order]
    for cat in ordered_cats:
        gloss_lines.append(f"## {cat} ({len(by_cat[cat])})")
        for en_t, ko_t in sorted(by_cat[cat]):
            gloss_lines.append(f"- `{en_t}` → **{ko_t}**")
        gloss_lines.append("")

    gloss_path.write_text("\n".join(gloss_lines), encoding="utf-8")

    print(f"✅ Extracted: {title}")
    print(f"   URL: {url or '(none)'}")
    print(f"   Source MD:   {src_path} ({len(md_text)} chars)")
    print(f"   Glossary MD: {gloss_path} ({len(all_terms)} official terms, {len(id_terms)} exact data-d4-id)")


if __name__ == "__main__":
    main()
