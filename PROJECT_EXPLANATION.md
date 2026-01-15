# Pathology Lab Management System - Project Overview

## Introduction
This project is a comprehensive **Pathology Lab Management System** designed to digitize and streamline the daily operations of a diagnostic laboratory. It handles the entire workflow from patient registration to report generation.

## How It Works (Workflow)
The system is designed to track the patient's journey through the lab:

1.  **Doctor Management**:
    *   Mantain a database of referring doctors.
    *   This helps in tracking which doctor referred which patient.

2.  **Patient Registration (Reception)**:
    *   When a patient arrives, their details (Name, Age, Gender, Mobile, Address) are entered into the system.
    *   They are linked to a referring Doctor.
    *   A unique Patient ID is generated.

3.  **Test Entry**:
    *   The system supports specific test modules. For each patient, you can add results for:
        *   **Haematology** (CBC, Hemoglobin, etc.)
        *   **Blood Sugar** (Fasting, PP, Random, Urine Sugar)
        *   **Kidney Function Tests** (Urea, Creatinine, etc.)
        *   **Urine Analysis** (Physical and Chemical examination)
        *   **HIV**
        *   **Microalbumin**
    *   The system allows you to enter the observed values for these tests. It often pre-fills normal values or allows selecting templates to save time.

4.  **Report Generation**:
    *   Once results are entered, the system automatically generates a professional **PDF Report**.
    *   This report includes the Lab's details (header/footer), Patient details, and the Test Results compared with Normal Values.
    *   Reports can be saved, printed, or emailed.

5.  **Administration**:
    *   **Lab Information**: You can configure your Lab's Name, Address, Phone, and other details which appear on the reports.
    *   **User Management**: Secure login for staff members to access the system.
    *   **Daily Reports**: Generate summaries of daily activities.

## Key Benefits
*   **Efficiency**: Reduces manual paperwork and calculation errors.
*   **Professionalism**: Generates standardized, computer-typed reports.
*   **Data Retrieval**: Easily search and find old patient records and history.
*   **Doctor Management**: Keeps track of your professional network.
