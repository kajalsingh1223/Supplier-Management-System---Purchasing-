# 🏭 Supplier Management System – Purchasing

### Integrated Supplier Management | Procurement | Supplier Quality | Purchasing Automation

\<p align="center">
&#x20; ![Python]\([https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white](https://img.shields.io/badge/Python-3.13-blue?logo=python\&logoColor=white))
&#x20; ![Flask]\([https://img.shields.io/badge/Flask-Web_Framework-black?logo=flask](https://img.shields.io/badge/Flask-Web_Framework-black?logo=flask))
&#x20; ![SQL Server]\([https://img.shields.io/badge/Database-MS_SQL_Server-red?logo=microsoftsqlserver&logoColor=white](https://img.shields.io/badge/Database-MS_SQL_Server-red?logo=microsoftsqlserver\&logoColor=white))
&#x20; ![Frontend]\([https://img.shields.io/badge/Frontend-HTML5%20%7C%20CSS3%20%7C%20JavaScript-orange](https://img.shields.io/badge/Frontend-HTML5%20%7C%20CSS3%20%7C%20JavaScript-orange))
&#x20; ![Status]\([https://img.shields.io/badge/Project-Active-success](https://img.shields.io/badge/Project-Active-success))
\</p>

---

## 📌 Project Overview

The **Supplier Management System – Purchasing** is an integrated, web-based enterprise application designed to streamline supplier management, procurement operations, purchasing activities, and supplier quality processes through a centralized digital platform.

The system brings multiple business functions together, enabling organizations to efficiently manage supplier sourcing, approved vendors, purchase requisitions, supplier audits, performance evaluations, part approvals, incoming quality assurance, first article inspections, and supplier corrective actions.

Developed with a focus on **process automation, operational efficiency, transparency, traceability, and data security**, the platform helps reduce manual activities, improve workflow coordination, and strengthen supplier and purchasing management.

## 🌟 Core Modules & Functionalities

### 1. 🏠 Home – Centralized Dashboard

- Centralized access to all system modules.
- User-friendly navigation and dashboard interface.
- Role-based module visibility.
- Quick access to important business activities.

### 2. 🔍 Supplier Sourcing

- Manage supplier sourcing activities.
- Maintain supplier information and sourcing records.
- Organize supplier details for procurement activities.
- Support supplier identification and evaluation processes.

### 3. 📋 Approved Vendor List (AVL)

- Maintain a centralized Approved Vendor List.
- Manage and update approved supplier records.
- Search and filter vendor information.
- Improve visibility of approved supplier details.

### 4. 🛒 Purchasing Management

- Manage Purchase Requisitions (PR).
- Support PR-to-PO workflow tracking.
- Manage quotation submissions and comparisons.
- Track purchase approval statuses.
- Generate and manage Purchase Orders.
- Maintain purchasing records and document history.

### 5. 🔎 Supplier Audit Management

- Create and maintain supplier audit records.
- Track audit findings and observations.
- Manage corrective action activities.
- Monitor verification and closure status.
- Maintain supplier audit history.

### 6. 📊 Supplier Score Card

- Maintain supplier performance evaluation records.
- Monitor supplier quality performance.
- Evaluate supplier-related performance parameters.
- Support supplier performance monitoring and improvement.

### 7. 📑 Supplier Part Approval (SPA)

