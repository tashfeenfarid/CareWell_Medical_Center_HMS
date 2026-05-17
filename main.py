from fastapi import FastAPI, Request, Form, HTTPException, Cookie
from fastapi.responses import HTMLResponse, FileResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from jinja2 import Environment, FileSystemLoader
import json, os, tempfile
from datetime import datetime, date
from pathlib import Path
from typing import Optional
from auth import (
    UserSignup, UserLogin, UserInDB,
    hash_password, verify_password,
    create_session_cookie, decode_session_cookie, get_current_user
)
from pdf_generator import (
    generate_patient_pdf, generate_appointment_pdf,
    generate_prescription_pdf, generate_billing_pdf,
    generate_report_pdf
)

app = FastAPI(title="CareWell Medical Center CMC")
BASE    = Path(__file__).parent
TMP     = Path(tempfile.gettempdir())
REPORTS = TMP / "cmc_reports"
REPORTS.mkdir(exist_ok=True)
STATIC  = BASE / "static"
STATIC.mkdir(exist_ok=True)

app.mount("/static", StaticFiles(directory=str(STATIC)), name="static")

jinja = Environment(loader=FileSystemLoader(str(BASE / "templates")), autoescape=True)

def render(tpl: str, request: Request = None, **ctx) -> HTMLResponse:
    user = get_current_user(request) if request else None
    ctx.setdefault("current_user", user)
    ctx.setdefault("active", "")
    return HTMLResponse(jinja.get_template(tpl).render(**ctx))

# ── In-memory store ────────────────────────────────────────────────────────────
_store = {
    "users": [
        # Default admin account: admin / admin123
        {
            "id": "U0001", "full_name": "CMC Administrator",
            "email": "admin@carewellcmc.pk", "username": "admin",
            "password_hash": hash_password("admin123"),
            "role": "admin", "created": "2024-01-01"
        }
    ],
    "doctors": [
        {"id":"D0001","name":"Aisha Siddiqui","specialization":"Cardiologist","phone":"+92-21-3456-0001","email":"aisha@carewellcmc.pk","experience":"12 years","schedule":"Mon–Fri 9am–4pm","available":True},
        {"id":"D0002","name":"Khalid Mehmood","specialization":"General Physician","phone":"+92-21-3456-0002","email":"khalid@carewellcmc.pk","experience":"8 years","schedule":"Mon–Sat 10am–6pm","available":True},
        {"id":"D0003","name":"Sara Nawaz","specialization":"Pediatrician","phone":"+92-21-3456-0003","email":"sara@carewellcmc.pk","experience":"6 years","schedule":"Tue–Sat 9am–3pm","available":True},
    ],
    "patients": [
        {"id":"P0001","name":"Ahmed Khan","age":"45","gender":"Male","phone":"+92-300-1111111","email":"ahmed@email.com","address":"Block 5, Gulshan-e-Iqbal, Karachi","blood_group":"B+","medical_history":"Hypertension, Type 2 Diabetes","registered":"2024-01-10"},
        {"id":"P0002","name":"Fatima Rizvi","age":"32","gender":"Female","phone":"+92-300-2222222","email":"fatima@email.com","address":"DHA Phase 6, Karachi","blood_group":"O+","medical_history":"Asthma","registered":"2024-02-15"},
    ],
    "appointments": [
        {"id":"A0001","patient_id":"P0001","patient_name":"Ahmed Khan","doctor_id":"D0001","doctor_name":"Aisha Siddiqui","specialization":"Cardiologist","date":"2024-05-15","time":"10:00","reason":"Routine cardiac check-up","status":"Completed","booked_by":"admin"},
        {"id":"A0002","patient_id":"P0002","patient_name":"Fatima Rizvi","doctor_id":"D0002","doctor_name":"Khalid Mehmood","specialization":"General Physician","date":"2025-05-15","time":"11:30","reason":"Flu symptoms","status":"Scheduled","booked_by":"admin"},
    ],
    "prescriptions": [
        {"id":"RX0001","patient_id":"P0001","patient_name":"Ahmed Khan","doctor_id":"D0001","doctor_name":"Aisha Siddiqui","specialization":"Cardiologist","diagnosis":"Hypertension — Stage 1","medicines":"Amlodipine 5mg – 1 tablet daily\nLosartan 50mg – 1 tablet daily\nAspirin 75mg – 1 tablet daily","instructions":"Reduce salt intake. Monitor BP daily.","follow_up":"2025-06-15","date":"2024-05-15"},
    ],
    "bills": [
        {"id":"B0001","patient_id":"P0001","patient_name":"Ahmed Khan","doctor_id":"D0001","doctor_name":"Aisha Siddiqui","services":"Consultation Fee\nECG\nMedicines","amount":"4500","status":"Paid","notes":"","date":"2024-05-15"},
        {"id":"B0002","patient_id":"P0002","patient_name":"Fatima Rizvi","doctor_id":"D0002","doctor_name":"Khalid Mehmood","services":"Consultation Fee\nBlood Test","amount":"2000","status":"Pending","notes":"","date":"2025-05-15"},
    ],
}

