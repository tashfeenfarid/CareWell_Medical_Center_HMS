from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch, cm
from reportlab.pdfgen import canvas
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from pathlib import Path
from datetime import datetime

# Brand colours
SEA_GREEN  = colors.HexColor("#20B2AA")
DARK_GREEN = colors.HexColor("#148F87")
LIGHT_MINT = colors.HexColor("#E0F7F5")
WHITE      = colors.white
DARK_GREY  = colors.HexColor("#2C3E50")
MID_GREY   = colors.HexColor("#7F8C8D")

HOSPITAL = "CareWell Medical Center"
SUBTITLE = "CMC — Quality Care, Every Time"
ADDRESS  = "123 Health Avenue, Medical District | Phone: +92-21-3456-7890"
EMAIL    = "info@carewellcmc.pk"


def _header_footer(c, doc):
    """Draw branded header + footer on every page."""
    w, h = A4
    c.saveState()

    # ── Header bar ────────────────────────────────────────────────────────────
    c.setFillColor(SEA_GREEN)
    c.rect(0, h - 90, w, 90, fill=True, stroke=False)

    # Cross symbol
    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 28)
    c.drawString(30, h - 55, "✚")

    # Hospital name
    c.setFont("Helvetica-Bold", 18)
    c.drawString(70, h - 45, HOSPITAL)
    c.setFont("Helvetica", 9)
    c.drawString(70, h - 58, SUBTITLE)
    c.setFont("Helvetica", 8)
    c.drawString(70, h - 70, ADDRESS)
    c.drawString(70, h - 81, EMAIL)

    # Page number (right side)
    c.setFont("Helvetica", 8)
    c.drawRightString(w - 30, h - 60, f"Page {doc.page}")
    c.drawRightString(w - 30, h - 72, datetime.now().strftime("%d %b %Y  %H:%M"))

    # ── Footer bar ────────────────────────────────────────────────────────────
    c.setFillColor(SEA_GREEN)
    c.rect(0, 0, w, 30, fill=True, stroke=False)
    c.setFillColor(WHITE)
    c.setFont("Helvetica", 8)
    c.drawCentredString(w / 2, 10, f"{HOSPITAL}  •  {ADDRESS}  •  {EMAIL}")

    c.restoreState()


def _base_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle("CMCTitle",
        fontSize=16, fontName="Helvetica-Bold", textColor=DARK_GREEN,
        spaceAfter=6, alignment=TA_CENTER))
    styles.add(ParagraphStyle("CMCHeading",
        fontSize=11, fontName="Helvetica-Bold", textColor=DARK_GREEN,
        spaceAfter=4, spaceBefore=10))
    styles.add(ParagraphStyle("CMCLabel",
        fontSize=9, fontName="Helvetica-Bold", textColor=MID_GREY))
    styles.add(ParagraphStyle("CMCValue",
        fontSize=10, fontName="Helvetica", textColor=DARK_GREY))
    styles.add(ParagraphStyle("CMCSmall",
        fontSize=8, fontName="Helvetica", textColor=MID_GREY, alignment=TA_CENTER))
    return styles


def _info_table(rows):
    """Two-column info grid with label | value pairs."""
    data = [[Paragraph(f"<b>{lbl}</b>", ParagraphStyle("lbl", fontSize=9, textColor=MID_GREY, fontName="Helvetica-Bold")),
             Paragraph(str(val), ParagraphStyle("val", fontSize=10, textColor=DARK_GREY, fontName="Helvetica"))]
            for lbl, val in rows]
    t = Table(data, colWidths=[2.5*cm*3, None])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0),(-1,-1), LIGHT_MINT),
        ("ROWBACKGROUNDS", (0,0),(-1,-1), [WHITE, LIGHT_MINT]),
        ("GRID", (0,0),(-1,-1), 0.4, colors.HexColor("#B2DFDB")),
        ("VALIGN", (0,0),(-1,-1), "MIDDLE"),
        ("TOPPADDING", (0,0),(-1,-1), 6),
        ("BOTTOMPADDING", (0,0),(-1,-1), 6),
        ("LEFTPADDING", (0,0),(-1,-1), 10),
    ]))
    return t


