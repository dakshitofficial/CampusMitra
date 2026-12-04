
import streamlit as st
import sqlite3
import hashlib
import pandas as pd
from pathlib import Path
from datetime import datetime

from database import (
    create_table,
    add_complaint,
    get_complaints,
    update_complaint_status,
    update_complaint_priority,
    delete_complaint,
    get_student_stars,
    get_leaderboard
)

# ==================================================
# CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="CampusMitra | COER University",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BASE_DIR = Path(__file__).parent
ASSETS = BASE_DIR / "assets"
UPLOADS = BASE_DIR / "uploads"
DB_PATH = BASE_DIR / "campus.db"

UPLOADS.mkdir(exist_ok=True)

create_table()


# ==================================================
# AUTHENTICATION DATABASE
# Separate table to avoid conflicts with old users table
# ==================================================

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def setup_auth():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS campusmitra_accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_number TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def register_user(name, roll, password):
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            """
            INSERT INTO campusmitra_accounts
            (name, roll_number, password)
            VALUES (?, ?, ?)
            """,
            (name, roll, hash_password(password))
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def authenticate_user(roll, password):
    conn = sqlite3.connect(DB_PATH)
    result = conn.execute(
        """
        SELECT name, roll_number
        FROM campusmitra_accounts
        WHERE roll_number=? AND password=?
        """,
        (roll, hash_password(password))
    ).fetchone()
    conn.close()
    return result


setup_auth()


# ==================================================
# SESSION STATE
# ==================================================

session_defaults = {
    "logged_in": False,
    "role": "",
    "student_name": "",
    "roll_number": ""
}

for key, value in session_defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# DESIGN / CSS
# ==================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #F3F6FA;
    color: #142B48;
}

.block-container {
    max-width: 1450px;
    padding-top: 3.5rem;
    padding-bottom: 3rem;
}

header[data-testid="stHeader"] {
    background: #F3F6FA;
}

[data-testid="stToolbar"] {
    right: 1rem;
}

.brand-name {
    color: #102B4C;
    font-size: 32px;
    font-weight: 800;
    margin: 0;
    line-height: 1.2;
}

.brand-tagline {
    color: #637890;
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: 700;
}

