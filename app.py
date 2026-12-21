import os

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="EV Battery Intelligence",
    page_icon="🔋",
    layout="wide",
)

# ----------------------------------------------------------
# VISUAL THEME - MODERN EV BATTERY CONTROL CENTER
# ----------------------------------------------------------
st.markdown("""
<style>
    :root {
        --bg-main: #07111f;
        --bg-panel: #0d1b2d;
        --bg-panel-2: #11243a;
        --accent: #20d6c7;
        --accent-blue: #4ea5ff;
        --text-main: #e8f1fb;
        --text-muted: #c3d3e2;
        --line: rgba(148, 178, 205, 0.16);
    }
    .stApp {
        --text-color: #e8f1fb;
        --background-color: #07111f;
        --secondary-background-color: #11243a;
        --primary-color: #20d6c7;
        background: radial-gradient(ellipse at 15% 0%, #102a40 0%, #07111f 48%, #060d18 100%);
        color: var(--text-main);
        color-scheme: dark;
    }
    [data-testid="stAppViewContainer"] p,
    [data-testid="stAppViewContainer"] label,
    [data-testid="stAppViewContainer"] li,
    [data-testid="stAppViewContainer"] small,
    [data-testid="stAppViewContainer"] summary,
    [data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"],
    [data-testid="stAppViewContainer"] [data-testid="stWidgetLabel"] {
        color: #d7e5f2;
    }
    [data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"] {
        opacity: 1;
    }
    [data-testid="stHeader"] { background: rgba(7, 17, 31, 0.82); }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1d30 0%, #091525 100%);
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #d7e5f2; }
    [data-testid="stSidebar"] label, [data-testid="stSidebar"] [role="radiogroup"] {
        color: #dce9f5;
    }
    [data-testid="stSidebar"] button {
        color: #e8f1fb;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label {
        padding: 9px 12px;
        border-radius: 10px;
        margin: 3px 0;
        transition: background .2s ease;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover { background: rgba(32,214,199,.10); }
    .hero {
        padding: 25px 28px 23px 28px;
        border: 1px solid rgba(67, 190, 208, .25);
        border-radius: 18px;
        background: linear-gradient(115deg, rgba(17,48,69,.96), rgba(12,29,49,.96) 58%, rgba(13,50,63,.92));
        box-shadow: 0 14px 40px rgba(0,0,0,.20);
        margin: 4px 0 24px 0;
    }
    .hero-kicker {
        color: #55dfd2;
        font-size: .76rem;
        font-weight: 700;
        letter-spacing: .16em;
        text-transform: uppercase;
        margin-bottom: 8px;
    }
    .hero h1 { color: #f2f8ff; font-size: clamp(1.65rem, 3vw, 2.35rem); margin: 0; font-weight: 750; }
    .hero p { color: #a9c1d6; margin: 8px 0 0 0; font-size: 1rem; }
    .hero-line { height: 3px; width: 76px; border-radius: 5px; background: linear-gradient(90deg,#20d6c7,#4ea5ff); margin-top: 18px; }
    h1, h2, h3 { color: #eaf4ff; }
    h2 { padding-bottom: 8px; border-bottom: 1px solid var(--line); }
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, rgba(17,36,58,.98), rgba(11,27,45,.98));
        border: 1px solid rgba(107,154,190,.20);
        padding: 15px 17px;
        border-radius: 14px;
        box-shadow: 0 7px 20px rgba(0,0,0,.13);
    }
    [data-testid="stMetricLabel"] { color: #c3d3e2; }
    [data-testid="stMetricValue"] { color: #f1f8ff; }
    [data-testid="stMetricDelta"] { color: #4ce0c8; }
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        border: 1px solid var(--line);
        border-radius: 12px;
        overflow: hidden;
    }
    div[data-testid="stPlotlyChart"] {
        background: rgba(13,27,45,.68);
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 8px 8px 0 8px;
    }
    div.stButton > button, div.stDownloadButton > button {
        border-radius: 10px;
        border: 1px solid rgba(32,214,199,.42);
        font-weight: 650;
        transition: all .18s ease;
    }
    div.stButton > button:not([kind="primary"]),
    div.stDownloadButton > button,
    [data-testid="stFileUploader"] button {
        background: #15304a;
        color: #f1f8ff;
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg,#0eaa9f,#167fc4);
        color: white;
        border: 0;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        border-color: #20d6c7;
        color: #20d6c7;
        transform: translateY(-1px);
    }
    [data-testid="stAlert"] { border-radius: 12px; }
    [data-testid="stFileUploader"] section {
        background: rgba(13,27,45,.72);
        border: 1px dashed rgba(80,180,205,.38);
        border-radius: 13px;
    }
    [data-testid="stFileUploader"] small,
    [data-testid="stFileUploader"] span,
    [data-testid="stFileUploader"] [data-testid="stMarkdownContainer"] {
        color: #d7e5f2;
        opacity: 1;
    }
    .stApp [data-baseweb="select"] > div,
    .stApp [data-baseweb="input"] > div,
    .stApp [data-baseweb="textarea"] {
        background-color: #11243a;
        border-color: #7893aa;
        color: #f1f8ff;
    }
    .stApp [data-baseweb="select"] *,
    .stApp input,
    .stApp textarea {
        color: #f1f8ff;
    }
    .stApp input::placeholder,
    .stApp textarea::placeholder {
        color: #b8c9d8;
        opacity: 1;
    }
    hr { border-color: var(--line); }
    .sidebar-brand {
        padding: 15px 13px;
        border: 1px solid rgba(32,214,199,.25);
        background: linear-gradient(135deg,rgba(20,75,85,.36),rgba(16,36,58,.7));
        border-radius: 13px;
        margin-bottom: 14px;
    }
    .sidebar-brand strong { display:block; color:#eaf7ff; font-size:1rem; }
    .sidebar-brand span { color:#66dcd2; font-size:.72rem; letter-spacing:.1em; text-transform:uppercase; }
    .footer-note { color:#b8c9d8; font-size:.78rem; text-align:center; padding:18px 0 8px 0; }
</style>
<div class="hero">
    <div class="hero-kicker">EV BATTERY INTELLIGENCE • MONITORING & ANALYTICS</div>
    <h1>🔋 EV Battery Intelligence System</h1>
    <p>AI-Powered Predictive Battery Compatibility and Mismatch Prevention</p>
    <div class="hero-line"></div>
</div>
""", unsafe_allow_html=True)

