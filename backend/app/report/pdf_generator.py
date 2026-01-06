import os
import logging
from fpdf import FPDF
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class PDFReport(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 15)
        self.cell(0, 10, 'AutoResearcher Report', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

class PDFGenerator:
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def generate(self, title: str, content: str, images: List[str] = []) -> str:
        pdf = PDFReport()
        pdf.add_page()
        
        # Title
        pdf.set_font("Arial", "B", 16)
        pdf.multi_cell(190, 10, title)
        pdf.ln(10)
        
        # Content (Simple text handling, splitting by paragraphs)
        pdf.set_font("Arial", "", 12)
        
        # Very basic markdown stripping (handling headers)
        for line in content.split('\n'):
            line = line.strip()
            if not line:
                pdf.ln(5)
                continue
            
            if line.startswith('#'):
                pdf.set_font("Arial", "B", 14)
                pdf.multi_cell(190, 10, line.replace('#', '').strip())
                pdf.set_font("Arial", "", 12)
            else:
                pdf.multi_cell(190, 7, line)

        # Images
        for img_path in images:
            if os.path.exists(img_path):
                pdf.add_page()
                pdf.set_font("Arial", "B", 12)
                pdf.cell(0, 10, f"Figure: {os.path.basename(img_path)}", 0, 1)
                try:
                    # Maintain aspect ratio - fit width
                    pdf.image(img_path, w=190)
                except Exception as e:
                    logger.error(f"Could not add image {img_path}: {e}")
        
        # Save
        filename = f"report_{title.replace(' ', '_').lower()[:20]}.pdf"
        filepath = os.path.join(self.output_dir, filename)
        pdf.output(filepath)
        
        return filepath