def load(name): return _store.get(name, [])
def save(name, data): _store[name] = data
def next_id(items, prefix=""):
    nums = [int(i["id"].replace(prefix,"")) for i in items if i["id"].startswith(prefix)] if items else [0]
    return f"{prefix}{max(nums)+1:04d}"

# ══════════════════════════════════════════════════════════════════════════════
# PUBLIC ROUTES — no login required
# ══════════════════════════════════════════════════════════════════════════════

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    doctors = load("doctors")
    user = get_current_user(request)
    if user and user.get("role") == "admin":
        return RedirectResponse("/admin", status_code=302)
    if user:
        return RedirectResponse("/dashboard", status_code=302)
    return render("home.html", request=request, doctors=doctors, active="home")

@app.get("/book", response_class=HTMLResponse)
async def public_book(request: Request):
    return render("public_book.html", request=request,
                  doctors=load("doctors"), active="book")

@app.post("/book")
async def public_book_submit(
    request: Request,
    patient_name: str = Form(...), patient_phone: str = Form(...),
    patient_email: str = Form(""), doctor_id: str = Form(...),
    date_: str = Form(..., alias="date"), time_: str = Form(..., alias="time"),
    reason: str = Form("")
):
    user = get_current_user(request)
    appointments = load("appointments")
    patients     = load("patients")
    doctors      = load("doctors")
    d = next((x for x in doctors if x["id"] == doctor_id), {})

    # Auto-create patient record
    existing_p = next((p for p in patients if p.get("phone") == patient_phone), None)
    if existing_p:
        pid = existing_p["id"]
    else:
        pid = next_id(patients, "P")
        patients.append({"id": pid, "name": patient_name, "age": "", "gender": "",
                         "phone": patient_phone, "email": patient_email, "address": "",
                         "blood_group": "", "medical_history": "", "registered": date.today().isoformat()})
        save("patients", patients)

    a = {"id": next_id(appointments, "A"), "patient_id": pid,
         "patient_name": patient_name, "doctor_id": doctor_id,
         "doctor_name": d.get("name",""), "specialization": d.get("specialization",""),
         "date": date_, "time": time_, "reason": reason, "status": "Scheduled",
         "booked_by": user["username"] if user else "guest"}
    appointments.append(a)
    save("appointments", appointments)
    return render("booking_success.html", request=request,
                  appointment=a, doctor=d)

# ══════════════════════════════════════════════════════════════════════════════
# AUTH ROUTES
# ══════════════════════════════════════════════════════════════════════════════

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    if get_current_user(request):
        return RedirectResponse("/", status_code=302)
    return render("login.html", request=request, error=None)

@app.post("/login")
async def login_submit(
    request: Request,
    username: str = Form(...), password: str = Form(...)
):
    users = load("users")
    u = next((x for x in users if x["username"] == username.lower()), None)
    if not u or not verify_password(password, u["password_hash"]):
        return render("login.html", request=request, error="Invalid username or password.")
    token = create_session_cookie(u)
    redirect_to = "/admin" if u["role"] == "admin" else "/dashboard"
    resp = RedirectResponse(redirect_to, status_code=303)
    resp.set_cookie("cmc_session", token, httponly=True, samesite="lax", max_age=60*60*8)
    return resp

