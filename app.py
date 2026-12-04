
import streamlit as st
import sqlite3
import hashlib
import uuid
from pathlib import Path

from database import (
    create_table,
    add_complaint,
    get_complaints,
    update_complaint_status,
    update_complaint_priority,
    get_student_stars,
    get_leaderboard
)

# =============== PAGE CONFIG ===============

st.set_page_config(
    page_title="CampusMitra | COER University",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BASE_DIR = Path(__file__).parent
ASSET_DIR = BASE_DIR / "assets"

IMAGE_PATH = ASSET_DIR / "coer_building.png.jpg"
LOGO_PATH = ASSET_DIR / "coer_logo.jpg"

UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# =============== DATABASE ===============

create_table()


def create_users_table():
    conn = sqlite3.connect(BASE_DIR / "campus.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT NOT NULL,
            roll_number TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


create_users_table()


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def register_student(name, roll, password):
    conn = sqlite3.connect(BASE_DIR / "campus.db")
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO users
            (student_name, roll_number, password_hash)
            VALUES (?, ?, ?)
        """, (name, roll, hash_password(password)))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def login_student(roll, password):
    conn = sqlite3.connect(BASE_DIR / "campus.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT student_name FROM users
        WHERE roll_number = ? AND password_hash = ?
    """, (roll, hash_password(password)))

    result = cursor.fetchone()
    conn.close()

    return result[0] if result else None


# =============== PREMIUM CSS ===============

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}

