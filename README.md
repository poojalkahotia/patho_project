# PathoProject - Pathology Lab Management System

## Overview
PathoProject is a Django-based web application designed to manage the workflow of a pathology laboratory. It enables the management of patients, doctors, and various fluid analysis tests, culminating in the automatic generation of PDF reports.

## Key Features

### 1. User Management
*   **Authentication**: Secure Login, Logout, Password Change, and Password Reset functionality.
*   **Role-Based Access**: restricted access to authorized personnel (e.g., Lab Technicians, Admins).

### 2. Core Entities
*   **Doctors**: Manage referring doctors (Add, Delete, View).
*   **Patients**: Comprehensive patient registration (Demographics, Reference Doctor linking).
*   **Lab Info**: Configurable lab details (Name, Address, Contact) for report headers.

### 3. Test Modules
The application supports specific data entry and reporting for the following test categories:
*   **Haematology**: Hemoglobin, RBC, Platelets, PCV, MCV, MCH, MCHC, Differential Count, etc.
*   **Blood Sugar**: Fasting, Post Prandial (PP), Random, Urine Sugar, Acetone.
*   **Kidney Profile**: Blood Urea, Serum Creatinine, BUN, Uric Acid.
*   **Urine Analysis**: Examination of properties, sediment, chemical analysis (Albumin, Sugar, etc.).
*   **HIV**: HIV test results.
*   **Microalbumin**: specific urine microalbumin tests.

### 4. Reporting
*   **PDF Generation**: Automatic generation of printable PDF reports for all test types using `reportlab`/`weasyprint` (inferred from dependencies).
*   **Daily Reports**: View summaries of daily lab activities.

### 5. Utilities
*   **Templates**: Manage normal values and test templates to speed up data entry.
*   **Search**: functionality to find patients and test records.

## Technology Stack
*   **Backend framework**: Django 5.1
*   **Database**: SQLite (default) / MySQL (supported via connector)
*   **PDF Generation**: ReportLab / WeasyPrint
*   **Frontend**: HTML/CSS (Django Templates)

## Installation and Setup

1.  **Clone the repository**:
    ```bash
    git clone <repository_url>
    cd pathoproject
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Database Migrations**:
    ```bash
    python manage.py migrate
    ```

4.  **Create Superuser** (for Admin access):
    ```bash
    python manage.py createsuperuser
    ```

5.  **Run Development Server**:
    ```bash
    python manage.py runserver
    ```

6.  **Access the App**:
    Open web browser and navigate to `http://127.0.0.1:8000/`

## Project Structure
*   `pathoapp/`: Main application directory containing Models, Views, and URL routing.
*   `pathoproject/`: Project configuration settings.
*   `templates/`: HTML templates for the UI.
*   `static/`: Static assets (CSS, JS, Images).