# Use a consistent dark Plotly theme for all analytics charts.
px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = ["#20d6c7", "#4ea5ff", "#f5b942", "#a78bfa", "#fb7185"]

DATASET_PATH = os.path.join(os.path.dirname(__file__), "battery_cycle_summary.csv")

uploaded_file = st.file_uploader(
    "Upload Battery Cycle CSV",
    type=["csv"],
    help="Upload a new battery cycle dataset or keep the default file.",
)

try:
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        dataset_name = uploaded_file.name
    elif os.path.exists(DATASET_PATH):
        df = pd.read_csv(DATASET_PATH)
        dataset_name = "battery_cycle_summary.csv"
    else:
        st.error("battery_cycle_summary.csv not found. Upload a CSV to continue.")
        st.stop()
except Exception as error:
    st.error(f"Dataset loading failed: {error}")
    st.stop()

required_columns = {
    "Cell_ID",
    "Cycle_Number",
    "Cycle_Type",
    "Capacity_Ah",
}
missing_columns = sorted(required_columns.difference(df.columns))
if missing_columns:
    st.error(
        f"Invalid dataset '{dataset_name}'. Missing required columns: "
        + ", ".join(missing_columns)
    )
    st.stop()

st.caption(f"Active dataset: {dataset_name}")

df["Capacity_Ah"] = pd.to_numeric(df["Capacity_Ah"], errors="coerce")
df["Cycle_Number"] = pd.to_numeric(df["Cycle_Number"], errors="coerce")

st.sidebar.markdown("""
<div class="sidebar-brand">
    <strong>🔋 BATTERY INTELLIGENCE</strong>
    <span>Control Center</span>
</div>
""", unsafe_allow_html=True)
st.sidebar.caption("SELECT A MODULE")

page = st.sidebar.radio(
    "Select a feature",
    [
        "Dashboard Overview",
        "Live Battery Monitoring",
        "Battery Health Analysis",
        "Battery Compatibility",
        "Degradation Risk Analysis",
        "Mismatch Detection",
        "Early Warning System",
        "Dataset Quality",
    ],
    key="main_navigation",
)

cell_ids = sorted(df["Cell_ID"].dropna().unique())
if not cell_ids:
    st.error("No valid battery cell IDs found in the dataset.")
    st.stop()

selected_cell = st.sidebar.selectbox(
    "Select battery cell",
    cell_ids,
    key="global_cell_selector",
)
st.sidebar.caption(f"Active dataset: {dataset_name}")

if page == "Dashboard Overview":
    st.header("📊 Battery Dataset Overview")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Battery Cells", df["Cell_ID"].nunique())
    col2.metric("Total Cycle Records", len(df))
    col3.metric("Average Capacity", f"{df['Capacity_Ah'].mean():.3f} Ah")
    col4.metric("Missing Capacity Values", int(df["Capacity_Ah"].isna().sum()))

    st.markdown("---")
    st.header("🔍 Individual Battery Analysis")

    cell_data = df[df["Cell_ID"] == selected_cell].copy()

    st.subheader(f"Capacity Trend - {selected_cell}")
    capacity_data = (
        cell_data.dropna(subset=["Capacity_Ah", "Cycle_Number"])
        .sort_values("Cycle_Number")
    )

    if not capacity_data.empty:
        fig = px.line(
            capacity_data,
            x="Cycle_Number",
            y="Capacity_Ah",
            markers=True,
            title="Battery Capacity Across Cycles",
            labels={
                "Cycle_Number": "Cycle Number",
                "Capacity_Ah": "Capacity (Ah)",
            },
        )
        st.plotly_chart(fig, width="stretch")
    else:
        st.warning("No valid capacity records available.")

    st.subheader("Battery Cell Statistics")
    valid_capacity = capacity_data["Capacity_Ah"]

    if not valid_capacity.empty:
        c1, c2, c3 = st.columns(3)
        c1.metric("Average Capacity", f"{valid_capacity.mean():.3f} Ah")
        c2.metric("Maximum Capacity", f"{valid_capacity.max():.3f} Ah")
        c3.metric("Minimum Capacity", f"{valid_capacity.min():.3f} Ah")

    st.markdown("---")

