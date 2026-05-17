# 🏥 CareWell Medical Center — Hospital Management System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688?style=for-the-badge&logo=fastapi)
![Jinja2](https://img.shields.io/badge/Jinja2-3.x-B41717?style=for-the-badge)
![ReportLab](https://img.shields.io/badge/ReportLab-PDF-red?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

A full-featured, lightweight **Hospital Management System** built with **FastAPI** and **Jinja2**, featuring branded PDF report generation for every module.

**Hospital:** CareWell Medical Center (CMC)  
**Color Theme:** White & Sea Green

</div>

---

## 📋 Table of Contents

- [Features](#-features)
- [Screenshots](#-screenshots)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Running the App](#-running-the-app)
- [PDF Reports](#-pdf-reports)
- [Modules Overview](#-modules-overview)
- [Demo Data](#-demo-data)
- [Compatibility](#-compatibility)
- [Contributing](#-contributing)
- [License](#-license)

---

## ✨ Features

- 🏠 **Dashboard** — Live stats: patients, doctors, today's appointments, total revenue
- 🧑‍⚕️ **Patient Management** — Register patients, view full records, download patient cards
- 👨‍⚕️ **Doctor Management** — Add doctors with specializations and schedules
- 📅 **Appointment Booking** — Book, update status inline, download appointment slips
- 💊 **Prescriptions** — Write detailed prescriptions with medicines list, download PDFs
- 🧾 **Billing & Invoicing** — Generate invoices, mark as paid, download invoice PDFs
- 📊 **Reports** — Full hospital summary report downloadable as a single PDF
- 📄 **All reports are downloadable as branded PDFs** with CMC letterhead, logo, header & footer

---

## 🖥️ Screenshots

> Dashboard — white & sea green UI with live statistics

```
┌─────────────────────────────────────────────────────┐
│  ✚ CareWell Medical Center CMC    [Sidebar Nav]     │
├──────────┬──────────────────────────────────────────┤
│ 🏠 Home  │  📊 Total Patients  │  👨‍⚕️ Doctors       │
│ 🧑 Pats  │  📅 Today Appts    │  💰 Revenue         │
│ 👨 Docs  ├──────────────────────────────────────────┤
│ 📅 Appts │  Recent Patients    Recent Appointments  │
│ 💊 Rx    │  ─────────────────  ──────────────────── │
│ 🧾 Bill  │  Ahmed Khan         A0001 | Scheduled    │
│ 📊 Rpts  │  Fatima Rizvi       A0002 | Completed    │
└──────────┴──────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Web Framework | [FastAPI](https://fastapi.tiangolo.com/) |
| Template Engine | [Jinja2](https://jinja.palletsprojects.com/) (direct, no Starlette wrapper) |
| PDF Generation | [ReportLab](https://www.reportlab.com/) |
| Server | [Uvicorn](https://www.uvicorn.org/) |
| Data Storage | JSON files (no database required) |
| Frontend | Pure HTML + CSS (no frameworks) |
| Python | 3.9+ (tested on 3.14) |

---

## 📁 Project Structure

```
cmc/
│
├── main.py                  # FastAPI app — all routes & logic
├── pdf_generator.py         # ReportLab PDF generation for all modules
├── seed.py                  # Demo data seeder (optional)
│
├── templates/               # Jinja2 HTML templates
│   ├── base.html            # Base layout with sidebar & topbar
│   ├── dashboard.html
│   ├── patients.html
│   ├── patient_form.html
│   ├── patient_detail.html
│   ├── doctors.html
│   ├── doctor_form.html
│   ├── appointments.html
│   ├── appointment_form.html
│   ├── prescriptions.html
│   ├── prescription_form.html
│   ├── billing.html
│   ├── billing_form.html
│   └── reports.html
│
├── data/                    # JSON data files (auto-created)
│   ├── patients.json
│   ├── doctors.json
│   ├── appointments.json
│   ├── prescriptions.json
│   └── bills.json
│
├── reports/                 # Generated PDF files (auto-created)
├── static/                  # Static assets (auto-created)
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.9 or higher
- pip

### Installation

**1. Clone the repository**

```bash
git clone https://github.com/your-username/carewell-cmc.git
cd carewell-cmc
```

**2. Install dependencies**

```bash
pip install fastapi uvicorn reportlab python-multipart jinja2
```

Or using a requirements file:

```bash
pip install -r requirements.txt
```

**3. (Optional) Load demo data**

```bash
python seed.py
```

This populates the app with sample patients, doctors, appointments, prescriptions, and bills so you can explore all features immediately.

---

## ▶️ Running the App

```bash
python -m uvicorn main:app --reload --port 8000
```

Then open your browser at:

```
http://localhost:8000
```

> **Note:** Use `python -m uvicorn` (not just `uvicorn`) to ensure it uses your active Python environment — especially important on Windows.

---

## 📄 PDF Reports

Every module generates a professionally branded PDF with:

- ✚ **CMC letterhead** — sea green header with hospital name, address & contact
- 📄 **Page numbers** and generation timestamp
- 🎨 **Sea green & white color scheme** throughout
- 📋 **Structured data tables** with alternating row colors

| Module | PDF Content |
|---|---|
| Patient Card | Full patient info + medical history |
| Appointment Slip | Appointment details + status indicator |
| Prescription | Diagnosis, medicines table, instructions, follow-up |
| Invoice | Services rendered, total amount, payment status |
| Hospital Summary | Overview stats + recent patients + full doctor list |

PDFs are saved to the `reports/` folder and served for direct download.

---

## 📦 Modules Overview

### 🧑‍⚕️ Patients
- Register new patients (name, age, gender, blood group, contact, medical history)
- View detailed patient profile with linked prescriptions and bills
- Download patient registration card as PDF

### 👨‍⚕️ Doctors
- Add doctors with specialization, experience, schedule
- List all medical staff

### 📅 Appointments
- Book appointments linking a patient to a doctor
- Update appointment status (Scheduled / Completed / Cancelled) inline
- Download appointment confirmation slip as PDF

### 💊 Prescriptions
- Write prescriptions with diagnosis, multi-line medicines, instructions, follow-up date
- Linked to patient and doctor records
- Download formatted prescription PDF

### 🧾 Billing
- Generate itemized invoices for services rendered
- Mark bills as Paid with one click
- Download printable invoice PDF

### 📊 Reports
- View hospital-wide statistics
- Download a full summary PDF covering all patients, doctors, appointments, and revenue

---

## 🌱 Demo Data

Run `python seed.py` to load the following sample records:

| Type | Records |
|---|---|
| Doctors | 3 (Cardiologist, General Physician, Pediatrician) |
| Patients | 3 (with medical histories) |
| Appointments | 3 (mix of Completed & Scheduled) |
| Prescriptions | 1 (with medicines list) |
| Bills | 2 (one Paid, one Pending) |

---

## ✅ Compatibility

| Environment | Status |
|---|---|
| Python 3.9 – 3.13 | ✅ Fully supported |
| Python 3.14 | ✅ Supported (uses direct Jinja2 — bypasses Starlette wrapper bug) |
| Windows | ✅ |
| macOS | ✅ |
| Linux | ✅ |

> **Python 3.14 note:** This project uses `jinja2.Environment` directly instead of FastAPI/Starlette's `Jinja2Templates` wrapper, which has a known incompatibility with Python 3.14 due to dict hashing changes.

---

## 📝 Requirements

Create a `requirements.txt` with:

```
fastapi
uvicorn
reportlab
python-multipart
jinja2
```

---

## 🤝 Contributing

Contributions are welcome! Here are some ideas for improvement:

- [ ] Add user authentication (login/logout)
- [ ] SQLite or PostgreSQL database integration
- [ ] Patient search and filtering
- [ ] Appointment calendar view
- [ ] Email notifications for appointments
- [ ] Lab results module
- [ ] Inventory / pharmacy module
- [ ] Docker support

To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m 'Add your feature'`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

---

## 📜 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

Made with ❤️ for **CareWell Medical Center CMC**

*Quality Care, Every Time*


#python -m uvicorn main:app --reload --port 8000

</div>
