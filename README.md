<img width="1500" height="997" alt="image" src="https://github.com/user-attachments/assets/68631a34-1cb5-4061-8ac8-10f72b740430" /># Kamiguchi Tech Manager

**Desktop Management System for Computer Repair and Technical Support Services**

<h1 align="center">Kamiguchi Tech Manager</h1>

<p align="center">
  <img width="220" alt="Kamiguchi Tech Logo"
  src="https://github.com/user-attachments/assets/9e1bfffb-c968-49a4-8862-ac8e4c796337" />
</p>

<p align="center">
  <strong>Desktop Management System for Computer Repair and Technical Support Services</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?logo=python">
  <img src="https://img.shields.io/badge/PySide6-Qt-green">
  <img src="https://img.shields.io/badge/Database-SQLite-blue">
  <img src="https://img.shields.io/badge/Platform-Windows-blue">
  <img src="https://img.shields.io/badge/Version-0.3.3-orange">
</p>

## Overview

Kamiguchi Tech Manager is a desktop application designed to streamline the management of computer repair and technical support businesses.

The application centralizes customer information, equipment records, service orders, technical diagnostics, financial transactions, and document generation within a single management platform.

Developed using Python, PySide6, SQLAlchemy, and SQLite, the project follows a layered architecture focused on maintainability, data integrity, modularity, and practical business requirements.

This project was created to address the operational needs of Kamiguchi Tech, combining software engineering concepts with real-world business management processes.

## Project Objectives

- Centralize technical support operations.
- Improve customer and equipment management.
- Track the complete lifecycle of service orders.
- Standardize technical documentation.
- Automate professional PDF generation.
- Monitor financial transactions.
- Reduce manual administrative tasks.
- Protect business information through encrypted backups.
- Provide a user-friendly desktop experience.

## Main Features

### Dashboard

The dashboard provides a centralized overview of business operations.

- Total registered customers.
- Total service orders.
- Active service orders.
- Monthly net receipts.
- Five most recent service orders.
- Customer identification and tracking protocols.
- Automatic indicator updates.

### Customer Management

- Customer registration.
- Customer information editing.
- Contact information management.
- Customer search and filtering.
- Customer activation and deactivation.
- Association between customers, equipment, and service orders.

### Equipment Management

Manage equipment submitted for technical assistance.

Supported equipment information includes:

- Equipment category.
- Manufacturer and model.
- Serial number.
- Processor.
- RAM.
- Storage.
- Operating system.
- Physical condition.
- Received accessories.
- Additional observations.
- Equipment ownership.

### Service Order Management

Manage and monitor technical support requests throughout their lifecycle.

- Automatic service order identification.
- Automatic tracking protocol generation.
- Customer and equipment association.
- Reported problem registration.
- Equipment intake information.
- Expected completion dates.
- Status management.
- Service order history.
- Search and filtering.
- Closed service order protection.
- Controlled reopening with justification.

### Service Order Statuses

| Status               | Description                             |
| -------------------- | --------------------------------------- |
| Received             | Equipment has been received.            |
| Diagnosis            | Technical analysis is in progress.      |
| Waiting for Approval | Awaiting customer approval.             |
| Waiting for Payment  | Awaiting payment.                       |
| Waiting for Parts    | Required components are unavailable.    |
| In Progress          | Technical service is being performed.   |
| Testing              | Equipment is undergoing validation.     |
| Ready for Pickup     | Equipment is ready for collection.      |
| Delivered            | Equipment has been returned.            |
| Canceled             | Service order has been canceled.        |
| Waiting for Customer | Awaiting customer communication.        |
| Waiting for Password | Awaiting equipment access credentials.  |
| Paused               | Service has been temporarily suspended. |

### Tracking Protocol

Each service order has an automatically derived tracking protocol.

Example:

```text
Service Order: KT-2026-0001
Tracking Protocol: KTECH-20261202-0001
```

Protocol structure:

```text
KTECH-YYYYMMDD-ID
```

The protocol is derived from the original creation date and the service order identifier.

It is available in service order listings, technical details, search operations, and generated PDF documents.

### Technical Diagnostics

Record technical assessments associated with individual service orders.