if page == "Battery Health Analysis":
    # BATTERY HEALTH ANALYSIS
    st.header("🔋 Battery Health Analysis")

    if "Cycle_Type" in df.columns:
        discharge_data = df[
            df["Cycle_Type"].astype(str).str.contains("discharge", case=False, na=False)
        ].copy()
    else:
        discharge_data = df.copy()

    health_records = []
    discharge_data = discharge_data.dropna(
        subset=["Cell_ID", "Cycle_Number", "Capacity_Ah"]
    )
    discharge_data = discharge_data[discharge_data["Capacity_Ah"] > 0]

    for cell_id, group in discharge_data.groupby("Cell_ID"):
        group = group.sort_values("Cycle_Number").copy()
        baseline = group["Capacity_Ah"].head(5).median()

        if pd.isna(baseline) or baseline <= 0:
            continue

        group["Baseline_Capacity_Ah"] = baseline
        group["Capacity_Retention_Percent"] = (
            group["Capacity_Ah"] / baseline
        ) * 100
        group["Capacity_Loss_Percent"] = (
            100 - group["Capacity_Retention_Percent"]
        )

        for _, row in group.iterrows():
            health_records.append({
                "Cell_ID": cell_id,
                "Cycle_Number": row["Cycle_Number"],
                "Capacity_Ah": row["Capacity_Ah"],
                "Baseline_Capacity_Ah": baseline,
                "Capacity_Retention_Percent": row["Capacity_Retention_Percent"],
                "Capacity_Loss_Percent": row["Capacity_Loss_Percent"],
            })

    health_df = pd.DataFrame(health_records)

    if not health_df.empty:
        latest_health = (
            health_df.sort_values("Cycle_Number")
            .groupby("Cell_ID")
            .tail(1)
            .copy()
        )

        retention_limit = st.slider(
            "Capacity retention screening threshold (%)",
            min_value=50,
            max_value=100,
            value=80,
        )

        latest_health["Screening_Status"] = latest_health[
            "Capacity_Retention_Percent"
        ].apply(
            lambda value: "Review Required"
            if value < retention_limit
            else "Above Screening Threshold"
        )

        selected_health = health_df[
            health_df["Cell_ID"] == selected_cell
        ].sort_values("Cycle_Number")

        st.subheader(f"Health Metrics - {selected_cell}")

        if not selected_health.empty:
            latest = selected_health.iloc[-1]
            h1, h2, h3 = st.columns(3)
            h1.metric("Baseline Capacity", f"{latest['Baseline_Capacity_Ah']:.3f} Ah")
            h2.metric(
                "Latest Capacity Retention",
                f"{latest['Capacity_Retention_Percent']:.2f}%",
            )
            h3.metric(
                "Estimated Capacity Loss",
                f"{latest['Capacity_Loss_Percent']:.2f}%",
            )

            fig_health = px.line(
                selected_health,
                x="Cycle_Number",
                y="Capacity_Retention_Percent",
                markers=True,
                title="Capacity Retention Across Discharge Cycles",
                labels={
                    "Cycle_Number": "Cycle Number",
                    "Capacity_Retention_Percent": "Capacity Retention (%)",
                },
            )
            fig_health.add_hline(
                y=retention_limit,
                line_dash="dash",
                annotation_text="Screening Threshold",
            )
            st.plotly_chart(fig_health, width="stretch")

        st.subheader("Battery Health Comparison")
        st.dataframe(
            latest_health[
                [
                    "Cell_ID",
                    "Capacity_Ah",
                    "Baseline_Capacity_Ah",
                    "Capacity_Retention_Percent",
                    "Capacity_Loss_Percent",
                    "Screening_Status",
                ]
            ].sort_values("Capacity_Retention_Percent"),
            width="stretch",
        )

        st.download_button(
            "Download Battery Health Report",
            data=latest_health.to_csv(index=False),
            file_name="battery_health_report.csv",
            mime="text/csv",
        )
    else:
        st.warning(
            "No valid discharge capacity records found. "
            "Please check the Cycle_Type column in your dataset."
        )

    st.markdown("---")

