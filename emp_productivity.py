import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Employee Attendance & Productivity", layout="wide")
st.title("👩‍💼 Employee Attendance & Productivity Dashboard")

# Upload attendance file
uploaded_file = st.file_uploader("Upload Attendance CSV/Excel", type=["csv", "xlsx"])
if uploaded_file:
    # Read file
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    st.subheader("📋 Data Preview")
    st.write(df.head())

    # Normalize column names
    df.columns = df.columns.str.strip().str.lower()

    # Required columns
    required_cols = ["date", "day", "in-time", "out-time"]
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        st.warning(f"Missing columns: {', '.join(missing)}")
        for col in missing:
            chosen = st.selectbox(f"Select column for {col}", df.columns)
            df[col] = df[chosen]

    # Convert date column
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    # Sidebar filters
    st.sidebar.header("📅 Filters")
    years = sorted(df["date"].dt.year.dropna().unique())
    months = sorted(df["date"].dt.month_name().dropna().unique())
    weeks = sorted(df["date"].dt.isocalendar().week.dropna().unique())

    filter_mode = st.sidebar.radio("Filter by:", ["Year", "Month", "Week", "Year+Month+Week"])

    selected_year = st.sidebar.selectbox("Select Year", years)
    selected_month = st.sidebar.selectbox("Select Month", months)
    selected_week = st.sidebar.selectbox("Select Week Number", weeks)

    # Apply flexible filters
    if filter_mode == "Year":
        filtered_df = df[df["date"].dt.year == selected_year]
    elif filter_mode == "Month":
        filtered_df = df[df["date"].dt.month_name() == selected_month]
    elif filter_mode == "Week":
        filtered_df = df[df["date"].dt.isocalendar().week == selected_week]
    else:  # Year+Month+Week
        filtered_df = df[
            (df["date"].dt.year == selected_year) &
            (df["date"].dt.month_name() == selected_month) &
            (df["date"].dt.isocalendar().week == selected_week)
        ]

    st.subheader("📋 Filtered Data Preview")
    st.write(filtered_df)

    # Employee columns
    employee_cols = [col for col in df.columns if col not in ["date", "day", "in-time", "out-time"]]

    # Attendance calculation
    attendance_summary = {}
    for emp in employee_cols:
        total_days = len(filtered_df)
        present_days = (filtered_df[emp].astype(str).str.lower() == "present").sum()
        attendance_pct = round((present_days / total_days) * 100, 2) if total_days > 0 else 0
        attendance_summary[emp] = {
            "Total Days": total_days,
            "Present Days": present_days,
            "Attendance %": attendance_pct
        }

    attendance_df = pd.DataFrame(attendance_summary).T
    st.subheader("✅ Attendance Summary (Filtered)")
    st.write(attendance_df)

    # Productivity calculation
    if not filtered_df.empty:
        time_df = filtered_df.copy()
        time_df["in-time"] = pd.to_datetime(time_df["in-time"], errors="coerce")
        time_df["out-time"] = pd.to_datetime(time_df["out-time"], errors="coerce")
        time_df["HoursWorked"] = (time_df["out-time"] - time_df["in-time"]).dt.seconds / 3600
        avg_hours = time_df["HoursWorked"].mean()

        st.subheader("⏱️ Productivity (Hours Worked)")
        st.write(f"Average Hours Worked per Day: {avg_hours:.2f} hrs")

        # Attendance %
        st.subheader("📊 Attendance Percentage by Employee")
        fig, ax = plt.subplots()
        attendance_df["Attendance %"].plot(kind="bar", ax=ax, color="skyblue", edgecolor="black")
        ax.set_ylabel("Attendance %")
        ax.set_title("Employee Attendance Rates")
        st.pyplot(fig)

        # Hours worked trend
        st.subheader("📈 Daily Hours Worked Trend")
        fig2, ax2 = plt.subplots()
        ax2.plot(time_df["date"], time_df["HoursWorked"], marker="o", linestyle="-", color="green")
        ax2.set_ylabel("Hours Worked")
        ax2.set_title("Daily Productivity Trend")
        st.pyplot(fig2)
    else:
        st.warning("No data available for the selected filters.")
