#!/usr/bin/env python3
"""Generate diagram PNG images for the project report using Edge headless screenshot."""
import os
import subprocess
import sys

OUTPUT_DIR = r"d:\大学学习\vscode\AI+团建\report_images"
EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def generate_diagram(name, html_content, width=1200, height=900):
    """Generate HTML and use Edge to take a screenshot."""
    html_path = os.path.join(OUTPUT_DIR, f"{name}.html")
    png_path = os.path.join(OUTPUT_DIR, f"{name}.png")

    full_html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ background: #fff; display: flex; justify-content: center; align-items: flex-start; }}
</style>
</head><body>
{html_content}
</body></html>"""

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(full_html)

    file_url = f"file:///{html_path}"

    cmd = [
        EDGE_PATH, "--headless", "--disable-gpu",
        f"--window-size={width},{height}",
        f"--screenshot={png_path}",
        f"--virtual-time-budget=3000",
        file_url
    ]

    print(f"  Rendering {name}...", end=" ", flush=True)
    # Use Popen instead of run to avoid encoding issues
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    try:
        proc.wait(timeout=20)
    except subprocess.TimeoutExpired:
        proc.kill()
        print("TIMEOUT")
        return None

    if os.path.exists(png_path) and os.path.getsize(png_path) > 1000:
        size_kb = os.path.getsize(png_path) / 1024
        print(f"OK ({size_kb:.0f} KB)")
        return png_path
    else:
        print(f"FAILED (file missing or too small)")
        return None


# ===== All diagram definitions (using ASCII-safe inline styles) =====

diagram1 = """
<div style="width:1100px;padding:24px;font-family:sans-serif;background:#fff;">
  <div style="text-align:center;font-size:20px;font-weight:700;color:#1a1a1a;margin-bottom:20px;">System Architecture - AI Tuanwei Platform</div>
  <div style="border:2px solid #e60012;border-radius:10px;padding:14px;margin-bottom:6px;background:#fff5f5;text-align:center;">
    <div style="font-weight:700;color:#e60012;font-size:13px;margin-bottom:8px;">User Layer</div>
    <span style="display:inline-block;background:#fff;border:1px solid #ffccc7;padding:5px 16px;border-radius:6px;margin:0 5px;font-size:12px;">Web Browser</span>
    <span style="display:inline-block;background:#fff;border:1px solid #ffccc7;padding:5px 16px;border-radius:6px;margin:0 5px;font-size:12px;">WeWork Browser</span>
    <span style="display:inline-block;background:#fff;border:1px solid #ffccc7;padding:5px 16px;border-radius:6px;margin:0 5px;font-size:12px;">Mobile</span>
  </div>
  <div style="text-align:center;color:#ccc;font-size:16px;">|</div>
  <div style="border:2px solid #1890ff;border-radius:10px;padding:14px;margin-bottom:6px;background:#f0f7ff;text-align:center;">
    <div style="font-weight:700;color:#1890ff;font-size:13px;margin-bottom:6px;">Presentation Layer (Frontend)</div>
    <div style="background:#e6f7ff;border:1px solid #91d5ff;border-radius:6px;padding:8px 20px;display:inline-block;">
      <span style="font-weight:700;color:#0050b3;font-size:13px;">React 18 + TypeScript + Ant Design 5.x</span>
    </div>
    <div style="color:#888;font-size:11px;margin-top:4px;">16 Modules / Responsive / WeWork OAuth</div>
  </div>
  <div style="text-align:center;color:#ccc;font-size:14px;">| RESTful API</div>
  <div style="border:2px solid #52c41a;border-radius:10px;padding:14px;margin-bottom:6px;background:#f6ffed;text-align:center;">
    <div style="font-weight:700;color:#52c41a;font-size:13px;margin-bottom:8px;">Business Layer (Backend) - Python FastAPI</div>
    <div style="display:flex;gap:6px;justify-content:center;flex-wrap:wrap;">
      <span style="background:#fff;border:1px solid #b7eb8f;padding:4px 12px;border-radius:5px;font-size:11px;">Members</span>
      <span style="background:#fff;border:1px solid #b7eb8f;padding:4px 12px;border-radius:5px;font-size:11px;">Meetings</span>
      <span style="background:#e60012;color:#fff;padding:4px 12px;border-radius:5px;font-size:11px;font-weight:700;">AI Service</span>
      <span style="background:#fff;border:1px solid #b7eb8f;padding:4px 12px;border-radius:5px;font-size:11px;">Messages</span>
      <span style="background:#fff;border:1px solid #b7eb8f;padding:4px 12px;border-radius:5px;font-size:11px;">Learning</span>
      <span style="background:#fff;border:1px solid #b7eb8f;padding:4px 12px;border-radius:5px;font-size:11px;">Analytics</span>
      <span style="background:#fff;border:1px solid #b7eb8f;padding:4px 12px;border-radius:5px;font-size:11px;">Templates</span>
    </div>
  </div>
  <div style="text-align:center;color:#ccc;font-size:16px;">|</div>
  <div style="border:2px solid #722ed1;border-radius:10px;padding:14px;margin-bottom:6px;background:#f9f0ff;text-align:center;">
    <div style="font-weight:700;color:#722ed1;font-size:13px;margin-bottom:6px;">Data Layer</div>
    <span style="display:inline-block;background:#fff;border:1px solid #d3adf7;padding:4px 12px;border-radius:5px;margin:0 3px;font-size:11px;">MySQL (14 tables)</span>
    <span style="display:inline-block;background:#fff;border:1px solid #d3adf7;padding:4px 12px;border-radius:5px;margin:0 3px;font-size:11px;">Redis (Cache)</span>
    <span style="display:inline-block;background:#fff;border:1px solid #d3adf7;padding:4px 12px;border-radius:5px;margin:0 3px;font-size:11px;">File Storage</span>
    <span style="display:inline-block;background:#fff;border:1px solid #d3adf7;padding:4px 12px;border-radius:5px;margin:0 3px;font-size:11px;">Dify AI</span>
  </div>
  <div style="text-align:center;color:#ccc;font-size:16px;">|</div>
  <div style="border:2px solid #fa8c16;border-radius:10px;padding:12px;background:#fff7e6;text-align:center;">
    <div style="font-weight:700;color:#fa8c16;font-size:13px;margin-bottom:6px;">Integration Layer</div>
    <span style="display:inline-block;background:#fff;border:1px solid #ffd591;padding:4px 12px;border-radius:5px;margin:0 3px;font-size:11px;">WeWork API</span>
    <span style="display:inline-block;background:#fff;border:1px solid #ffd591;padding:4px 12px;border-radius:5px;margin:0 3px;font-size:11px;">OAuth Login</span>
    <span style="display:inline-block;background:#fff;border:1px solid #ffd591;padding:4px 12px;border-radius:5px;margin:0 3px;font-size:11px;">Bot Webhook</span>
  </div>
  <div style="margin-top:10px;text-align:center;font-size:11px;color:#999;">
    Microservices Architecture | Horizontally Scalable | Docker Deployment
  </div>