if page == "Battery Compatibility":
    # BATTERY COMPATIBILITY ANALYSIS
    st.header("🤖 AI-Based Battery Compatibility Analysis")

    predictions_path = os.path.join(
        os.path.dirname(__file__),
        "battery_compatibility_predictions.csv",
    )
    pairwise_path = os.path.join(
        os.path.dirname(__file__),
        "battery_pairwise_compatibility_scores.csv",
    )
    pack_path = os.path.join(
        os.path.dirname(__file__),
        "optimal_battery_pack_combinations.csv",
    )

    if os.path.exists(predictions_path) and os.path.exists(pairwise_path):
        compatibility_predictions = pd.read_csv(predictions_path)
        pairwise_scores = pd.read_csv(pairwise_path)

        score_column = (
            "Compatibility_Score"
            if "Compatibility_Score" in pairwise_scores.columns
            else "Score"
        )

        total_cells = compatibility_predictions["Cell_ID"].nunique()
        total_groups = compatibility_predictions["Compatibility_Group"].nunique()
        total_pairs = len(pairwise_scores)

        if not pairwise_scores.empty:
            highest_pair = pairwise_scores.loc[
                pairwise_scores[score_column].idxmax()
            ]
            average_score = pairwise_scores[score_column].mean()

            st.subheader("Compatibility Overview")
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Cells Analyzed", total_cells)
            m2.metric("Compatibility Groups", total_groups)
            m3.metric("Cell Pairs Compared", total_pairs)
            m4.metric("Average Similarity Score", f"{average_score:.2f}")

            st.subheader("🏆 Most Similar Battery Pair")
            st.write(
                f"**{highest_pair['Cell_A']} and {highest_pair['Cell_B']}**"
            )
            st.metric(
                "Pair Similarity Score",
                f"{highest_pair[score_column]:.2f} / 100",
            )
            st.caption(
                "Heuristic similarity based on scaled feature distance; "
                "not a probability or certified safety measurement."
            )

            st.subheader("📊 Battery Compatibility Group Distribution")
            group_counts = (
                compatibility_predictions["Compatibility_Group"]
                .value_counts()
                .sort_index()
                .reset_index()
            )
            group_counts.columns = ["Compatibility_Group", "Number_of_Cells"]

            fig_groups = px.bar(
                group_counts,
                x="Compatibility_Group",
                y="Number_of_Cells",
                text="Number_of_Cells",
                title="Number of Cells in Each Compatibility Group",
                labels={
                    "Compatibility_Group": "Group",
                    "Number_of_Cells": "Number of Cells",
                },
            )
            st.plotly_chart(fig_groups, width="stretch")

            st.subheader("Battery Group Assignments")
            st.dataframe(
                compatibility_predictions.sort_values("Compatibility_Group"),
                width="stretch",
            )

            st.subheader("🔗 Top 15 Most Similar Battery Pairs")
            top_pairs = pairwise_scores.sort_values(
                score_column,
                ascending=False,
            ).head(15)
            st.dataframe(top_pairs, width="stretch")

            st.download_button(
                "Download Pairwise Compatibility Report",
                data=pairwise_scores.to_csv(index=False),
                file_name="battery_pairwise_compatibility_report.csv",
                mime="text/csv",
            )
            st.download_button(
                "Download Battery Group Assignments",
                data=compatibility_predictions.to_csv(index=False),
                file_name="battery_compatibility_groups.csv",
                mime="text/csv",
            )

            st.subheader("🔋 Recommended Battery Pack Combinations")
            if os.path.exists(pack_path):
                pack_combinations = pd.read_csv(pack_path)
                st.dataframe(pack_combinations, width="stretch")
                st.download_button(
                    "Download Battery Pack Recommendations",
                    data=pack_combinations.to_csv(index=False),
                    file_name="optimal_battery_pack_combinations.csv",
                    mime="text/csv",
                )
            else:
                st.info("Optimal battery pack combinations file was not found.")
        else:
            st.warning("No pairwise compatibility scores available.")
    else:
        st.warning(
            "Compatibility result files are missing. "
            "Run prediction and pairwise score generation first."
        )

    st.markdown("---")

