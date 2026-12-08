
import streamlit as st
import pandas as pd
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

st.set_page_config(
    page_title="Bike Demand Planner",
    layout="wide"
)

# Load saved results only once
@st.cache_data
def load_data():

    forecasts = pd.read_csv(
        ROOT / "forecasts.csv",
        parse_dates=["timestamp"]
    ).set_index("timestamp")

    comparison = pd.read_csv(
        ROOT / "model_comparison.csv"
    )

    tuning = pd.read_csv(
        ROOT / "tuning_results.csv"
    )

    validation = pd.read_csv(
        ROOT / "validation_comparison.csv"
    )

    checks = pd.read_csv(
        ROOT / "counterfactual_validation.csv"
    )

    with open(ROOT / "explanations.json") as f:
        explanations = json.load(f)

    with open(ROOT / "metadata.json") as f:
        metadata = json.load(f)

    return (
        forecasts, comparison, tuning,
        validation, checks, explanations, metadata
    )

(
    forecasts, comparison, tuning,
    validation, checks, explanations, metadata
) = load_data()

# Application heading
st.title("Bike-Share Demand Planner")

st.caption(
    "Hourly demand forecasts with model-driven "
    "explanations and operational recommendations."
)

st.info(
    "Historical evaluation: December 2012. "
    "Forecasts use information available before "
    "the selected day. Actual rentals are shown "
    "only for retrospective comparison."
)

# Date and model selection
left, right = st.columns(2)

with left:

    day = st.date_input(
        "Forecast date",
        value=pd.Timestamp(
            metadata["test_start"]
        ).date(),
        min_value=pd.Timestamp(
            metadata["test_start"]
        ).date(),
        max_value=pd.Timestamp(
            metadata["test_end"]
        ).date()
    )

with right:

    models = [
        "LightGBM", "Seasonal Naive", "AutoReg"
    ]

    model = st.selectbox(
        "Forecasting model",
        models,
        index=models.index(
            metadata["selected_model"]
        )
    )

forecast_tab, comparison_tab, validation_tab = st.tabs([
    "Demand planner",
    "Model comparison",
    "Explanation validation"
])


def show_reasons(reasons):

    for reason in reasons:

        value = reason["value"]

        if value > 0:
            effect = f":green[↑ +{value:,}]"

        elif value < 0:
            effect = f":red[↓ −{abs(value):,}]"

        else:
            effect = "0"

        st.markdown(
            f"{reason['label']}: **{effect}**"
        )


def format_difference(value):

    if value > 0:
        return f"{value:,} rentals above typical"

    if value < 0:
        return f"{abs(value):,} rentals below typical"

    return "Approximately the same as typical"