@app.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    if get_current_user(request):
        return RedirectResponse("/", status_code=302)
    return render("signup.html", request=request, error=None)

@app.post("/signup")
async def signup_submit(
    request: Request,
    full_name: str = Form(...), email: str = Form(...),
    username: str = Form(...), password: str = Form(...),
    confirm_password: str = Form(...)
):
    errors = []
    if len(username) < 3 or not username.replace("_","").replace("-","").isalnum():
        errors.append("Username must be at least 3 alphanumeric characters.")
    if len(password) < 6:
        errors.append("Password must be at least 6 characters.")
    if password != confirm_password:
        errors.append("Passwords do not match.")
    if not full_name.strip():
        errors.append("Full name is required.")

    users = load("users")
    if any(u["username"] == username.lower() for u in users):
        errors.append("Username already taken.")
    if any(u["email"] == email.lower() for u in users):
        errors.append("Email already registered.")

    if errors:
        return render("signup.html", request=request, error=" ".join(errors))

    new_user = {
        "id": next_id(users, "U"),
        "full_name": full_name.strip(),
        "email": email.lower(),
        "username": username.lower(),
        "password_hash": hash_password(password),
        "role": "user",
        "created": date.today().isoformat()
    }
    users.append(new_user)
    save("users", users)
    token = create_session_cookie(new_user)
    resp = RedirectResponse("/dashboard", status_code=303)
    resp.set_cookie("cmc_session", token, httponly=True, samesite="lax", max_age=60*60*8)
    return resp

@app.get("/logout")
async def logout():
    resp = RedirectResponse("/", status_code=302)
    resp.delete_cookie("cmc_session")
    return resp

# ══════════════════════════════════════════════════════════════════════════════
# USER DASHBOARD (logged-in users)
# ══════════════════════════════════════════════════════════════════════════════

@app.get("/dashboard", response_class=HTMLResponse)
async def user_dashboard(request: Request):
    user = get_current_user(request)
    if not user: return RedirectResponse("/login", status_code=302)
    if user["role"] == "admin": return RedirectResponse("/admin", status_code=302)
    appointments = [a for a in load("appointments") if a.get("booked_by") == user["username"]]
    doctors = load("doctors")
    return render("user_dashboard.html", request=request,
                  appointments=appointments[::-1], doctors=doctors, active="dashboard")

@app.get("/my-appointments", response_class=HTMLResponse)
async def my_appointments(request: Request):
    user = get_current_user(request)
    if not user: return RedirectResponse("/login", status_code=302)
    appointments = [a for a in load("appointments") if a.get("booked_by") == user["username"]]
    return render("my_appointments.html", request=request,
                  appointments=appointments[::-1], active="appointments")

@app.get("/my-appointments/{aid}/pdf")
async def my_appointment_pdf(aid: str, request: Request):
    user = get_current_user(request)
    if not user: return RedirectResponse("/login", status_code=302)
    appointments = load("appointments")
    a = next((x for x in appointments if x["id"] == aid), None)
    if not a: raise HTTPException(404)
    path = generate_appointment_pdf(a, REPORTS)
    return FileResponse(path, media_type="application/pdf", filename=f"Appointment_{aid}.pdf")

# ══════════════════════════════════════════════════════════════════════════════
# ADMIN ROUTES — admin only
# ══════════════════════════════════════════════════════════════════════════════

def admin_only(request: Request):
    user = get_current_user(request)
    if not user: return None, RedirectResponse("/login", status_code=302)
    if user["role"] != "admin": return None, RedirectResponse("/dashboard", status_code=302)
    return user, None