if page == "Degradation Risk Analysis":
    # BATTERY DEGRADATION RISK ANALYSIS
    st.header("⚠️ Predictive Battery Degradation Risk Analysis")

    risk_path = os.path.join(
        os.path.dirname(__file__),
        "battery_degradation_risk_results.csv",
    )

    if os.path.exists(risk_path):
        risk_df = pd.read_csv(risk_path)

        required_risk_columns = {
            "Cell_ID",
            "Cycle_Number",
            "Risk_Probability",
            "Risk_Status",
        }
        missing_risk_columns = sorted(required_risk_columns.difference(risk_df.columns))

        if missing_risk_columns:
            st.warning(
                "Degradation risk data is missing required columns: "
                + ", ".join(missing_risk_columns)
            )
        else:
            risk_df["Risk_Probability"] = pd.to_numeric(
                risk_df["Risk_Probability"],
                errors="coerce",
            )
            risk_df["Cycle_Number"] = pd.to_numeric(
                risk_df["Cycle_Number"],
                errors="coerce",
            )
            risk_df = risk_df.dropna(
                subset=["Cell_ID", "Risk_Probability", "Risk_Status"]
            )

            if not risk_df.empty:
                total_predictions = len(risk_df)
                high_risk_count = (risk_df["Risk_Status"] == "HIGH RISK").sum()
                normal_count = (risk_df["Risk_Status"] == "NORMAL").sum()
                average_risk = risk_df["Risk_Probability"].mean()

                st.subheader("Overall Degradation Risk Overview")
                r1, r2, r3, r4 = st.columns(4)
                r1.metric("Total Predictions", total_predictions)
                r2.metric("Normal Records", int(normal_count))
                r3.metric("High-Risk Records", int(high_risk_count))
                r4.metric("Average Risk Score", f"{average_risk:.2f}%")

                st.caption(
                    "Risk scores are outputs from the existing saved Random Forest "
                    "model. They are not verified failure probabilities or safety certifications."
                )

                st.subheader("Degradation Risk Distribution")
                risk_distribution = (
                    risk_df["Risk_Status"]
                    .value_counts()
                    .reset_index()
                )
                risk_distribution.columns = ["Risk_Status", "Records"]

                fig_risk = px.pie(
                    risk_distribution,
                    names="Risk_Status",
                    values="Records",
                    title="Normal vs High-Risk Predictions",
                    hole=0.45,
                )
                st.plotly_chart(fig_risk, width="stretch")

                st.subheader("Battery-Wise Risk Comparison")
                risk_summary = risk_df.groupby("Cell_ID").agg(
                    Total_Records=("Risk_Status", "count"),
                    High_Risk_Records=(
                        "Risk_Status",
                        lambda values: (values == "HIGH RISK").sum(),
                    ),
                    Average_Risk=("Risk_Probability", "mean"),
                    Maximum_Risk=("Risk_Probability", "max"),
                ).reset_index()
                risk_summary["High_Risk_Percent"] = (
                    risk_summary["High_Risk_Records"]
                    / risk_summary["Total_Records"]
                    * 100
                )
                risk_summary = risk_summary.sort_values(
                    "High_Risk_Percent",
                    ascending=False,
                )

                fig_battery_risk = px.bar(
                    risk_summary,
                    x="Cell_ID",
                    y="High_Risk_Percent",
                    title="High-Risk Record Percentage by Battery",
                    labels={
                        "Cell_ID": "Battery Cell",
                        "High_Risk_Percent": "High-Risk Records (%)",
                    },
                )
                st.plotly_chart(fig_battery_risk, width="stretch")
                st.dataframe(risk_summary.round(2), width="stretch")

                st.subheader("Individual Battery Risk Monitoring")
                risk_cells = sorted(risk_df["Cell_ID"].dropna().unique())
                risk_selected_cell = st.selectbox(
                    "Select a Battery for Risk Monitoring",
                    risk_cells,
                    key="risk_cell_selector",
                )
                selected_risk_data = risk_df[
                    risk_df["Cell_ID"] == risk_selected_cell
                ].sort_values("Cycle_Number")

                if not selected_risk_data.empty:
                    latest_risk = selected_risk_data.iloc[-1]
                    q1, q2 = st.columns(2)
                    q1.metric(
                        "Latest Risk Score",
                        f"{latest_risk['Risk_Probability']:.2f}%",
                    )
                    q2.metric(
                        "Latest Model Classification",
                        latest_risk["Risk_Status"],
                    )

                    fig_risk_trend = px.line(
                        selected_risk_data,
                        x="Cycle_Number",
                        y="Risk_Probability",
                        markers=True,
                        title=f"Degradation Risk Trend - {risk_selected_cell}",
                        labels={
                            "Cycle_Number": "Cycle Number",
                            "Risk_Probability": "Model Risk Score (%)",
                        },
                    )
                    st.plotly_chart(fig_risk_trend, width="stretch")

                st.download_button(
                    "Download Degradation Risk Report",
                    data=risk_summary.to_csv(index=False),
                    file_name="battery_degradation_risk_summary.csv",
                    mime="text/csv",
                )
            else:
                st.warning("No valid degradation risk records available.")
    else:
        st.warning("Battery degradation risk results file not found.")

    st.markdown("---")

if page == "Early Warning System":
    # EARLY WARNING SYSTEM
    st.header("🚦 Combined Battery Early Warning")

    early_warning_path = os.path.join(
        os.path.dirname(__file__),
        "battery_early_warning_report.csv",
    )

    if os.path.exists(early_warning_path):
        warning_df = pd.read_csv(early_warning_path)
        required_warning_columns = {
            "Cell_ID",
            "Warning_Count",
            "Warning_Level",
        }
        missing_warning_columns = sorted(
            required_warning_columns.difference(warning_df.columns)
        )

        if missing_warning_columns:
            st.warning(
                "Early warning data is missing required columns: "
                + ", ".join(missing_warning_columns)
            )
        else:
            warning_df["Warning_Count"] = pd.to_numeric(
                warning_df["Warning_Count"],
                errors="coerce",
            )
            warning_df = warning_df.dropna(
                subset=["Cell_ID", "Warning_Count", "Warning_Level"]
            )

            if not warning_df.empty:
                warning_counts = warning_df["Warning_Level"].value_counts()
                w1, w2, w3 = st.columns(3)
                w1.metric(
                    "High-Priority Reviews",
                    int(warning_counts.get("HIGH PRIORITY REVIEW", 0)),
                )
                w2.metric(
                    "Attention Required",
                    int(warning_counts.get("ATTENTION REQUIRED", 0)),
                )
                w3.metric(
                    "Normal Screening",
                    int(warning_counts.get("NORMAL SCREENING", 0)),
                )

                st.caption(
                    "Warning levels combine health, degradation-risk, and mismatch "
                    "flags for screening. They are not certified failure predictions."
                )

                warning_distribution = (
                    warning_df["Warning_Level"]
                    .value_counts()
                    .reset_index()
                )
                warning_distribution.columns = ["Warning_Level", "Cell_Count"]
                fig_warning = px.pie(
                    warning_distribution,
                    names="Warning_Level",
                    values="Cell_Count",
                    title="Combined Battery Warning Levels",
                    hole=0.45,
                )
                st.plotly_chart(fig_warning, width="stretch")

                st.subheader("Battery-Wise Early Warning Results")
                display_warning_columns = [
                    column
                    for column in [
                        "Cell_ID",
                        "Capacity_Retention_Percent",
                        "Latest_Risk_Status",
                        "Mismatch_Status",
                        "Warning_Count",
                        "Warning_Level",
                    ]
                    if column in warning_df.columns
                ]
                st.dataframe(
                    warning_df[display_warning_columns].sort_values(
                        ["Warning_Count", "Cell_ID"],
                        ascending=[False, True],
                    ),
                    width="stretch",
                    hide_index=True,
                )
                st.download_button(
                    "Download Early Warning Report",
                    data=warning_df.to_csv(index=False),
                    file_name="battery_early_warning_report.csv",
                    mime="text/csv",
                )
            else:
                st.warning("No valid early warning records found.")
    else:
        st.warning(
            "Early warning report not found. "
            "Run generate_early_warning.py first."
        )