</div>
"""

diagram2 = """
<div style="width:1100px;padding:24px;font-family:sans-serif;background:#fff;">
  <div style="text-align:center;font-size:20px;font-weight:700;color:#1a1a1a;margin-bottom:16px;">AI Capability Architecture</div>
  <div style="border:2px solid #e60012;border-radius:10px;padding:16px;margin-bottom:8px;background:#fff5f5;text-align:center;">
    <div style="font-size:18px;font-weight:700;color:#c62828;margin-bottom:8px;">DeepSeek LLM</div>
    <div style="display:flex;gap:20px;justify-content:center;font-size:12px;color:#555;">
      <span>Chinese Language Superior</span>
      <span>Cost: 1/20 of GPT-4</span>
      <span>1M Token Context</span>
    </div>
  </div>
  <div style="text-align:center;color:#ccc;font-size:14px;">|</div>
  <div style="border:2px solid #1565c0;border-radius:10px;padding:16px;margin-bottom:8px;background:#e3f2fd;text-align:center;">
    <div style="font-size:16px;font-weight:700;color:#1565c0;margin-bottom:8px;">Dify AI Platform</div>
    <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;">
      <span style="background:#fff;border:1px solid #90caf9;padding:4px 14px;border-radius:5px;font-size:12px;">Knowledge Base</span>
      <span style="background:#fff;border:1px solid #90caf9;padding:4px 14px;border-radius:5px;font-size:12px;">RAG Retrieval</span>
      <span style="background:#fff;border:1px solid #90caf9;padding:4px 14px;border-radius:5px;font-size:12px;">Prompt Templates</span>
      <span style="background:#fff;border:1px solid #90caf9;padding:4px 14px;border-radius:5px;font-size:12px;">Log Tracing</span>
    </div>
  </div>
  <div style="display:flex;gap:10px;margin-bottom:8px;">
    <div style="flex:1;border:2px solid #2e7d32;border-radius:10px;padding:14px;background:#e8f5e9;">
      <div style="font-weight:700;color:#2e7d32;font-size:14px;margin-bottom:8px;text-align:center;">Prompt Engine</div>
      <div style="font-size:12px;color:#444;line-height:2;">
        News Draft<br>Activity Plan<br>Meeting Minutes<br>Work Summary<br>SVG PPT
      </div>
    </div>
    <div style="flex:1;border:2px solid #6a1b9a;border-radius:10px;padding:14px;background:#f3e5f5;">
      <div style="font-weight:700;color:#6a1b9a;font-size:14px;margin-bottom:8px;text-align:center;">Knowledge Base (RAG)</div>
      <div style="font-size:12px;color:#444;line-height:2;">
        League Materials<br>Policy Documents<br>Study Resources<br>Charter & Rules<br>Activity Cases
      </div>
    </div>
  </div>
  <div style="border:2px solid #e65100;border-radius:10px;padding:14px;background:#fff3e0;text-align:center;">
    <div style="font-size:14px;font-weight:700;color:#e65100;margin-bottom:8px;">Layout Templates - 23 Professional Designs</div>
    <div style="display:flex;gap:6px;justify-content:center;flex-wrap:wrap;">
      <span style="background:#e60012;color:#fff;padding:3px 10px;border-radius:4px;font-size:11px;">Government (5)</span>
      <span style="background:#1565c0;color:#fff;padding:3px 10px;border-radius:4px;font-size:11px;">Academic (4)</span>
      <span style="background:#00695c;color:#fff;padding:3px 10px;border-radius:4px;font-size:11px;">Tech (4)</span>
      <span style="background:#37474f;color:#fff;padding:3px 10px;border-radius:4px;font-size:11px;">Business (4)</span>
      <span style="background:#4a148c;color:#fff;padding:3px 10px;border-radius:4px;font-size:11px;">Professional (3)</span>
      <span style="background:#e65100;color:#fff;padding:3px 10px;border-radius:4px;font-size:11px;">Special (3)</span>
    </div>
    <div style="color:#888;font-size:11px;margin-top:6px;">Design specs injected into prompts - AI strictly follows color/font/layout</div>
  </div>
