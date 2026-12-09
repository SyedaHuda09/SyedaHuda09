import os
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from career_agent.parser import extract_text, infer_skills
from career_agent.discovery import search_jobs, manual_job
from career_agent.matcher import match_job
from career_agent.workflow import add_application, list_applications, update_status, get_cover_letter

load_dotenv()
st.set_page_config(page_title="AI Career Agent", page_icon="🧭", layout="wide")
st.title("🧭 AI Career Agent")
st.caption("Discover, evaluate and prepare job applications — with your approval before every submission.")

if "cv_text" not in st.session_state:
    st.session_state.cv_text = ""
if "jobs" not in st.session_state:
    st.session_state.jobs = []
if "ranked" not in st.session_state:
    st.session_state.ranked = []

with st.sidebar:
    st.header("Candidate profile")
    uploaded = st.file_uploader("Upload CV", type=["pdf", "docx", "txt", "md"])
    if uploaded:
        try:
            st.session_state.cv_text = extract_text(uploaded.name, uploaded.getvalue())
            st.success("CV extracted. Review the text before continuing.")
        except Exception as exc:
            st.error(str(exc))
    st.text_area("CV text (editable)", key="cv_text", height=220)
    inferred = infer_skills(st.session_state.cv_text)
    skills_text = st.text_area("Your verified skills (comma-separated)", value=", ".join(inferred))
    skills = [s.strip() for s in skills_text.split(",") if s.strip()]
    st.caption("Only keep skills you can genuinely demonstrate.")

tab_search, tab_manual, tab_review = st.tabs(["Find & match jobs", "Add a job manually", "Application review"])

with tab_search:
    st.subheader("Discover vacancies")
    c1, c2, c3 = st.columns(3)
    query = c1.text_input("Role / keyword", "Machine Learning Engineer")
    location = c2.text_input("Location", "Germany")
    remote = c3.checkbox("Remote only")
    if st.button("Search public listings", type="primary"):
        try:
            with st.spinner("Fetching public job listings..."):
                st.session_state.jobs = search_jobs(query, location, remote, pages=2)
            st.success(f"Found {len(st.session_state.jobs)} matching listings.")
        except Exception as exc:
            st.error(f"Job search failed: {exc}")
    if st.button("Score discovered jobs"):
        if not st.session_state.cv_text.strip():
            st.warning("Upload or paste your CV first.")
        else:
            st.session_state.ranked = []
            for job in st.session_state.jobs:
                result = match_job(st.session_state.cv_text, job, skills)
                st.session_state.ranked.append({**job, **result})
            st.session_state.ranked.sort(key=lambda x: x["score"], reverse=True)
    for idx, job in enumerate(st.session_state.ranked):
        with st.expander(f"{job['score']}% — {job['title']} | {job['company']}"):
            st.write(f"**Location:** {job['location']}")
            st.write(f"**Matched profile skills:** {', '.join(job['matched_skills']) or 'No exact skill matches detected'}")
            st.write(f"**Potential missing keywords:** {', '.join(job['missing_keywords'][:15])}")
            st.write(job["description"][:2500], unsafe_allow_html=False)
            if job.get("url"):
                st.markdown(f"[Open original vacancy]({job['url']})")
            if st.button("Prepare application for review", key=f"prepare_{idx}"):
                st.session_state.selected_job = job
                st.session_state.selected_score = job["score"]
                st.info("Job selected. Open the Application review tab to draft and queue your application.")

with tab_manual:
    st.subheader("Paste a vacancy")
    with st.form("manual_job"):
        title = st.text_input("Job title")
        company = st.text_input("Company")
        place = st.text_input("Location")
        url = st.text_input("Job URL")
        description = st.text_area("Full job description", height=220)
        submitted = st.form_submit_button("Add and score")
    if submitted:
        if not st.session_state.cv_text.strip() or not description.strip():
            st.error("A CV and job description are required.")
        else:
            job = manual_job(title, company, place, description, url)
            result = match_job(st.session_state.cv_text, job, skills)
            st.session_state.selected_job = {**job, **result}
            st.session_state.selected_score = result["score"]
            st.success(f"Match score: {result['score']}% — selected for review.")

with tab_review:
    st.subheader("Prepare application — submission requires your action")
    job = st.session_state.get("selected_job")
    if job:
        st.write(f"**{job.get('title')} — {job.get('company')}**")
        st.metric("Match score", f"{st.session_state.get('selected_score', 0)}%")
        default_letter = (f"Dear Hiring Team,\n\nI am interested in the {job.get('title')} position at {job.get('company')}. "
                          "My background and verified skills appear relevant to the role. I would welcome the opportunity "
                          "to discuss how my experience could contribute to your team.\n\nKind regards")
        if st.button("Generate AI cover-letter draft"):
            api_key = os.getenv("OPENAI_API_KEY")
            if api_key:
                try:
                    from openai import OpenAI
                    client = OpenAI(api_key=api_key)
                    response = client.chat.completions.create(
                        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                        messages=[
                            {"role": "system", "content": "Draft a truthful, concise job-specific cover letter. Never invent qualifications. Use only facts in the CV. If evidence is missing, omit the claim."},
                            {"role": "user", "content": f"CV:\n{st.session_state.cv_text[:10000]}\n\nJOB:\n{job.get('title')} at {job.get('company')}\n{job.get('description','')[:6000]}"}
                        ], temperature=0.3
                    )
                    st.session_state.cover_letter = response.choices[0].message.content
                except Exception as exc:
                    st.error(f"AI drafting failed: {exc}")
            else:
                st.session_state.cover_letter = default_letter
                st.info("OPENAI_API_KEY not configured; created a basic editable template.")
        letter = st.text_area("Review and edit cover letter", value=st.session_state.get("cover_letter", default_letter), height=260, key="letter_editor")
        if st.button("Add to application review queue", type="primary"):
            add_application(job, float(st.session_state.get("selected_score", 0)), letter)
            st.success("Saved to your local review queue. Nothing has been submitted.")
        if job.get("url"):
            st.markdown(f"[Continue to employer application page]({job['url']})")
        st.warning("Approval gate: verify the vacancy, CV claims, contact details and every form field. Submit manually on the employer's website.")
    else:
        st.info("Select a discovered job or add one manually first.")

    st.divider()
    st.subheader("Application tracker")
    rows = list_applications()
    if rows:
        df = pd.DataFrame(rows, columns=["ID", "Role", "Company", "Location", "URL", "Match", "Status", "Created"])
        st.dataframe(df, use_container_width=True, hide_index=True)
        app_id = st.number_input("Application ID to update", min_value=1, step=1)
        status = st.selectbox("New status", ["Needs review", "Approved", "Submitted manually", "Interview", "Rejected", "Withdrawn"])
        if st.button("Update tracker status"):
            update_status(int(app_id), status)
            st.success("Tracker updated.")
        chosen = st.selectbox("View saved cover letter (ID)", [r[0] for r in rows])
        st.text_area("Saved draft", get_cover_letter(int(chosen)), height=180)
    else:
        st.caption("No applications saved yet.")