if page == "Live Battery Monitoring":
    # ==========================================================
    # CONTINUOUS LIVE BATTERY SENSOR SIMULATION
    # ==========================================================

    import numpy as np
    from datetime import datetime
    from live_data_collector import (
        save_sensor_readings,
        load_sensor_history,
        get_sensor_history,
    )

    st.divider()
    st.header("🔴 Live Battery Sensor Monitoring")

    st.write(
        "Continuously simulates battery voltage, temperature "
        "and pack current measurements."
    )
    st.info(
        "Virtual hardware simulation only. No physical sensors "
        "or battery pack are connected."
    )

    if "live_monitoring" not in st.session_state:
        st.session_state.live_monitoring = False

    if "live_sensor_history" not in st.session_state:
        st.session_state.live_sensor_history = load_sensor_history()

    st.subheader("Monitoring Configuration")


    c1, c2, c3, c4, c5 = st.columns(5)

    with c1:
        voltage_limit = st.number_input(
            "Minimum cell voltage (V)",
            min_value=2.5,
            max_value=4.0,
            value=3.3,
            step=0.1,
            key="live_voltage_limit"
        )

    with c2:
        temperature_limit = st.number_input(
            "Maximum temperature (°C)",
            min_value=25,
            max_value=70,
            value=40,
            step=1,
            key="live_temperature_limit"
        )

    with c3:
        imbalance_limit = st.number_input(
            "Maximum voltage difference (V)",
            min_value=0.01,
            max_value=0.5,
            value=0.08,
            step=0.01,
            key="live_imbalance_limit"
        )

    with c4:
        current_limit = st.number_input(
            "Maximum pack current (A)",
            min_value=1.0,
            max_value=20.0,
            value=6.0,
            step=0.5,
            key="live_current_limit"
        )

    with c5:
        drop_limit = st.number_input(
            "Sudden voltage drop (V)",
            min_value=0.01,
            max_value=0.5,
            value=0.08,
            step=0.01,
            key="live_drop_limit"
        )


    inject_anomaly = st.checkbox(
        "Simulate abnormal behaviour in Cell 3",
        key="live_inject_anomaly",
    )

    st.subheader("Monitoring Controls")

    start_col, stop_col, reset_col = st.columns(3)

    with start_col:
        if st.button("▶ Start Monitoring", type="primary", key="live_start"):
            st.session_state.live_monitoring = True
            st.session_state.live_previous_readings = {}
            st.session_state.live_base_voltage = float(
                np.random.uniform(3.70, 3.78)
            )

    with stop_col:
        if st.button("⏹ Stop Monitoring", key="live_stop"):
            st.session_state.live_monitoring = False

    with reset_col:
        if st.button("↻ Reset History", key="live_reset"):
            st.session_state.live_sensor_history = []

    if st.session_state.live_monitoring:
        st.success("Monitoring is running. Readings update every 2 seconds.")
    else:
        st.warning("Monitoring is stopped. Press Start Monitoring to begin.")


    @st.fragment(run_every="2s")
    def live_sensor_dashboard():
        if not st.session_state.live_monitoring:
            st.info("Start monitoring to generate live sensor readings.")
            return

        rng = np.random.default_rng()
        previous_readings = st.session_state.get(
            "live_previous_readings", {}
        )
        base_voltage = st.session_state.get("live_base_voltage")
        if base_voltage is None:
            base_voltage = float(rng.uniform(3.70, 3.78))
            st.session_state.live_base_voltage = base_voltage

        base_temperature = 30.0
        readings = []

        for i in range(4):
            cell_name = f"Cell {i + 1}"
            voltage = base_voltage + rng.normal(0, 0.008)
            temperature = base_temperature + rng.normal(0, 0.3)

            if inject_anomaly and i == 2:
                voltage = 3.10 + rng.normal(0, 0.01)
                temperature = 44 + rng.normal(0, 0.5)

            readings.append(
                {
                    "Cell_ID": cell_name,
                    "Voltage_V": round(float(voltage), 3),
                    "Temperature_C": round(float(temperature), 2),
                }
            )

        if inject_anomaly:
            pack_current = round(float(rng.uniform(7.0, 8.0)), 2)
        else:
            pack_current = round(float(rng.uniform(1.0, 5.0)), 2)

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        voltages = [item["Voltage_V"] for item in readings]
        voltage_difference = max(voltages) - min(voltages)
        imbalance_abnormal = voltage_difference > imbalance_limit

        for item in readings:
            cell_name = item["Cell_ID"]
            item["Timestamp"] = timestamp
            item["Pack_Current_A"] = pack_current

            voltage_abnormal = item["Voltage_V"] < voltage_limit
            temperature_abnormal = item["Temperature_C"] > temperature_limit
            current_abnormal = pack_current > current_limit
            previous_voltage = previous_readings.get(cell_name)
            sudden_drop = (
                previous_voltage is not None
                and previous_voltage - item["Voltage_V"] > drop_limit
            )

            item["Voltage_Status"] = (
                "LOW VOLTAGE" if voltage_abnormal else "NORMAL"
            )
            item["Temperature_Status"] = (
                "HIGH TEMPERATURE" if temperature_abnormal else "NORMAL"
            )
            item["Current_Status"] = (
                "HIGH CURRENT" if current_abnormal else "NORMAL"
            )
            item["Sudden_Drop_Status"] = (
                "SUDDEN VOLTAGE DROP" if sudden_drop else "NORMAL"
            )
            item["Voltage_Difference_V"] = round(voltage_difference, 3)
            
            if (
                voltage_abnormal
                or temperature_abnormal
                or sudden_drop
            ):
                item["Overall_Status"] = "ABNORMAL"
            elif (
                imbalance_abnormal
                and item["Voltage_V"] == min(voltages)
            ):
                item["Overall_Status"] = "POTENTIAL MISMATCH"
            else:
                item["Overall_Status"] = "NORMAL"


        st.session_state.live_previous_readings = {
            item["Cell_ID"]: item["Voltage_V"]
            for item in readings
        }


        save_sensor_readings(readings)
        st.session_state.live_sensor_history.extend(readings)
        st.session_state.live_sensor_history = (
            st.session_state.live_sensor_history[-500:]
        )

        latest_df = pd.DataFrame(readings)
        history_df = pd.DataFrame(st.session_state.live_sensor_history)

        st.subheader("Live Monitoring Overview")
        abnormal_count = (latest_df["Overall_Status"] == "ABNORMAL").sum()
        mismatch_count = (
            latest_df["Overall_Status"] == "POTENTIAL MISMATCH"
        ).sum()

        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Monitored Cells", 4)
        m2.metric("Pack Current", f"{pack_current:.2f} A")
        m3.metric("Abnormal Cells", int(abnormal_count))
        m4.metric("Potential Mismatches", int(mismatch_count))
        m5.metric("Voltage Difference", f"{voltage_difference:.3f} V")

        st.subheader("Live Cell Sensor Readings")
        st.dataframe(
            latest_df[
                [
                    "Cell_ID",
                    "Voltage_V",
                    "Temperature_C",
                    "Pack_Current_A",
                    "Voltage_Status",
                    "Temperature_Status",
                    "Current_Status",
                    "Sudden_Drop_Status",
                    "Overall_Status",
                ]
            ],
            width="stretch",
            hide_index=True,
        )

        st.subheader("Live Voltage Monitoring")
        voltage_chart = history_df.pivot(
            index="Timestamp",
            columns="Cell_ID",
            values="Voltage_V",
        )
        st.line_chart(voltage_chart)

        st.subheader("Live Temperature Monitoring")
        temperature_chart = history_df.pivot(
            index="Timestamp",
            columns="Cell_ID",
            values="Temperature_C",
        )
        st.line_chart(temperature_chart)

        st.subheader("Live Pack Current")
        current_chart = (
            history_df[["Timestamp", "Pack_Current_A"]]
            .drop_duplicates("Timestamp")
            .set_index("Timestamp")
        )
        st.line_chart(current_chart)

        st.subheader("Live Battery Mismatch Alerts")
        if pack_current > current_limit:
            st.error(f"HIGH PACK CURRENT DETECTED: {pack_current:.2f} A")

        sudden_drop_cells = latest_df.loc[
            latest_df["Sudden_Drop_Status"] == "SUDDEN VOLTAGE DROP",
            "Cell_ID",
        ].tolist()
        if sudden_drop_cells:
            st.error(
                "Sudden voltage drop detected in: "
                + ", ".join(sudden_drop_cells)
            )

        hot_cells = latest_df.loc[
            latest_df["Temperature_Status"] == "HIGH TEMPERATURE",
            "Cell_ID",
        ].tolist()
        if hot_cells:
            st.warning(
                "High temperature detected in: "
                + ", ".join(hot_cells)
            )

        if voltage_difference > imbalance_limit:
            st.error(
                "Voltage imbalance detected! "
                f"Cell-to-cell difference: {voltage_difference:.3f} V"
            )

        if mismatch_count > 0:
            mismatch_cells = latest_df[
                latest_df["Overall_Status"] == "POTENTIAL MISMATCH"
            ]["Cell_ID"].tolist()
            st.warning(
                "Pack voltage imbalance detected. Potential mismatch: "
                + ", ".join(mismatch_cells)
            )

        if abnormal_count > 0:
            st.warning(f"{int(abnormal_count)} cell(s) require inspection.")
            for _, row in latest_df.iterrows():
                if row["Overall_Status"] == "ABNORMAL":
                    st.write(
                        f"{row['Cell_ID']} — "
                        f"{row['Voltage_Status']}, {row['Temperature_Status']}, "
                        f"{row['Current_Status']}, {row['Sudden_Drop_Status']}"
                    )
        elif mismatch_count == 0:
            st.success(
                "All simulated cells are within the configured "
                "demonstration thresholds."
            )

        st.caption(f"Last simulated reading: {timestamp}")


    live_sensor_dashboard()

    permanent_history_df = get_sensor_history()
    st.metric(
        "Total Permanently Collected Records",
        len(permanent_history_df),
    )
    st.download_button(
        "Download Complete Live Sensor Dataset",
        data=permanent_history_df.to_csv(index=False),
        file_name="live_battery_sensor_data.csv",
        mime="text/csv",
        key="live_history_download",
    )

    st.markdown("---")

