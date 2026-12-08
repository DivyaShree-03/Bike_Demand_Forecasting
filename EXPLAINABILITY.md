# Explanation Methodology and Validation

## Objective

Help non-technical bike-share operators understand
hourly demand forecasts, their main contributing
factors and conditions requiring additional caution.

## Model-Specific Explanation Methods

LightGBM uses SHAP TreeExplainer. Individual feature
contributions are grouped into understandable factors:
time of day, calendar patterns, seasonal patterns,
recent demand and weekly demand.

Seasonal Naive explains predictions using the actual
historical rental count and its source timestamp.

AutoReg explanations use learned coefficients multiplied
by historical rental inputs.

## Comparable-Day Reference

The reference consists of four earlier non-holiday days
with the same weekday. Their forecasts are retrospectively
calculated using the fixed selected model.

Differences between the selected forecast and reference
forecast are decomposed into model-specific contributions.

Hourly contributions are summed for the daily explanation.
The three highest predicted hours receive individual
explanations.

## Validation

Numerical consistency checks ensure that the summed
contribution differences reconstruct the difference
between the forecast and the comparable-day reference.

Twelve counterfactual checks were performed for
4 December 2012. All twelve supported the direction
of the tested explanations.

For LightGBM at 08:00:

- Original forecast: 726.77 rentals
- Modified forecast: 640.73 rentals
- SHAP attributed contribution: +63.61 rentals
- Measured counterfactual effect: +86.05 rentals

Replacing weekly historical demand inputs reduced
the forecast, supporting the attributed direction.

SHAP contributions and counterfactual effects do not
necessarily have identical magnitudes.

## Uncertainty and Failure Analysis

Christmas Day had zero training days matching its exact
weekday, holiday and working-day combination.

LightGBM predicted approximately 2,636 daily rentals.

Observed rental total: 1013
Observed hours: 23 of 24
Hourly MAE: 71.83
Hourly RMSE: 98.26

The model overpredicted demand despite accounting for
calendar information.

The application warns about rare calendar conditions,
missing historical inputs and previously observed
adverse weather.

## Limitations

SHAP explains model behaviour, not real-world causation.
Correlated features can influence attribution.
The four-day reference and rarity threshold are heuristics.
Counterfactual combinations may be uncommon in real data.

Peak explanations quantify differences from comparable
hours, rather than independently proving why an hour
is busier than every other hour.

The counterfactual checks cover selected factors on one day,
not every explanation.

Future observed weather is excluded from predictions
and forecast-time reliability warnings.

The system cannot determine exact station-level bike
transfers because station inventory data is unavailable.