</div>
"""

diagram3 = """
<div style="width:1100px;padding:24px;font-family:sans-serif;background:#fff;">
  <div style="text-align:center;font-size:20px;font-weight:700;color:#1a1a1a;margin-bottom:20px;">AI Agent PPT Generation - Core Flow</div>
  <div style="display:flex;flex-direction:column;align-items:center;gap:6px;">
    <div style="border:2px solid #e60012;border-radius:10px;padding:12px 30px;background:#fff5f5;text-align:center;width:60%;">
      <div style="font-weight:700;color:#c62828;font-size:14px;">User Input</div>
      <div style="color:#555;font-size:13px;">Theme + Requirements + Page Count</div>
    </div>
    <div style="color:#ccc;font-size:14px;">|</div>
    <div style="display:flex;gap:12px;width:90%;justify-content:center;">
      <div style="flex:1;border:2px solid #1565c0;border-radius:8px;padding:10px;background:#e3f2fd;text-align:center;">
        <div style="font-weight:700;color:#1565c0;font-size:12px;">Choose Template</div>
        <div style="color:#555;font-size:11px;">23 styles / 6 categories</div>
      </div>
      <div style="flex:1;border:2px solid #1565c0;border-radius:8px;padding:10px;background:#e3f2fd;text-align:center;">
        <div style="font-weight:700;color:#1565c0;font-size:12px;">Add School Logo</div>
        <div style="color:#555;font-size:11px;">Auto transparent bg</div>
      </div>
      <div style="flex:1;border:2px solid #1565c0;border-radius:8px;padding:10px;background:#e3f2fd;text-align:center;">
        <div style="font-weight:700;color:#1565c0;font-size:12px;">Knowledge Base</div>
        <div style="color:#555;font-size:11px;">Upload -> Learn -> Generate</div>
      </div>
    </div>
    <div style="color:#ccc;font-size:14px;">|</div>
    <div style="border:2px solid #2e7d32;border-radius:10px;padding:16px 24px;background:#e8f5e9;width:95%;">
      <div style="font-weight:700;color:#2e7d32;font-size:14px;text-align:center;margin-bottom:8px;">AI Direct Generation (Skip Outline, One-Step)</div>
      <div style="font-size:12px;color:#333;line-height:1.9;">
        1. Template design spec injected into prompt (colors/fonts/layout)<br>
        2. DeepSeek + Dify generates SVG pages (5-10 pages)<br>
        3. SVG post-processing (icons/path optimization/validation)<br>
        4. python-pptx builds editable PPTX file<br>
        5. Optional: Logo overlay (top-right, 150px)
      </div>
    </div>
    <div style="color:#ccc;font-size:14px;">|</div>
    <div style="border:2px solid #6a1b9a;border-radius:10px;padding:12px 30px;background:#f3e5f5;text-align:center;width:70%;">
      <div style="font-size:18px;font-weight:700;color:#6a1b9a;margin-bottom:4px;">Downloadable PPTX</div>
      <div style="color:#555;font-size:12px;">Standard .pptx | Editable in Office/WPS | Full content preserved</div>
    </div>
    <div style="display:flex;gap:24px;margin-top:10px;font-size:12px;color:#888;">
      <span>Gen Time: 60-120s</span>
      <span>Templates: 23 sets</span>
      <span>Direct Editing</span>
      <span>Logo Support</span>
    </div>
  </div>
