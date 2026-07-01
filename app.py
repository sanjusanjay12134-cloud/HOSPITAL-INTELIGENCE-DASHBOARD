import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Page Configuration
st.set_page_config(
    page_title="Hospital Data Dashboard",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
    <style>
    .main-title { font-size:32px; font-weight:bold; color: #1E3A8A; margin-bottom:20px; }
    .metric-box { background-color: #F0F4F8; padding: 15px; border-radius: 10px; text-align: center; }
    </style>
""", unsafe_allow_html=True)

# 2. Load Data
@st.cache_data
def load_data():
    # Looks for the file in your current VS Code directory
    df = pd.read_csv("hospital data analysis.csv")
    return df

try:
    df = load_data()
except FileNotFoundError:
    st.error("⚠️ 'hospital data analysis.csv' not found. Please place the CSV file in the same folder as this script.")
    st.stop()

# 3. Sidebar Navigation & Filters
st.sidebar.image("https://img.icons8.com/fluent/96/000000/hospital.png", width=80)
st.sidebar.title("Dashboard Filters")
st.sidebar.markdown("---")

# Gender Filter
gender_options = ["All"] + list(df['Gender'].unique())
selected_gender = st.sidebar.selectbox("Select Gender", gender_options)

# Condition Filter
condition_options = ["All"] + list(df['Condition'].unique())
selected_condition = st.sidebar.selectbox("Select Medical Condition", condition_options)

# Age Filter Slider
min_age, max_age = int(df['Age'].min()), int(df['Age'].max())
age_range = st.sidebar.slider("Select Age Range", min_age, max_age, (min_age, max_age))

# Apply Filters to Data
filtered_df = df[
    (df['Age'] >= age_range[0]) &
    (df['Age'] <= age_range[1])
]
if selected_gender != "All":
    filtered_df = filtered_df[filtered_df['Gender'] == selected_gender]
if selected_condition != "All":
    filtered_df = filtered_df[filtered_df['Condition'] == selected_condition]

# 4. Main Dashboard Layout
st.markdown('<div class="main-title">🏥 Hospital Performance Analytics</div>', unsafe_allow_html=True)

# Key Metrics Row
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(label="Total Patients", value=f"{len(filtered_df):,}")
with col2:
    avg_cost = filtered_df['Cost'].mean() if not filtered_df.empty else 0
    st.metric(label="Avg Treatment Cost", value=f"${avg_cost:,.2f}")
with col3:
    avg_stay = filtered_df['Length_of_Stay'].mean() if not filtered_df.empty else 0
    st.metric(label="Avg Stay (Days)", value=f"{avg_stay:.1f}")
with col4:
    readmit_rate = (filtered_df['Readmission'].value_counts(normalize=True).get('Yes', 0) * 100) if not filtered_df.empty else 0
    st.metric(label="Readmission Rate", value=f"{readmit_rate:.1f}%")

st.markdown("---")

# Charts Row 1: Cost Analysis & Satisfaction
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("💰 Cost Distribution by Condition")
    if not filtered_df.empty:
        fig_cost = px.box(
            filtered_df,
            x='Condition',
            y='Cost',
            color='Condition',
            title="Treatment Cost Ranges",
            template="plotly_white"
        )
        fig_cost.update_layout(showlegend=False)
        st.plotly_chart(fig_cost, use_container_width=True)
    else:
        st.info("No data available for the current filters.")

with chart_col2:
    st.subheader("⭐ Patient Satisfaction Scores")
    if not filtered_df.empty:
        # Group by score
        satisfaction_counts = filtered_df['Satisfaction'].value_counts().reset_index()
        satisfaction_counts.columns = ['Rating', 'Count']
        fig_sat = px.bar(
            satisfaction_counts,
            x='Rating',
            y='Count',
            labels={'Rating': 'Satisfaction Rating (1-5)', 'Count': 'Number of Patients'},
            color='Count',
            color_continuous_scale=px.colors.sequential.Viridis
        )
        st.plotly_chart(fig_sat, use_container_width=True)
    else:
        st.info("No data available.")

# Charts Row 2: Demographics & Data Preview
chart_col3, chart_col4 = st.columns([1, 2])

with chart_col3:
    st.subheader("👤 Gender Demographics")
    if not filtered_df.empty:
        fig_pie = px.pie(
            filtered_df,
            names='Gender',
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        st.plotly_chart(fig_pie, use_container_width=True)

with chart_col4:
    st.subheader("📋 Filtered Patient Data Records")
    st.dataframe(filtered_df.head(100), use_container_width=True, hide_index=True)



