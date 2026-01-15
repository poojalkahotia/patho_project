from .base_report import BaseReport
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle

class KidneyReport(BaseReport):
    def __init__(self, buffer, kidney_test):
        super().__init__(buffer)
        self.kidney_test = kidney_test

    def add_test_details(self):
        """Add Kidney test details to the PDF."""
        test_data = [
            ["Test ID", str(self.kidney_test.test_id)],
            ["Test Date", self.kidney_test.test_date.strftime("%Y-%m-%d")],
            ["Blood Urea", f"{self.kidney_test.bloodurea} mg/dL"],
            ["Serum Creatinine", f"{self.kidney_test.serumcreatinine} mg/dL"],
            ["BUN", f"{self.kidney_test.bun} mg/dL"],
            ["Uric Acid", f"{self.kidney_test.uricacid} mg/dL"],
            ["Other Test", self.kidney_test.other_test],
            ["Result", self.kidney_test.result],
            ["Normal Value", self.kidney_test.normal_value],
            ["Remarks", self.kidney_test.remarks],
        ]
        test_table = Table(test_data, colWidths=[150, 250])
        test_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),  # Header row background
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),    # Header row font
            ('FONTSIZE', (0, 0), (-1, -1), 10),                # Font size for all cells
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),      # Grid lines
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),             # Center align all cells
        ]))
        self.elements.append(test_table)

    def generate(self, pathology_info):
        """Generate the complete PDF report."""
        self.add_logo()
        self.add_header(pathology_info)  # Add pathology center information
        self.add_patient_details(self.kidney_test.patient)  # Add patient details
        self.add_test_details()  # Add Kidney test details
        return self.build_pdf()  # Build and return the PDF