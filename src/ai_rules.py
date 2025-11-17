# src/ai_rules.py
import pandas as pd
from .config import TABLE_DIR, FIG_DIR
import matplotlib.pyplot as plt

def categorize_usage(value, thresholds=None):
    """
    thresholds: dict or tuple (low_up_to, med_up_to)
    If None, use percentiles based on historical distribution: <=25% Low, 25-75% Medium, >75% High.
    """
    if thresholds is None:
        # compute from table saved earlier
        import pandas as pd
        try:
            hist = pd.read_csv(f"{TABLE_DIR}/hourly_avg.csv")
            series = hist['Global_active_power']
        except Exception:
            # fallback static thresholds (kW)
            q1, q3 = 0.5, 2.0
            low_th, med_th = q1, q3
            thresholds = (low_th, med_th)
    if isinstance(thresholds, tuple):
        low_th, med_th = thresholds
    else:
        low_th, med_th = thresholds.get('low'), thresholds.get('med')

    if value <= low_th:
        return 'Low Usage'
    elif value <= med_th:
        return 'Medium Usage'
    else:
        return 'High Usage'

def generate_suggestion(category):
    suggestions = {
        'Low Usage': "Usage low: consider scheduling heavy appliances during peak hours if needed.",
        'Medium Usage': "Medium usage: monitor appliance usage; avoid simultaneous high-load devices.",
        'High Usage': "High usage: check for faulty appliances or shift non-essential loads to off-peak; consider energy audit."
    }
    return suggestions.get(category, "No suggestion available.")

def example_rule_output(pred_value, thresholds):
    category = categorize_usage(pred_value, thresholds)
    suggestion = generate_suggestion(category)
    out = {
        'predicted_value': pred_value,
        'category': category,
        'suggestion': suggestion
    }
    # save a small example csv
    import json, os
    import pandas as pd
    df = pd.DataFrame([out])
    df.to_csv(f"{TABLE_DIR}/ai_example_output.csv", index=False)
    return out
