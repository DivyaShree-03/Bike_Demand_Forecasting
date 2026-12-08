# Bike-Share Demand Planner with Explainable Forecasts

## Overview

A CPU-based forecasting and decision-support application
that predicts hourly bike rentals for the next 24 hours
and explains predictions in plain language.

## Dataset

UCI Bike Sharing Dataset, hourly records from 2011-2012.

Source:
https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset

- Original records: 17,379
- Missing hourly timestamps: 165
- Validation: 6 November to 3 December 2012
- Held-out test: 4 December to 31 December 2012
- Predictions per model: 672
- Observed test hours used for evaluation: 670

## Forecasting Models

1. Seasonal Naive: same hour last week.
2. LightGBM: calendar and historical rental features.
3. AutoReg: weighted historical rental observations.

## Inputs Available at Forecast Time

Forecasts are issued at midnight before the target day's
hourly demand is observed.

| Input | Available | Usage |
|---|---|---|
| Calendar and hour | Yes | Forecasting |
| Holiday and working day | Yes | Forecasting |
| Rentals at least 24 hours earlier | Yes | Forecasting |
| Previous-day observed weather | Yes | Reliability warnings only |
| Target-day observed weather | No | Excluded |
| Target-hour casual rentals | No | Excluded |
| Target-hour registered rentals | No | Excluded |
| Target-hour total rentals | No | Evaluation target only |

Models are trained and tuned before the test period.
Completed test days become historical inputs for later
forecasts, without retraining or parameter tuning.

## Final Test Results

| Model | MAE | RMSE | Total CPU time |
|---|---:|---:|---:|
| Seasonal Naive | 62.88 | 110.18 | 0.0727 s |
| LightGBM | 57.11 | 92.68 | 0.3400 s |
| AutoReg | 57.76 | 93.88 | 0.1316 s |

Selected model: LightGBM.

LightGBM achieved the lowest validation MAE and RMSE.
It reduced held-out test MAE by 9.18% relative to the
baseline and supports calendar-aware explanations.

AutoReg was faster and nearly as accurate on the test set.

Complete measured CPU evaluation time: 0.5495 seconds.

Runtime includes model training and rolling forecast
evaluation, not application export or SHAP computation.

## Hyperparameter Tuning

Eight configurations were compared on validation data.

Settings tested:
- Number of leaves: 15 and 31
- Learning rate: 0.05 and 0.10
- Historical lags: two alternatives

Selected configuration:
- Number of leaves: 31
- Learning rate: 0.10
- Maximum depth: 5
- Boosting rounds: 200
- Lags: 24, 48, 168, 336 hours

Validation MAE improved from 55.16 to 53.38,
a reduction of approximately 3.22%.

See tuning_results.csv for all experiments.

## Explainability

- LightGBM: SHAP TreeExplainer with grouped contributions.
- Seasonal Naive: direct historical source observations.
- AutoReg: learned coefficients multiplied by inputs.
- Python templates convert numerical evidence into English.
- Four earlier regular days with the same weekday form
  the comparable-day reference.

See EXPLAINABILITY.md for details.

## Explanation Validation

Twelve counterfactual checks were performed on
4 December 2012 across all three models.

All twelve supported the direction of the selected
attributed contributions.

This does not establish causation or validate every
possible explanation.

## Run the Application

Extract the project ZIP and open a terminal in its folder.

Install dependencies:

    python -m pip install -r requirements.txt

Launch:

    python -m streamlit run app.py

Open http://localhost:8501 in a browser.

## Reproduce the Forecasting Pipeline

Open Bike_Share_Demand_Planner.ipynb in Google Colab.
Select Python 3 and CPU runtime.

Run Cells 1-13 in order.

The notebook downloads the official dataset, prepares
features, trains models, performs rolling evaluation,
generates explanations and exports the application.

See requirements-training.txt for recorded library versions.

The Streamlit app reads precomputed forecasts and
explanations using cached data loading.

## Limitations

- No legitimate archived day-ahead weather forecasts.
- Reduced reliability on holidays and rare day types.
- Missing historical observations require model-specific handling.
- Reliability warnings are qualitative, not calibrated probabilities.
- Station-level inventory and redistribution data are unavailable.
- The application covers the historical 28-day test period.

## Demo Video

[REPLACE WITH FINAL VIDEO LINK OR MP4 FILENAME]

## References

Dataset:
https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset

Seasonal Naive:
https://otexts.com/fpp3/simple-methods.html

Rolling forecasts:
https://otexts.com/fpp3/tscv.html

LightGBM:
https://lightgbm.readthedocs.io/en/stable/Parameters.html
https://lightgbm.readthedocs.io/en/stable/Parameters-Tuning.html

AutoReg:
https://www.statsmodels.org/stable/generated/statsmodels.tsa.ar_model.AutoReg.html

SHAP:
https://shap.readthedocs.io/en/latest/generated/shap.TreeExplainer.html
https://christophm.github.io/interpretable-ml-book/shap.html

Counterfactual explanations:
https://christophm.github.io/interpretable-ml-book/counterfactual.html

Streamlit:
https://docs.streamlit.io/develop/concepts/architecture/caching
https://docs.streamlit.io/develop/api-reference/widgets/st.date_input