- Diagnostic descriptions.
- Technical findings.
- Recommendations.
- Responsible technician.
- Diagnostic date.

### Technical Procedures

Document the services performed on customer equipment.

- Procedure type.
- Service description.
- Technical results.
- Additional observations.
- Responsible technician.
- Execution date.

### Technical Testing

Register equipment validation and quality assurance activities.

- Test identification.
- Expected results.
- Actual results.
- Test observations.
- Responsible technician.
- Test date.

Supported test results:

- Passed.
- Failed.
- Not applicable.

### Financial Management

The financial module supports service-related financial operations.

- Service quotations.
- Labor charges.
- Parts and additional charges.
- Diagnostic fees.
- Diagnostic fee credits.
- Quotation approval.
- Payment registration.
- Expense registration.
- Refund registration.
- Cash flow monitoring.
- Financial summaries.

Approved quotations are protected against direct modification.

Financial summaries represent cash movements and should not be interpreted as formal accounting profit.

### Service Catalog

Maintain a catalog of available technical services and their prices.

The catalog supports service registration and price management.

Automatic integration between catalog items and quotations is planned for a future release.

### PDF Document Generation

Generate professional customer-facing documents using information stored in the selected service order.

Available document types:

| Document                | Purpose                                                                         |
| ----------------------- | ------------------------------------------------------------------------------- |
| Quotation               | Presents service charges and commercial conditions.                             |
| Payment Receipt         | Summarizes registered payments and refunds.                                     |
| Technical Report        | Documents diagnostics, procedures, and technical tests.                         |
| Complete Service Report | Consolidates technical, operational, and customer-facing financial information. |

Generated documents may include:

- Company logo and contact information.
- Customer identification.
- Equipment information.
- Service order number.
- Tracking protocol.
- Technical diagnostics.
- Executed procedures.
- Technical test results.
- Service history.
- Quotation information.
- Payments and refunds.
- Outstanding balances.
- Signature fields.
- Page numbering.

PDF generation retrieves records associated with the selected service order.

Internal expense entries and internal status-change reasons are excluded from customer-facing reports. Free-text fields must still be reviewed before sharing documents to avoid exposing confidential information.

Generated receipts are not official tax invoices.

### Excel Export

Export financial transactions to Microsoft Excel-compatible spreadsheets.

- Service order identification.
- Transaction categories.
- Transaction descriptions.
- Financial amounts.
- Transaction dates.
- Column formatting.
- Automatic filters.

Financial spreadsheets are intended for internal business use.

### Backup and Recovery

The application provides password-protected encrypted database backups.

- SQLite database snapshots.
- Fernet authenticated encryption.
- Scrypt password-based key derivation.
- Random cryptographic salts.
- Password-protected backup recovery.
- Optional storage in locally synchronized cloud folders.

A minimum password length of 12 characters is required.

The active SQLite database is not encrypted. Encryption currently applies to exported backup files.

### Company Settings

Customize company information displayed in generated documents.

- Company name.
- Telephone number.
- Email address.
- Business address.
- Company identification number.

### Windows Distribution

The project includes tools for packaging and distributing the application on Windows.

- Standalone application bundle.
- Custom application icon.
- PyInstaller build script.
- Inno Setup installer configuration.
- Start Menu shortcut.
- Separate application data storage.

End users do not need to install Python when using a successfully packaged application.

## Technology Stack

| Technology   | Purpose                          |
| ------------ | -------------------------------- |
| Python       | Main programming language        |
| PySide6      | Desktop graphical user interface |
| Qt           | Interface components             |
| SQLAlchemy   | Object-relational mapping        |
| SQLite       | Local relational database        |
| ReportLab    | PDF document generation          |
| OpenPyXL     | Excel spreadsheet generation     |
| Cryptography | Backup encryption                |
| PyInstaller  | Application packaging            |
| Inno Setup   | Windows installer creation       |
| unittest     | Automated testing                |
| PowerShell   | Windows build automation         |

## Software Architecture

The application follows a layered architecture that separates presentation, business logic, persistence, and supporting services.