@app.get("/admin", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    patients     = load("patients")
    appointments = load("appointments")
    doctors      = load("doctors")
    bills        = load("bills")
    users        = load("users")
    today        = date.today().isoformat()
    today_appts  = [a for a in appointments if a.get("date") == today]
    total_revenue = sum(float(b.get("amount",0)) for b in bills if b.get("status")=="Paid")
    return render("admin_dashboard.html", request=request,
        active="dashboard",
        total_patients=len(patients), total_doctors=len(doctors),
        today_appointments=len(today_appts), total_revenue=f"{total_revenue:,.0f}",
        total_users=len([u for u in users if u["role"]=="user"]),
        recent_patients=patients[-5:][::-1],
        recent_appointments=appointments[-5:][::-1],
    )

# ── Admin: Patients ─────────────────────────────────────────────────────────
@app.get("/admin/patients", response_class=HTMLResponse)
async def admin_patients(request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    return render("patients.html", request=request, patients=load("patients")[::-1], active="patients")

@app.get("/admin/patients/new", response_class=HTMLResponse)
async def admin_patient_new(request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    return render("patient_form.html", request=request, patient=None, active="patients")

@app.post("/admin/patients/new")
async def admin_patient_create(
    request: Request,
    name: str = Form(...), age: str = Form(...), gender: str = Form(...),
    phone: str = Form(...), email: str = Form(""), address: str = Form(""),
    blood_group: str = Form(""), medical_history: str = Form("")
):
    user, redir = admin_only(request)
    if redir: return redir
    patients = load("patients")
    p = {"id": next_id(patients,"P"), "name": name, "age": age, "gender": gender,
         "phone": phone, "email": email, "address": address, "blood_group": blood_group,
         "medical_history": medical_history, "registered": date.today().isoformat()}
    patients.append(p); save("patients", patients)
    return RedirectResponse("/admin/patients", status_code=303)

@app.get("/admin/patients/{pid}", response_class=HTMLResponse)
async def admin_patient_detail(request: Request, pid: str):
    user, redir = admin_only(request)
    if redir: return redir
    patients = load("patients")
    p = next((x for x in patients if x["id"]==pid), None)
    if not p: raise HTTPException(404)
    prescriptions = [x for x in load("prescriptions") if x.get("patient_id")==pid]
    bills = [x for x in load("bills") if x.get("patient_id")==pid]
    return render("patient_detail.html", request=request, patient=p,
                  prescriptions=prescriptions, bills=bills, active="patients")

@app.get("/admin/patients/{pid}/pdf")
async def admin_patient_pdf(pid: str, request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    patients = load("patients")
    p = next((x for x in patients if x["id"]==pid), None)
    if not p: raise HTTPException(404)
    path = generate_patient_pdf(p, REPORTS)
    return FileResponse(path, media_type="application/pdf", filename=f"Patient_{pid}.pdf")

# ── Admin: Doctors ──────────────────────────────────────────────────────────
@app.get("/admin/doctors", response_class=HTMLResponse)
async def admin_doctors(request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    return render("doctors.html", request=request, doctors=load("doctors")[::-1], active="doctors")

@app.get("/admin/doctors/new", response_class=HTMLResponse)
async def admin_doctor_new(request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    return render("doctor_form.html", request=request, doctor=None, active="doctors")

@app.post("/admin/doctors/new")
async def admin_doctor_create(
    request: Request,
    name: str = Form(...), specialization: str = Form(...),
    phone: str = Form(...), email: str = Form(""),
    experience: str = Form(""), schedule: str = Form("")
):
    user, redir = admin_only(request)
    if redir: return redir
    doctors = load("doctors")
    d = {"id": next_id(doctors,"D"), "name": name, "specialization": specialization,
         "phone": phone, "email": email, "experience": experience,
         "schedule": schedule, "available": True}
    doctors.append(d); save("doctors", doctors)
    return RedirectResponse("/admin/doctors", status_code=303)

# ── Admin: Appointments ─────────────────────────────────────────────────────
@app.get("/admin/appointments", response_class=HTMLResponse)
async def admin_appointments(request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    return render("appointments.html", request=request,
                  appointments=load("appointments")[::-1], active="appointments")

@app.get("/admin/appointments/new", response_class=HTMLResponse)
async def admin_appt_new(request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    return render("appointment_form.html", request=request,
                  patients=load("patients"), doctors=load("doctors"), active="appointments")

@app.post("/admin/appointments/new")
async def admin_appt_create(
    request: Request,
    patient_id: str = Form(...), doctor_id: str = Form(...),
    date_: str = Form(..., alias="date"), time_: str = Form(..., alias="time"),
    reason: str = Form(""), status: str = Form("Scheduled")
):
    user, redir = admin_only(request)
    if redir: return redir
    appointments = load("appointments")
    patients = load("patients"); doctors = load("doctors")
    p = next((x for x in patients if x["id"]==patient_id), {})
    d = next((x for x in doctors  if x["id"]==doctor_id),  {})
    a = {"id": next_id(appointments,"A"), "patient_id": patient_id,
         "patient_name": p.get("name",""), "doctor_id": doctor_id,
         "doctor_name": d.get("name",""), "specialization": d.get("specialization",""),
         "date": date_, "time": time_, "reason": reason, "status": status,
         "booked_by": user["username"]}
    appointments.append(a); save("appointments", appointments)
    return RedirectResponse("/admin/appointments", status_code=303)

@app.post("/admin/appointments/{aid}/status")
async def admin_appt_status(request: Request, aid: str, status: str = Form(...)):
    user, redir = admin_only(request)
    if redir: return redir
    appointments = load("appointments")
    for a in appointments:
        if a["id"] == aid: a["status"] = status
    save("appointments", appointments)
    return RedirectResponse("/admin/appointments", status_code=303)

@app.get("/admin/appointments/{aid}/pdf")
async def admin_appt_pdf(aid: str, request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    a = next((x for x in load("appointments") if x["id"]==aid), None)
    if not a: raise HTTPException(404)
    path = generate_appointment_pdf(a, REPORTS)
    return FileResponse(path, media_type="application/pdf", filename=f"Appointment_{aid}.pdf")

# ── Admin: Prescriptions ────────────────────────────────────────────────────
@app.get("/admin/prescriptions", response_class=HTMLResponse)
async def admin_prescriptions(request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    return render("prescriptions.html", request=request,
                  prescriptions=load("prescriptions")[::-1], active="prescriptions")

@app.get("/admin/prescriptions/new", response_class=HTMLResponse)
async def admin_rx_new(request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    return render("prescription_form.html", request=request,
                  patients=load("patients"), doctors=load("doctors"), active="prescriptions")

@app.post("/admin/prescriptions/new")
async def admin_rx_create(
    request: Request,
    patient_id: str = Form(...), doctor_id: str = Form(...),
    diagnosis: str = Form(...), medicines: str = Form(...),
    instructions: str = Form(""), follow_up: str = Form("")
):
    user, redir = admin_only(request)
    if redir: return redir
    prescriptions = load("prescriptions")
    patients = load("patients"); doctors = load("doctors")
    p = next((x for x in patients if x["id"]==patient_id), {})
    d = next((x for x in doctors  if x["id"]==doctor_id),  {})
    rx = {"id": next_id(prescriptions,"RX"), "patient_id": patient_id,
          "patient_name": p.get("name",""), "doctor_id": doctor_id,
          "doctor_name": d.get("name",""), "specialization": d.get("specialization",""),
          "diagnosis": diagnosis, "medicines": medicines,
          "instructions": instructions, "follow_up": follow_up,
          "date": date.today().isoformat()}
    prescriptions.append(rx); save("prescriptions", prescriptions)
    return RedirectResponse("/admin/prescriptions", status_code=303)

@app.get("/admin/prescriptions/{rxid}/pdf")
async def admin_rx_pdf(rxid: str, request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    rx = next((x for x in load("prescriptions") if x["id"]==rxid), None)
    if not rx: raise HTTPException(404)
    path = generate_prescription_pdf(rx, REPORTS)
    return FileResponse(path, media_type="application/pdf", filename=f"Prescription_{rxid}.pdf")

# ── Admin: Billing ──────────────────────────────────────────────────────────
@app.get("/admin/billing", response_class=HTMLResponse)
async def admin_billing(request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    return render("billing.html", request=request, bills=load("bills")[::-1], active="billing")

@app.get("/admin/billing/new", response_class=HTMLResponse)
async def admin_bill_new(request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    return render("billing_form.html", request=request,
                  patients=load("patients"), doctors=load("doctors"), active="billing")

@app.post("/admin/billing/new")
async def admin_bill_create(
    request: Request,
    patient_id: str = Form(...), doctor_id: str = Form(...),
    services: str = Form(...), amount: str = Form(...),
    status: str = Form("Pending"), notes: str = Form("")
):
    user, redir = admin_only(request)
    if redir: return redir
    bills = load("bills"); patients = load("patients"); doctors = load("doctors")
    p = next((x for x in patients if x["id"]==patient_id), {})
    d = next((x for x in doctors  if x["id"]==doctor_id),  {})
    b = {"id": next_id(bills,"B"), "patient_id": patient_id,
         "patient_name": p.get("name",""), "doctor_id": doctor_id,
         "doctor_name": d.get("name",""), "services": services,
         "amount": amount, "status": status, "notes": notes,
         "date": date.today().isoformat()}
    bills.append(b); save("bills", bills)
    return RedirectResponse("/admin/billing", status_code=303)

@app.post("/admin/billing/{bid}/pay")
async def admin_bill_pay(bid: str, request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    bills = load("bills")
    for b in bills:
        if b["id"] == bid: b["status"] = "Paid"
    save("bills", bills)
    return RedirectResponse("/admin/billing", status_code=303)

@app.get("/admin/billing/{bid}/pdf")
async def admin_bill_pdf(bid: str, request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    b = next((x for x in load("bills") if x["id"]==bid), None)
    if not b: raise HTTPException(404)
    path = generate_billing_pdf(b, REPORTS)
    return FileResponse(path, media_type="application/pdf", filename=f"Invoice_{bid}.pdf")

# ── Admin: Users ────────────────────────────────────────────────────────────
@app.get("/admin/users", response_class=HTMLResponse)
async def admin_users(request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    users = [u for u in load("users") if u["role"] != "admin"]
    return render("admin_users.html", request=request, users=users[::-1], active="users")

@app.post("/admin/users/{uid}/delete")
async def admin_user_delete(uid: str, request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    users = [u for u in load("users") if u["id"] != uid or u["role"] == "admin"]
    save("users", users)
    return RedirectResponse("/admin/users", status_code=303)

@app.post("/admin/users/{uid}/role")
async def admin_user_role(uid: str, request: Request, role: str = Form(...)):
    user, redir = admin_only(request)
    if redir: return redir
    users = load("users")
    for u in users:
        if u["id"] == uid: u["role"] = role
    save("users", users)
    return RedirectResponse("/admin/users", status_code=303)

# ── Admin: Reports ──────────────────────────────────────────────────────────
@app.get("/admin/reports", response_class=HTMLResponse)
async def admin_reports(request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    patients = load("patients"); doctors = load("doctors")
    appointments = load("appointments"); bills = load("bills")
    total_revenue = sum(float(b.get("amount",0)) for b in bills if b.get("status")=="Paid")
    pending       = sum(float(b.get("amount",0)) for b in bills if b.get("status")=="Pending")
    return render("reports.html", request=request, active="reports",
        total_patients=len(patients), total_doctors=len(doctors),
        total_appointments=len(appointments),
        total_revenue=f"{total_revenue:,.0f}", pending_amount=f"{pending:,.0f}",
        completed=len([a for a in appointments if a.get("status")=="Completed"]),
        scheduled=len([a for a in appointments if a.get("status")=="Scheduled"]),
    )

@app.get("/admin/reports/summary/pdf")
async def admin_summary_pdf(request: Request):
    user, redir = admin_only(request)
    if redir: return redir
    data = {"patients": load("patients"), "doctors": load("doctors"),
            "appointments": load("appointments"), "bills": load("bills")}
    path = generate_report_pdf(data, REPORTS)
    return FileResponse(path, media_type="application/pdf", filename="CMC_Summary_Report.pdf")