with forecast_tab:

    selected_day = pd.Timestamp(day)

    daily = forecasts[
        forecasts.index.normalize() == selected_day
    ].copy()

    metrics = comparison[
        comparison["Model"] == model
    ].iloc[0]

    explanation = explanations[str(day)][model]

    summary = explanation["summary"]

    peaks = pd.DataFrame(
        explanation["compact_peaks"]
    )

    # Summary metrics
    a, b, c, d = st.columns(4)

    a.metric(
        "Expected daily rentals",
        f"{summary['predicted']:,}"
    )

    b.metric(
        "Peak hourly demand",
        f"{daily[model].max():,.0f}"
    )

    c.metric(
        "Test MAE", f"{metrics['MAE']:.2f}"
    )

    d.metric(
        "Test RMSE", f"{metrics['RMSE']:.2f}"
    )

    # Operator recommendation comes first
    earliest_peak = min(peaks["Hour"])

    preparation_time = (
        pd.Timestamp(f"{day} {earliest_peak}")
        - pd.Timedelta(hours=1)
    )

    st.info(
        f"**Operator recommendation:** "
        f"Review bike availability by "
        f"{preparation_time:%d %b, %H:%M}, "
        f"before the first predicted peak at "
        f"{earliest_peak}. Check station inventories "
        "before deciding where and how many bikes to move."
    )

    st.caption(
        "System-wide demand only. Exact station-level "
        "transfers require inventory data."
    )

    # Display warnings only when necessary
    if explanation["warnings"]:

        st.warning(
            "**Lower reliability — use caution**"
        )

        for warning in explanation["warnings"]:
            st.write("• " + warning)

    st.caption(explanation["limitation"])

    # Hourly demand chart
    st.subheader("Hourly demand forecast")

    chart_data = daily[[model, "Actual"]].rename(
        columns={model: "Predicted"}
    )

    chart_data.index = chart_data.index.strftime(
        "%H:%M"
    )

    st.line_chart(
        chart_data,
        height=320
    )

    if daily["Actual"].isna().any():
        st.caption(
            "Some actual observations are missing."
        )

    st.caption(
        "MAE and RMSE cover 670 observed test hours."
    )

    # Peak-hour table with whole rental counts
    st.subheader("Top three peak hours")

    st.dataframe(
        peaks[["Hour", "Predicted", "Typical"]],
        hide_index=True,
        use_container_width=True
    )

    # Compact day-level explanation
    st.subheader("Why this day's demand?")

    difference = summary["difference"]

    st.markdown(
        f"**This day's forecast is "
        f"{format_difference(difference)}.**"
    )

    st.write(
        f"Expected: {summary['predicted']:,} rentals. "
        f"Typical: {summary['typical']:,} rentals."
    )

    st.caption(
        "Main model contributions compared "
        "with a typical comparable day:"
    )

    show_reasons(summary["reasons"])

    st.caption(
        "Smaller contributions are omitted. "
        "Rental counts are rounded independently."
    )

    if model == "Seasonal Naive":

        st.write(
            "This model copies the same hour last week "
            "without adjusting for holidays or weather."
        )

        fallback_hours = explanation["fallback_hours"]

        if fallback_hours:
            st.caption(
                f"{fallback_hours} hours used older "
                "matching historical observations."
            )

    # Collapsible reference information
    with st.expander("Comparable reference days"):

        st.write(
            ", ".join(explanation["reference_days"])
        )

        st.caption(
            "The reference is based on model forecasts "
            "for four previous regular days with "
            "the same weekday."
        )

    # Compact peak-hour explanations
    st.subheader("Why these peak hours?")

    st.caption(
        "Open an hour to see its main contributing factors."
    )

    for peak in explanation["compact_peaks"]:

        with st.expander(
            f"{peak['Hour']} — "
            f"{peak['Predicted']:,} rentals"
        ):

            st.write(
                f"Typical demand: "
                f"{peak['Typical']:,} rentals."
            )

            st.markdown(
                f"**{format_difference(peak['Difference'])}**"
            )

            st.caption(
                "Main contributions compared "
                "with the typical forecast:"
            )

            show_reasons(peak["reasons"])

            st.caption(
                "Smaller contributions may be omitted."
            )

            if "source" in peak:

                st.write(
                    "Copied from actual demand on "
                    + peak["source"]
                )


with comparison_tab:

    st.header("Model performance")

    st.success(
        f"Selected model: {metadata['selected_model']}"
    )

    st.subheader("Held-out test results")

    st.dataframe(
        comparison.round(4),
        hide_index=True,
        use_container_width=True
    )

    st.metric(
        "Complete CPU evaluation time",
        f"{metadata['cpu_runtime']:.4f} seconds"
    )

    st.write(
        "LightGBM achieved the lowest validation "
        "and test errors. It reduced test MAE by "
        "9.18% compared with Seasonal Naive. "
        "AutoReg was faster and nearly as accurate."
    )

    st.subheader("Validation results")

    st.dataframe(
        validation.round(4),
        hide_index=True,
        use_container_width=True
    )

    st.subheader("What tuning changed")

    @st.cache_data
    def load_tuning_summary():

        return pd.read_csv(
            ROOT / "tuning_summary.csv"
        )

    tuning_summary = load_tuning_summary()

    st.dataframe(
        tuning_summary.round(2),
        hide_index=True,
        use_container_width=True
    )

    st.caption(
        "Each row changes one setting relative "
        "to the original configuration."
    )

    x, y, z = st.columns(3)

    x.metric("Original MAE", "55.16")

    y.metric("Tuned MAE", "53.38")

    z.metric("Error reduction", "3.22%")

    st.write(
        "**Selected settings:** 31 leaves, "
        "0.10 learning rate and four historical lags."
    )

    with st.expander("View all eight tuning experiments"):

        st.dataframe(
            tuning.round(4),
            hide_index=True,
            use_container_width=True
        )


with validation_tab:

    st.header("Counterfactual validation")

    st.write(
        "Historical inputs were replaced with "
        "comparable values and the trained models "
        "were evaluated again."
    )

    st.caption(
        "These checks cover 4 December 2012. "
        "They are not validation of every test date."
    )

    st.dataframe(
        checks.round(2),
        hide_index=True,
        use_container_width=True
    )

    supported = (
        checks["Result"] == "Supported"
    ).sum()

    st.metric(
        "Supported directions",
        f"{supported} / {len(checks)}"
    )

    st.caption(
        "The 12 supported checks confirm direction only. SHAP attribution and counterfactual "
        "effects can differ in magnitude. "
        "Neither establishes real-world causation."
    )