- Manage supplier part qualification and approval activities.
- Maintain structured part and supplier information:
  - Part Number
  - Part Description
  - Supplier Name
  - Final Product
  - Internal Qualification Report (CCB#)
  - Supplier PSW/PPAP Document (Signed by SQM)
- Upload and manage qualification documents.
- Interactive masterlist and detailed record management.
- Advanced searching, filtering, and editing.
- Action-based alerts and notifications.

### 8. 🧪 Incoming Quality Assurance (IQA)

- Manage incoming quality inspection activities.
- Maintain inspection-related records.
- Support incoming material quality monitoring.
- Improve inspection traceability and documentation.

### 9. 📝 First Article Inspection (FAI)

- Manage First Article Inspection records.
- Maintain part inspection documentation.
- Track inspection and qualification activities.
- Support product quality verification.

### 10. ⚠️ Supplier Corrective Action Request (SCAR)

- Create and manage Supplier Corrective Action Requests.
- Record supplier quality issues and non-conformities.
- Track corrective and preventive action implementation.
- Manage review and verification activities.
- Monitor corrective action status and closure.

---
## 📸 Application Screenshots

### 🏠 Supplier Management Dashboard
![Supplier Management Dashboard](screenshots/01-supplier-management-dashboard.png)

### 🔍 Sourcing & Supply Dashboard
![Sourcing & Supply Dashboard](screenshots/02-sourcing-supply-dashboard.png)

### 🏢 Vendor Dashboard
![Vendor Dashboard](screenshots/03-vendor-dashboard.png)

### 🛒 Purchasing System
![Purchasing System](screenshots/04-purchasing-system.png)

### 🔎 Audit System Dashboard
![Audit System Dashboard](screenshots/05-audit-system-dashboard.png)

### 📊 Supplier Scorecard Dashboard
![Supplier Scorecard Dashboard](screenshots/06-supplier-scorecard-dashboard.png)

### 📑 Supplier Part Approval
![Supplier Part Approval](screenshots/07-supplier-part-approval.png)

### 🧪 Incoming Quality Assurance (IQA)
![Incoming Quality Assurance](screenshots/08-incoming-quality-assurance.png)

### 📝 First Article Inspection (FAI)
![First Article Inspection](screenshots/09-first-article-inspection.png)

### ⚠️ Supplier Corrective Action Request (SCAR)
![SCAR](screenshots/10-scar-dashboard.png)

---

## 🚀 Key System Capabilities

| Capability              | Description                                       |
| :---------------------- | :------------------------------------------------ |
| Centralized Management  | Integrated supplier and purchasing operations     |
| Workflow Automation     | Streamlined business processes and approvals      |
| Role-Based Access       | Controlled access based on user responsibilities  |
| Document Management     | Centralized upload and management of documents    |
| Advanced Filtering      | Quick search and organized record retrieval       |
| Approval Tracking       | Transparent approval status monitoring            |
| Email Notifications     | Improved communication and workflow awareness     |
| Audit Trail             | Better activity tracking and traceability         |
| Interactive Masterlists | Efficient record viewing, editing, and management |
| Data Security           | Controlled access and secure data handling        |

## 🛠️ Technology Stack

| Technology           | Implementation                 |
| :------------------- | :----------------------------- |
| Python               | Backend Development            |
| Flask                | Web Application Framework      |
| Microsoft SQL Server | Relational Database Management |
| HTML5                | Frontend Structure             |
| CSS3                 | UI Design and Styling          |
| JavaScript           | Dynamic Frontend Functionality |
| Bootstrap            | Responsive UI Components       |
| SMTP                 | Email Notifications            |

## 🏗️ System Architecture

```text
                 SUPPLIER MANAGEMENT SYSTEM
                             |
                CENTRALIZED WEB APPLICATION
                             |
          -------------------------------------
          |                                   |
     SUPPLIER MANAGEMENT                 PURCHASING
          |                                   |
     Supplier Sourcing                 Purchase Requisition
     Approved Vendor List              Quotation Management
     Supplier Audit                     Purchase Orders
     Supplier Score Card                PR-to-PO Tracking
     Supplier Part Approval
          |
     SUPPLIER QUALITY
          |
     Incoming Quality Assurance (IQA)
     First Article Inspection (FAI)
     Supplier Corrective Action (SCAR)
          |
          --------------------------------
                          |
                  DATABASE MANAGEMENT
                   Microsoft SQL Server
```

## 📂 Project Structure

```text
Supplier-Management-System---Purchasing-/
│
├── app.py
│
├── templates/
│   ├── dashboard/
│   ├── supplier_sourcing/
│   ├── approved_vendor_list/
│   ├── purchasing/
│   ├── supplier_audit/
│   ├── supplier_score_card/
│   ├── supplier_part_approval/
│   ├── incoming_quality/
│   ├── first_article_inspection/
│   └── supplier_scar/
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── uploads/
│
├── requirements.txt
│
└── README.md
```

*Note: The directory structure above illustrates the logical organization of the modules and may differ from the actual implementation.*

## ⚙️ Installation & Setup

### 1. Clone Repository

```bash
git clone https://github.com/USERNAME/Supplier-Management-System---Purchasing-.git
```

### 2. Navigate to Project Directory

```bash
cd Supplier-Management-System---Purchasing-
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Database

- Install and configure Microsoft SQL Server.
- Create the required database and tables.
- Configure database connection parameters.
- Set the required environment variables.

### 5. Run Application

```bash
python app.py
```

Access the application through:

```text
http://127.0.0.1:5000/
```

---

## 🎯 Project Objectives

- Establish a centralized supplier and purchasing management platform.
- Digitize supplier sourcing and vendor approval activities.
- Improve purchasing and PR-to-PO process visibility.
- Strengthen supplier audit and quality management.
- Simplify supplier part qualification and approval.
- Improve incoming quality and inspection traceability.
- Streamline supplier corrective action management.
- Enhance data security, accountability, and operational efficiency.

## 🔮 Future Enhancements

- Advanced supplier performance analytics.
- Interactive management dashboards and reports.
- Enhanced automated approval notifications.
- Supplier performance trend analysis.
- Advanced purchasing and supplier quality reporting.
- Further integration between procurement and supplier quality modules.

---

## 💡 Business Value

The Supplier Management System provides a unified digital environment connecting **Procurement, Purchasing, Supplier Management, and Supplier Quality Assurance**.

By integrating these business processes into a single platform, the system supports better decision-making, improves process visibility, strengthens supplier quality control, and reduces dependency on manual record management.

---

## 👨‍💻 Project Development

**Project:** Supplier Management System – Purchasing

**Technology:** Python | Flask | Microsoft SQL Server

**Focus Areas:** Supplier Management | Procurement | Purchasing | Supplier Quality | Process Automation

*Designed and developed to support efficient, transparent, and digitally managed supplier and purchasing operations.*

---

\<p align="center">   \<b>🏭 Connecting Suppliers, Purchasing & Quality Through Digital Transformation.\</b>   \<br>\<br>   ⭐ If you find this project interesting, don't forget to give it a star! \</p>