</div>
"""

diagram4 = """
<div style="width:1100px;padding:24px;font-family:sans-serif;background:#fff;">
  <div style="text-align:center;font-size:20px;font-weight:700;color:#1a1a1a;margin-bottom:20px;">Knowledge Base Flow - Upload / Learn / Generate</div>
  <div style="border:2px dashed #1565c0;border-radius:10px;padding:12px 20px;margin-bottom:6px;background:#e3f2fd;text-align:center;width:65%;margin:0 auto 6px;">
    <div style="font-weight:700;color:#1565c0;font-size:13px;">Upload Materials (PDF / Word / TXT)</div>
    <div style="color:#666;font-size:11px;">Activity plans, work summaries, policy documents, charter</div>
  </div>
  <div style="text-align:center;color:#ccc;font-size:14px;">|</div>
  <div style="border:2px solid #2e7d32;border-radius:10px;padding:12px;margin-bottom:6px;background:#e8f5e9;text-align:center;width:65%;margin:0 auto 6px;">
    <div style="font-weight:700;color:#2e7d32;font-size:13px;">AI Auto Processing</div>
    <div style="color:#555;font-size:12px;">Text Extraction -> AI Summary -> Tag Classification -> Store to KB</div>
  </div>
  <div style="text-align:center;color:#ccc;font-size:14px;">|</div>
  <div style="border:2px solid #6a1b9a;border-radius:10px;padding:12px;margin-bottom:6px;background:#f3e5f5;text-align:center;width:75%;margin:0 auto 6px;">
    <div style="font-weight:700;color:#6a1b9a;font-size:13px;">Dify RAG Retrieval-Augmented Generation</div>
    <div style="color:#555;font-size:12px;">Query -> Vector Search -> Context Injection -> Accurate Response</div>
  </div>
  <div style="text-align:center;color:#ccc;font-size:14px;">|</div>
  <div style="display:flex;gap:10px;width:90%;margin:0 auto;">
    <div style="flex:1;border:2px solid #c62828;border-radius:8px;padding:12px;background:#ffebee;text-align:center;">
      <div style="font-weight:700;color:#c62828;font-size:12px;">Q&A</div>
      <div style="color:#555;font-size:11px;">Knowledge-based answers</div>
    </div>
    <div style="flex:1;border:2px solid #c62828;border-radius:8px;padding:12px;background:#ffebee;text-align:center;">
      <div style="font-weight:700;color:#c62828;font-size:12px;">Doc Generation</div>
      <div style="color:#555;font-size:11px;">5 document types</div>
    </div>
    <div style="flex:1;border:2px solid #c62828;border-radius:8px;padding:12px;background:#fff5f5;text-align:center;border-width:3px;">
      <div style="font-weight:700;color:#c62828;font-size:13px;">PPT Generation</div>
      <div style="color:#555;font-size:11px;">KB + Template + Logo</div>
    </div>
    <div style="flex:1;border:2px solid #c62828;border-radius:8px;padding:12px;background:#ffebee;text-align:center;">
      <div style="font-weight:700;color:#c62828;font-size:12px;">Daily Learning</div>
      <div style="color:#555;font-size:11px;">Auto content generation</div>
    </div>
  </div>
  <div style="margin-top:14px;border-top:2px solid #e0e0e0;padding-top:10px;text-align:center;">
    <div style="font-size:13px;color:#c62828;font-weight:700;">Digital Knowledge Inheritance - Experience Preserved Beyond Transitions</div>
  </div>