```mermaid
flowchart TD
    A[Desktop User Interface - PySide6] --> B[Business Services]
    B --> C[SQLAlchemy Models]
    C --> D[(SQLite Database)]
    B --> E[PDF Generation]
    B --> F[Excel Export]
    B --> G[Encrypted Backup]
    H[Core Configuration] --> B
    H --> C
```

### Presentation Layer

Responsible for graphical interfaces, user interactions, forms, tables, dialogs, and navigation.

### Service Layer

Responsible for business rules, data validation, service order management, financial operations, and document generation.

### Persistence Layer

Responsible for database entities, relationships, SQLAlchemy sessions, and SQLite persistence.

### Infrastructure Layer

Responsible for database configuration, application resources, backup encryption, and Windows distribution.

## Project Structure

```text
kamiguchi-tech-manager/
│
├── assets/
│   ├── app.ico
│   └── logo.jpg
│
├── core/
│   ├── __init__.py
│   ├── brand.py
│   └── database.py
│
├── models/
│   ├── __init__.py
│   ├── base.py
│   ├── customer.py
│   ├── device.py
│   ├── finance.py
│   ├── service_order.py
│   └── service_order_details.py
│
├── services/
│   ├── __init__.py
│   ├── backup.py
│   ├── customer_service.py
│   ├── device_service.py
│   ├── documents.py
│   ├── finance.py
│   ├── service_order_service.py
│   └── service_order_details_service.py
│
├── ui/
│   └── screens/
│       ├── customers/
│       ├── devices/
│       ├── service_orders/
│       └── business.py
│
├── tests/
│   ├── test_documents.py
│   ├── test_finance.py
│   └── test_integridade.py
│
├── .gitignore
├── build_windows.ps1
├── init_db.py
├── installer.iss
├── main.py
├── requirements.txt
└── README.md
```

## Database Architecture

The application uses SQLite with SQLAlchemy ORM to manage relational data.

The main database entities include:

- Customers.
- Devices.
- Service orders.
- Service order status history.
- Technical diagnostics.
- Technical procedures.
- Technical tests.
- Service catalog items.
- Quotations.
- Financial transactions.
- Company settings.

```mermaid
erDiagram
    CUSTOMER ||--o{ DEVICE : owns
    CUSTOMER ||--o{ SERVICE_ORDER : requests
    DEVICE ||--o{ SERVICE_ORDER : receives
    SERVICE_ORDER ||--o{ DIAGNOSIS : contains
    SERVICE_ORDER ||--o{ PROCEDURE : contains
    SERVICE_ORDER ||--o{ TECHNICAL_TEST : contains
    SERVICE_ORDER ||--o{ STATUS_HISTORY : tracks
    SERVICE_ORDER ||--o| QUOTATION : has
    SERVICE_ORDER ||--o{ FINANCIAL_TRANSACTION : records
```

### Database Configuration

The database configuration includes:

- Foreign key enforcement.
- Write-Ahead Logging (WAL).
- SQLAlchemy session management.
- Database lock timeout configuration.
- Automatic database directory creation.

On Windows, application data is stored at:

```text
%LOCALAPPDATA%\KamiguchiTechManager\database\kamiguchi.db
```

The database is stored separately from the application executable to support data persistence across application updates.

## Installation

### Prerequisites

- Windows 10 or Windows 11.
- Python 3.13 recommended for development.
- Git.
- PowerShell.
- Compatible Python dependencies.

### 1. Clone the Repository

```bash
git clone https://github.com/Rodrigokamiguchi/kamiguchi-tech-manager.git
```

### 2. Access the Project Directory

```bash
cd kamiguchi-tech-manager
```

### 3. Create a Virtual Environment

```powershell
py -3.13 -m venv .venv
```

### 4. Activate the Virtual Environment

```powershell
Set-ExecutionPolicy -Scope Process RemoteSigned
.\.venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 6. Initialize the Database

The application initializes its database tables automatically.

Manual initialization is also available:

```powershell
python init_db.py
```

### 7. Run the Application

```powershell
python main.py
```

## Application Workflow

```mermaid
flowchart TD
    A[Register Customer] --> B[Register Equipment]
    B --> C[Create Service Order]
    C --> D[Generate Tracking Protocol]
    D --> E[Perform Technical Diagnosis]
    E --> F[Prepare Quotation]
    F --> G[Customer Approval]
    G --> H[Register Payment]
    H --> I[Perform Technical Procedures]
    I --> J[Execute Technical Tests]
    J --> K[Generate Service Report]
    K --> L[Deliver Equipment]
    L --> M[Close Service Order]
