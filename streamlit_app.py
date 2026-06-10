from datetime import date

import pandas as pd
import streamlit as st

from revenue_engine.forecasting import build_forecast, load_occupancy_model
from revenue_engine.schemas import ForecastRequest


st.set_page_config(
    page_title="Hotel Revenue Intelligence",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource
def cached_model():
    return load_occupancy_model()


def money(value: float) -> str:
    return f"${value:,.0f}"


def demand_label(occupancy: float) -> str:
    if occupancy >= 0.9:
        return "Sellout risk"
    if occupancy >= 0.75:
        return "High demand"
    if occupancy <= 0.45:
        return "Soft demand"
    return "Balanced demand"


def add_history(row: dict) -> None:
    st.session_state.setdefault("history", [])
    st.session_state["history"].insert(0, row)
    st.session_state["history"] = st.session_state["history"][:8]


st.markdown(
    """
    <style>
      .block-container { padding-top: 2rem; padding-bottom: 2.5rem; }
      [data-testid="stSidebar"] { background: #f6f8f9; border-right: 1px solid #dce4ea; }
      .hero {
        border: 1px solid #dce4ea;
        border-radius: 10px;
        padding: 22px 24px;
        background: linear-gradient(135deg, #ffffff 0%, #eef7f6 100%);
        margin-bottom: 20px;
      }
      .hero h1 { margin: 0; font-size: 2.2rem; letter-spacing: 0; }
      .hero p { margin: 8px 0 0; color: #5b6875; max-width: 760px; }
      .metric-card {
        border: 1px solid #dce4ea;
        border-radius: 10px;
        padding: 18px;
        background: #ffffff;
        min-height: 132px;
      }
      .metric-label { color: #5b6875; font-size: 0.82rem; font-weight: 750; text-transform: uppercase; }
      .metric-value { margin-top: 6px; color: #17212b; font-size: 2.25rem; font-weight: 850; line-height: 1; }
      .metric-note { margin-top: 10px; color: #5b6875; font-size: 0.92rem; }
      .section-card {
        border: 1px solid #dce4ea;
        border-radius: 10px;
        padding: 18px;
        background: #ffffff;
      }
      .good { color: #0f766e; font-weight: 800; }
      .warn { color: #b45309; font-weight: 800; }
    </style>
    """,
    unsafe_allow_html=True,
)

model = cached_model()

with st.sidebar:
    st.header("Forecast Controls")
    hotel_id = st.selectbox("Hotel", ["City Hotel", "Resort Hotel"])
    room_type = st.selectbox("Room type", ["A", "D", "E", "F", "G", "H"])
    stay_date = st.date_input("Stay date", value=date(2026, 7, 15))
    days_until_arrival = st.number_input("Days until arrival", min_value=0, value=34, step=1)
    current_bookings = st.number_input("Current bookings", min_value=0, value=68, step=1)
    room_capacity = st.number_input("Room capacity", min_value=1, value=100, step=1)
    base_rate = st.number_input("Base rate", min_value=1.0, value=140.0, step=5.0)
    competitor_rate = st.number_input("Competitor rate", min_value=1.0, value=155.0, step=5.0)
    event_score = st.slider("Event demand", min_value=0.0, max_value=1.0, value=0.4, step=0.05)
    generate = st.button("Generate forecast", type="primary", use_container_width=True)

request = ForecastRequest(
    hotel_id=hotel_id,
    room_type=room_type,
    stay_date=stay_date,
    current_bookings=current_bookings,
    room_capacity=room_capacity,
    days_until_arrival=days_until_arrival,
    base_rate=base_rate,
    competitor_rate=competitor_rate,
    event_score=event_score,
)

response, recommendation = build_forecast(request, model=model)
current_occupancy = current_bookings / room_capacity
rate_delta = response.recommended_rate - base_rate

if generate or "history" not in st.session_state:
    add_history(
        {
            "Hotel": response.hotel_id,
            "Room": response.room_type,
            "Stay Date": response.stay_date.isoformat(),
            "Predicted Occupancy": f"{response.predicted_occupancy:.1%}",
            "Recommended Rate": money(response.recommended_rate),
            "Reason": response.pricing_reason,
        }
    )

st.markdown(
    """
    <div class="hero">
      <h1>Hotel Revenue Intelligence</h1>
      <p>Predict occupancy from the trained Kaggle booking model and convert demand into a guarded nightly rate recommendation.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

status = "Trained model loaded" if model is not None else "Model missing: using baseline fallback"
status_class = "good" if model is not None else "warn"
st.markdown(f'<span class="{status_class}">{status}</span>', unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(
        f"""
        <div class="metric-card">
          <div class="metric-label">Predicted occupancy</div>
          <div class="metric-value">{response.predicted_occupancy:.0%}</div>
          <div class="metric-note">{demand_label(response.predicted_occupancy)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col2:
    st.markdown(
        f"""
        <div class="metric-card">
          <div class="metric-label">Recommended rate</div>
          <div class="metric-value">{money(response.recommended_rate)}</div>
          <div class="metric-note">{rate_delta:+.0f} vs base rate</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col3:
    st.markdown(
        f"""
        <div class="metric-card">
          <div class="metric-label">Current occupancy</div>
          <div class="metric-value">{current_occupancy:.0%}</div>
          <div class="metric-note">{current_bookings:,} rooms on the books</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col4:
    st.markdown(
        f"""
        <div class="metric-card">
          <div class="metric-label">Demand signal</div>
          <div class="metric-value">{event_score:.2f}</div>
          <div class="metric-note">Event and market pressure</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

left, right = st.columns([1.35, 1])

with left:
    st.subheader("Rate Strategy")
    chart_data = pd.DataFrame(
        {
            "Rate": ["Base", "Competitor", "Recommended"],
            "Amount": [base_rate, competitor_rate, response.recommended_rate],
        }
    )
    st.bar_chart(chart_data, x="Rate", y="Amount", color="#0f766e", height=300)

with right:
    st.subheader("Recommendation")
    st.markdown(
        f"""
        <div class="section-card">
          <p><strong>{response.pricing_reason}</strong></p>
          <p>For <strong>{hotel_id}</strong>, room type <strong>{room_type}</strong>, the model predicts <strong>{response.predicted_occupancy:.1%}</strong> occupancy for <strong>{stay_date.isoformat()}</strong>.</p>
          <p>The pricing engine recommends <strong>{money(response.recommended_rate)}</strong>, while guardrails limit aggressive daily movement.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.subheader("Recent Forecasts")
history_frame = pd.DataFrame(st.session_state.get("history", []))
st.dataframe(history_frame, use_container_width=True, hide_index=True)

with st.expander("Model and data notes"):
    st.write(
        "The occupancy model is trained from the Kaggle Hotel Booking Demand dataset. "
        "Because the raw dataset does not include direct room capacity, the training pipeline derives "
        "a capacity proxy from non-canceled bookings grouped by hotel, room type, and stay date."
    )
    st.code(
        "Source rows: 119,390\nTraining rows: 73,419\nMAE: 0.0896\nR2: 0.7162",
        language="text",
    )