</div>
"""

diagram5 = """
<div style="width:1150px;padding:24px;font-family:sans-serif;background:#fff;">
  <div style="text-align:center;font-size:18px;font-weight:700;color:#1a1a1a;margin-bottom:16px;">User Journey Map - Theme Day Activity Planning</div>
  <table style="width:100%;border-collapse:collapse;font-size:11px;">
    <tr>
      <th style="background:#c62828;color:#fff;padding:8px;border:1px solid #c62828;width:8%;">Stage</th>
      <th style="background:#c62828;color:#fff;padding:8px;border:1px solid #c62828;width:15%;">Task Received</th>
      <th style="background:#c62828;color:#fff;padding:8px;border:1px solid #c62828;width:15%;">Plan Writing</th>
      <th style="background:#c62828;color:#fff;padding:8px;border:1px solid #c62828;width:15%;">Notification</th>
      <th style="background:#c62828;color:#fff;padding:8px;border:1px solid #c62828;width:15%;">Execution</th>
      <th style="background:#c62828;color:#fff;padding:8px;border:1px solid #c62828;width:15%;">Summary</th>
      <th style="background:#c62828;color:#fff;padding:8px;border:1px solid #c62828;width:15%;">Archive</th>
    </tr>
    <tr style="background:#fff5f5;">
      <td style="font-weight:700;padding:6px;border:1px solid #ddd;text-align:center;">Behavior</td>
      <td style="padding:6px;border:1px solid #ddd;font-size:11px;">Receive notice</td>
      <td style="padding:6px;border:1px solid #ddd;font-size:11px;">Search & write plan</td>
      <td style="padding:6px;border:1px solid #ddd;font-size:11px;">WeChat group notice</td>
      <td style="padding:6px;border:1px solid #ddd;font-size:11px;">Organize & photos</td>
      <td style="padding:6px;border:1px solid #ddd;font-size:11px;">Write news report</td>
      <td style="padding:6px;border:1px solid #ddd;font-size:11px;">Fill forms</td>
    </tr>
    <tr>
      <td style="font-weight:700;padding:6px;border:1px solid #ddd;text-align:center;">Pain</td>
      <td style="padding:6px;border:1px solid #ddd;font-size:11px;">Tight deadline</td>
      <td style="padding:6px;border:1px solid #ddd;font-size:11px;">No references</td>
      <td style="padding:6px;border:1px solid #ddd;font-size:11px;">Messy responses</td>
      <td style="padding:6px;border:1px solid #ddd;font-size:11px;">Sign-in friction</td>
      <td style="padding:6px;border:1px solid #ddd;font-size:11px;">Writing difficulty</td>
      <td style="padding:6px;border:1px solid #ddd;font-size:11px;">Duplicate data entry</td>
    </tr>
    <tr>
      <td style="font-weight:700;padding:8px;border:1px solid #ddd;text-align:center;color:#c62828;">AI Solution</td>
      <td style="padding:8px;border:1px solid #ddd;background:#e8f5e9;color:#2e7d32;font-weight:700;font-size:11px;">Auto generate plan</td>
      <td style="padding:8px;border:1px solid #ddd;background:#e8f5e9;color:#2e7d32;font-weight:700;font-size:11px;">AI-assisted writing</td>
      <td style="padding:8px;border:1px solid #ddd;background:#e8f5e9;color:#2e7d32;font-weight:700;font-size:11px;">Auto notify + signup</td>
      <td style="padding:8px;border:1px solid #ddd;background:#e8f5e9;color:#2e7d32;font-weight:700;font-size:11px;">QR check-in</td>
      <td style="padding:8px;border:1px solid #ddd;background:#e8f5e9;color:#2e7d32;font-weight:700;font-size:11px;">AI news + photos</td>
      <td style="padding:8px;border:1px solid #ddd;background:#e8f5e9;color:#2e7d32;font-weight:700;font-size:11px;">One-click archive</td>
    </tr>
  </table>
  <div style="margin-top:8px;font-size:11px;color:#888;text-align:center;">
    AI covers all 6 stages | Traditional: 4-6 hours | AI mode: 20-30 minutes | 10x+ efficiency gain
  </div>