.hero {
    background: linear-gradient(125deg, #102B4C, #174F85 65%, #246AA5);
    border-radius: 20px;
    padding: 42px;
    min-height: 380px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    box-shadow: 0 12px 30px rgba(16,43,76,0.12);
}

.hero-kicker {
    color: #B9D5F2 !important;
    font-size: 12px;
    letter-spacing: 3px;
    font-weight: 800;
}

.hero h1 {
    color: white !important;
    font-size: 39px;
    line-height: 1.2;
    font-weight: 800;
}

.hero p {
    color: #E5EDF7 !important;
    font-size: 16px;
    line-height: 1.8;
}

.feature-card {
    background: white;
    border: 1px solid #E0E8F1;
    border-radius: 16px;
    padding: 23px;
    min-height: 155px;
    box-shadow: 0 5px 18px rgba(16,43,76,0.04);
}

.feature-card h3 {
    color: #174F85;
    font-size: 19px;
}

.feature-card p {
    color: #65758A;
    font-size: 14px;
    line-height: 1.7;
}

.section-heading {
    color: #102B4C;
    font-size: 27px;
    font-weight: 800;
    margin: 15px 0;
}

.metric-card {
    background: white;
    border: 1px solid #E0E8F1;
    border-radius: 15px;
    padding: 20px;
    min-height: 100px;
}

.metric-number {
    color: #174F85;
    font-size: 30px;
    font-weight: 800;
}

.metric-label {
    color: #647890;
    font-size: 13px;
}

.stButton > button {
    background: #174F85 !important;
    color: white !important;
    border: 1px solid #174F85 !important;
    border-radius: 9px !important;
    min-height: 43px;
    font-weight: 700 !important;
}

.stButton > button:hover {
    background: #10365D !important;
    border-color: #10365D !important;
}

.stTextInput input,
.stTextArea textarea {
    background: white !important;
    color: #102B4C !important;
    border: 1px solid #C9D6E5 !important;
    border-radius: 9px !important;
}

[data-testid="stSidebar"] {
    background: #102B4C !important;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

[data-testid="stSidebar"] .stButton > button {
    background: #1B5489 !important;
    border-color: #4778A5 !important;
}

[data-testid="stDialog"] [role="dialog"] {
    background: white !important;
    color: #102B4C !important;
    border-radius: 18px !important;
}

[data-testid="stDialog"] h1,
[data-testid="stDialog"] h2,
[data-testid="stDialog"] h3,
[data-testid="stDialog"] p,
[data-testid="stDialog"] label,
[data-testid="stDialog"] span {
    color: #102B4C !important;
}

[data-testid="stDialog"] input {
    background: white !important;
    color: #102B4C !important;
    border: 1px solid #C9D6E5 !important;
}

[data-testid="stDialog"] [data-testid="stForm"] {
    background: white !important;
    border: 1px solid #E0E8F1 !important;
    border-radius: 13px !important;
}

[data-testid="stDialog"] button {
    background: #174F85 !important;
    color: white !important;
    border: none !important;
}

[data-testid="stForm"] {
    background: white;
    border: 1px solid #E0E8F1;
    border-radius: 14px;
    padding: 18px;
}

hr {
    border-color: #DCE5EF;
}

@media(max-width: 768px) {
    .block-container {
        padding-top: 3rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .hero {
        padding: 25px;
        min-height: 300px;
    }

    .hero h1 {
        font-size: 29px;
    }

    .brand-name {
        font-size: 25px;
    }
}
</style>
""", unsafe_allow_html=True)


# ==================================================
# COMMON FUNCTIONS
# ==================================================

def get_df():
    rows = get_complaints()

    columns = [
        "ID", "Student", "Roll Number", "Title",
        "Description", "Category", "Location",
        "Priority", "Status", "Stars",
        "Created At", "Image"
    ]

    return pd.DataFrame(rows, columns=columns)


def show_metric(label, value):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-number">{value}</div>
        <div class="metric-label">{label}</div>
    </div>
    """, unsafe_allow_html=True)


def show_table(df):
    if df.empty:
        st.info("No complaints available.")
    else:
        st.dataframe(
            df.drop(columns=["Image"], errors="ignore"),
            use_container_width=True,
            hide_index=True
        )


def logout():
    for key, value in session_defaults.items():
        st.session_state[key] = value
    st.rerun()


# ==================================================
# STUDENT LOGIN / REGISTRATION
# ==================================================

@st.dialog("Student Account", width="small")
def student_dialog():

    login_tab, register_tab = st.tabs(
        ["Login", "Create Account"]
    )

    with login_tab:
        st.write("Welcome back to CampusMitra.")

        with st.form("student_login_form"):
            roll = st.text_input("Roll Number")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if submit:
            user = authenticate_user(roll.strip(), password)

            if user:
                st.session_state.logged_in = True
                st.session_state.role = "student"
                st.session_state.student_name = user[0]
                st.session_state.roll_number = user[1]
                st.rerun()
            else:
                st.error("Incorrect Roll Number or Password.")

    with register_tab:
        st.write("Create your student account.")

        with st.form("student_register_form"):
            name = st.text_input("Full Name")
            new_roll = st.text_input("Roll Number")
            new_password = st.text_input(
                "Create Password",
                type="password"
            )
            confirm = st.text_input(
                "Confirm Password",
                type="password"
            )

            submit_register = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

        if submit_register:
            if not name.strip() or not new_roll.strip() or not new_password:
                st.error("Please fill all fields.")
            elif new_password != confirm:
                st.error("Passwords do not match.")
            elif len(new_password) < 6:
                st.error("Password must be at least 6 characters.")
            elif register_user(
                name.strip(),
                new_roll.strip(),
                new_password
            ):
                st.success("Account created! Please login.")
            else:
                st.error("This Roll Number is already registered.")


# ==================================================
# ADMIN LOGIN
# ==================================================

@st.dialog("Admin Login", width="small")
def admin_dialog():

    st.write("Authorized administrator access.")

    with st.form("admin_login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button(
            "Login",
            use_container_width=True
        )

    if submit:
        if username == "admin" and password == "admin123":
            st.session_state.logged_in = True
            st.session_state.role = "admin"
            st.session_state.student_name = "Administrator"
            st.rerun()
        else:
            st.error("Invalid admin credentials.")


# ==================================================
# LANDING PAGE
# ==================================================

if not st.session_state.logged_in:

    # Header: Login buttons have their own space,
    # away from Streamlit's Deploy toolbar.

    logo_col, name_col, gap_col, student_col, admin_col = st.columns(
        [0.55, 2.1, 1.1, 1.15, 1.0],
        vertical_alignment="center"
    )

    with logo_col:
        logo = ASSETS / "coer_logo.jpg"

        if logo.exists():
            st.image(str(logo), width=62)
        else:
            st.markdown("🎓")

    with name_col:
        st.markdown(
            '<div class="brand-name">CampusMitra</div>',
            unsafe_allow_html=True
        )
        st.markdown(
            '<div class="brand-tagline">YOUR CAMPUS, YOUR VOICE</div>',
            unsafe_allow_html=True
        )

    with gap_col:
        st.write("")

    with student_col:
        if st.button(
            "Student Login",
            key="student_top",
            use_container_width=True
        ):
            student_dialog()

    with admin_col:
        if st.button(
            "Admin Login",
            key="admin_top",
            use_container_width=True
        ):
            admin_dialog()

    st.write("")
    st.divider()

    # Hero section

    left, right = st.columns([0.95, 1.15], gap="large")

    with left:
        building = ASSETS / "coer_building.png.jpg"
        campus = ASSETS / "campus.jpg"

        if building.exists():
            st.image(str(building), use_container_width=True)
        elif campus.exists():
            st.image(str(campus), use_container_width=True)
        else:
            st.markdown("""
            <div class="feature-card">
                <h3>COER University</h3>
                <p>Roorkee, Uttarakhand</p>
            </div>
            """, unsafe_allow_html=True)

    with right:
        st.markdown("""
        <div class="hero">
            <p class="hero-kicker">COER UNIVERSITY • ROORKEE</p>
            <h1>A Better Campus Starts With You.</h1>
            <p>
                Your voice matters. Raise campus concerns,
                track complaint progress and help make our
                university a better place for everyone.
            </p>
            <h3 style="color:white;">
                Your Campus. Your Voice. Your Impact.
            </h3>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    st.markdown(
        '<div class="section-heading">One Platform. A Better Campus.</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class="feature-card">
            <h3>📝 Raise Complaints</h3>
            <p>
                Register campus-related problems easily
                and share details with the administration.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="feature-card">
            <h3>📊 Track Progress</h3>
            <p>
                Stay updated about your complaint status
                and follow its progress.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="feature-card">
            <h3>⭐ Earn Rewards</h3>
            <p>
                Earn five stars when your complaint
                is successfully resolved.
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.divider()
    st.caption("© 2026 CampusMitra | COER University")


# ==================================================
# LOGGED-IN NAVIGATION
# ==================================================

else:

    with st.sidebar:
        st.markdown("## 🎓 CampusMitra")
        st.write(f"Welcome, {st.session_state.student_name}")
        st.divider()

        if st.session_state.role == "student":
            page = st.radio(
                "STUDENT MENU",
                [
                    "My Dashboard",
                    "Register Complaint",
                    "Campus Overview",
                    "Leaderboard"
                ]
            )
        else:
            page = st.radio(
                "ADMIN MENU",
                [
                    "Admin Dashboard",
                    "Campus Overview",
                    "Leaderboard"
                ]
            )

        st.divider()

        if st.button("Logout", use_container_width=True):
            logout()

    # ==================================================
    # REGISTER COMPLAINT
    # ==================================================

    if page == "Register Complaint":

        st.title("Register a Complaint")
        st.write("Tell us about the issue you are facing on campus.")

        with st.form("complaint_form", clear_on_submit=True):

            title = st.text_input("Complaint Title")
            description = st.text_area("Describe Your Problem")

            col1, col2 = st.columns(2)

            with col1:
                category = st.selectbox(
                    "Category",
                    [
                        "Classroom", "Hostel", "Library",
                        "Wi-Fi / Internet", "Cleanliness",
                        "Washroom", "Electricity", "Transport",
                        "Canteen", "Other"
                    ]
                )

                location = st.text_input("Location")

            with col2:
                priority = st.selectbox(
                    "Priority",
                    ["Low", "Medium", "High"]
                )

                image_file = st.file_uploader(
                    "Upload Image (Optional)",
                    type=["png", "jpg", "jpeg"]
                )

            submit = st.form_submit_button(
                "Submit Complaint",
                use_container_width=True
            )

        if submit:
            if not title.strip() or not description.strip() or not location.strip():
                st.error("Please fill all required fields.")
            else:
                image_path = ""

                if image_file:
                    filename = (
                        datetime.now().strftime("%Y%m%d%H%M%S")
                        + "_" + Path(image_file.name).name
                    )

                    destination = UPLOADS / filename
                    destination.write_bytes(image_file.getbuffer())

                    image_path = str(Path("uploads") / filename)

                add_complaint(
                    st.session_state.student_name,
                    st.session_state.roll_number,
                    title,
                    description,
                    category,
                    location,
                    priority,
                    image_path
                )

                st.success("Complaint registered successfully!")
                st.rerun()

    # ==================================================
    # STUDENT DASHBOARD
    # ==================================================

    elif page == "My Dashboard":

        st.title("My Dashboard")

        df = get_df()
        roll = st.session_state.roll_number

        mine = (
            df[df["Roll Number"] == roll].copy()
            if not df.empty
            else pd.DataFrame()
        )

        stars = get_student_stars(roll)

        total = len(mine)
        resolved = len(mine[mine["Status"] == "Resolved"]) if total else 0
        pending = len(mine[mine["Status"] == "Pending"]) if total else 0
        progress = len(mine[mine["Status"] == "In Progress"]) if total else 0

        a, b, c, d = st.columns(4)

        with a:
            show_metric("My Complaints", total)
        with b:
            show_metric("Resolved", resolved)
        with c:
            show_metric("In Progress", progress)
        with d:
            show_metric("My Stars ⭐", stars)

        st.write("")
        st.subheader("My Complaint History")
        show_table(mine)

        if not mine.empty:
            st.subheader("Complaint Details")

            for _, row in mine.iterrows():
                with st.expander(f"#{row['ID']} — {row['Title']}"):
                    st.write("**Description:**", row["Description"])
                    st.write("**Category:**", row["Category"])
                    st.write("**Location:**", row["Location"])
                    st.write("**Priority:**", row["Priority"])
                    st.write("**Status:**", row["Status"])

                    if row["Image"]:
                        image_path = BASE_DIR / str(row["Image"])

                        if image_path.exists():
                            st.image(str(image_path), width=300)

    # ==================================================
    # ADMIN DASHBOARD
    # ==================================================

    elif page == "Admin Dashboard":

        st.title("Admin Dashboard")
        st.write("Manage and resolve student complaints.")

        df = get_df()

        total = len(df)
        resolved = len(df[df["Status"] == "Resolved"]) if total else 0
        pending = len(df[df["Status"] == "Pending"]) if total else 0
        progress = len(df[df["Status"] == "In Progress"]) if total else 0

        a, b, c, d = st.columns(4)

        with a:
            show_metric("Total Complaints", total)
        with b:
            show_metric("Resolved", resolved)
        with c:
            show_metric("In Progress", progress)
        with d:
            show_metric("Pending", pending)

        if not df.empty:

            st.write("")
            search = st.text_input("Search by title, student or roll number")

            filtered = df.copy()

            if search:
                mask = (
                    filtered["Title"].astype(str).str.contains(
                        search, case=False, na=False
                    )
                    | filtered["Student"].astype(str).str.contains(
                        search, case=False, na=False
                    )
                    | filtered["Roll Number"].astype(str).str.contains(
                        search, case=False, na=False
                    )
                )
                filtered = filtered[mask]

            status_filter = st.selectbox(
                "Filter by Status",
                ["All", "Pending", "In Progress", "Resolved"]
            )

            if status_filter != "All":
                filtered = filtered[
                    filtered["Status"] == status_filter
                ]

            st.subheader("All Complaints")
            show_table(filtered)

            st.divider()
            st.subheader("Manage Complaint")

            if not filtered.empty:

                selected_id = st.selectbox(
                    "Select Complaint ID",
                    filtered["ID"].tolist()
                )

                selected = df[df["ID"] == selected_id].iloc[0]

                st.write("**Student:**", selected["Student"])
                st.write("**Title:**", selected["Title"])
                st.write("**Description:**", selected["Description"])
                st.write("**Location:**", selected["Location"])

                if selected["Image"]:
                    image_path = BASE_DIR / str(selected["Image"])

                    if image_path.exists():
                        st.image(str(image_path), width=300)

                status = st.selectbox(
                    "Update Status",
                    ["Pending", "In Progress", "Resolved"],
                    index=[
                        "Pending", "In Progress", "Resolved"
                    ].index(selected["Status"])
                )

                priority = st.selectbox(
                    "Update Priority",
                    ["Low", "Medium", "High"],
                    index=["Low", "Medium", "High"].index(
                        selected["Priority"]
                    )
                )

                left, right = st.columns(2)

                with left:
                    if st.button("Save Changes", use_container_width=True):
                        update_complaint_status(selected_id, status)
                        update_complaint_priority(selected_id, priority)
                        st.success("Complaint updated successfully.")
                        st.rerun()

                with right:
                    if st.button("Delete Complaint", use_container_width=True):
                        delete_complaint(selected_id)
                        st.success("Complaint deleted.")
                        st.rerun()

            else:
                st.info("No matching complaints found.")

        else:
            st.info("No complaints have been registered yet.")

    # ==================================================
    # CAMPUS OVERVIEW
    # ==================================================

    elif page == "Campus Overview":

        st.title("Campus Overview")
        st.write("Overall campus complaint statistics.")

        df = get_df()

        total = len(df)
        resolved = len(df[df["Status"] == "Resolved"]) if total else 0
        progress = len(df[df["Status"] == "In Progress"]) if total else 0
        pending = len(df[df["Status"] == "Pending"]) if total else 0

        a, b, c, d = st.columns(4)

        with a:
            show_metric("Total", total)
        with b:
            show_metric("Resolved", resolved)
        with c:
            show_metric("In Progress", progress)
        with d:
            show_metric("Pending", pending)

        if total:
            percentage = (resolved / total) * 100

            st.subheader("Resolution Progress")
            st.progress(int(percentage))
            st.write(f"{percentage:.1f}% complaints resolved.")

        st.subheader("All Campus Complaints")
        show_table(df)

    # ==================================================
    # LEADERBOARD
    # ==================================================

    elif page == "Leaderboard":

        st.title("⭐ Student Leaderboard")
        st.write("Students earning stars for resolved complaints.")

        leaderboard = get_leaderboard()

        if leaderboard:
            board = pd.DataFrame(
                leaderboard,
                columns=["Roll Number", "Student Name", "Stars"]
            )

            board.index = range(1, len(board) + 1)
            board.index.name = "Rank"

            st.dataframe(
                board,
                use_container_width=True
            )
        else:
            st.info("Leaderboard will appear when students earn stars.")

    st.divider()
    st.caption("CampusMitra | COER University")
