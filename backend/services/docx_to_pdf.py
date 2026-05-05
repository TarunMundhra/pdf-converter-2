from pathlib import Path
from uuid import uuid4

import mammoth
import weasyprint
from pypdf import PdfReader, PdfWriter

from backend.config import settings
from backend.security import validate_path

LEGAL_STYLE_MAP = """
p[style-name='Heading 1'] => h1:fresh
p[style-name='Heading 2'] => h2:fresh
b => strong
i => em
"""

BASE_CSS_TEMPLATE = """
@page {{ size: {page_size}; margin: 2.54cm; }}
body {{ font-family: 'Times New Roman', Georgia, serif; font-size: 12pt; line-height: 1.5; }}
p {{ margin: 0 0 6pt; orphans: 3; widows: 3; }}
table {{ border-collapse: collapse; width: 100%; page-break-inside: avoid; }}
td, th {{ border: 1px solid #000; padding: 4pt 6pt; }}
h1,h2,h3 {{ page-break-after: avoid; font-weight: bold; }}
"""


def convert(source_path: Path, page_size: str, strip_metadata: bool, custom_css: str = "") -> tuple[Path, list[str]]:
    result = mammoth.convert_to_html(str(source_path), style_map=LEGAL_STYLE_MAP)
    html_body = result.value
    warnings = [str(m) for m in result.messages]

    css = BASE_CSS_TEMPLATE.format(page_size=page_size)
    if custom_css:
        css += "\n" + custom_css

    full_html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>{css}</style>
</head>
<body>
{html_body}
</body>
</html>"""

    doc = weasyprint.HTML(string=full_html)
    pdf_bytes = doc.write_pdf()

    if strip_metadata:
        reader = PdfReader(pdf_bytes)
        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)
        writer.add_metadata({})
        if "/Metadata" in writer._root_object:
            del writer._root_object["/Metadata"]
        from io import BytesIO
        buf = BytesIO()
        writer.write(buf)
        pdf_bytes = buf.getvalue()

    out_name = f"{uuid4()}.pdf"
    out_path = settings.outputs_dir / out_name
    validate_path(out_path, settings.outputs_dir)

    with open(out_path, "wb") as f:
        f.write(pdf_bytes)

    return out_path, warnings
