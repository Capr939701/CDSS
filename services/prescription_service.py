from fpdf import FPDF
import os
from datetime import datetime

class PrescriptionService:
    @staticmethod
    def generate_pdf(data, output_path=None):
        """Generates a professional medical PDF prescription."""
        pdf = FPDF()
        pdf.add_page()
        
        # --- Professional Header ---
        pdf.set_font("helvetica", 'B', 22)
        pdf.set_text_color(30, 58, 138) # Deep Blue (#1e3a8a)
        pdf.cell(0, 12, "CITYVIEW MEDICAL CLINIC", ln=True, align='C')
        
        pdf.set_font("helvetica", size=9)
        pdf.set_text_color(71, 85, 105) # Slate-600
        pdf.cell(0, 5, "123 Health Ave, New York, NY 10001 | Tel: (212) 555-0100", ln=True, align='C')
        pdf.cell(0, 5, "Email: contact@cityviewclinic.com | Website: www.cityviewclinic.com", ln=True, align='C')
        pdf.ln(8)
        
        # Divider Line
        pdf.set_draw_color(30, 58, 138)
        pdf.set_line_width(0.8)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(10)

        # --- Document Title ---
        pdf.set_font("helvetica", 'B', 16)
        pdf.set_text_color(15, 23, 42) # Slate-900
        pdf.cell(0, 10, "OFFICIAL CLINICAL PRESCRIPTION", ln=True, align='C')
        pdf.ln(5)

        # --- Patient Information Section ---
        pdf.set_fill_color(226, 232, 240) # Slate-200
        pdf.set_font("helvetica", 'B', 10)
        pdf.cell(0, 8, "  PATIENT INFORMATION", ln=True, fill=True)
        pdf.ln(3)

        pdf.set_font("helvetica", 'B', 10)
        pdf.cell(30, 7, "Patient Name:", 0)
        pdf.set_font("helvetica", size=10)
        pdf.cell(70, 7, data.get('patient_name', 'Anonymous'), 0)
        
        pdf.set_font("helvetica", 'B', 10)
        pdf.cell(30, 7, "Patient ID:", 0)
        pdf.set_font("helvetica", size=10)
        pdf.cell(0, 7, data.get('patient_id', 'N/A'), ln=True)
        
        pdf.set_font("helvetica", 'B', 10)
        pdf.cell(30, 7, "Date of Birth:", 0)
        pdf.set_font("helvetica", size=10)
        pdf.cell(70, 7, data.get('patient_dob', 'N/A'), 0)

        pdf.set_font("helvetica", 'B', 10)
        pdf.cell(30, 7, "Report Date:", 0)
        pdf.set_font("helvetica", size=10)
        date_str = data.get('date', datetime.now().strftime('%Y-%m-%d'))
        pdf.cell(0, 7, date_str, ln=True)

        # Vitals Row
        pdf.set_font("helvetica", 'B', 10)
        pdf.cell(30, 7, "Weight:", 0)
        pdf.set_font("helvetica", size=10)
        pdf.cell(20, 7, f"{data.get('patient_weight', '--')} kg", 0)

        pdf.set_font("helvetica", 'B', 10)
        pdf.cell(20, 7, "BP:", 0)
        pdf.set_font("helvetica", size=10)
        pdf.cell(30, 7, data.get('patient_bp', '--'), 0)

        pdf.set_font("helvetica", 'B', 10)
        pdf.cell(20, 7, "Temp:", 0)
        pdf.set_font("helvetica", size=10)
        pdf.cell(0, 7, f"{data.get('patient_temp', '--')} C", ln=True)

        # Allergies
        if data.get('patient_allergies') and data.get('patient_allergies').lower() != 'none':
            pdf.set_text_color(220, 38, 38) # Red-600
            pdf.set_font("helvetica", 'B', 10)
            pdf.cell(30, 7, "ALLERGIES:", 0)
            pdf.set_font("helvetica", 'B', 10)
            pdf.cell(0, 7, data.get('patient_allergies'), ln=True)
            pdf.set_text_color(0, 0, 0)
        
        pdf.ln(6)

        # --- Diagnosis Result Section ---
        pdf.set_fill_color(241, 245, 249) # Slate-100
        pdf.set_font("helvetica", 'B', 11)
        pdf.cell(0, 10, "  DIAGNOSIS & CLINICAL ASSESSMENT", ln=True, fill=True)
        pdf.ln(2)
        
        pdf.set_font("helvetica", 'B', 10)
        pdf.cell(45, 8, "  Primary Diagnosis:", 0)
        pdf.set_font("helvetica", 'B', 11)
        pdf.set_text_color(185, 28, 28) # Red-700
        pdf.cell(0, 8, data.get('predicted_disease', 'N/A'), ln=True)
        
        pdf.set_font("helvetica", 'B', 10)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(45, 8, "  AI Confidence:", 0)
        pdf.set_font("helvetica", size=10)
        pdf.cell(0, 8, f"{data.get('confidence', 'N/A')}% (Reference: CDSS-REF-{data.get('id', 'TEMP')})", ln=True)
        pdf.ln(5)

        # --- Medication Section ---
        pdf.set_fill_color(241, 245, 249)
        pdf.set_font("helvetica", 'B', 11)
        pdf.cell(0, 10, "  PRESCRIBED MEDICATION", ln=True, fill=True)
        pdf.ln(2)
        
        pdf.set_font("helvetica", 'B', 10)
        pdf.cell(45, 8, "  Rx Medication:", 0)
        pdf.set_font("helvetica", 'B', 10)
        pdf.set_text_color(30, 58, 138)
        pdf.cell(0, 8, data.get('medicine', 'N/A'), ln=True)
        
        pdf.set_text_color(15, 23, 42)
        pdf.set_font("helvetica", 'B', 10)
        pdf.cell(45, 8, "  Dosage/Instructions:", 0)
        pdf.set_font("helvetica", size=10)
        pdf.cell(0, 8, data.get('dosage', 'N/A'), ln=True)
        pdf.ln(5)

        # --- Advice Section ---
        pdf.set_fill_color(241, 245, 249)
        pdf.set_font("helvetica", 'B', 11)
        pdf.cell(0, 10, "  CLINICAL ADVICE & GENERAL INSTRUCTIONS", ln=True, fill=True)
        pdf.ln(4)
        
        pdf.set_font("helvetica", size=10)
        pdf.multi_cell(0, 6, f"Primary Advice: {data.get('prescription', 'N/A')}")
        pdf.ln(2)
        pdf.multi_cell(0, 6, f"Follow-up Instructions: {data.get('general_instructions', 'N/A')}")
        pdf.ln(10)

        # --- Footer Section ---
        if pdf.get_y() > 250:
            pdf.add_page()
            
        pdf.set_draw_color(148, 163, 184) # Slate-400
        pdf.line(130, pdf.get_y() + 10, 190, pdf.get_y() + 10)
        pdf.ln(12)
        pdf.set_font("helvetica", 'I', 9)
        pdf.cell(0, 5, "Authorized Digital Signature", ln=True, align='R')
        pdf.cell(0, 5, "Dr. Elizabeth Wright, MD, FACP", ln=True, align='R')
        pdf.ln(10)
        
        pdf.set_font("helvetica", size=8)
        pdf.set_text_color(100, 116, 139) # Slate-500
        pdf.multi_cell(0, 4, "Disclaimer: This report is generated for demonstration purposes only in a non-production environment. All data entries are fixed for simulation. Not intended for real medical diagnosis or treatment.", align='C')

        if output_path:
            pdf.output(output_path)
            return output_path
        
        return pdf.output()
