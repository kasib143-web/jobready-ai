"""
JobReady AI - Job seekers ke liye free AI tool (CV, Cover Letter, Email, Interview, LinkedIn)
Run:  streamlit run app.py
"""
import os
import requests
import streamlit as st

# ---------------- Settings ----------------
st.set_page_config(page_title="JobReady AI", page_icon="💼", layout="centered")

MODEL = st.secrets.get("GEMINI_MODEL", os.getenv("GEMINI_MODEL", "gemini-2.5-flash"))
API_KEY = st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY", ""))
# Premium codes: secrets mein "PREMIUM_CODES" = "ALI123,SARA456" (comma se alag)
PREMIUM_CODES = [
    c.strip()
    for c in str(st.secrets.get("PREMIUM_CODES", os.getenv("PREMIUM_CODES", ""))).split(",")
    if c.strip()
]
FREE_LIMIT = int(st.secrets.get("FREE_LIMIT", os.getenv("FREE_LIMIT", 3)))
CONTACT = st.secrets.get("CONTACT", os.getenv("CONTACT", "WhatsApp: 03XX-XXXXXXX"))
PRICE_TEXT = st.secrets.get("PRICE_TEXT", os.getenv("PRICE_TEXT", "Rs. 300 / mahina (JazzCash / Easypaisa)"))

# ---------------- Session state ----------------
if "uses" not in st.session_state:
    st.session_state.uses = 0
if "premium" not in st.session_state:
    st.session_state.premium = False


# ---------------- AI call ----------------
def ask_ai(prompt: str) -> str:
    if not API_KEY:
        return "ERROR: GEMINI_API_KEY set nahi hai. README ka Step 2 dekhein."
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": 2048},
    }
    try:
        r = requests.post(
            url, json=body, headers={"x-goog-api-key": API_KEY}, timeout=60
        )
        if r.status_code == 429:
            return "ERROR: Abhi bohat log istemal kar rahe hain. 1 minute baad dobara try karein."
        r.raise_for_status()
        data = r.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:  # noqa
        return f"ERROR: Kuch masla aaya ({e}). Dobara try karein."


def can_use() -> bool:
    return st.session_state.premium or st.session_state.uses < FREE_LIMIT


def run_tool(prompt: str, filename: str):
    if not can_use():
        st.warning(
            f"Aap ke {FREE_LIMIT} free istemal khatam ho gaye. "
            f"Unlimited ke liye: {PRICE_TEXT}. Rabta: {CONTACT}"
        )
        return
    with st.spinner("Likh raha hoon..."):
        out = ask_ai(prompt)
    if out.startswith("ERROR:"):
        st.error(out)
        return
    st.session_state.uses += 1
    st.markdown(out)
    st.download_button("Text file download karein", out, file_name=filename)


LANG_NOTE = (
    "Output professional English mein do, jab tak user ne kuch aur na kaha ho. "
    "Koi jhoothi information mat banao; sirf wohi use karo jo user ne di hai. "
    "Jahan information kam ho wahan [placeholder] likho."
)

# ---------------- UI ----------------
st.title("💼 JobReady AI")
st.caption("CV, Cover Letter, Job Email aur Interview ki tayyari - Urdu/English mein, free.")

with st.sidebar:
    st.header("Account")
    if st.session_state.premium:
        st.success("Premium active ✅ (unlimited)")
    else:
        left = max(FREE_LIMIT - st.session_state.uses, 0)
        st.info(f"Free istemal baqi: {left} / {FREE_LIMIT}")
        code = st.text_input("Premium code (agar hai)", type="password")
        if st.button("Activate"):
            if code and code in PREMIUM_CODES:
                st.session_state.premium = True
                st.rerun()
            else:
                st.error("Code ghalat hai.")
        st.markdown(f"**Unlimited chahiye?**  \n{PRICE_TEXT}  \n{CONTACT}")

tab_cv, tab_cl, tab_mail, tab_int, tab_li = st.tabs(
    ["📄 CV", "✉️ Cover Letter", "📧 Job Email", "🎤 Interview", "🔗 LinkedIn"]
)

