"""
PDF Generator for QuantumVault WORKFLOW_EXPLANATION.md
Converts markdown with anchor tags, Mermaid sequence diagrams, KaTeX formulas,
tables, and code blocks into an executive-ready publication PDF.
"""

import os
import re
import sys
import subprocess
import time
import markdown_it

def generate_pdf():
    workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    md_path = os.path.join(workspace_dir, "Understanding", "WORKFLOW_EXPLANATION.md")
    html_path = os.path.join(workspace_dir, "Understanding", "WORKFLOW_EXPLANATION.html")
    pdf_path = os.path.join(workspace_dir, "Understanding", "WORKFLOW_EXPLANATION.pdf")

    print(f"Reading Markdown: {md_path}")
    with open(md_path, "r", encoding="utf-8") as f:
        md_text = f.read()

    # 1. Map of exact Table of Contents slug anchors to headings
    anchor_mappings = {
        "1. System Architecture & Component Roles": "1-system-architecture--component-roles",
        "2. End-to-End Encryption Workflow": "2-end-to-end-encryption-workflow",
        "Phase 1: Input Target Validation": "phase-1-input-target-validation",
        "Phase 2: Quantum Entropy & Key Generation": "phase-2-quantum-entropy--key-generation",
        "Phase 3: Quantum Nonce (IV) Generation": "phase-3-quantum-nonce-iv-generation",
        "Phase 4: AES-256-GCM AEAD Encryption": "phase-4-aes-256-gcm-aead-encryption",
        "Phase 5: Atomic Staging & `.qenc` Container Assembly": "phase-5-atomic-staging--qenc-container-assembly",
        "Phase 6: DoD 5220.22-M 3-Pass Secure Overwrite Shredding": "phase-6-dod-522022-m-3-pass-secure-overwrite-shredding",
        "Phase 7: Cryptographic Key Export (`_quantum_key.txt`)": "phase-7-cryptographic-key-export-_quantum_keytxt",
        "3. End-to-End Decryption Workflow": "3-end-to-end-decryption-workflow",
        "Phase 1: Encrypted File & Key Source Acquisition": "phase-1-encrypted-file--key-source-acquisition",
        "Phase 2: Key Ingestion, Extraction & Base64 Decoding": "phase-2-key-ingestion-extraction--base64-decoding",
        "Phase 3: Magic Header Validation (`QENCv1`)": "phase-3-magic-header-validation-qencv1",
        "Phase 4: Binary Stream Slicing (Nonce, Ciphertext, Tag)": "phase-4-binary-stream-slicing-nonce-ciphertext-tag",
        "Phase 5: AES-256-GCM AEAD Authentication & Decryption": "phase-5-aes-256-gcm-aead-authentication--decryption",
        "Phase 6: Plaintext Output Path Resolution & Write": "phase-6-plaintext-output-path-resolution--write",
        "Phase 7: Optional Secure Cleanup of `.qenc`": "phase-7-optional-secure-cleanup-of-qenc",
        "4. Binary Container Layout (`.qenc`) & Byte Specifications": "4-binary-container-layout-qenc--byte-specifications",
        "5. Key File Specification (`_quantum_key.txt`)": "5-key-file-specification-_quantum_keytxt",
        "6. Mathematical & Quantum Foundations": "6-mathematical--quantum-foundations",
        "Hadamard Superposition": "hadamard-superposition",
        "BB84 QKD Protocol, Sifting & QBER Calculation": "bb84-qkd-protocol-sifting--qber-calculation",
        "Galois/Counter Mode (GCM) GHASH Authentication Polynomial": "galoiscounter-mode-gcm-ghash-authentication-polynomial",
        "DoD 5220.22-M Overwrite Standard": "dod-522022-m-overwrite-standard",
        "7. Security Guarantees & Tamper Resistance": "7-security-guarantees--tamper-resistance",
        "8. Error Handling & Failure Modes Matrix": "8-error-handling--failure-modes-matrix",
        "9. Visual Sequence Diagrams": "9-visual-sequence-diagrams",
        "10. Code Mapping Reference Table": "10-code-mapping-reference-table",
    }

    # Extract and protect Mermaid diagrams before standard markdown parser
    mermaid_blocks = []
    def save_mermaid(match):
        idx = len(mermaid_blocks)
        content = match.group(1).strip()
        mermaid_blocks.append(content)
        return f"\n\n<!--MERMAID_BLOCK_{idx}-->\n\n"

    processed_md = re.sub(r'```mermaid\s*\n(.*?)\n```', save_mermaid, md_text, flags=re.DOTALL)

    # Protect MathJax / KaTeX blocks $$ ... $$ and $ ... $
    math_blocks = []
    def save_block_math(match):
        idx = len(math_blocks)
        math_blocks.append(match.group(0))
        return f"<!--MATH_BLOCK_{idx}-->"
    processed_md = re.sub(r'\$\$(.*?)\$\$', save_block_math, processed_md, flags=re.DOTALL)

    inline_math = []
    def save_inline_math(match):
        idx = len(inline_math)
        inline_math.append(match.group(0))
        return f"<!--INLINE_MATH_{idx}-->"
    processed_md = re.sub(r'(?<!\$)\$([^\$\n]+)\$(?!\$)', save_inline_math, processed_md)

    # Replace headings with explicit HTML anchors
    lines = processed_md.splitlines()
    new_lines = []
    for line in lines:
        h_match = re.match(r'^(#{1,4})\s+(.+)$', line)
        if h_match:
            hashes, raw_title = h_match.groups()
            clean_title = raw_title.strip()
            level = len(hashes)
            
            # Find matching anchor
            slug = None
            for key, val in anchor_mappings.items():
                if clean_title == key or key in clean_title:
                    slug = val
                    break
            
            if not slug:
                # Fallback slug generator
                slug = re.sub(r'[^a-zA-Z0-9\s-]', '', clean_title).strip().lower()
                slug = re.sub(r'[\s_]+', '-', slug)

            is_major = level == 2 and any(clean_title.startswith(f"{i}.") for i in range(1, 11))
            page_break_class = ' class="section-heading section-break"' if is_major else ' class="section-heading"'
            
            # Insert anchor and Back to TOC button before new major sections
            heading_html = f'<a id="{slug}"></a><a name="{slug}"></a><h{level} id="{slug}"{page_break_class}>{clean_title}</h{level}>'
            if is_major and slug != "1-system-architecture--component-roles":
                heading_html = f'<div class="back-link-wrapper"><a href="#table-of-contents" class="back-to-toc">↑ Return to Table of Contents</a></div>\n' + heading_html
            new_lines.append(heading_html)
        else:
            new_lines.append(line)

    processed_md = "\n".join(new_lines)

    # Add TOC anchor
    processed_md = processed_md.replace("## 📑 Table of Contents", '<a id="table-of-contents"></a><a name="table-of-contents"></a><h2>📑 Table of Contents</h2>')

    # Convert Markdown to HTML
    md_parser = markdown_it.MarkdownIt("commonmark").enable("table")
    rendered_body = md_parser.render(processed_md)

    # Restore Mermaid diagrams
    for idx, content in enumerate(mermaid_blocks):
        diagram_html = f'''
        <div class="mermaid-diagram-container">
            <pre class="mermaid">
{content}
            </pre>
        </div>
        '''
        rendered_body = rendered_body.replace(f"<!--MERMAID_BLOCK_{idx}-->", diagram_html)
        rendered_body = rendered_body.replace(f"&lt;!--MERMAID_BLOCK_{idx}--&gt;", diagram_html)

    # Restore Math blocks
    for idx, content in enumerate(math_blocks):
        rendered_body = rendered_body.replace(f"<!--MATH_BLOCK_{idx}-->", content)
        rendered_body = rendered_body.replace(f"&lt;!--MATH_BLOCK_{idx}--&gt;", content)
    for idx, content in enumerate(inline_math):
        rendered_body = rendered_body.replace(f"<!--INLINE_MATH_{idx}-->", content)
        rendered_body = rendered_body.replace(f"&lt;!--INLINE_MATH_{idx}--&gt;", content)

    # HTML Document Wrapper with high-end print styling
    html_doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>QuantumVault Technical Workflow: Encryption & Decryption</title>
  
  <!-- Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
  
  <!-- KaTeX for crisp math typesetting -->
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.css">
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.js"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/contrib/auto-render.min.js"
    onload="renderMathInElement(document.body, {{delimiters: [{{left: '$$', right: '$$', display: true}}, {{left: '$', right: '$', display: false}}]}});"></script>

  <!-- Mermaid for sequence diagrams -->
  <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
  <script>
    mermaid.initialize({{
      startOnLoad: true,
      theme: 'neutral',
      fontFamily: "'Inter', sans-serif",
      sequence: {{
        actorMargin: 40,
        boxMargin: 10,
        boxTextMargin: 5,
        noteMargin: 10,
        messageMargin: 30,
        useMaxWidth: true,
        mirrorActors: false
      }}
    }});
  </script>

  <style>
    @page {{
      size: A4 portrait;
      margin: 18mm 14mm 18mm 14mm;
      @bottom-right {{
        content: counter(page) " of " counter(pages);
        font-family: 'Inter', sans-serif;
        font-size: 8pt;
        color: #94a3b8;
      }}
      @top-right {{
        content: "QuantumVault Cryptographic Architecture";
        font-family: 'Inter', sans-serif;
        font-size: 8pt;
        color: #94a3b8;
      }}
    }}

    * {{
      box-sizing: border-box;
    }}

    body {{
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 9.5pt;
      line-height: 1.6;
      color: #1e293b;
      background: #ffffff;
      margin: 0;
      padding: 0;
      text-rendering: optimizeLegibility;
      -webkit-font-smoothing: antialiased;
    }}

    /* Title Cover Header */
    .doc-header {{
      border-bottom: 2px solid #0284c7;
      padding-bottom: 16px;
      margin-bottom: 24px;
    }}

    .badge-bar {{
      display: flex;
      gap: 8px;
      margin-bottom: 12px;
    }}

    .badge {{
      display: inline-block;
      font-size: 7.5pt;
      font-weight: 700;
      letter-spacing: 0.05em;
      text-transform: uppercase;
      padding: 3px 8px;
      border-radius: 4px;
      border: 1px solid currentColor;
    }}
    .badge-cyan {{ color: #0284c7; background: #f0f9ff; border-color: #bae6fd; }}
    .badge-purple {{ color: #7c3aed; background: #f5f3ff; border-color: #ddd6fe; }}
    .badge-emerald {{ color: #059669; background: #ecfdf5; border-color: #a7f3d0; }}

    h1 {{
      font-size: 20pt;
      font-weight: 800;
      color: #0f172a;
      margin: 0 0 8px 0;
      letter-spacing: -0.02em;
    }}

    h2 {{
      font-size: 13pt;
      font-weight: 700;
      color: #0f172a;
      border-bottom: 1.5px solid #e2e8f0;
      padding-bottom: 6px;
      margin-top: 26px;
      margin-bottom: 12px;
      page-break-after: avoid;
    }}

    h3 {{
      font-size: 10.5pt;
      font-weight: 700;
      color: #0284c7;
      margin-top: 18px;
      margin-bottom: 8px;
      page-break-after: avoid;
    }}

    p {{
      margin: 0 0 10px 0;
    }}

    /* Table of Contents */
    #table-of-contents + ul, ol {{
      background: #f8fafc;
      border: 1px solid #e2e8f0;
      border-radius: 8px;
      padding: 14px 20px 14px 36px;
      margin: 12px 0 24px 0;
      font-size: 9pt;
      line-height: 1.6;
    }}

    /* Anchor Links */
    a {{
      color: #0284c7;
      text-decoration: none;
      font-weight: 500;
    }}
    a:hover {{
      text-decoration: underline;
    }}

    .back-link-wrapper {{
      text-align: right;
      margin-bottom: -10px;
    }}

    .back-to-toc {{
      display: inline-block;
      font-size: 8pt;
      color: #64748b;
      background: #f1f5f9;
      padding: 2px 8px;
      border-radius: 4px;
      border: 1px solid #e2e8f0;
    }}

    /* Blockquotes */
    blockquote {{
      border-left: 4px solid #0284c7;
      background: #f0f9ff;
      padding: 10px 14px;
      margin: 14px 0;
      border-radius: 0 6px 6px 0;
      font-size: 9pt;
      color: #334155;
    }}

    /* Code & Pre */
    code {{
      font-family: 'JetBrains Mono', 'Consolas', monospace;
      font-size: 8.5pt;
      color: #0369a1;
      background: #f1f5f9;
      padding: 1px 5px;
      border-radius: 3px;
      border: 1px solid #e2e8f0;
    }}

    pre {{
      background: #0f172a;
      color: #f8fafc;
      border-radius: 8px;
      padding: 12px 16px;
      font-family: 'JetBrains Mono', 'Consolas', monospace;
      font-size: 8pt;
      line-height: 1.45;
      overflow-x: auto;
      margin: 12px 0;
      page-break-inside: avoid;
    }}

    pre code {{
      background: none;
      padding: 0;
      border: none;
      color: inherit;
    }}

    /* Tables */
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 16px 0;
      font-size: 8.5pt;
      page-break-inside: avoid;
    }}

    th {{
      background-color: #f1f5f9;
      color: #0f172a;
      font-weight: 700;
      text-align: left;
      padding: 7px 10px;
      border: 1px solid #cbd5e1;
    }}

    td {{
      padding: 6px 10px;
      border: 1px solid #e2e8f0;
      vertical-align: top;
    }}

    tr:nth-child(even) td {{
      background-color: #f8fafc;
    }}

    /* Mermaid Container */
    .mermaid-diagram-container {{
      background: #f8fafc;
      border: 1px solid #e2e8f0;
      border-radius: 8px;
      padding: 16px;
      margin: 16px 0;
      text-align: center;
      page-break-inside: avoid;
    }}

    .mermaid {{
      font-family: 'Inter', sans-serif !important;
      display: inline-block;
    }}

    /* Page Breaks for Print */
    @media print {{
      .section-break {{
        page-break-before: always;
      }}
      body {{
        background: #ffffff;
      }}
      .back-to-toc {{
        display: none;
      }}
    }}
  </style>
</head>
<body>

  <!-- Cover Header -->
  <div class="doc-header">
    <div class="badge-bar">
      <span class="badge badge-cyan">QuantumVault v2.5</span>
      <span class="badge badge-purple">Qiskit 2.x Superposition</span>
      <span class="badge badge-emerald">DoD 5220.22-M Sanitized</span>
      <span class="badge badge-cyan">AES-256-GCM AEAD</span>
    </div>
    <h1>⚛️ QuantumVault: Complete Technical Workflow</h1>
    <div style="font-size: 9pt; color: #64748b;">
      <strong>Scope:</strong> End-to-End Cryptographic Architecture, BB84 Quantum Protocol, Galois Field Verification, Container Structure, and Secure Shredding.
    </div>
  </div>

  <!-- Content -->
  <div class="content-body">
    {rendered_body}
  </div>

  <footer style="margin-top: 40px; padding-top: 12px; border-top: 1px solid #e2e8f0; text-align: center; font-size: 8pt; color: #94a3b8;">
    QuantumVault Technical Guide • Quantum Computation Cryptographic File Encryption & Erasure System
  </footer>

</body>
</html>'''

    print(f"Writing HTML preview: {html_path}")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_doc)

    print("Launching Edge Headless to render PDF with complete anchor tags, KaTeX math, and Mermaid diagrams...")
    edge_exe = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    if not os.path.exists(edge_exe):
        edge_exe = r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"

    file_url = f"file:///{html_path.replace(os.sep, '/')}"
    cmd = [
        edge_exe,
        "--headless=new",
        "--disable-gpu",
        "--virtual-time-budget=6000",
        "--run-all-compositor-stages-before-draw",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        file_url
    ]

    subprocess.run(cmd, check=True)

    if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 0:
        pdf_size = os.path.getsize(pdf_path)
        print(f"SUCCESS: Generated PDF at {pdf_path}")
        print(f"File Size: {pdf_size:,} bytes")
        return True
    else:
        print("ERROR: PDF was not generated properly.", file=sys.stderr)
        return False

if __name__ == "__main__":
    success = generate_pdf()
    sys.exit(0 if success else 1)