```

This diagram represents a typical technical support workflow. The application also supports alternative service order statuses and transitions.

## Automated Testing

The project includes automated tests using Python's built-in `unittest` framework.

Test coverage currently includes:

- Monetary value validation.
- Financial calculations.
- Closed service order integrity.
- Generation of all four PDF document types.

Run the test suite:

```powershell
python -m unittest discover -s tests -v
```

The current PDF test verifies that documents are successfully generated with a valid PDF file signature.

Automated graphical interface testing, comprehensive privacy testing, and full Windows installer validation are planned improvements.

## Building the Windows Executable

### Install PyInstaller

```powershell
python -m pip install pyinstaller
```

### Run the Build Script

```powershell
Unblock-File -Path .\build_windows.ps1
.\build_windows.ps1
```

Alternatively, run PyInstaller manually:

```powershell
python -m PyInstaller --noconfirm --windowed --name KamiguchiTechManager --icon assets/app.ico --add-data "assets;assets" --collect-all reportlab main.py
```

### Build Output

```text
dist/
└── KamiguchiTechManager/
    ├── KamiguchiTechManager.exe
    └── _internal/
```

Run the application:

```powershell
.\dist\KamiguchiTechManager\KamiguchiTechManager.exe
```

The executable and its supporting files must remain together.

## Creating the Windows Installer

The project includes an Inno Setup configuration file.

1. Download and install Inno Setup.
2. Build the application using PyInstaller.
3. Open `installer.iss` in Inno Setup Compiler.
4. Compile the installer.
5. Locate the generated installation package.

Expected output:

```text
Output/KamiguchiSetup.exe
```

Official website:

[https://jrsoftware.org/](https://jrsoftware.org/)

## Security and Data Privacy

Security and data integrity are important aspects of the project.

Currently implemented measures include:

- Foreign key enforcement.
- Business rule validation.
- Closed service order protection.
- Service order status history.
- Service-order-specific document queries.
- Encrypted backup files.
- Password-based encryption key derivation.
- Separation of executable files and persistent application data.

### Privacy Considerations

Customer information must be handled responsibly and in accordance with applicable data protection regulations, including the Brazilian General Data Protection Law (LGPD).

Never publish:

- Production databases.
- Customer information.
- Customer documents.
- Equipment passwords.
- Financial records.
- Backup files.
- Encryption keys.
- Confidential company information.

The current application does not implement full database encryption, user authentication, role-based access control, or automated sensitive-data redaction.

These features are planned for future development.

## Screenshots

Application screenshots and demonstration materials will be added to the repository.

Planned screenshots:

- Main dashboard.
- Customer management.
- Equipment management.
- Service order management.
- Technical diagnostics.
- Financial management.
- Generated PDF documents.

All demonstration materials should use fictional customer information.

## Development Roadmap

### Current Features

- [x] Desktop application architecture.
- [x] SQLite database integration.
- [x] Customer management.
- [x] Equipment management.
- [x] Service order management.
- [x] Automatic tracking protocols.
- [x] Technical diagnostics.
- [x] Technical procedures.
- [x] Technical testing.
- [x] Financial management.
- [x] Service catalog.
- [x] PDF generation.
- [x] Excel export.
- [x] Encrypted backups.
- [x] Company settings.
- [x] Dashboard indicators.
- [x] Automated unit tests.
- [x] Windows executable packaging.
- [x] Installer configuration.

### Planned Improvements

- [ ] User authentication.
- [ ] Role-based access control.
- [ ] Multi-user support.
- [ ] Encryption of sensitive customer fields.
- [ ] Database migration management.
- [ ] Advanced audit logging.
- [ ] Inventory and spare parts management.
- [ ] Automatic service catalog integration.
- [ ] Quotation revision management.
- [ ] Advanced financial reports.
- [ ] Customer notifications.
- [ ] Customer service tracking portal.
- [ ] Digital signature integration.
- [ ] Cloud backup integration.
- [ ] Automated application updates.
- [ ] Continuous integration with GitHub Actions.
- [ ] Expanded automated test coverage.
- [ ] English interface localization.
- [ ] Complete installer validation.
- [ ] Official stable release.

## Version History

| Version | Description                                                                   |
| ------- | ----------------------------------------------------------------------------- |
| v0.1.0  | Initial application architecture and core management modules.                 |
| v0.2.0  | Integration of financial management, documents, backups, and settings.        |
| v0.3.0  | Company branding and professional PDF documents.                              |
| v0.3.1  | Complete service report generation.                                           |
| v0.3.2  | Automatic tracking protocols.                                                 |
| v0.3.3  | Redesigned dashboard with real database indicators and recent service orders. |

## Current Project Status

**Version:** 0.3.3

**Development status:** Active development / pre-release.

**Target platform:** Windows.

**Application language:** Brazilian Portuguese.

The project is continuously evolving based on practical technical support requirements.

## Contributing

Suggestions, technical feedback, and improvement proposals are welcome.

If contributions are enabled by the repository owner:

1. Fork the repository.
2. Create a feature branch.
3. Implement and test your changes.
4. Commit your changes.
5. Submit a pull request.

Never include real customer information or confidential business records in contributions.

## License

A software license has not yet been selected.

Publication of the source code does not automatically grant permission to reproduce, redistribute, modify, or commercially use the software.

## Author

**Rodrigo Guilherme Kamiguchi Braga**

Computer Science Graduate | Software Developer

- GitHub: [https://github.com/Rodrigokamiguchi](https://github.com/Rodrigokamiguchi)
- LinkedIn: [https://www.linkedin.com/in/kamiguchi/](https://www.linkedin.com/in/kamiguchi/)

## Acknowledgments

This project was developed to apply software engineering principles to real-world technical support and business management challenges.

Special thanks to the open-source communities behind Python, Qt, SQLAlchemy, SQLite, ReportLab, and the other technologies used throughout the project.

---

\<p align="center">   \<strong>Kamiguchi Tech Manager\</strong>\<br>   Technology, Organization and Efficiency.\<br>\<br>   Developed by Rodrigo Kamiguchi — 2026. \</p>


## Screenshots

### Dashboard

<img width="100%" alt="Dashboard" src="https://github.com/user-attachments/assets/67c505ed-f4b2-47fa-9186-2e27b8e262a5" />

### Customer Management

<img width="100%" alt="Customers" src="https://github.com/user-attachments/assets/ade6bbc6-e2bd-4a0b-b144-af3d5e185162" />

<p align="center">
  <img width="400" alt="Customer Registration" src="https://github.com/user-attachments/assets/41a8f64a-79d4-4d8a-824e-ad92a17eea7b" />
</p>

### Equipment Management

<img width="100%" alt="Devices" src="https://github.com/user-attachments/assets/62e6d53a-1b74-46f3-bbb9-a55f3dd960d0" />

### Service Order Management

<img width="100%" alt="Service Orders" src="https://github.com/user-attachments/assets/aa4a759a-568c-45bd-b535-32744f53f6c7" />

### Financial Management

<img width="100%" alt="Finance" src="https://github.com/user-attachments/assets/0ab85715-bbd8-4ff6-a5d6-bef3d78d722d" />

### Document Generation

<img width="100%" alt="Documents" src="https://github.com/user-attachments/assets/6b120619-e800-4fa7-a334-640942d0ba3c" />

### Backup and Recovery

<img width="100%" alt="Backup" src="https://github.com/user-attachments/assets/d600f5f8-8b7a-4b8d-a924-cc676ba78c78" />

### Company Settings

<img width="100%" alt="Settings" src="https://github.com/user-attachments/assets/bce83830-31c6-49c3-93e9-4ec7d572891f" />

### Service Catalog

<img width="100%" alt="Service Catalog" src="https://github.com/user-attachments/assets/f4acc67b-7fa8-4252-90af-bec5e9fcde95" />
