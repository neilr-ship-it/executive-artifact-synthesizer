from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from datetime import datetime
import os

def export_to_docx(summary, metadata, filename="3x3_summary.docx"):
    """
    Export 3x3 summary to Word document.
    
    Args:
        summary: Dict with wins, upcoming, risks
        metadata: Dict with filters, documents, etc.
        filename: Output filename
    
    Returns:
        Path to created file
    """
    doc = Document()
    
    # Title
    title = doc.add_heading('3x3 Executive Summary', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Metadata section
    doc.add_paragraph()
    meta_para = doc.add_paragraph()
    meta_para.add_run('Generated: ').bold = True
    meta_para.add_run(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    
    if metadata.get('filters'):
        filters = metadata['filters']
        if filters.get('project') and filters['project'] != "All":
            p = doc.add_paragraph()
            p.add_run('Project: ').bold = True
            p.add_run(filters['project'])
        if filters.get('team') and filters['team'] != "All":
            p = doc.add_paragraph()
            p.add_run('Team: ').bold = True
            p.add_run(filters['team'])
        if filters.get('week') and filters['week'] != "All":
            p = doc.add_paragraph()
            p.add_run('Week: ').bold = True
            p.add_run(filters['week'])
    
    if metadata.get('documents'):
        doc.add_paragraph()
        p = doc.add_paragraph()
        p.add_run('Source Documents:').bold = True
        for doc_name in metadata['documents']:
            doc.add_paragraph(doc_name, style='List Bullet')
    
    doc.add_paragraph()
    doc.add_paragraph('_' * 80)
    doc.add_paragraph()
    
    # Wins section
    wins_heading = doc.add_heading('Wins', level=1)
    wins_heading.runs[0].font.color.rgb = RGBColor(0, 128, 0)
    
    for i, win in enumerate(summary['wins'], 1):
        p = doc.add_paragraph()
        p.add_run(f'{i}. ').bold = True
        p.add_run(win)
    
    doc.add_paragraph()
    
    # Upcoming section
    upcoming_heading = doc.add_heading('Upcoming', level=1)
    upcoming_heading.runs[0].font.color.rgb = RGBColor(0, 0, 255)
    
    for i, item in enumerate(summary['upcoming'], 1):
        p = doc.add_paragraph()
        p.add_run(f'{i}. ').bold = True
        p.add_run(item)
    
    doc.add_paragraph()
    
    # Risks section
    risks_heading = doc.add_heading('Risks', level=1)
    risks_heading.runs[0].font.color.rgb = RGBColor(255, 0, 0)
    
    for i, risk in enumerate(summary['risks'], 1):
        p = doc.add_paragraph()
        p.add_run(f'{i}. ').bold = True
        p.add_run(risk)
    
    # Save to exports directory in project folder
    output_dir = "./exports"
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, filename)
    doc.save(filepath)
    
    return filepath

def export_to_pdf(summary, metadata, filename="3x3_summary.pdf"):
    """
    Export 3x3 summary to PDF.
    
    Args:
        summary: Dict with wins, upcoming, risks
        metadata: Dict with filters, documents, etc.
        filename: Output filename
    
    Returns:
        Path to created file
    """
    output_dir = "./exports"
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, filename)
    
    doc = SimpleDocTemplate(filepath, pagesize=letter,
                           rightMargin=72, leftMargin=72,
                           topMargin=72, bottomMargin=18)
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor='black',
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor='black',
        spaceAfter=12,
        spaceBefore=12
    )
    
    normal_style = styles['BodyText']
    
    # Title
    elements.append(Paragraph("3x3 Executive Summary", title_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Metadata
    elements.append(Paragraph(f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", normal_style))
    
    if metadata.get('filters'):
        filters = metadata['filters']
        if filters.get('project') and filters['project'] != "All":
            elements.append(Paragraph(f"<b>Project:</b> {filters['project']}", normal_style))
        if filters.get('team') and filters['team'] != "All":
            elements.append(Paragraph(f"<b>Team:</b> {filters['team']}", normal_style))
        if filters.get('week') and filters['week'] != "All":
            elements.append(Paragraph(f"<b>Week:</b> {filters['week']}", normal_style))
    
    if metadata.get('documents'):
        elements.append(Spacer(1, 0.1*inch))
        elements.append(Paragraph("<b>Source Documents:</b>", normal_style))
        for doc_name in metadata['documents']:
            elements.append(Paragraph(f"• {doc_name}", normal_style))
    
    elements.append(Spacer(1, 0.3*inch))
    
    # Wins
    elements.append(Paragraph("Wins", heading_style))
    for i, win in enumerate(summary['wins'], 1):
        elements.append(Paragraph(f"<b>{i}.</b> {win}", normal_style))
        elements.append(Spacer(1, 0.1*inch))
    
    elements.append(Spacer(1, 0.2*inch))
    
    # Upcoming
    elements.append(Paragraph("Upcoming", heading_style))
    for i, item in enumerate(summary['upcoming'], 1):
        elements.append(Paragraph(f"<b>{i}.</b> {item}", normal_style))
        elements.append(Spacer(1, 0.1*inch))
    
    elements.append(Spacer(1, 0.2*inch))
    
    # Risks
    elements.append(Paragraph("Risks", heading_style))
    for i, risk in enumerate(summary['risks'], 1):
        elements.append(Paragraph(f"<b>{i}.</b> {risk}", normal_style))
        elements.append(Spacer(1, 0.1*inch))
    
    # Build PDF
    doc.build(elements)
    
    return filepath