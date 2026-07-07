#!/usr/bin/env python3
"""Convert 项目阐述报告.md to HTML + PDF"""
import markdown
import os
import sys

MD_FILE = r"d:\大学学习\vscode\AI+团建\项目阐述报告.md"
HTML_FILE = r"d:\大学学习\vscode\AI+团建\项目阐述报告.html"
PDF_FILE = r"d:\大学学习\vscode\AI+团建\项目阐述报告.pdf"

CSS = """
@page {
  size: A4;
  margin: 2cm 2.5cm;
  @bottom-center {
    content: counter(page) " / " counter(pages);
    font-size: 10px;
    color: #888;
    font-family: 'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif;
  }
}

* { box-sizing: border-box; }

body {
  font-family: 'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', 'SimSun', sans-serif;
  font-size: 12pt;
  line-height: 1.8;
  color: #1a1a1a;
  max-width: 100%;
  padding: 0;
  margin: 0;
}

/* Cover page */
.cover-page {
  page-break-after: always;
  text-align: center;
  padding-top: 6cm;
}
.cover-page .project-name {
  font-size: 14pt;
  color: #e60012;
  letter-spacing: 4px;
  margin-bottom: 1cm;
}
.cover-page h1 {
  font-size: 28pt;
  font-weight: 700;
  color: #1a1a1a;
  margin-bottom: 0.5cm;
  line-height: 1.3;
}
.cover-page .subtitle {
  font-size: 16pt;
  color: #555;
  margin-bottom: 2cm;
}
.cover-page .meta {
  font-size: 12pt;
  color: #777;
  margin-top: 3cm;
}
.cover-page .divider-line {
  width: 80px;
  height: 3px;
  background: #e60012;
  margin: 1cm auto;
}

/* Headings */
h1 { font-size: 22pt; color: #1a1a1a; margin-top: 1.5cm; margin-bottom: 0.6cm; border-bottom: 2px solid #e60012; padding-bottom: 0.3cm; page-break-before: always; }
h1:first-of-type { page-break-before: avoid; }
h2 { font-size: 16pt; color: #333; margin-top: 1cm; margin-bottom: 0.4cm; border-left: 4px solid #e60012; padding-left: 0.4cm; }
h3 { font-size: 14pt; color: #444; margin-top: 0.8cm; margin-bottom: 0.3cm; }
h4 { font-size: 12pt; color: #555; margin-top: 0.6cm; margin-bottom: 0.2cm; }

p { margin: 0.3cm 0; text-indent: 2em; }
p:first-of-type { text-indent: 0; }

/* Tables */
table {
  width: 100%;
  border-collapse: collapse;
  margin: 0.5cm 0;
  font-size: 10.5pt;
  page-break-inside: avoid;
}
th {
  background: #f5f5f5;
  font-weight: 600;
  text-align: left;
  padding: 8px 10px;
  border: 1px solid #ddd;
}
td {
  padding: 7px 10px;
  border: 1px solid #ddd;
  vertical-align: top;
}
tr:nth-child(even) td { background: #fafafa; }

/* Code blocks */
pre, code {
  font-family: 'JetBrains Mono', 'Consolas', 'Courier New', monospace;
  font-size: 9.5pt;
}
pre {
  background: #f8f9fa;
  border: 1px solid #e9ecef;
  border-radius: 4px;
  padding: 12px 15px;
  overflow-x: auto;
  line-height: 1.5;
  margin: 0.4cm 0;
  page-break-inside: avoid;
  white-space: pre-wrap;
  word-break: break-all;
}
code {
  background: #f5f5f5;
  padding: 1px 4px;
  border-radius: 3px;
  color: #d63384;
}
pre code {
  background: none;
  padding: 0;
  color: inherit;
}

/* Blockquotes */
blockquote {
  border-left: 4px solid #e60012;
  margin: 0.5cm 0;
  padding: 10px 15px;
  background: #fff5f5;
  font-size: 12pt;
  color: #555;
}
blockquote p { text-indent: 0; margin: 0; }

/* Lists */
ul, ol { margin: 0.3cm 0; padding-left: 2em; }
li { margin: 0.15cm 0; }

/* Strong */
strong { font-weight: 700; color: #1a1a1a; }

/* Horizontal rules */
hr {
  border: none;
  border-top: 1px solid #ddd;
  margin: 1cm 0;
  page-break-after: avoid;
}

/* Print-specific */
@media print {
  body { font-size: 11pt; }
  h1 { page-break-before: always; }
  h1:first-of-type { page-break-before: avoid; }
  h2, h3, h4 { page-break-after: avoid; }
  table, pre, blockquote { page-break-inside: avoid; }
}

/* TOC-like section styling */
.section-marker {
  display: inline-block;
  background: #e60012;
  color: white;
  font-size: 10pt;
  padding: 2px 10px;
  border-radius: 3px;
  margin-right: 8px;
}
"""


def convert():
    with open(MD_FILE, "r", encoding="utf-8") as f:
        md_content = f.read()

    # Convert markdown to HTML with extensions
    html_body = markdown.markdown(
        md_content,
        extensions=[
            'markdown.extensions.tables',
            'markdown.extensions.fenced_code',
            'markdown.extensions.codehilite',
            'markdown.extensions.nl2br',
        ]
    )

    # Build full HTML
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>AI 团务管理平台 — 项目阐述报告</title>
<style>
{CSS}
</style>
</head>
<body>

{html_body}

</body>
</html>"""

    with open(HTML_FILE, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"HTML generated: {HTML_FILE}")

    # Convert to PDF via weasyprint
    try:
        from weasyprint import HTML
        HTML(string=html).write_pdf(PDF_FILE)
        print(f"PDF generated: {PDF_FILE}")
    except ImportError:
        print("weasyprint not installed. Please install: pip install weasyprint")
        print("You can open the HTML file in a browser and print to PDF manually.")


if __name__ == "__main__":
    convert()