# ── Patient Report ─────────────────────────────────────────────────────────────
def generate_patient_pdf(patient, out_dir: Path) -> str:
    path = str(out_dir / f"Patient_{patient['id']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
        topMargin=110, bottomMargin=50, leftMargin=40, rightMargin=40)
    styles = _base_styles()
    story = [
        Paragraph("PATIENT REGISTRATION CARD", styles["CMCTitle"]),
        HRFlowable(width="100%", thickness=1.5, color=SEA_GREEN),
        Spacer(1, 12),
        _info_table([
            ("Patient ID",       patient.get("id","")),
            ("Full Name",        patient.get("name","")),
            ("Age",              patient.get("age","") + " years"),
            ("Gender",           patient.get("gender","")),
            ("Blood Group",      patient.get("blood_group","")),
            ("Phone",            patient.get("phone","")),
            ("Email",            patient.get("email","")),
            ("Address",          patient.get("address","")),
            ("Registration Date",patient.get("registered","")),
        ]),
        Spacer(1, 18),
        Paragraph("Medical History", styles["CMCHeading"]),
        HRFlowable(width="100%", thickness=0.5, color=SEA_GREEN),
        Spacer(1, 6),
        Paragraph(patient.get("medical_history","—") or "—", styles["CMCValue"]),
        Spacer(1, 30),
        Paragraph("Authorised by CareWell Medical Center CMC", styles["CMCSmall"]),
    ]
    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
    return path


# ── Appointment Slip ───────────────────────────────────────────────────────────
def generate_appointment_pdf(appt, out_dir: Path) -> str:
    path = str(out_dir / f"Appointment_{appt['id']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
        topMargin=110, bottomMargin=50, leftMargin=40, rightMargin=40)
    styles = _base_styles()

    status_color = {"Scheduled": "#1E88E5","Completed": "#43A047","Cancelled": "#E53935"}.get(appt.get("status",""), "#555")
    story = [
        Paragraph("APPOINTMENT CONFIRMATION SLIP", styles["CMCTitle"]),
        HRFlowable(width="100%", thickness=1.5, color=SEA_GREEN),
        Spacer(1, 12),
        _info_table([
            ("Appointment ID", appt.get("id","")),
            ("Patient Name",   appt.get("patient_name","")),
            ("Doctor",         "Dr. " + appt.get("doctor_name","")),
            ("Specialization", appt.get("specialization","")),
            ("Date",           appt.get("date","")),
            ("Time",           appt.get("time","")),
            ("Reason",         appt.get("reason","—") or "—"),
            ("Status",         appt.get("status","")),
        ]),
        Spacer(1, 20),
        Paragraph(
            f'Status: <font color="{status_color}"><b>{appt.get("status","")}</b></font>',
            ParagraphStyle("st", fontSize=11, fontName="Helvetica-Bold", alignment=TA_CENTER)),
        Spacer(1, 30),
        Paragraph("Please arrive 15 minutes before your scheduled appointment.", styles["CMCSmall"]),
        Spacer(1,4),
        Paragraph("Authorised by CareWell Medical Center CMC", styles["CMCSmall"]),
    ]
    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
    return path


# ── Prescription ───────────────────────────────────────────────────────────────
def generate_prescription_pdf(rx, out_dir: Path) -> str:
    path = str(out_dir / f"Prescription_{rx['id']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
        topMargin=110, bottomMargin=50, leftMargin=40, rightMargin=40)
    styles = _base_styles()

    medicines = rx.get("medicines","").split("\n")
    med_rows = [["#", "Medicine / Dosage"]]
    for i, m in enumerate(medicines, 1):
        if m.strip():
            med_rows.append([str(i), m.strip()])
    med_table = Table(med_rows, colWidths=[1*cm, None])
    med_table.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0), SEA_GREEN),
        ("TEXTCOLOR",(0,0),(-1,0), WHITE),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
        ("FONTSIZE",(0,0),(-1,0),9),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[WHITE, LIGHT_MINT]),
        ("GRID",(0,0),(-1,-1),0.4,colors.HexColor("#B2DFDB")),
        ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
        ("TOPPADDING",(0,0),(-1,-1),6),
        ("BOTTOMPADDING",(0,0),(-1,-1),6),
        ("LEFTPADDING",(0,0),(-1,-1),8),
    ]))

    story = [
        Paragraph("PRESCRIPTION", styles["CMCTitle"]),
        HRFlowable(width="100%", thickness=1.5, color=SEA_GREEN),
        Spacer(1,12),
        _info_table([
            ("Prescription ID", rx.get("id","")),
            ("Date",            rx.get("date","")),
            ("Patient",         rx.get("patient_name","")),
            ("Doctor",          "Dr. " + rx.get("doctor_name","")),
            ("Specialization",  rx.get("specialization","")),
            ("Diagnosis",       rx.get("diagnosis","")),
        ]),
        Spacer(1,16),
        Paragraph("Prescribed Medicines", styles["CMCHeading"]),
        HRFlowable(width="100%", thickness=0.5, color=SEA_GREEN),
        Spacer(1,6),
        med_table,
        Spacer(1,14),
        Paragraph("Instructions", styles["CMCHeading"]),
        HRFlowable(width="100%", thickness=0.5, color=SEA_GREEN),
        Spacer(1,6),
        Paragraph(rx.get("instructions","—") or "—", styles["CMCValue"]),
        Spacer(1,14),
        Paragraph("Follow-up Date", styles["CMCHeading"]),
        Paragraph(rx.get("follow_up","—") or "—", styles["CMCValue"]),
        Spacer(1,40),
        HRFlowable(width="40%", thickness=0.5, color=MID_GREY),
        Paragraph("Doctor's Signature", styles["CMCSmall"]),
        Spacer(1,8),
        Paragraph("Authorised by CareWell Medical Center CMC", styles["CMCSmall"]),
    ]
    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
    return path


