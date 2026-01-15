from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet
import os
from django.conf import settings 

class HaematologyReport:
    def __init__(self, buffer, haematology_test):
        self.buffer = buffer
        self.haematology_test = haematology_test
        self.styles = getSampleStyleSheet()
        self.elements = []

    def add_logo(self):
        """Add the pathology center logo to the PDF."""
        logo_path = os.path.join(settings.STATIC_ROOT, 'images', 'logo.jpeg')
        if os.path.exists(logo_path):
            logo = Image(logo_path, width=100, height=100)
            self.elements.append(logo)
        else:
            self.elements.append(Paragraph("Logo not found", self.styles['Normal']))

    def add_header(self, pathology_info):
        """Add the pathology center information to the PDF."""
        if pathology_info:
            header_data = [
                [pathology_info.name],  # Use dot notation
                [f"Address: {pathology_info.add1}, {pathology_info.add2}, {pathology_info.city}"],
                [f"Mobile: {pathology_info.mobile}"],
            ]
            header_table = Table(header_data, colWidths=[400])
            header_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
            ]))
            self.elements.append(header_table)
            
    def add_patient_details(self, patient):
        """Add patient details to the PDF."""
        patient_data = [
            ["Patient Name", patient.patientname],
            ["Age", str(patient.age)],
            ["Gender", patient.gender],
            ["Mobile", patient.mobile],
            ["Email", patient.email if patient.email else "N/A"],
        ]
        patient_table = Table(patient_data, colWidths=[150, 250])
        patient_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ]))
        self.elements.append(patient_table)

    def add_test_details(self):
        """Add Haematology test details to the PDF."""
        test_data = [
            ["Test ID", str(self.haematology_test.test_id)],
            ["Test Date", self.haematology_test.test_date.strftime("%Y-%m-%d")],
            ["Haemoglobin", f"{self.haematology_test.haemoglobin} g/dL"],
            ["RBC Count", f"{self.haematology_test.rbc_count} million/μL"],
            ["Platelets", f"{self.haematology_test.platelets} /μL"],
            ["PCV", f"{self.haematology_test.pcv} %"],
            ["MCV", f"{self.haematology_test.mcv} fL"],
            ["MCH", f"{self.haematology_test.mch} pg"],
            ["MCHC", f"{self.haematology_test.mchc} g/dL"],
            ["Reticulocyte Count", f"{self.haematology_test.reticulocyte_count} %"],
            ["Bleeding Time", f"{self.haematology_test.bleeding_time} min"],
            ["Clotting Time", f"{self.haematology_test.clotting_time} min"],
            ["Eosinophil Exam", self.haematology_test.eosinophil_exam],
            ["Sickling Exam", self.haematology_test.sickling_exam],
            ["Other Test", self.haematology_test.other_test],
            ["Result", self.haematology_test.result],
            ["Remarks", self.haematology_test.remarks],
        ]
        test_table = Table(test_data, colWidths=[150, 250])
        test_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ]))
        self.elements.append(test_table)

    def generate(self, pathology_info):
        """Generate the complete PDF report."""
        self.add_logo()
        self.add_header(pathology_info)  # Pass the dictionary here
        self.add_patient_details(self.haematology_test.patient)
        self.add_test_details()
        pdf = SimpleDocTemplate(self.buffer, pagesize=letter)
        pdf.build(self.elements)
        return self.buffer