</div>
"""

diagram6 = """
<div style="width:1000px;padding:24px;font-family:sans-serif;background:#fff;">
  <div style="text-align:center;font-size:20px;font-weight:700;color:#1a1a1a;margin-bottom:16px;">Efficiency Comparison - Traditional vs AI Mode</div>
  <table style="width:100%;border-collapse:collapse;font-size:13px;">
    <tr>
      <th style="background:#c62828;color:#fff;padding:10px 12px;border:1px solid #c62828;text-align:left;width:28%;">Metric</th>
      <th style="background:#c62828;color:#fff;padding:10px 12px;border:1px solid #c62828;text-align:center;width:28%;">Traditional</th>
      <th style="background:#c62828;color:#fff;padding:10px 12px;border:1px solid #c62828;text-align:center;width:28%;">AI Mode</th>
      <th style="background:#c62828;color:#fff;padding:10px 12px;border:1px solid #c62828;text-align:center;width:16%;">Improvement</th>
    </tr>
    <tr>
      <td style="padding:10px 12px;border:1px solid #ddd;"><b>News Report Writing</b></td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;">30 min</td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;color:#2e7d32;font-weight:700;">10 sec</td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;color:#c62828;font-weight:700;font-size:18px;">180x</td>
    </tr>
    <tr style="background:#fafafa;">
      <td style="padding:10px 12px;border:1px solid #ddd;"><b>Activity Plan Writing</b></td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;">2 hours</td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;color:#2e7d32;font-weight:700;">10 min</td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;color:#c62828;font-weight:700;font-size:18px;">12x</td>
    </tr>
    <tr>
      <td style="padding:10px 12px;border:1px solid #ddd;"><b>Meeting Minutes</b></td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;">30 min</td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;color:#2e7d32;font-weight:700;">Instant</td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;color:#c62828;font-weight:700;">Infinite</td>
    </tr>
    <tr style="background:#fafafa;">
      <td style="padding:10px 12px;border:1px solid #ddd;"><b>Notification Reach Rate</b></td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;">~60% (WeChat group)</td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;color:#2e7d32;font-weight:700;">95%+ (WeWork)</td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;color:#c62828;font-weight:700;font-size:18px;">1.6x</td>
    </tr>
    <tr>
      <td style="padding:10px 12px;border:1px solid #ddd;"><b>Knowledge Transfer</b></td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;">Verbal handover</td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;color:#2e7d32;font-weight:700;">KB preserved</td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;color:#c62828;font-weight:700;">Sustainable</td>
    </tr>
    <tr style="background:#fafafa;">
      <td style="padding:10px 12px;border:1px solid #ddd;"><b>Record Keeping</b></td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;">Scattered files</td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;color:#2e7d32;font-weight:700;">AI organized</td>
      <td style="padding:10px 12px;border:1px solid #ddd;text-align:center;color:#c62828;font-weight:700;">Systematic</td>
    </tr>
  </table>
  <div style="margin-top:12px;text-align:center;font-size:12px;color:#888;">
    Daily savings: 2-3 hours per secretary | Annual savings: 500+ hours per branch
  </div>
</div>
"""

diagrams = [
    ("system_architecture", diagram1, 1100, 700),
    ("ai_architecture", diagram2, 1100, 650),
    ("ppt_generation_flow", diagram3, 1100, 650),
    ("knowledge_flow", diagram4, 1100, 550),
    ("user_journey", diagram5, 1150, 400),
    ("benefits", diagram6, 1000, 600),
]


def main():
    print("=" * 50)
    print("Generating diagram images for project report")
    print("=" * 50)

    for name, html, w, h in diagrams:
        generate_diagram(name, html, w, h)

    print("-" * 50)
    print(f"All diagrams generated in: {OUTPUT_DIR}")
    print("Files:")
    for f in sorted(os.listdir(OUTPUT_DIR)):
        if f.endswith(".png"):
            fp = os.path.join(OUTPUT_DIR, f)
            size = os.path.getsize(fp) // 1024
            print(f"  {f}  ({size} KB)")


if __name__ == "__main__":
    main()