# ── Invoice ────────────────────────────────────────────────────────────────────
def generate_billing_pdf(bill, out_dir: Path) -> str:
    path = str(out_dir / f"Invoice_{bill['id']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
        topMargin=110, bottomMargin=50, leftMargin=40, rightMargin=40)
    styles = _base_styles()

    services = bill.get("services","").split("\n")
    svc_rows = [["#", "Service Description", "Amount (PKR)"]]
    for i, s in enumerate(services, 1):
        if s.strip():
            svc_rows.append([str(i), s.strip(), ""])
    svc_rows.append(["", "TOTAL", f"PKR {float(bill.get('amount',0)):,.0f}"])
    svc_table = Table(svc_rows, colWidths=[1*cm, None, 3.5*cm])
    svc_table.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0), SEA_GREEN),
        ("TEXTCOLOR",(0,0),(-1,0), WHITE),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
        ("FONTSIZE",(0,0),(-1,0),9),
        ("ROWBACKGROUNDS",(0,1),(-1,-2),[WHITE, LIGHT_MINT]),
        ("BACKGROUND",(0,-1),(-1,-1), DARK_GREEN),
        ("TEXTCOLOR",(0,-1),(-1,-1), WHITE),
        ("FONTNAME",(0,-1),(-1,-1),"Helvetica-Bold"),
        ("ALIGN",(2,0),(2,-1),"RIGHT"),
        ("GRID",(0,0),(-1,-1),0.4,colors.HexColor("#B2DFDB")),
        ("TOPPADDING",(0,0),(-1,-1),7),
        ("BOTTOMPADDING",(0,0),(-1,-1),7),
        ("LEFTPADDING",(0,0),(-1,-1),8),
    ]))

    paid_color = "#43A047" if bill.get("status")=="Paid" else "#E53935"
    story = [
        Paragraph("INVOICE / BILL", styles["CMCTitle"]),
        HRFlowable(width="100%", thickness=1.5, color=SEA_GREEN),
        Spacer(1,12),
        _info_table([
            ("Invoice ID",    bill.get("id","")),
            ("Date",          bill.get("date","")),
            ("Patient",       bill.get("patient_name","")),
            ("Doctor",        "Dr. " + bill.get("doctor_name","")),
            ("Payment Status",bill.get("status","")),
        ]),
        Spacer(1,16),
        Paragraph("Services Rendered", styles["CMCHeading"]),
        HRFlowable(width="100%", thickness=0.5, color=SEA_GREEN),
        Spacer(1,6),
        svc_table,
        Spacer(1,14),
        Paragraph(
            f'Payment Status: <font color="{paid_color}"><b>{bill.get("status","")}</b></font>',
            ParagraphStyle("ps", fontSize=12, fontName="Helvetica-Bold", alignment=TA_CENTER)),
        Spacer(1,10),
        Paragraph(bill.get("notes","") or "", styles["CMCValue"]),
        Spacer(1,30),
        Paragraph("Thank you for choosing CareWell Medical Center CMC.", styles["CMCSmall"]),
        Spacer(1,4),
        Paragraph("Authorised by CareWell Medical Center CMC", styles["CMCSmall"]),
    ]
    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
    return path


