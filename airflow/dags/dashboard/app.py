
import streamlit as st
import pandas as pd
import snowflake.connector
import plotly.express as px
import plotly.graph_objects as go

from datetime import date


# =====================================================
# PAGE CONFIG
# =====================================================
st.set_page_config(
    page_title="Egypt Weather | Analytics",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =====================================================
# PREMIUM UI STYLE
# =====================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at 15% 0%, #14243b 0%, transparent 32%),
            #080e19;
        color: #e8eef7;
    }

    section[data-testid="stSidebar"] {
        background: #0b1321;
        border-right: 1px solid #1c2a3d;
    }

    section[data-testid="stSidebar"] * {
        color: #dbe6f5;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1600px;
    }

    .hero {
        padding: 28px 32px;
        border-radius: 24px;
        background: linear-gradient(120deg, #13243b, #102c3b 60%, #17354a);
        border: 1px solid #29435c;
        margin-bottom: 26px;
        box-shadow: 0 16px 45px rgba(0,0,0,.22);
    }

    .hero-label {
        color: #70d8f5;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 2px;
        text-transform: uppercase;
    }

    .hero-title {
        font-size: 34px;
        font-weight: 800;
        color: #f4f8ff;
        margin: 8px 0 6px 0;
    }

    .hero-subtitle {
        color: #a9bdd2;
        font-size: 14px;
    }

    .section-title {
        font-size: 21px;
        font-weight: 700;
        color: #f0f5fc;
        margin: 12px 0 16px 0;
    }

    .section-caption {
        color: #8fa4bb;
        font-size: 13px;
        margin-top: -10px;
        margin-bottom: 18px;
    }

    .metric-card {
        background: linear-gradient(145deg, #121e2e, #0e1725);
        border: 1px solid #23364b;
        border-radius: 18px;
        padding: 20px 22px;
        min-height: 145px;
        box-shadow: 0 10px 28px rgba(0,0,0,.15);
    }

    .metric-label {
        color: #9db1c8;
        font-size: 13px;
        font-weight: 600;
    }

    .metric-value {
        color: #f5f8ff;
        font-size: 29px;
        font-weight: 800;
        margin-top: 12px;
        line-height: 1.2;
    }

    .metric-foot {
        color: #6fd7ee;
        font-size: 12px;
        margin-top: 8px;
    }

    .insight-card {
        background: #101b2b;
        border: 1px solid #23364b;
        border-radius: 16px;
        padding: 17px 19px;
        margin-bottom: 10px;
    }

    .insight-title {
        color: #8fa8c2;
        font-size: 12px;
        font-weight: 600;
    }

    .insight-value {
        color: #f4f7fc;
        font-size: 20px;
        font-weight: 700;
        margin-top: 6px;
    }

    div[data-testid="stPlotlyChart"] {
        background: #0e1725;
        border: 1px solid #203247;
        border-radius: 18px;
        padding: 12px;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #203247;
        border-radius: 14px;
        overflow: hidden;
    }

    div[data-testid="stMetric"] {
        background: #101b2b;
        border: 1px solid #23364b;
        border-radius: 16px;
        padding: 16px;
    }

    div[data-testid="stMetricLabel"] {
        color: #9db1c8;
    }

    div[data-testid="stMetricValue"] {
        color: #f4f8ff;
    }

    .footer {
        color: #6f849b;
        font-size: 12px;
        text-align: center;
        padding: 24px 0 0 0;
    }

    hr {
        border-color: #203247;
    }
</style>
""", unsafe_allow_html=True)


# =====================================================
# SNOWFLAKE CONNECTION
# =====================================================
@st.cache_resource
def get_snowflake_connection():
    return snowflake.connector.connect(
        account=st.secrets["snowflake"]["account"],
        user=st.secrets["snowflake"]["user"],
        password=st.secrets["snowflake"]["password"],
        warehouse="WEATHER_WH",
        database="EGYPT_WEATHER_DB",
        schema="RAW",
        role=st.secrets["snowflake"]["role"],
    )


# =====================================================
# LOAD DAILY MART
# =====================================================
@st.cache_data(ttl=300)
def load_weather_data():
    conn = get_snowflake_connection()

    query = """
        SELECT
            WEATHER_DAY,
            AVG_TEMPERATURE,
            MIN_TEMPERATURE,
            MAX_TEMPERATURE,
            AVG_HUMIDITY,
            TOTAL_RAIN,
            AVG_WIND_SPEED
        FROM EGYPT_WEATHER_DB.RAW.MART_CAIRO_WEATHER_DAILY
        ORDER BY WEATHER_DAY
    """

    cursor = conn.cursor()

    try:
        cursor.execute(query)
        df = cursor.fetch_pandas_all()
    finally:
        cursor.close()

    df.columns = df.columns.str.upper()
    df["WEATHER_DAY"] = pd.to_datetime(
        df["WEATHER_DAY"]
    ).dt.date

    return df


# =====================================================
# LOAD DATA
# =====================================================
try:
    df = load_weather_data()

except Exception as error:
    st.error("Could not connect to Snowflake or load the data.")
    st.code(str(error))
    st.stop()

if df.empty:
    st.warning("No weather data found.")
    st.stop()


# =====================================================
# SIDEBAR FILTERS
# =====================================================
st.sidebar.markdown("## 🌍 Cairo Weather")
st.sidebar.caption("Weather analytics workspace")
st.sidebar.divider()

min_date = df["WEATHER_DAY"].min()
max_date = df["WEATHER_DAY"].max()

st.sidebar.markdown("### Date Range")

selected_dates = st.sidebar.date_input(
    "Choose analysis period",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
    format="YYYY/MM/DD",
)

if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
elif isinstance(selected_dates, date):
    start_date = end_date = selected_dates
else:
    start_date, end_date = min_date, max_date

filtered_df = df[
    (df["WEATHER_DAY"] >= start_date)
    & (df["WEATHER_DAY"] <= end_date)
].copy()

if filtered_df.empty:
    st.warning("No data available for this date range.")
    st.stop()

st.sidebar.divider()
st.sidebar.markdown("### Data Info")
st.sidebar.caption(f"Available records: {len(df):,} days")
st.sidebar.caption(f"Selected records: {len(filtered_df):,} days")
st.sidebar.caption("Source: Snowflake Daily Mart")


# =====================================================
# PREPARE DATA
# =====================================================
filtered_df["WEATHER_DAY"] = pd.to_datetime(
    filtered_df["WEATHER_DAY"]
)

filtered_df["MONTH"] = filtered_df["WEATHER_DAY"].dt.to_period("M").astype(str)

avg_temp = filtered_df["AVG_TEMPERATURE"].mean()
avg_humidity = filtered_df["AVG_HUMIDITY"].mean()
total_rain = filtered_df["TOTAL_RAIN"].sum()
avg_wind = filtered_df["AVG_WIND_SPEED"].mean()

hottest = filtered_df.loc[
    filtered_df["MAX_TEMPERATURE"].idxmax()
]

coldest = filtered_df.loc[
    filtered_df["MIN_TEMPERATURE"].idxmin()
]

rainiest = filtered_df.loc[
    filtered_df["TOTAL_RAIN"].idxmax()
]

rainy_days = int((filtered_df["TOTAL_RAIN"] > 0).sum())


# =====================================================
# HERO HEADER
# =====================================================
st.markdown(f"""
<div class="hero">
    <div class="hero-label">Climate Intelligence • Egypt</div>
    <div class="hero-title">🌤️ Cairo Weather Analytics</div>
    <div class="hero-subtitle">
        Daily climate insights, historical trends and weather patterns
        powered by Snowflake.
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown(
    f'<div class="section-title">Weather Overview</div>',
    unsafe_allow_html=True,
)

st.markdown(
    f'<div class="section-caption">'
    f'Analysis period: {start_date:%d %b %Y} — {end_date:%d %b %Y}'
    f'</div>',
    unsafe_allow_html=True,
)


# =====================================================
# KPI CARDS
# =====================================================
k1, k2, k3, k4 = st.columns(4)

def metric_card(column, icon, label, value, foot):
    column.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{icon} &nbsp; {label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-foot">{foot}</div>
    </div>
    """, unsafe_allow_html=True)


metric_card(
    k1, "🌡️", "Average Temperature",
    f"{avg_temp:.1f} °C", "Daily average for selected period"
)

metric_card(
    k2, "💧", "Average Humidity",
    f"{avg_humidity:.1f} %", "Relative humidity"
)

metric_card(
    k3, "🌧️", "Total Rainfall",
    f"{total_rain:.1f} mm", f"{rainy_days:,} rainy days"
)

metric_card(
    k4, "💨", "Average Wind Speed",
    f"{avg_wind:.1f} km/h", "Daily average wind speed"
)


# =====================================================
# TABS
# =====================================================
overview_tab, trends_tab, data_tab = st.tabs([
    "📊 Overview",
    "📈 Climate Trends",
    "🗂️ Daily Records",
])


# =====================================================
# PLOTLY STYLE
# =====================================================
plot_template = "plotly_dark"

plot_layout = dict(
    template=plot_template,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#c7d5e5", family="Inter"),
    margin=dict(l=20, r=20, t=45, b=20),
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="left",
        x=0,
    ),
    hovermode="x unified",
)


# =====================================================
# OVERVIEW TAB
# =====================================================
with overview_tab:

    st.markdown(
        '<div class="section-title">Temperature Profile</div>',
        unsafe_allow_html=True,
    )

    temp_fig = go.Figure()

    temp_fig.add_trace(go.Scatter(
        x=filtered_df["WEATHER_DAY"],
        y=filtered_df["MAX_TEMPERATURE"],
        name="Maximum",
        line=dict(color="#ff9f43", width=2),
    ))

    temp_fig.add_trace(go.Scatter(
        x=filtered_df["WEATHER_DAY"],
        y=filtered_df["AVG_TEMPERATURE"],
        name="Average",
        line=dict(color="#38c8f5", width=3),
    ))

    temp_fig.add_trace(go.Scatter(
        x=filtered_df["WEATHER_DAY"],
        y=filtered_df["MIN_TEMPERATURE"],
        name="Minimum",
        line=dict(color="#a78bfa", width=2),
    ))

    temp_fig.update_layout(
        **plot_layout,
        height=420,
        yaxis_title="Temperature (°C)",
        xaxis_title="Date",
    )

    st.plotly_chart(
        temp_fig,
        use_container_width=True,
        config={"displayModeBar": True},
    )

    left, right = st.columns(2)

    with left:
        st.markdown(
            '<div class="section-title">Humidity</div>',
            unsafe_allow_html=True,
        )

        humidity_fig = px.area(
            filtered_df,
            x="WEATHER_DAY",
            y="AVG_HUMIDITY",
            labels={
                "WEATHER_DAY": "Date",
                "AVG_HUMIDITY": "Humidity (%)",
            },
        )

        humidity_fig.update_traces(
            line_color="#38c8f5",
            fillcolor="rgba(56,200,245,0.18)",
        )

        humidity_fig.update_layout(
            **plot_layout,
            height=330,
            showlegend=False,
        )

        st.plotly_chart(
            humidity_fig,
            use_container_width=True,
        )

    with right:
        st.markdown(
            '<div class="section-title">Daily Rainfall</div>',
            unsafe_allow_html=True,
        )

        rain_fig = px.bar(
            filtered_df,
            x="WEATHER_DAY",
            y="TOTAL_RAIN",
            labels={
                "WEATHER_DAY": "Date",
                "TOTAL_RAIN": "Rainfall (mm)",
            },
        )

        rain_fig.update_traces(
            marker_color="#4f9cff",
            marker_line_width=0,
        )

        rain_fig.update_layout(
            **plot_layout,
            height=330,
            showlegend=False,
        )

        st.plotly_chart(
            rain_fig,
            use_container_width=True,
        )


# =====================================================
# CLIMATE TRENDS TAB
# =====================================================
with trends_tab:

    st.markdown(
        '<div class="section-title">Monthly Climate Analysis</div>',
        unsafe_allow_html=True,
    )

    monthly_df = (
        filtered_df
        .groupby("MONTH", as_index=False)
        .agg(
            AVG_TEMPERATURE=("AVG_TEMPERATURE", "mean"),
            MAX_TEMPERATURE=("MAX_TEMPERATURE", "mean"),
            MIN_TEMPERATURE=("MIN_TEMPERATURE", "mean"),
            AVG_HUMIDITY=("AVG_HUMIDITY", "mean"),
            TOTAL_RAIN=("TOTAL_RAIN", "sum"),
            AVG_WIND_SPEED=("AVG_WIND_SPEED", "mean"),
        )
    )

    monthly_temp_fig = px.line(
        monthly_df,
        x="MONTH",
        y=[
            "AVG_TEMPERATURE",
            "MAX_TEMPERATURE",
            "MIN_TEMPERATURE",
        ],
        markers=True,
        labels={
            "MONTH": "Month",
            "value": "Temperature (°C)",
            "variable": "Metric",
        },
    )

    monthly_temp_fig.update_layout(
        **plot_layout,
        height=400,
    )

    st.plotly_chart(
        monthly_temp_fig,
        use_container_width=True,
    )

    trend_left, trend_right = st.columns(2)

    with trend_left:
        monthly_rain_fig = px.bar(
            monthly_df,
            x="MONTH",
            y="TOTAL_RAIN",
            labels={
                "MONTH": "Month",
                "TOTAL_RAIN": "Rainfall (mm)",
            },
        )

        monthly_rain_fig.update_traces(
            marker_color="#4f9cff"
        )

        monthly_rain_fig.update_layout(
            **plot_layout,
            height=350,
            showlegend=False,
        )

        st.plotly_chart(
            monthly_rain_fig,
            use_container_width=True,
        )

    with trend_right:
        wind_fig = px.line(
            filtered_df,
            x="WEATHER_DAY",
            y="AVG_WIND_SPEED",
            labels={
                "WEATHER_DAY": "Date",
                "AVG_WIND_SPEED": "Wind Speed (km/h)",
            },
        )

        wind_fig.update_traces(
            line_color="#a78bfa",
            line_width=2,
        )

        wind_fig.update_layout(
            **plot_layout,
            height=350,
            showlegend=False,
        )

        st.plotly_chart(
            wind_fig,
            use_container_width=True,
        )


# =====================================================
# DAILY RECORDS TAB
# =====================================================
with data_tab:

    st.markdown(
        '<div class="section-title">Daily Weather Records</div>',
        unsafe_allow_html=True,
    )

    display_df = filtered_df.copy()

    display_df["WEATHER_DAY"] = (
        display_df["WEATHER_DAY"].dt.strftime("%Y-%m-%d")
    )

    display_df = display_df.rename(columns={
        "WEATHER_DAY": "Date",
        "AVG_TEMPERATURE": "Average Temp (°C)",
        "MIN_TEMPERATURE": "Minimum Temp (°C)",
        "MAX_TEMPERATURE": "Maximum Temp (°C)",
        "AVG_HUMIDITY": "Humidity (%)",
        "TOTAL_RAIN": "Rainfall (mm)",
        "AVG_WIND_SPEED": "Wind Speed (km/h)",
    })

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
    )

    csv = display_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download filtered data (CSV)",
        data=csv,
        file_name="cairo_weather_data.csv",
        mime="text/csv",
    )


# =====================================================
# WEATHER INSIGHTS
# =====================================================
st.markdown("---")

st.markdown(
    '<div class="section-title">✨ Weather Insights</div>',
    unsafe_allow_html=True,
)

i1, i2, i3, i4 = st.columns(4)

def insight_card(column, title, value):
    column.markdown(f"""
    <div class="insight-card">
        <div class="insight-title">{title}</div>
        <div class="insight-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


insight_card(
    i1,
    "🔥 Hottest day",
    f"{hottest['MAX_TEMPERATURE']:.1f} °C"
    f"<br><small>{hottest['WEATHER_DAY']}</small>",
)

insight_card(
    i2,
    "❄️ Coldest day",
    f"{coldest['MIN_TEMPERATURE']:.1f} °C"
    f"<br><small>{coldest['WEATHER_DAY']}</small>",
)

insight_card(
    i3,
    "🌧️ Rainiest day",
    f"{rainiest['TOTAL_RAIN']:.1f} mm"
    f"<br><small>{rainiest['WEATHER_DAY']}</small>",
)

insight_card(
    i4,
    "☔ Rainy days",
    f"{rainy_days:,} days"
)


# =====================================================
# FOOTER
# =====================================================
st.markdown("""
<div class="footer">
    EGYPT WEATHER ANALYTICS &nbsp; • &nbsp;
    Data Warehouse: Snowflake &nbsp; • &nbsp;
    Orchestration: Apache Airflow &nbsp; • &nbsp;
    Transformation: dbt
</div>
""", unsafe_allow_html=True)