if page == "Mismatch Detection":
    # BATTERY MISMATCH DETECTION
    st.header("🚨 AI-Based Battery Mismatch Detection")

    mismatch_path = os.path.join(
        os.path.dirname(__file__),
        "battery_mismatch_detection_results.csv",
    )

    if os.path.exists(mismatch_path):
        mismatch_df = pd.read_csv(mismatch_path)
        mismatch_df["Anomaly_Score"] = pd.to_numeric(
            mismatch_df["Anomaly_Score"],
            errors="coerce",
        )
        mismatch_df = mismatch_df.dropna(
            subset=["Cell_ID", "Anomaly_Score", "Mismatch_Status"]
        )

        if not mismatch_df.empty:
            total_cells = len(mismatch_df)
            anomaly_count = (
                mismatch_df["Mismatch_Status"] == "POTENTIAL MISMATCH"
            ).sum()
            normal_count = (
                mismatch_df["Mismatch_Status"] == "NORMAL PROFILE"
            ).sum()

            st.subheader("Mismatch Detection Overview")
            m1, m2, m3 = st.columns(3)
            m1.metric("Cells Analysed", total_cells)
            m2.metric("Normal Profiles", int(normal_count))
            m3.metric("Potential Anomalies", int(anomaly_count))
            st.caption(
                "Isolation Forest anomaly detection results. Potential anomalies "
                "require further engineering verification and are not confirmed "
                "battery failures."
            )

            st.subheader("Anomaly Detection Distribution")
            mismatch_distribution = (
                mismatch_df["Mismatch_Status"]
                .value_counts()
                .reset_index()
            )
            mismatch_distribution.columns = ["Mismatch_Status", "Cell_Count"]

            fig_mismatch = px.pie(
                mismatch_distribution,
                names="Mismatch_Status",
                values="Cell_Count",
                title="Normal Profiles vs Potential Anomalies",
                hole=0.45,
            )
            st.plotly_chart(fig_mismatch, width="stretch")

            st.subheader("Battery Anomaly Score Comparison")
            mismatch_sorted = mismatch_df.sort_values(
                "Anomaly_Score",
                ascending=False,
            )
            fig_anomaly = px.bar(
                mismatch_sorted,
                x="Cell_ID",
                y="Anomaly_Score",
                color="Mismatch_Status",
                title="Anomaly Score by Battery Cell",
                labels={
                    "Cell_ID": "Battery Cell",
                    "Anomaly_Score": "Anomaly Score",
                },
            )
            st.plotly_chart(fig_anomaly, width="stretch")

            st.subheader("Potentially Mismatched Battery Cells")
            flagged_cells = mismatch_sorted[
                mismatch_sorted["Mismatch_Status"] == "POTENTIAL MISMATCH"
            ]

            if not flagged_cells.empty:
                st.warning(
                    f"{len(flagged_cells)} battery profiles were flagged "
                    "for further investigation."
                )
                st.dataframe(
                    flagged_cells,
                    width="stretch",
                    hide_index=True,
                )
            else:
                st.success("No potential anomalies detected.")

            st.subheader("Complete Battery Mismatch Report")
            st.dataframe(
                mismatch_sorted,
                width="stretch",
                hide_index=True,
            )
            st.download_button(
                "Download Mismatch Detection Report",
                data=mismatch_sorted.to_csv(index=False),
                file_name="battery_mismatch_report.csv",
                mime="text/csv",
            )
        else:
            st.warning("No valid mismatch detection records found.")
    else:
        st.warning("Mismatch detection results file not found.")


if page == "Dataset Quality":
    st.markdown("---")
    st.header("⚠️ Dataset Quality Inspection")

    zero_capacity = int((df["Capacity_Ah"] <= 0).sum())
    missing_capacity = int(df["Capacity_Ah"].isna().sum())
    st.write("Records with zero or negative capacity:", zero_capacity)
    st.write("Records with missing capacity:", missing_capacity)
    st.caption("These are data-quality flags, not confirmed battery failures.")

    with st.expander("View Dataset Records"):
        st.dataframe(cell_data, width="stretch")

    st.success("Battery dataset loaded successfully!")



st.markdown("<div class='footer-note'>EV Battery Intelligence System · Virtual sensor simulation and historical battery analytics</div>", unsafe_allow_html=True)
