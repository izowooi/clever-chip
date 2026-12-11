#!/usr/bin/env python3
"""
Render a translated Diablo IV Markdown guide into a clean, self-contained dark-theme HTML file
ready for uploading to pagekeep.pages.dev or reading directly in any browser.
"""

import argparse
import html
import re
from pathlib import Path


def md_to_html(md_text: str) -> str:
    """Clean Markdown -> HTML converter supporting headings, tables, blockquotes, lists, bold, code, links."""
    lines = md_text.splitlines()
    out = []
    in_ul = False
    in_ol = False
    in_table = False
    table_header_done = False

    def inline_fmt(s: str) -> str:
        s = html.escape(s)
        s = s.replace("&lt;br&gt;", "<br />").replace("&lt;br/&gt;", "<br />").replace("&lt;br /&gt;", "<br />")
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
        s = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>', s)
        return s

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    def close_table():
        nonlocal in_table, table_header_done
        if in_table:
            out.append("</tbody></table></div>")
            in_table = False
            table_header_done = False

    for raw_line in lines:
        line = raw_line.rstrip()
        stripped = line.strip()

        if not stripped:
            close_lists()
            close_table()
            continue

        # Horizontal rule
        if re.match(r"^-{3,}$", stripped):
            close_lists()
            close_table()
            out.append("<hr />")
            continue

        # Table row
        if stripped.startswith("|") and stripped.endswith("|"):
            close_lists()
            cells = [c.strip() for c in stripped[1:-1].split("|")]
            # Separator row like |---|---|
            if all(re.match(r"^:?-{2,}:?$", c) for c in cells):
                continue
            if not in_table:
                in_table = True
                table_header_done = True
                out.append('<div class="table-wrap"><table><thead><tr>')
                for c in cells:
                    out.append(f"<th>{inline_fmt(c)}</th>")
                out.append("</tr></thead><tbody>")
            else:
                out.append("<tr>")
                for c in cells:
                    out.append(f"<td>{inline_fmt(c)}</td>")
                out.append("</tr>")
            continue
        else:
            close_table()

        # Headings
        m = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if m:
            close_lists()
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>{inline_fmt(m.group(2))}</h{lvl}>")
            continue

        # Blockquote
        if stripped.startswith("> "):
            close_lists()
            out.append(f"<blockquote>{inline_fmt(stripped[2:])}</blockquote>")
            continue

        # Unordered list
        if re.match(r"^[-*]\s+", stripped):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            item_txt = re.sub(r"^[-*]\s+", "", stripped)
            out.append(f"<li>{inline_fmt(item_txt)}</li>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            item_txt = re.sub(r"^\d+\.\s+", "", stripped)
            out.append(f"<li>{inline_fmt(item_txt)}</li>")
            continue

        close_lists()
        out.append(f"<p>{inline_fmt(stripped)}</p>")

    close_lists()
    close_table()
    return "\n".join(out)


def render_page(title: str, source_url: str, body_html: str) -> str:
    esc_title = html.escape(title)
    src_block = (
        f'<div class="meta">원본 공략: <a href="{html.escape(source_url)}" target="_blank" rel="noopener noreferrer">{html.escape(source_url)}</a> · 블리자드 공식 한글 용어 적용</div>'
        if source_url
        else '<div class="meta">블리자드 공식 한글 용어 적용 (D4-KR)</div>'
    )
    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc_title}</title>
  <style>
    :root {{
      --bg: #110d10;
      --surface: #1a1417;
      --border: #33252a;
      --gold: #e8be6b;
      --gold-soft: #f5d896;
      --crimson: #a81c1c;
      --text: #efe8dd;
      --muted: #a6998d;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: "Pretendard", "Apple SD Gothic Neo", "Malgun Gothic", -apple-system, sans-serif;
      line-height: 1.78;
      font-size: 16px;
    }}
    .wrap {{
      max-width: 880px;
      margin: 0 auto;
      padding: 36px 24px 72px;
    }}
    .meta {{
      font-size: 13px;
      color: var(--muted);
      padding: 10px 14px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      margin-bottom: 28px;
      word-break: break-all;
    }}
    .meta a {{ color: var(--gold); text-decoration: none; }}
    .meta a:hover {{ text-decoration: underline; }}
    h1 {{
      color: var(--gold);
      font-size: 28px;
      line-height: 1.3;
      margin: 0 0 14px;
      padding-bottom: 12px;
      border-bottom: 2px solid var(--crimson);
    }}
    h2 {{
      color: var(--gold);
      font-size: 21px;
      margin: 36px 0 12px;
      padding-left: 12px;
      border-left: 4px solid var(--crimson);
    }}
    h3 {{
      color: var(--gold-soft);
      font-size: 17.5px;
      margin: 24px 0 8px;
    }}
    h4 {{
      color: #d8cbbd;
      font-size: 15.5px;
      margin: 18px 0 6px;
    }}
    p {{ margin: 10px 0; }}
    strong {{ color: var(--gold-soft); font-weight: 600; }}
    code {{
      background: #241b1f;
      border: 1px solid #3c2c32;
      padding: 1px 6px;
      border-radius: 5px;
      font-size: 0.9em;
      color: #f3d28e;
    }}
    blockquote {{
      margin: 16px 0;
      padding: 12px 16px;
      background: var(--surface);
      border-left: 3px solid var(--gold);
      border-radius: 0 8px 8px 0;
      color: #d8cec2;
    }}
    ul, ol {{ padding-left: 22px; margin: 10px 0; }}
    li {{ margin: 6px 0; }}
    hr {{ border: none; border-top: 1px solid var(--border); margin: 28px 0; }}
    .table-wrap {{ overflow-x: auto; margin: 16px 0; }}
    table {{
      width: 100%;
      border-collapse: collapse;
      background: var(--surface);
      border-radius: 8px;
      overflow: hidden;
      font-size: 14.5px;
    }}
    th, td {{
      padding: 10px 14px;
      border-bottom: 1px solid var(--border);
      text-align: left;
    }}
    th {{
      background: #241a1e;
      color: var(--gold);
      font-weight: 600;
    }}
    a {{ color: var(--gold); }}
  </style>
</head>
<body>
  <article class="wrap">
    {src_block}
    {body_html}
  </article>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description="Render translated D4 Markdown into standalone dark HTML")
    parser.add_argument("input", help="Translated Markdown file")
    parser.add_argument("-o", "--output", required=True, help="Output HTML file")
    parser.add_argument("--title", default="디아블로 4 공략 번역", help="HTML page title")
    parser.add_argument("--source-url", default="", help="Original guide URL")
    args = parser.parse_args()

    md_text = Path(args.input).read_text(encoding="utf-8")
    body_html = md_to_html(md_text)
    full_html = render_page(args.title, args.source_url, body_html)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(full_html, encoding="utf-8")
    print(f"✅ Rendered HTML: {out_path} ({len(full_html):,} bytes)")


if __name__ == "__main__":
    main()