# ── Summary Report ─────────────────────────────────────────────────────────────
def generate_report_pdf(data, out_dir: Path) -> str:
    from datetime import date
    path = str(out_dir / f"CMC_Report_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
        topMargin=110, bottomMargin=50, leftMargin=40, rightMargin=40)
    styles = _base_styles()

    patients     = data.get("patients",[])
    doctors      = data.get("doctors",[])
    appointments = data.get("appointments",[])
    bills        = data.get("bills",[])
    total_rev    = sum(float(b.get("amount",0)) for b in bills if b.get("status")=="Paid")
    pending      = sum(float(b.get("amount",0)) for b in bills if b.get("status")=="Pending")

    def stat_table(rows):
        t = Table(rows, colWidths=[None, 4*cm])
        t.setStyle(TableStyle([
            ("BACKGROUND",(0,0),(-1,0), SEA_GREEN),
            ("TEXTCOLOR",(0,0),(-1,0), WHITE),
            ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
            ("FONTSIZE",(0,0),(-1,-1),9),
            ("ROWBACKGROUNDS",(0,1),(-1,-1),[WHITE, LIGHT_MINT]),
            ("GRID",(0,0),(-1,-1),0.4,colors.HexColor("#B2DFDB")),
            ("ALIGN",(1,0),(1,-1),"CENTER"),
            ("TOPPADDING",(0,0),(-1,-1),6),
            ("BOTTOMPADDING",(0,0),(-1,-1),6),
            ("LEFTPADDING",(0,0),(-1,-1),8),
        ]))
        return t

    story = [
        Paragraph("HOSPITAL SUMMARY REPORT", styles["CMCTitle"]),
        Paragraph(f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M')}", styles["CMCSmall"]),
        HRFlowable(width="100%", thickness=1.5, color=SEA_GREEN),
        Spacer(1,14),

        # Overview
        Paragraph("Overview", styles["CMCHeading"]),
        HRFlowable(width="100%", thickness=0.5, color=SEA_GREEN),
        Spacer(1,6),
        stat_table([
            ["Metric", "Count / Value"],
            ["Total Patients", str(len(patients))],
            ["Total Doctors", str(len(doctors))],
            ["Total Appointments", str(len(appointments))],
            ["Completed Appointments", str(len([a for a in appointments if a.get("status")=="Completed"]))],
            ["Scheduled Appointments", str(len([a for a in appointments if a.get("status")=="Scheduled"]))],
            ["Total Bills", str(len(bills))],
            ["Total Revenue (Paid)", f"PKR {total_rev:,.0f}"],
            ["Pending Amount", f"PKR {pending:,.0f}"],
        ]),
        Spacer(1,18),

        # Recent patients
        Paragraph("Recent Patients (Last 10)", styles["CMCHeading"]),
        HRFlowable(width="100%", thickness=0.5, color=SEA_GREEN),
        Spacer(1,6),
    ]

    p_rows = [["ID","Name","Age","Gender","Blood Group","Phone"]]
    for p in patients[-10:][::-1]:
        p_rows.append([p.get("id",""), p.get("name",""), p.get("age",""),
                       p.get("gender",""), p.get("blood_group",""), p.get("phone","")])
    pt = Table(p_rows, colWidths=[1.2*cm, None, 1*cm, 1.5*cm, 1.5*cm, 2.5*cm])
    pt.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0), SEA_GREEN),
        ("TEXTCOLOR",(0,0),(-1,0), WHITE),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
        ("FONTSIZE",(0,0),(-1,-1),8),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[WHITE, LIGHT_MINT]),
        ("GRID",(0,0),(-1,-1),0.4,colors.HexColor("#B2DFDB")),
        ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
        ("LEFTPADDING",(0,0),(-1,-1),6),
    ]))
    story.append(pt)
    story.append(Spacer(1,18))

    # Doctors
    story.append(Paragraph("Medical Staff", styles["CMCHeading"]))
    story.append(HRFlowable(width="100%", thickness=0.5, color=SEA_GREEN))
    story.append(Spacer(1,6))
    d_rows = [["ID","Name","Specialization","Phone","Experience"]]
    for d in doctors:
        d_rows.append([d.get("id",""), "Dr. "+d.get("name",""), d.get("specialization",""),
                       d.get("phone",""), d.get("experience","")])
    dt = Table(d_rows, colWidths=[1.2*cm, None, 3*cm, 2.5*cm, 2*cm])
    dt.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0), SEA_GREEN),
        ("TEXTCOLOR",(0,0),(-1,0), WHITE),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
        ("FONTSIZE",(0,0),(-1,-1),8),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[WHITE, LIGHT_MINT]),
        ("GRID",(0,0),(-1,-1),0.4,colors.HexColor("#B2DFDB")),
        ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
        ("LEFTPADDING",(0,0),(-1,-1),6),
    ]))
    story.append(dt)
    story.append(Spacer(1,30))
    story.append(Paragraph("Authorised by CareWell Medical Center CMC", styles["CMCSmall"]))

    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
    return path
