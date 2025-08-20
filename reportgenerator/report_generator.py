from typing import List, Dict
from io import BytesIO
from docx import Document

def generate_word_report(url: str, results: List[Dict]) -> bytes:
    doc = Document()
    doc.add_heading("Accessibility Report", level=1)

    # URL
    p = doc.add_paragraph()
    p.add_run("URL: ").bold = True
    p.add_run(url)
    doc.add_paragraph("")  # empty line

    for res in results:
        doc.add_heading(res.get("rule",""), level=2)
        status = "PASSED ✅" if res.get("passed") else "FAILED ❌"
        doc.add_paragraph(f"Status: {status}")
        doc.add_paragraph(f"Summary: {res.get('summary','')}")
        
        failed_items = res.get("failed_items", [])
        if failed_items:
            doc.add_paragraph("Failed Items:", style='Intense Quote')
            for item in failed_items:
                doc.add_paragraph(f"- {item}", style='List Bullet')
        
        doc.add_paragraph("")  # spacing between rules

    # Save to BytesIO
    bio = BytesIO()
    doc.save(bio)
    bio.seek(0)
    return bio.read()