.stApp {
    background: #F1F5FB !important;
    color: #172B4D !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

.block-container {
    max-width: 1250px;
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

/* BRAND */

.brand-name {
    color: #153B70 !important;
    font-size: 29px;
    font-weight: 800;
    letter-spacing: -1px;
}

.brand-tagline {
    color: #526783 !important;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
}

/* HERO */

.hero-card {
    background: linear-gradient(135deg, #102D55, #2055A0);
    padding: 35px;
    border-radius: 22px;
    color: #FFFFFF !important;
    min-height: 285px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    box-shadow: 0 12px 30px rgba(16, 45, 85, 0.18);
}

.hero-card h1 {
    color: #FFFFFF !important;
    font-size: 37px;
    font-weight: 800;
    line-height: 1.2;
}

.hero-card p {
    color: #E3EDFC !important;
    font-size: 15px;
    line-height: 1.7;
}

/* HEADINGS */

.section-title {
    color: #153B70 !important;
    font-size: 25px;
    font-weight: 800;
}

.section-subtitle {
    color: #526783 !important;
    font-size: 13px;
}

/* METRIC CARDS */

.metric-card {
    background: #FFFFFF !important;
    border: 1px solid #D5E1F0;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 5px 18px rgba(25, 55, 95, 0.07);
}

.metric-label {
    color: #526783 !important;
    font-size: 13px;
    font-weight: 700;
}

.metric-value {
    color: #153B70 !important;
    font-size: 30px;
    font-weight: 800;
    margin-top: 5px;
}

/* ALL BUTTONS - HIGH CONTRAST FIX */

div.stButton > button,
div.stButton > button[kind="secondary"],
div.stButton > button[kind="primary"],
[data-testid="stFormSubmitButton"] button {
    background: #2055A0 !important;
    color: #FFFFFF !important;
    border: 1px solid #2055A0 !important;
    border-radius: 11px !important;
    font-weight: 750 !important;
    min-height: 45px !important;
    opacity: 1 !important;
    box-shadow: 0 4px 12px rgba(32, 85, 160, 0.18) !important;
}

div.stButton > button *,
[data-testid="stFormSubmitButton"] button * {
    color: #FFFFFF !important;
    opacity: 1 !important;
}

div.stButton > button:hover,
[data-testid="stFormSubmitButton"] button:hover {
    background: #153B70 !important;
    border-color: #153B70 !important;
    color: #FFFFFF !important;
    transform: translateY(-1px);
}

div.stButton > button:disabled {
    background: #8299B8 !important;
    color: #FFFFFF !important;
}

/* INPUTS */

.stTextInput label,
.stTextArea label,
.stSelectbox label,
.stFileUploader label {
    color: #193B65 !important;
    font-weight: 650 !important;
}

.stTextInput input,
.stTextArea textarea {
    background: #FFFFFF !important;
    color: #172B4D !important;
    border: 1px solid #C6D4E6 !important;
    border-radius: 9px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #2055A0 !important;
    box-shadow: 0 0 0 2px rgba(32, 85, 160, 0.12) !important;
}

/* SELECT BOX */

[data-baseweb="select"] > div {
    background: #FFFFFF !important;
    border-color: #C6D4E6 !important;
    color: #172B4D !important;
}

/* TABS */

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: #E8EFF8;
    padding: 6px;
    border-radius: 12px;
}

.stTabs [data-baseweb="tab"] {
    color: #29476D !important;
    font-weight: 700 !important;
}

.stTabs [aria-selected="true"] {
    background: #FFFFFF !important;
    color: #153B70 !important;
    border-radius: 9px !important;
}

/* DIALOG / POPUP */

[data-testid="stDialog"] {
    border-radius: 20px !important;
}

[data-testid="stDialog"] > div {
    background: #FFFFFF !important;
    border: 1px solid #D5E1F0 !important;
    border-radius: 20px !important;
    box-shadow: 0 20px 60px rgba(10, 35, 70, 0.22) !important;
}

[data-testid="stDialog"] h1,
[data-testid="stDialog"] h2,
[data-testid="stDialog"] h3 {
    color: #153B70 !important;
}

[data-testid="stDialog"] p,
[data-testid="stDialog"] label {
    color: #405775 !important;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #102D55 !important;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #FFFFFF !important;
}

/* FORMS AND EXPANDERS */

div[data-testid="stForm"] {
    background: #FFFFFF !important;
    border: 1px solid #D5E1F0 !important;
    border-radius: 15px !important;
    padding: 20px !important;
}

[data-testid="stExpander"] {
    background: #FFFFFF !important;
    border: 1px solid #D5E1F0 !important;
    border-radius: 12px !important;
}

[data-testid="stExpander"] summary {
    color: #153B70 !important;
    font-weight: 700 !important;
}

/* FOOTER */

.footer {
    text-align: center;
    color: #526783 !important;
    font-size: 12px;
    padding: 25px 0 5px;
}

hr {
    border-color: #D5E1F0 !important;
}

</style>
""", unsafe_allow_html=True)


# =============== SESSION STATE ===============

defaults = {
    "role": None,
    "student_name": "",
    "roll_number": "",
    "active_dialog": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =============== BRAND ===============

def show_brand():
    col1, col2 = st.columns([0.65, 3])

    with col1:
        if LOGO_PATH.exists():
            st.image(str(LOGO_PATH), width=65)
        else:
            st.markdown("## 🎓")

    with col2:
        st.markdown(
            '<div class="brand-name">CampusMitra</div>'
            '<div class="brand-tagline">YOUR CAMPUS, YOUR VOICE</div>',
            unsafe_allow_html=True
        )


# =============== STUDENT LOGIN POPUP ===============

@st.dialog("Student Login", width="small")
def student_login_dialog():

    st.markdown("### Welcome back!")
    st.caption("Login to access your student dashboard.")

    login_tab, register_tab = st.tabs(["Login", "Create Account"])

    with login_tab:
        with st.form("student_login_form"):

            roll = st.text_input("Roll Number")
            password = st.text_input("Password", type="password")

            submitted = st.form_submit_button(
                "Login to CampusMitra",
                type="primary",
                use_container_width=True
            )

            if submitted:
                if not roll.strip() or not password:
                    st.error("Please enter all details.")
                else:
                    student_name = login_student(
                        roll.strip(), password
                    )

                    if student_name:
                        st.session_state.role = "student"
                        st.session_state.student_name = student_name
                        st.session_state.roll_number = roll.strip()
                        st.rerun()
                    else:
                        st.error("Invalid roll number or password.")

    with register_tab:
        with st.form("student_register_form"):

            name = st.text_input("Full Name")
            roll = st.text_input("Roll Number")
            password = st.text_input("Create Password", type="password")
            confirm = st.text_input("Confirm Password", type="password")

            submitted = st.form_submit_button(
                "Create Account",
                type="primary",
                use_container_width=True
            )

            if submitted:
                if not name.strip() or not roll.strip() or not password:
                    st.error("Please fill all fields.")

                elif len(password) < 6:
                    st.error("Password must be at least 6 characters.")

                elif password != confirm:
                    st.error("Passwords do not match.")

                else:
                    success = register_student(
                        name.strip(),
                        roll.strip(),
                        password
                    )

                    if success:
                        st.success("Account created! Please login.")
                    else:
                        st.error("This roll number is already registered.")


# =============== ADMIN LOGIN POPUP ===============

@st.dialog("Admin Login", width="small")
def admin_login_dialog():

    st.markdown("### Admin Portal")
    st.caption("Manage and resolve student complaints.")

    with st.form("admin_login_form"):

        username = st.text_input("Admin Username")
        password = st.text_input("Password", type="password")

        submitted = st.form_submit_button(
            "Login as Admin",
            type="primary",
            use_container_width=True
        )

        if submitted:
            if username == "admin" and password == "admin123":
                st.session_state.role = "admin"
                st.session_state.student_name = "Administrator"
                st.rerun()
            else:
                st.error("Incorrect username or password.")


# =============== LOGIN PAGE ===============

def login_page():

    top_left, top_right = st.columns([2, 1])

    with top_left:
        show_brand()

    with top_right:
        st.write("")
        btn1, btn2 = st.columns(2)

        with btn1:
            if st.button(
                "Student Login",
                type="primary",
                use_container_width=True
            ):
                st.session_state.active_dialog = "student"
                st.rerun()

        with btn2:
            if st.button(
                "Admin Login",
                type="primary",
                use_container_width=True
            ):
                st.session_state.active_dialog = "admin"
                st.rerun()

    st.write("")
    st.write("")

    left, right = st.columns([1.15, 1.85], gap="large")

    with left:
        if IMAGE_PATH.exists():
            st.image(str(IMAGE_PATH), use_container_width=True)
        else:
            st.markdown("""
            <div class="hero-card">
                <h1>COER University</h1>
                <p>Your campus. Your community. Your voice.</p>
            </div>
            """, unsafe_allow_html=True)

    with right:
        st.markdown("""
        <div class="hero-card">
            <p style="font-weight:700; letter-spacing:2px;">
                WELCOME TO CAMPUSMITRA
            </p>
            <h1>Your Campus,<br>Your Voice.</h1>
            <p>
                A smarter way to raise concerns, track complaints
                and make our campus better together.
            </p>
            <p style="font-weight:700; color:white;">
                🎓 COER University
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.markdown("### A better campus starts with you")

    f1, f2, f3 = st.columns(3)

    with f1:
        st.markdown("**📝 Register Complaints**")
        st.caption("Raise campus concerns easily.")

    with f2:
        st.markdown("**📊 Track Progress**")
        st.caption("Track the status of your complaints.")

    with f3:
        st.markdown("**⭐ Earn Rewards**")
        st.caption("Earn stars when complaints are resolved.")

    st.markdown(
        '<div class="footer">CampusMitra • COER University</div>',
        unsafe_allow_html=True
    )

    if st.session_state.active_dialog == "student":
        student_login_dialog()

    elif st.session_state.active_dialog == "admin":
        admin_login_dialog()


# =============== COMMON FUNCTIONS ===============

def metric_card(label, value):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


def get_all_complaints():
    return get_complaints()


# =============== CAMPUS OVERVIEW ===============

def campus_overview():

    st.markdown(
        '<div class="section-title">Campus Overview</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Complete overview of campus complaints and progress.</div>',
        unsafe_allow_html=True
    )

    complaints = get_all_complaints()

    total = len(complaints)
    resolved = sum(1 for c in complaints if c[8] == "Resolved")
    progress = sum(1 for c in complaints if c[8] == "In Progress")
    pending = sum(1 for c in complaints if c[8] == "Pending")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("Total Complaints", total)

    with c2:
        metric_card("Resolved", resolved)

    with c3:
        metric_card("In Progress", progress)

    with c4:
        metric_card("Pending", pending)

    percentage = int((resolved / total) * 100) if total else 0

    st.write("")
    st.markdown("**Overall Resolution Progress**")
    st.progress(percentage / 100)
    st.caption(f"{percentage}% complaints resolved")

    st.divider()
    st.markdown("### All Campus Complaints")

    if not complaints:
        st.info("No complaints registered yet.")
        return

    for complaint in complaints:

        (
            complaint_id, student_name, roll_number, title,
            description, category, location, priority, status,
            stars, created_at, image_path
        ) = complaint

        with st.expander(f"#{complaint_id} | {title} | {status}"):

            st.write(f"**Student:** {student_name} ({roll_number})")
            st.write(f"**Category:** {category}")
            st.write(f"**Location:** {location}")
            st.write(f"**Priority:** {priority}")
            st.write(f"**Description:** {description}")
            st.caption(f"Date: {created_at}")

            if image_path:
                full_path = BASE_DIR / image_path

                if full_path.exists():
                    st.image(str(full_path), width=300)

            if status == "Resolved":
                st.success("Resolved ⭐")


# =============== STUDENT DASHBOARD ===============

def student_dashboard():

    roll = st.session_state.roll_number
    name = st.session_state.student_name

    st.markdown(
        f'<div class="section-title">Welcome, {name} 👋</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Your personal student dashboard.</div>',
        unsafe_allow_html=True
    )

    complaints = [
        c for c in get_all_complaints()
        if str(c[2]).strip() == str(roll).strip()
    ]

    total = len(complaints)
    resolved = sum(1 for c in complaints if c[8] == "Resolved")
    pending = sum(1 for c in complaints if c[8] == "Pending")
    stars = get_student_stars(roll)

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("My Complaints", total)

    with c2:
        metric_card("Resolved", resolved)

    with c3:
        metric_card("Pending", pending)

    with c4:
        metric_card("My Stars ⭐", stars)

    st.divider()
    st.markdown("### Register a Complaint")

    with st.form("complaint_form", clear_on_submit=True):

        title = st.text_input("Complaint Title")
        description = st.text_area("Describe your complaint")

        col1, col2 = st.columns(2)

        with col1:
            category = st.selectbox(
                "Category",
                [
                    "Classroom", "Hostel", "Washroom",
                    "Library", "Canteen", "Electricity",
                    "Water", "Other"
                ]
            )

        with col2:
            location = st.text_input("Location")

        priority = st.selectbox(
            "Priority",
            ["Low", "Medium", "High"]
        )

        uploaded_file = st.file_uploader(
            "Upload Image (Optional)",
            type=["png", "jpg", "jpeg"]
        )

        submitted = st.form_submit_button(
            "Submit Complaint",
            type="primary",
            use_container_width=True
        )

        if submitted:

            if not title.strip() or not description.strip() or not location.strip():
                st.error("Please fill title, description and location.")

            else:
                image_path = ""

                if uploaded_file:
                    extension = Path(uploaded_file.name).suffix
                    filename = f"{uuid.uuid4().hex}{extension}"
                    save_path = UPLOAD_DIR / filename

                    with open(save_path, "wb") as file:
                        file.write(uploaded_file.getbuffer())

                    image_path = str(Path("uploads") / filename)

                add_complaint(
                    name,
                    roll,
                    title.strip(),
                    description.strip(),
                    category,
                    location.strip(),
                    priority,
                    image_path
                )

                st.success("Complaint submitted successfully!")
                st.rerun()

    st.divider()
    st.markdown("### My Complaints")

    if not complaints:
        st.info("You have not submitted any complaints yet.")

    else:
        for complaint in complaints:

            (
                complaint_id, student_name, roll_number, title,
                description, category, location, priority, status,
                stars_awarded, created_at, image_path
            ) = complaint

            with st.expander(f"{title} — {status}"):

                st.write(f"**Category:** {category}")
                st.write(f"**Location:** {location}")
                st.write(f"**Priority:** {priority}")
                st.write(f"**Description:** {description}")
                st.caption(f"Submitted: {created_at}")

                if image_path:
                    full_path = BASE_DIR / image_path

                    if full_path.exists():
                        st.image(str(full_path), width=300)

                if status == "Resolved":
                    st.success("Complaint resolved! You earned 5 stars ⭐")

                elif status == "In Progress":
                    st.info("Your complaint is being worked on.")

                else:
                    st.warning("Your complaint is waiting for action.")

    st.divider()
    st.markdown("### 🏆 Student Leaderboard")

    leaderboard = get_leaderboard()

    if leaderboard:

        for index, student in enumerate(leaderboard, start=1):
            student_roll, student_name, student_stars = student[:3]

            st.write(
                f"**{index}. {student_name}** — {student_stars} ⭐"
            )

    else:
        st.info("Leaderboard will appear once students earn stars.")


# =============== ADMIN DASHBOARD ===============

def admin_dashboard():

    st.markdown(
        '<div class="section-title">Admin Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Manage and resolve student complaints.</div>',
        unsafe_allow_html=True
    )

    complaints = get_all_complaints()

    if not complaints:
        st.info("No complaints submitted yet.")
        return

    total = len(complaints)
    resolved = sum(1 for c in complaints if c[8] == "Resolved")
    pending = sum(1 for c in complaints if c[8] == "Pending")

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card("Total Complaints", total)

    with c2:
        metric_card("Resolved", resolved)

    with c3:
        metric_card("Pending", pending)

    st.divider()
    st.markdown("### Manage Complaints")

    for complaint in complaints:

        (
            complaint_id, student_name, roll_number, title,
            description, category, location, priority, status,
            stars_awarded, created_at, image_path
        ) = complaint

        with st.expander(f"#{complaint_id} | {title} | {status}"):

            st.write(f"**Student:** {student_name} ({roll_number})")
            st.write(f"**Category:** {category}")
            st.write(f"**Location:** {location}")
            st.write(f"**Description:** {description}")
            st.write(f"**Submitted:** {created_at}")

            if image_path:
                full_path = BASE_DIR / image_path

                if full_path.exists():
                    st.image(str(full_path), width=350)

            col1, col2 = st.columns(2)

            with col1:
                new_status = st.selectbox(
                    "Update Status",
                    ["Pending", "In Progress", "Resolved"],
                    index=["Pending", "In Progress", "Resolved"].index(status),
                    key=f"status_{complaint_id}"
                )

            with col2:
                new_priority = st.selectbox(
                    "Update Priority",
                    ["Low", "Medium", "High"],
                    index=["Low", "Medium", "High"].index(priority),
                    key=f"priority_{complaint_id}"
                )

            if st.button(
                "Save Changes",
                key=f"save_{complaint_id}",
                type="primary"
            ):

                update_complaint_status(complaint_id, new_status)
                update_complaint_priority(complaint_id, new_priority)

                st.success("Complaint updated successfully!")
                st.rerun()


# =============== MAIN APP ===============

if not st.session_state.role:

    login_page()

else:

    with st.sidebar:

        show_brand()
        st.divider()

        st.markdown(f"### Hello, {st.session_state.student_name}")

        if st.session_state.role == "student":

            menu = st.radio(
                "Navigation",
                ["Campus Overview", "My Dashboard"]
            )

        else:

            menu = st.radio(
                "Navigation",
                ["Campus Overview", "Admin Dashboard"]
            )

        st.divider()

        if st.button("Logout", use_container_width=True):

            st.session_state.role = None
            st.session_state.student_name = ""
            st.session_state.roll_number = ""
            st.session_state.active_dialog = None

            st.rerun()

    if menu == "Campus Overview":
        campus_overview()

    elif menu == "My Dashboard":
        student_dashboard()

    elif menu == "Admin Dashboard":
        admin_dashboard()

    st.markdown(
        '<div class="footer">CampusMitra • COER University</div>',
        unsafe_allow_html=True
    )
