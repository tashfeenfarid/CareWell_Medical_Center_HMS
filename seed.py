import json
from pathlib import Path

DATA = Path("/home/claude/cmc/data")
DATA.mkdir(exist_ok=True)

doctors = [
    {"id":"D0001","name":"Aisha Siddiqui","specialization":"Cardiologist","phone":"+92-21-3456-0001","email":"aisha@carewellcmc.pk","experience":"12 years","schedule":"Mon–Fri 9am–4pm"},
    {"id":"D0002","name":"Khalid Mehmood","specialization":"General Physician","phone":"+92-21-3456-0002","email":"khalid@carewellcmc.pk","experience":"8 years","schedule":"Mon–Sat 10am–6pm"},
    {"id":"D0003","name":"Sara Nawaz","specialization":"Pediatrician","phone":"+92-21-3456-0003","email":"sara@carewellcmc.pk","experience":"6 years","schedule":"Tue–Sat 9am–3pm"},
]

patients = [
    {"id":"P0001","name":"Ahmed Khan","age":"45","gender":"Male","phone":"+92-300-1111111","email":"ahmed@email.com","address":"Block 5, Gulshan-e-Iqbal, Karachi","blood_group":"B+","medical_history":"Hypertension, Type 2 Diabetes","registered":"2024-01-10"},
    {"id":"P0002","name":"Fatima Rizvi","age":"32","gender":"Female","phone":"+92-300-2222222","email":"fatima@email.com","address":"DHA Phase 6, Karachi","blood_group":"O+","medical_history":"Asthma","registered":"2024-02-15"},
    {"id":"P0003","name":"Imran Shaikh","age":"58","gender":"Male","phone":"+92-300-3333333","email":"","address":"North Karachi, Block 10","blood_group":"A-","medical_history":"Heart disease, High cholesterol","registered":"2024-03-05"},
]

appointments = [
    {"id":"A0001","patient_id":"P0001","patient_name":"Ahmed Khan","doctor_id":"D0001","doctor_name":"Aisha Siddiqui","specialization":"Cardiologist","date":"2024-05-15","time":"10:00","reason":"Routine cardiac check-up","status":"Completed"},
    {"id":"A0002","patient_id":"P0002","patient_name":"Fatima Rizvi","doctor_id":"D0002","doctor_name":"Khalid Mehmood","specialization":"General Physician","date":"2025-05-15","time":"11:30","reason":"Flu symptoms","status":"Scheduled"},
    {"id":"A0003","patient_id":"P0003","patient_name":"Imran Shaikh","doctor_id":"D0001","doctor_name":"Aisha Siddiqui","specialization":"Cardiologist","date":"2025-05-16","time":"09:00","reason":"Post-surgery follow-up","status":"Scheduled"},
]

prescriptions = [
    {"id":"RX0001","patient_id":"P0001","patient_name":"Ahmed Khan","doctor_id":"D0001","doctor_name":"Aisha Siddiqui","specialization":"Cardiologist","diagnosis":"Hypertension — Stage 1","medicines":"Amlodipine 5mg – 1 tablet daily (morning)\nLosartan 50mg – 1 tablet daily (evening)\nAspirin 75mg – 1 tablet daily (after meal)","instructions":"Reduce salt intake. Avoid strenuous exercise. Monitor BP daily.","follow_up":"2025-06-15","date":"2024-05-15"},
]

bills = [
    {"id":"B0001","patient_id":"P0001","patient_name":"Ahmed Khan","doctor_id":"D0001","doctor_name":"Aisha Siddiqui","services":"Consultation Fee\nECG\nBlood Pressure Monitoring\nMedicines","amount":"4500","status":"Paid","notes":"Insurance claim submitted.","date":"2024-05-15"},
    {"id":"B0002","patient_id":"P0002","patient_name":"Fatima Rizvi","doctor_id":"D0002","doctor_name":"Khalid Mehmood","services":"Consultation Fee\nBlood Test - CBC","amount":"2000","status":"Pending","notes":"","date":"2025-05-15"},
]

for name, obj in [("doctors",doctors),("patients",patients),("appointments",appointments),("prescriptions",prescriptions),("bills",bills)]:
    (DATA / f"{name}.json").write_text(json.dumps(obj, indent=2))
    print(f"✓ {name}.json seeded")
print("Done!")