# ---- CV ----
with tab_cv:
    st.subheader("ATS-friendly CV banayein")
    name = st.text_input("Poora naam", key="cv_name")
    contact = st.text_input("Email / Phone / City", key="cv_contact")
    target = st.text_input("Kaun si job chahiye? (e.g. Sales Executive)", key="cv_target")
    edu = st.text_area("Education (degree, university, saal)", key="cv_edu")
    exp = st.text_area("Experience / Internship (jo bhi hai, simple alfaz mein likhein)", key="cv_exp")
    skills = st.text_area("Skills", key="cv_skills")
    extra = st.text_area("Aur kuch (projects, courses, languages)", key="cv_extra")
    if st.button("CV banao", key="cv_btn"):
        if not (name and target):
            st.error("Kam az kam naam aur job ka naam likhein.")
        else:
            prompt = f"""{LANG_NOTE}
Ek ATS-friendly, saaf aur professional CV likho (plain text/markdown, headings: Summary, Skills,
Experience, Education, Projects). Experience ki bullet points action verbs se shuru karo aur jahan
mumkin ho natija/number dikhao (lekin number khud mat banao).
Naam: {name}
Contact: {contact}
Target job: {target}
Education: {edu}
Experience: {exp}
Skills: {skills}
Extra: {extra}"""
            run_tool(prompt, "cv.txt")

# ---- Cover letter ----
with tab_cl:
    st.subheader("Cover Letter")
    cl_name = st.text_input("Aap ka naam", key="cl_name")
    cl_job = st.text_input("Job title + Company", key="cl_job")
    cl_jd = st.text_area("Job description (copy-paste)", key="cl_jd")
    cl_bg = st.text_area("Aap ka mukhtasar background / skills", key="cl_bg")
    if st.button("Cover letter likho", key="cl_btn"):
        if not (cl_job and cl_bg):
            st.error("Job aur apna background likhein.")
        else:
            prompt = f"""{LANG_NOTE}
Ek mutasir karne wala cover letter likho (200-250 alfaz), job description ke keywords ke mutabiq.
Naam: {cl_name}
Job: {cl_job}
Job description: {cl_jd}
Mera background: {cl_bg}"""
            run_tool(prompt, "cover_letter.txt")

# ---- Email ----
with tab_mail:
    st.subheader("Job application email")
    em_job = st.text_input("Job title / Company", key="em_job")
    em_bg = st.text_area("Aap ke baare mein 2-3 line", key="em_bg")
    if st.button("Email likho", key="em_btn"):
        if not em_job:
            st.error("Job likhein.")
        else:
            prompt = f"""{LANG_NOTE}
Ek chhoti professional job application email likho jis ke saath CV attach hai. Subject line bhi do.
Job: {em_job}
Mera background: {em_bg}"""
            run_tool(prompt, "email.txt")

# ---- Interview ----
with tab_int:
    st.subheader("Interview ki tayyari")
    in_role = st.text_input("Role (e.g. Accountant, Software Engineer)", key="in_role")
    in_level = st.selectbox("Level", ["Fresh graduate", "1-3 saal", "3+ saal"], key="in_level")
    if st.button("Sawal aur jawab banao", key="in_btn"):
        if not in_role:
            st.error("Role likhein.")
        else:
            prompt = f"""{LANG_NOTE}
{in_role} ({in_level}) ke interview mein aane wale 8 aam sawal likho, har ek ka acha namuna jawab
aur ek line ka tip do. Aakhir mein 3 sawal jo candidate ko interviewer se poochne chahiyen.
Output English mein do aur har sawal ke neeche ek line Roman Urdu mein mukhtasar tip."""
            run_tool(prompt, "interview_prep.txt")

# ---- LinkedIn ----
with tab_li:
    st.subheader("LinkedIn headline + About")
    li_bg = st.text_area("Aap kya karte hain / karna chahte hain, skills, experience", key="li_bg")
    if st.button("LinkedIn profile likho", key="li_btn"):
        if not li_bg:
            st.error("Apna background likhein.")
        else:
            prompt = f"""{LANG_NOTE}
LinkedIn ke liye 3 headline options aur ek 120-150 alfaz ka About section likho.
Mera background: {li_bg}"""
            run_tool(prompt, "linkedin.txt")

st.divider()
st.caption("AI ka likha hua text bhejne se pehle khud ek baar zaroor parh lein aur ghalatiyan theek karein.")
