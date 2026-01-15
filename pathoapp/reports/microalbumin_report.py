from .base_report import BaseReport
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle

class MicroalbuminReport(BaseReport):
    def __init__(self, buffer, microalbumin_test):
        super().__init__(buffer)
        self.microalbumin_test = microalbumin_test

    def add_test_details(self):
        """Add Microalbumin test details to the PDF."""
        test_data = [
            ["Test ID", str(self.microalbumin_test.test_id)],
            ["Test Date", self.microalbumin_test.test_date.strftime("%Y-%m-%d")],
            ["Colour", self.microalbumin_test.colour],
            ["Clarity", self.microalbumin_test.clarity],
            ["Albumin", self.microalbumin_test.albumin],
            ["Creatine", self.microalbumin_test.creatine],
            ["AC Ratio", self.microalbumin_test.acratio],
            ["Other Test", self.microalbumin_test.other_test],
            ["Result", self.microalbumin_test.result],
            ["Remark", self.microalbumin_test.remark],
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
        self.add_patient_details(self.microalbumin_test.patient)  # Add patient details
        self.add_test_details()  # Add Microalbumin test details
        return self.build_pdf()  # Build and return the PDF