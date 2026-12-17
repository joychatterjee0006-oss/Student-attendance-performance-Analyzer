import os
import io
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

# ============================================================
# STUDENT PERFORMANCE & ATTENDANCE ANALYTICS
# ============================================================

st.set_page_config(
    page_title="Student Analytics | Academic Intelligence",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

FILE_NAME = "student_records.csv"
SUBJECTS = [
    "Python",
    "Discrete_Mathematics",
    "HTML",
    "Operating_System",
    "DBMS",
    "AI_Application"
]
SUBJECT_LABELS = {
    "Python": "Python",
    "Discrete_Mathematics": "Discrete Mathematics",
    "HTML": "HTML",
    "Operating_System": "Operating System",
    "DBMS": "DBMS",
    "AI_Application": "AI Application"
}
BASE_COLUMNS = [
    "Roll_No", "Name", "Department", *SUBJECTS,
    "Total", "Average", "Percentage", "Grade", "Attendance"
]

# ----------------------------- THEME -----------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');

:root {
    --navy: #14213d;
    --blue: #3157d5;
    --muted: #718096;
    --surface: #ffffff;
    --page: #f4f7fc;
}
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp { background: var(--page); }
[data-testid="stHeader"] { background: rgba(244,247,252,0.92); }
.block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1500px; }
[data-testid="stSidebar"] {
    background: #111d35;
    border-right: 1px solid rgba(255,255,255,.08);
}
[data-testid="stSidebar"] * { color: #e9eefb !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 8px 10px;
    border-radius: 9px;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(255,255,255,.09);
}
.brand {
    padding: 10px 4px 22px 4px;
    border-bottom: 1px solid rgba(255,255,255,.14);
    margin-bottom: 20px;
}
.brand-mark {
    display: inline-flex; width: 42px; height: 42px;
    align-items: center; justify-content: center;
    border-radius: 13px; background: #3157d5;
    font-size: 22px; margin-bottom: 12px;
}
.brand-name { font: 800 18px 'Manrope'; color: white; }
.brand-sub { color: #9eacc7; font-size: 11px; letter-spacing: 1.3px; text-transform: uppercase; margin-top: 4px; }
.page-kicker { color: #3157d5; font-size: 11px; font-weight: 800; letter-spacing: 1.8px; text-transform: uppercase; }
.page-title { color: #14213d; font: 800 30px 'Manrope'; margin: 2px 0 3px 0; }
.page-subtitle { color: #718096; font-size: 14px; margin-bottom: 22px; }
.section-heading { color: #14213d; font: 700 18px 'Manrope'; margin: 12px 0 3px 0; }
.section-caption { color: #8491a5; font-size: 12px; margin-bottom: 12px; }
.metric-card {
    background: white; border: 1px solid #e8edf5; border-radius: 15px;
    padding: 17px 18px; min-height: 118px;
    box-shadow: 0 4px 15px rgba(24,43,77,.035);
}
.metric-label { color: #77849a; font-size: 12px; font-weight: 600; }
.metric-value { color: #172644; font: 800 27px 'Manrope'; margin-top: 7px; }
.metric-note { color: #8793a6; font-size: 11px; margin-top: 4px; }
.panel {
    background: white; border: 1px solid #e8edf5; border-radius: 15px;
    padding: 18px 20px; box-shadow: 0 4px 15px rgba(24,43,77,.035);
}
.insight {
    background: #edf3ff; border-left: 4px solid #3157d5;
    border-radius: 9px; padding: 12px 15px; color: #243b68;
    font-size: 13px; margin: 7px 0;
}
.warning-insight {
    background: #fff5e8; border-left: 4px solid #e49a28;
    border-radius: 9px; padding: 12px 15px; color: #76501a;
    font-size: 13px; margin: 7px 0;
}
.success-insight {
    background: #eaf8f1; border-left: 4px solid #269b69;
    border-radius: 9px; padding: 12px 15px; color: #176345;
    font-size: 13px; margin: 7px 0;
}
div.stButton > button, div.stDownloadButton > button {
    border-radius: 9px; font-weight: 700; min-height: 42px;
}
div.stButton > button[kind="primary"] {
    background: #3157d5; border-color: #3157d5;
}
.stTabs [data-baseweb="tab"] { font-weight: 700; }
div[data-testid="stDataFrame"] { border: 1px solid #e8edf5; border-radius: 10px; overflow: hidden; }
hr { border-color: #e6ebf3; }
.small-muted { color: #8290a5; font-size: 12px; }
</style>
""", unsafe_allow_html=True)

# ----------------------------- DATA LAYER -----------------------------

def calculate_grade(percentage):
    if percentage >= 85:
        return "A"
    elif percentage >= 75:
        return "B"
    elif percentage >= 50:
        return "C"
    elif percentage >= 30:
        return "D"
    return "Fail"


def empty_data():
    return pd.DataFrame(columns=BASE_COLUMNS)


def normalise_data(df):
    """Keep older CSV files compatible with the current project."""
    if df is None or df.empty:
        return empty_data()

    for col in BASE_COLUMNS:
        if col not in df.columns:
            df[col] = 0 if col in SUBJECTS + ["Total", "Average", "Percentage", "Attendance"] else ""

    numeric_cols = SUBJECTS + ["Total", "Average", "Percentage", "Attendance"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    for col in ["Roll_No", "Name", "Department", "Grade"]:
        df[col] = df[col].fillna("").astype(str)

    # Recalculate derived values to repair older/inconsistent records.
    df["Total"] = df[SUBJECTS].sum(axis=1)
    df["Average"] = df[SUBJECTS].mean(axis=1).round(2)
    df["Percentage"] = df["Average"].round(2)
    df["Grade"] = df["Percentage"].apply(calculate_grade)
    return df[BASE_COLUMNS].copy()


def load_data():
    if not os.path.exists(FILE_NAME):
        return empty_data()
    try:
        return normalise_data(pd.read_csv(FILE_NAME))
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError) as exc:
        st.error(f"Could not read {FILE_NAME}: {exc}")
        return empty_data()
    except Exception as exc:
        st.error(f"Unexpected file error: {exc}")
        return empty_data()


def save_data(df):
    try:
        normalise_data(df).to_csv(FILE_NAME, index=False)
        return True
    except Exception as exc:
        st.error(f"Could not save records: {exc}")
        return False


def make_student(roll, name, department, marks, attendance):
    total = sum(marks)
    average = total / len(SUBJECTS)
    percentage = average  # Each subject is marked out of 100.
    student = {
        "Roll_No": str(roll).strip(),
        "Name": str(name).strip(),
        "Department": department,
        **dict(zip(SUBJECTS, marks)),
        "Total": round(total, 2),
        "Average": round(average, 2),
        "Percentage": round(percentage, 2),
        "Grade": calculate_grade(percentage),
        "Attendance": float(attendance)
    }
    return student


# ----------------------------- REUSABLE UI -----------------------------

def page_header(kicker, title, subtitle):
    st.markdown(
        f'<div class="page-kicker">{kicker}</div>'
        f'<div class="page-title">{title}</div>'
        f'<div class="page-subtitle">{subtitle}</div>',
        unsafe_allow_html=True
    )


def metric_card(label, value, note, symbol):
    st.markdown(
        f"""<div class="metric-card">
        <div class="metric-label">{symbol} &nbsp; {label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-note">{note}</div>
        </div>""",
        unsafe_allow_html=True
    )


def section(title, caption=None):
    st.markdown(f'<div class="section-heading">{title}</div>', unsafe_allow_html=True)
    if caption:
        st.markdown(f'<div class="section-caption">{caption}</div>', unsafe_allow_html=True)


def chart_style(ax):
    ax.set_facecolor("white")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#e5eaf2")
    ax.spines["bottom"].set_color("#e5eaf2")
    ax.tick_params(colors="#68758b", labelsize=9)
    ax.grid(axis="y", color="#edf1f7", linewidth=0.8)
    ax.set_axisbelow(True)


def show_empty_state():
    st.markdown("""
    <div class="panel" style="text-align:center;padding:42px 20px;">
      <div style="font-size:42px;">📊</div>
      <h3 style="color:#172644;font-family:Manrope;">Your analytics workspace is ready</h3>
      <p style="color:#718096;">Add student records or import an existing CSV file to unlock academic insights.</p>
    </div>
    """, unsafe_allow_html=True)


def filtered_records(df, key_prefix="main"):
    if df.empty:
        return df
    c1, c2, c3 = st.columns([1, 1, 1.2])
    departments = ["All departments"] + sorted(df["Department"].dropna().unique().tolist())
    grades = ["All grades"] + sorted(df["Grade"].dropna().unique().tolist())
    with c1:
        dep = st.selectbox("Department", departments, key=f"{key_prefix}_dep")
    with c2:
        grade = st.selectbox("Grade", grades, key=f"{key_prefix}_grade")
    with c3:
        search = st.text_input("Search student", placeholder="Name or roll number", key=f"{key_prefix}_search")
    result = df.copy()
    if dep != "All departments":
        result = result[result["Department"] == dep]
    if grade != "All grades":
        result = result[result["Grade"] == grade]
    if search.strip():
        term = search.strip().lower()
        result = result[
            result["Name"].str.lower().str.contains(term, na=False) |
            result["Roll_No"].str.lower().str.contains(term, na=False)
        ]
    return result


# ----------------------------- DASHBOARD -----------------------------

def overview_page(df, threshold):
    page_header("ACADEMIC INTELLIGENCE", "Student Analytics Overview",
                "A live snapshot of academic performance, attendance health and student outcomes.")

    if df.empty:
        show_empty_state()
        return

    total_students = len(df)
    avg_score = df["Percentage"].mean()
    avg_attendance = df["Attendance"].mean()
    top_score = df["Percentage"].max()
    low_attendance = int((df["Attendance"] < threshold).sum())
    pass_rate = (df["Grade"] != "Fail").mean() * 100
    top_student = df.loc[df["Percentage"].idxmax()]

    cards = st.columns(5)
    values = [
        ("Students", f"{total_students}", "Total registered records", "👥"),
        ("Average score", f"{avg_score:.1f}%", "Across all students", "📈"),
        ("Pass rate", f"{pass_rate:.1f}%", "Grade A to D", "🎯"),
        ("Attendance", f"{avg_attendance:.1f}%", "Average attendance", "🗓️"),
        ("At-risk students", f"{low_attendance}", f"Below {threshold}% attendance", "⚠️")
    ]
    for col, item in zip(cards, values):
        with col:
            metric_card(*item)

    st.write("")
    left, right = st.columns([1.45, 1])
    with left:
        section("Performance distribution", "How students are distributed across grade categories.")
        grade_order = ["A", "B", "C", "D", "Fail"]
        counts = df["Grade"].value_counts().reindex(grade_order, fill_value=0)
        fig, ax = plt.subplots(figsize=(8, 3.6))
        ax.bar(counts.index, counts.values, width=.58)
        ax.set_ylabel("Number of students")
        ax.set_ylim(0, max(1, int(counts.max() * 1.2)))
        chart_style(ax)
        for i, val in enumerate(counts.values):
            ax.text(i, val + .05, str(val), ha="center", color="#253653", fontsize=9, fontweight="bold")
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    with right:
        section("Academic highlights", "Key findings generated from the current records.")
        st.markdown(
            f'<div class="insight"><b>🏆 Top performer</b><br>{top_student["Name"]} '
            f'({top_student["Roll_No"]}) leads with {top_student["Percentage"]:.1f}%.</div>',
            unsafe_allow_html=True
        )
        best_subject = df[SUBJECTS].mean().idxmax()
        weak_subject = df[SUBJECTS].mean().idxmin()
        st.markdown(
            f'<div class="success-insight"><b>Strongest subject</b><br>'
            f'{SUBJECT_LABELS[best_subject]} · {df[best_subject].mean():.1f}% average</div>',
            unsafe_allow_html=True
        )
        st.markdown(
            f'<div class="warning-insight"><b>Needs attention</b><br>'
            f'{SUBJECT_LABELS[weak_subject]} · {df[weak_subject].mean():.1f}% average</div>',
            unsafe_allow_html=True
        )
        if low_attendance:
            st.markdown(
                f'<div class="warning-insight"><b>Attendance alert</b><br>{low_attendance} '
                f'student(s) are below the {threshold}% attendance threshold.</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                '<div class="success-insight"><b>Attendance status</b><br>'
                'All students meet the configured attendance threshold.</div>',
                unsafe_allow_html=True
            )

    st.write("")
    section("Subject performance", "Average marks across all six subjects.")
    subject_avg = df[SUBJECTS].mean().rename(index=SUBJECT_LABELS)
    fig, ax = plt.subplots(figsize=(11, 3.6))
    bars = ax.bar(subject_avg.index, subject_avg.values, width=.62)
    ax.set_ylabel("Average marks (%)")
    ax.set_ylim(0, 110)
    ax.tick_params(axis="x", rotation=15)
    chart_style(ax)
    for bar, val in zip(bars, subject_avg.values):
        ax.text(bar.get_x() + bar.get_width()/2, val + 2, f"{val:.1f}", ha="center", fontsize=8, color="#253653")
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    st.write("")
    top = df.sort_values("Percentage", ascending=False).head(5)
    section("Leaderboard", "Top five students ranked by overall percentage.")
    leaderboard = top[["Roll_No", "Name", "Department", "Percentage", "Grade", "Attendance"]].copy()
    leaderboard.insert(0, "Rank", range(1, len(leaderboard) + 1))
    leaderboard["Percentage"] = leaderboard["Percentage"].map(lambda x: f"{x:.1f}%")
    leaderboard["Attendance"] = leaderboard["Attendance"].map(lambda x: f"{x:.1f}%")
    st.dataframe(leaderboard, hide_index=True, use_container_width=True)

    # Quick delete option directly on the main dashboard
    st.write("")
    section("Quick record correction", "Remove an incorrectly entered student record from the CSV database.")
    with st.expander("🗑️ Delete an incorrect student record", expanded=False):
        delete_col1, delete_col2 = st.columns([2, 1])
        with delete_col1:
            delete_roll = st.selectbox(
                "Select the student record to delete",
                df["Roll_No"].astype(str).tolist(),
                format_func=lambda roll: (
                    f"{roll} — "
                    f"{df.loc[df['Roll_No'].astype(str) == roll, 'Name'].iloc[0]}"
                ),
                key="dashboard_delete_roll"
            )
        with delete_col2:
            st.write("")
            st.write("")
            confirm_delete = st.checkbox(
                "I confirm this deletion",
                key="dashboard_confirm_delete"
            )

        selected_student = df[df["Roll_No"].astype(str) == delete_roll].iloc[0]
        st.warning(
            f"You are about to permanently delete **{selected_student['Name']}** "
            f"(Roll No: **{delete_roll}**) from {FILE_NAME}."
        )
        if st.button(
            "Delete selected student from CSV",
            type="primary",
            disabled=not confirm_delete,
            key="dashboard_delete_button"
        ):
            updated_df = df[df["Roll_No"].astype(str) != delete_roll].copy()
            if save_data(updated_df):
                st.success(
                    f"Record for {selected_student['Name']} ({delete_roll}) "
                    "was deleted successfully."
                )
                st.rerun()


# ----------------------------- PERFORMANCE ANALYTICS -----------------------------

def performance_page(df):
    page_header("DEEP-DIVE REPORTS", "Performance Analytics",
                "Compare subjects, identify learning gaps and explore student-level academic outcomes.")
    if df.empty:
        show_empty_state()
        return

    chosen = filtered_records(df, "performance")
    if chosen.empty:
        st.info("No students match the selected filters.")
        return

    section("Subject comparison", "Compare average marks and variation for each subject.")
    subject_avg = chosen[SUBJECTS].mean().rename(index=SUBJECT_LABELS)
    subject_median = chosen[SUBJECTS].median().rename(index=SUBJECT_LABELS)
    tab1, tab2, tab3 = st.tabs(["Average marks", "Score distribution", "Student comparison"])

    with tab1:
        fig, ax = plt.subplots(figsize=(10, 4))
        bars = ax.bar(subject_avg.index, subject_avg.values, width=.6)
        ax.plot(subject_median.index, subject_median.values, marker="o", linewidth=2, label="Median")
        ax.set_ylabel("Marks (%)")
        ax.set_ylim(0, 110)
        ax.tick_params(axis="x", rotation=15)
        ax.legend(frameon=False)
        chart_style(ax)
        for bar, val in zip(bars, subject_avg.values):
            ax.text(bar.get_x()+bar.get_width()/2, val+2, f"{val:.1f}", ha="center", fontsize=8)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    with tab2:
        subject_choice = st.selectbox(
            "Select subject",
            SUBJECTS,
            format_func=lambda x: SUBJECT_LABELS[x],
            key="performance_hist_subject"
        )
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.hist(chosen[subject_choice], bins=10, edgecolor="white")
        ax.set_xlabel("Marks")
        ax.set_ylabel("Number of students")
        ax.set_title(f"{SUBJECT_LABELS[subject_choice]} score distribution")
        chart_style(ax)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    with tab3:
        compare = chosen.sort_values("Percentage", ascending=False).head(15)
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(compare["Name"], compare["Percentage"], marker="o", linewidth=2)
        ax.set_ylabel("Overall percentage")
        ax.set_ylim(0, 105)
        ax.tick_params(axis="x", rotation=35)
        chart_style(ax)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    st.write("")
    section("Performance summary", "Key subject-level statistics for the filtered group.")
    summary = pd.DataFrame({
        "Subject": [SUBJECT_LABELS[s] for s in SUBJECTS],
        "Average": [chosen[s].mean() for s in SUBJECTS],
        "Highest": [chosen[s].max() for s in SUBJECTS],
        "Lowest": [chosen[s].min() for s in SUBJECTS]
    })
    st.dataframe(
        summary.style.format({"Average": "{:.1f}", "Highest": "{:.1f}", "Lowest": "{:.1f}"}),
        hide_index=True, use_container_width=True
    )

    best = subject_avg.idxmax()
    weak = subject_avg.idxmin()
    st.markdown(
        f'<div class="insight"><b>Insight:</b> {best} is the strongest subject in this selection, '
        f'while {weak} has the lowest average. Consider reviewing the topics and support needs '
        f'in the weaker subject.</div>',
        unsafe_allow_html=True
    )


# ----------------------------- ATTENDANCE -----------------------------

def attendance_page(df, threshold):
    page_header("STUDENT ENGAGEMENT", "Attendance Insights",
                "Monitor attendance levels and quickly identify students who may need follow-up.")
    if df.empty:
        show_empty_state()
        return

    avg = df["Attendance"].mean()
    at_risk = df[df["Attendance"] < threshold].sort_values("Attendance")
    compliant = len(df) - len(at_risk)
    c1, c2, c3 = st.columns(3)
    with c1:
        metric_card("Average attendance", f"{avg:.1f}%", "Across all student records", "🗓️")
    with c2:
        metric_card("Meeting threshold", str(compliant), f"At or above {threshold}%", "✓")
    with c3:
        metric_card("Below threshold", str(len(at_risk)), "Requires attention", "⚠️")

    st.write("")
    section("Attendance distribution", "Understand how attendance is spread across the cohort.")
    fig, ax = plt.subplots(figsize=(10, 3.8))
    ax.hist(df["Attendance"], bins=[0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110], edgecolor="white")
    ax.axvline(threshold, linestyle="--", linewidth=2, label=f"Threshold: {threshold}%")
    ax.set_xlabel("Attendance (%)")
    ax.set_ylabel("Number of students")
    ax.legend(frameon=False)
    chart_style(ax)
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    st.write("")
    section("Students requiring attention", f"Students with attendance below {threshold}%.")
    if at_risk.empty:
        st.success("No students are currently below the attendance threshold.")
    else:
        display = at_risk[["Roll_No", "Name", "Department", "Attendance", "Percentage", "Grade"]].copy()
        display["Attendance"] = display["Attendance"].map(lambda x: f"{x:.1f}%")
        display["Percentage"] = display["Percentage"].map(lambda x: f"{x:.1f}%")
        st.dataframe(display, hide_index=True, use_container_width=True)
        csv_bytes = at_risk.to_csv(index=False).encode("utf-8")
        st.download_button("Download at-risk student report", csv_bytes,
                           "attendance_alerts.csv", "text/csv")


# ----------------------------- STUDENT DIRECTORY -----------------------------

def directory_page(df):
    page_header("RECORD EXPLORER", "Student Directory",
                "Search, filter, sort and inspect student academic records.")
    if df.empty:
        show_empty_state()
        return

    result = filtered_records(df, "directory")
    if result.empty:
        st.info("No records match your search or filters.")
        return

    c1, c2 = st.columns([1, 1])
    with c1:
        sort_by = st.selectbox("Sort records by", ["Percentage", "Attendance", "Name", "Roll_No"])
    with c2:
        order = st.selectbox("Order", ["Highest to lowest", "Lowest to highest"])
    result = result.sort_values(sort_by, ascending=(order == "Lowest to highest"))
    columns = ["Roll_No", "Name", "Department", "Total", "Average", "Percentage", "Grade", "Attendance"]
    st.caption(f"{len(result)} student record(s) found")
    st.dataframe(
        result[columns].style.format({
            "Total": "{:.1f}", "Average": "{:.1f}",
            "Percentage": "{:.1f}%", "Attendance": "{:.1f}%"
        }),
        hide_index=True, use_container_width=True
    )

    st.write("")
    section("Individual student profile", "Select a student to inspect subject-wise marks.")
    selected_roll = st.selectbox("Choose roll number", result["Roll_No"].tolist(), key="profile_roll")
    student = result[result["Roll_No"] == selected_roll].iloc[0]
    p1, p2, p3, p4 = st.columns(4)
    with p1:
        metric_card("Student", student["Name"], f"Roll no. {student['Roll_No']}", "👤")
    with p2:
        metric_card("Overall score", f"{student['Percentage']:.1f}%", f"Grade {student['Grade']}", "📊")
    with p3:
        metric_card("Attendance", f"{student['Attendance']:.1f}%", student["Department"], "🗓️")
    with p4:
        metric_card("Total marks", f"{student['Total']:.0f}/600", "Six subjects", "📚")

    fig, ax = plt.subplots(figsize=(10, 3.5))
    labels = [SUBJECT_LABELS[s] for s in SUBJECTS]
    marks = [student[s] for s in SUBJECTS]
    bars = ax.bar(labels, marks, width=.6)
    ax.set_ylim(0, 110)
    ax.set_ylabel("Marks")
    ax.tick_params(axis="x", rotation=15)
    chart_style(ax)
    for bar, val in zip(bars, marks):
        ax.text(bar.get_x()+bar.get_width()/2, val+2, f"{val:.0f}", ha="center", fontsize=8)
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


# ----------------------------- ADD STUDENT -----------------------------

def add_student_page(df):
    page_header("STUDENT MANAGEMENT", "Add Student Record",
                "Register a student and enter their marks and attendance. Analytics update automatically.")
    with st.form("add_student_form", clear_on_submit=True):
        st.markdown("#### Student information")
        c1, c2, c3 = st.columns(3)
        with c1:
            roll = st.text_input("Roll number", placeholder="e.g. MCA001")
        with c2:
            name = st.text_input("Student name", placeholder="Full name")
        with c3:
            department = st.selectbox("Department", ["MCA", "BCA", "B.Tech", "M.Tech", "Other"])

        st.markdown("---")
        st.markdown("#### Subject marks")
        st.caption("Enter marks out of 100 for each subject.")
        mark_cols = st.columns(3)
        marks = []
        for i, subject in enumerate(SUBJECTS):
            with mark_cols[i % 3]:
                marks.append(st.number_input(
                    SUBJECT_LABELS[subject], min_value=0.0, max_value=100.0,
                    value=0.0, step=1.0, key=f"new_{subject}"
                ))

        attendance = st.number_input(
            "Attendance percentage", min_value=0.0, max_value=100.0,
            value=75.0, step=1.0
        )
        submitted = st.form_submit_button("Save student record", type="primary", use_container_width=True)

    if submitted:
        try:
            if not roll.strip():
                raise ValueError("Roll number cannot be empty.")
            if not name.strip():
                raise ValueError("Student name cannot be empty.")
            if not df.empty and roll.strip().lower() in df["Roll_No"].str.lower().values:
                raise ValueError("This roll number already exists.")
            if len(marks) != len(SUBJECTS) or any(pd.isna(m) or m < 0 or m > 100 for m in marks):
                raise ValueError("Please enter valid marks between 0 and 100.")
            student = make_student(roll, name, department, marks, attendance)
            updated = pd.concat([df, pd.DataFrame([student])], ignore_index=True)
            if save_data(updated):
                st.success(f"{name} has been added successfully.")
                st.rerun()
        except ValueError as exc:
            st.error(str(exc))
        except Exception as exc:
            st.error(f"Unable to add student: {exc}")


# ----------------------------- DATA MANAGEMENT -----------------------------

def data_management_page(df):
    page_header("DATA CONTROL CENTRE", "Data Management",
                "Import, export, back up or remove student records.")
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown("#### Export current records")
    st.caption("Download the complete dataset as a CSV file for backup or further analysis.")
    export_data = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download student_records.csv", export_data,
                       "student_records.csv", "text/csv", disabled=df.empty)
    st.markdown("</div>", unsafe_allow_html=True)

    st.write("")
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown("#### Import records from CSV")
    st.caption("Your CSV should contain Roll_No, Name, Department and the six subject mark columns. Derived totals and grades are recalculated.")
    uploaded = st.file_uploader("Choose a CSV file", type=["csv"])
    import_mode = st.radio("Import method", ["Add to existing records", "Replace all records"], horizontal=True)
    if st.button("Import CSV", type="primary", disabled=uploaded is None):
        try:
            incoming = normalise_data(pd.read_csv(uploaded))
            if incoming[["Roll_No", "Name"]].eq("").any().any():
                st.warning("Some imported rows have blank roll numbers or names. Review the file before importing.")
            else:
                if import_mode == "Add to existing records":
                    combined = pd.concat([df, incoming], ignore_index=True)
                    combined = combined.drop_duplicates(subset=["Roll_No"], keep="last")
                else:
                    combined = incoming.drop_duplicates(subset=["Roll_No"], keep="last")
                if save_data(combined):
                    st.success(f"Imported successfully. Current record count: {len(combined)}.")
                    st.rerun()
        except Exception as exc:
            st.error(f"Import failed: {exc}")
    st.markdown("</div>", unsafe_allow_html=True)

    st.write("")
    section("Record maintenance", "Delete a student record when it is no longer required.")
    if df.empty:
        st.info("There are no records to manage.")
    else:
        selected = st.selectbox(
            "Select student to delete",
            df["Roll_No"].tolist(),
            format_func=lambda r: f"{r} — {df.loc[df['Roll_No'] == r, 'Name'].iloc[0]}",
            key="delete_roll"
        )
        confirm = st.checkbox("I understand this action permanently removes the selected record.")
        if st.button("Delete selected record", type="secondary", disabled=not confirm):
            updated = df[df["Roll_No"] != selected].copy()
            if save_data(updated):
                st.success(f"Record {selected} deleted.")
                st.rerun()


# ----------------------------- SIDEBAR / ROUTING -----------------------------

with st.sidebar:
    st.markdown("""
    <div class="brand">
      <div class="brand-mark">🎓</div>
      <div class="brand-name">Student Analytics</div>
      <div class="brand-sub">Academic intelligence platform</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("##### WORKSPACE")
    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Performance Analytics",
            "Attendance Insights",
            "Student Directory",
            "Add Student",
            "Data Management"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("##### ANALYSIS SETTINGS")
    attendance_threshold = st.slider(
        "Attendance alert threshold",
        min_value=50, max_value=100, value=75, step=5,
        help="Students below this percentage appear in the attendance alert report."
    )
    st.markdown("---")
    st.markdown(
        '<div class="small-muted">Student Performance & Attendance Analyzer<br>Built with Python · Pandas · Matplotlib · Streamlit</div>',
        unsafe_allow_html=True
    )

df = load_data()

if page == "Overview":
    overview_page(df, attendance_threshold)
elif page == "Performance Analytics":
    performance_page(df)
elif page == "Attendance Insights":
    attendance_page(df, attendance_threshold)
elif page == "Student Directory":
    directory_page(df)
elif page == "Add Student":
    add_student_page(df)
elif page == "Data Management":
    data_management_page(df)
