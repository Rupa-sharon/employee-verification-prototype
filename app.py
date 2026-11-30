import streamlit as st
import pandas as pd
from io import BytesIO

st.set_page_config(page_title="My Benefits Check", page_icon="🩺", layout="centered")

st.markdown("""
<style>
.block-container {max-width: 760px; padding-top: 1.2rem; padding-bottom: 2rem;}
.hero {padding: 1.1rem; border-radius: 18px; background: #f2efff; color: #282044;}
.small {color:#666; font-size:.9rem;}
div[data-testid="stMetric"] {background:#f8f7fc; padding:12px; border-radius:12px;}
</style>
""", unsafe_allow_html=True)

st.title("🩺 My Benefits Check")
st.write("**A quick check today can help your health cover work smoothly.**")
st.caption("Demo prototype • Dummy employee information only")

# Synthetic roster only. No real employee information is used.
if "records" not in st.session_state:
    st.session_state.records = [
        {"employee_id":"NV1001","name":"Aarav Mehta","dob":"1998-04-12","email":"aarav.demo@example.com","department":"Operations","dependents":[{"name":"Mira Mehta","relationship":"Spouse","dob":"1999-08-03"}],"status":"Verified"},
        {"employee_id":"NV1002","name":"Diya Rao","dob":"1996-11-25","email":"diya.demo@example.com","department":"Finance","dependents":[],"status":"Pending"},
        {"employee_id":"NV1003","name":"Kabir Nair","dob":"1994-02-09","email":"kabir.demo@example.com","department":"Technology","dependents":[{"name":"Ishaan Nair","relationship":"Child","dob":"2021-06-18"}],"status":"Pending"},
        {"employee_id":"NV1004","name":"Anaya Das","dob":"1997-07-30","email":"anaya.demo@example.com","department":"People","dependents":[],"status":"Verified"},
        {"employee_id":"NV1005","name":"Vivaan Shah","dob":"1992-01-16","email":"vivaan.demo@example.com","department":"Sales","dependents":[],"status":"Pending"},
    ]

records = st.session_state.records
verified = sum(1 for r in records if r["status"] == "Verified")
total = len(records)
pct = round(verified / total * 100) if total else 0

st.markdown('<div class="hero"><b>Your team is making progress!</b><br>Every completed check helps HR send cleaner details to the benefits provider.</div>', unsafe_allow_html=True)
c1, c2 = st.columns(2)
c1.metric("Team verified", f"{pct}%")
c2.metric("Completed", f"{verified} of {total}")
st.progress(pct / 100 if total else 0)
st.caption(f"{total-verified} demo team members still have a check to complete. Please nudge your teammates.")

st.divider()
st.subheader("Verify your details")
ids = [r["employee_id"] for r in records]
selected_id = st.selectbox("Choose your demo employee profile", ids)
record = next(r for r in records if r["employee_id"] == selected_id)

with st.form("employee_check"):
    name = st.text_input("Full name", value=record["name"])
    dob = st.text_input("Date of birth (YYYY-MM-DD)", value=record["dob"], help="Use YYYY-MM-DD.")
    email = st.text_input("Work email", value=record["email"])
    department = st.text_input("Department", value=record["department"])
    st.markdown("**Dependents covered under your policy**")
    st.caption("Add your spouse or children if they should be included. Do not enter medical details.")
    deps = record["dependents"]
    dep_count = st.number_input("Number of dependents", min_value=0, max_value=5, value=len(deps), step=1)
    new_deps = []
    for i in range(int(dep_count)):
        existing = deps[i] if i < len(deps) else {"name":"","relationship":"Spouse","dob":""}
        st.markdown(f"Dependent {i+1}")
        d1, d2 = st.columns(2)
        dname = d1.text_input("Dependent full name", value=existing["name"], key=f"dep_name_{selected_id}_{i}")
        rel = d2.selectbox("Relationship", ["Spouse","Child","Other"], index=["Spouse","Child","Other"].index(existing["relationship"]) if existing["relationship"] in ["Spouse","Child","Other"] else 0, key=f"dep_rel_{selected_id}_{i}")
        ddob = st.text_input("Dependent date of birth (YYYY-MM-DD)", value=existing["dob"], key=f"dep_dob_{selected_id}_{i}")
        new_deps.append({"name":dname.strip(),"relationship":rel,"dob":ddob.strip()})
    confirm = st.checkbox("I have checked these details and confirm they are correct.")
    submitted = st.form_submit_button("Save and verify details", use_container_width=True)

if submitted:
    errors = []
    if not name.strip(): errors.append("Full name is required.")
    if not dob.strip(): errors.append("Date of birth is required.")
    elif len(dob) != 10 or dob[4:5] != "-" or dob[7:8] != "-": errors.append("Date of birth must use YYYY-MM-DD.")
    if not email.strip() or "@" not in email: errors.append("Enter a valid work email.")
    if not department.strip(): errors.append("Department is required.")
    for i, d in enumerate(new_deps, start=1):
        if not d["name"]: errors.append(f"Dependent {i}: name is required.")
        if not d["dob"] or len(d["dob"]) != 10 or d["dob"][4:5] != "-" or d["dob"][7:8] != "-":
            errors.append(f"Dependent {i}: date of birth must use YYYY-MM-DD.")
    if not confirm: errors.append("Please confirm that you checked the details.")
    if any(r["employee_id"] != selected_id and r["name"].strip().lower() == name.strip().lower() for r in records):
        errors.append("This name already appears in the demo roster. Please check with HR; do not create a second profile.")
    if errors:
        for e in errors: st.error(e)
    else:
        record.update({"name":name.strip(),"dob":dob.strip(),"email":email.strip(),"department":department.strip(),"dependents":new_deps,"status":"Verified"})
        st.session_state.records = records
        st.success("Your demo details have been saved and marked Verified.")
        st.rerun()

st.divider()
st.subheader("HR export")
st.write("Download the verified demo records as a clean CSV for HR review. Pending records are excluded.")
verified_records = [r for r in records if r["status"] == "Verified"]
rows = []
for r in verified_records:
    if r["dependents"]:
        for d in r["dependents"]:
            rows.append({"Employee ID":r["employee_id"],"Employee Name":r["name"],"Employee DOB":r["dob"],"Work Email":r["email"],"Department":r["department"],"Dependent Name":d["name"],"Relationship":d["relationship"],"Dependent DOB":d["dob"]})
    else:
        rows.append({"Employee ID":r["employee_id"],"Employee Name":r["name"],"Employee DOB":r["dob"],"Work Email":r["email"],"Department":r["department"],"Dependent Name":"","Relationship":"","Dependent DOB":""})
df = pd.DataFrame(rows, columns=["Employee ID","Employee Name","Employee DOB","Work Email","Department","Dependent Name","Relationship","Dependent DOB"])
csv = df.to_csv(index=False).encode("utf-8-sig")
st.download_button("⬇️ Download verified records (CSV)", data=csv, file_name="verified_employee_details_demo.csv", mime="text/csv", use_container_width=True, disabled=len(verified_records)==0)

with st.expander("Privacy and safety guardrails"):
    st.write("- Demo uses synthetic records only. Do not enter real employee information in this prototype.")
    st.write("- Collects identity and dependent details only; never asks for diagnoses, treatment, claims or other health information.")
    st.write("- In production, use authenticated access, encryption, role-based permissions, audit logs, retention limits and HR-approved consent wording.")
    st.write("- HR must review the export before sending it to Nova or an insurer.")
st.caption("Prototype only — not connected to Nova, an insurer, WhatsApp or a live employee database.")
