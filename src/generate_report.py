$fixed = @"
# src/generate_report.py (fixed formatting to avoid CSS brace KeyError)
import os
import argparse
import pandas as pd
import glob
import html
from pathlib import Path

# try to import the pipeline runner if you want to run the pipeline before generating report
try:
    from src import main as pipeline_main
    HAVE_PIPELINE = True
except Exception:
    HAVE_PIPELINE = False

ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / 'outputs' / 'figures'
TABLE_DIR = ROOT / 'outputs' / 'tables'
REPORT_PATH = ROOT / 'outputs' / 'report.html'

EXPECTED_FIGS = {
    'Task1_time_series': 'time_series_global_active_power.png',
    'Task1_hourly_pattern': 'hourly_pattern.png',
    'Task1_hourday_heatmap': 'hourday_heatmap.png',
    'Task2_actual_vs_pred': 'forecast_actual_vs_pred.png',
    'Task3_anomalies': 'anomalies_isolationforest.png',
    'Task3_daily_clusters': 'daily_profiles_clusters.png',
    'Task4_monthly_means': 'monthly_means.png'
}

EXPECTED_TABLES = {
    'abnormal_readings': 'abnormal_readings.csv',
    'hourly_avg': 'hourly_avg.csv',
    'hourday_pivot': 'hourday_pivot.csv',
    'forecast_predictions': 'forecast_predictions.csv',
    'anomaly_flags': 'anomaly_flags.csv',
    'daily_profile_clusters': 'daily_profile_clusters.csv',
    'ai_example_output': 'ai_example_output.csv',
    'monthly_means': 'monthly_means.csv'
}

# HTML template — contains CSS with { } so we must avoid using str.format() directly on it.
# We'll replace only our known placeholders safely.
HTML_TEMPLATE = \"\"\"<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Electricity Consumption Analysis — Report</title>
<style>
body{font-family: Arial, Helvetica, sans-serif; margin: 18px; color:#111}
header{display:flex;align-items:center;gap:12px;margin-bottom:18px}
h1{margin:0;font-size:22px}
h2{font-size:18px;border-bottom:1px solid #ddd;padding-bottom:6px}
section{margin-bottom:22px}
.figure{margin:12px 0;padding:8px;border:1px solid #eee;background:#fafafa}
.figure img{max-width:100%;height:auto;display:block;margin:0 auto}
.caption{font-size:13px;color:#444;margin-top:6px;text-align:center}
.table-wrap{overflow:auto;border:1px solid #eee;padding:8px;background:#fff}
.toc{margin-bottom:12px}
.small{font-size:13px;color:#666}
footer{margin-top:28px;color:#666;font-size:13px}
@media (min-width:760px){ .container{max-width:900px;margin:0 auto} }
</style>
</head>
<body>
<div class="container">
<header>
<h1>Electricity Consumption Analysis — Auto Report</h1>
<div class="small">Generated: {generated}</div>
</header>

<div class="toc">
<strong>Contents</strong>
<ul>
<li><a href="#task1">Task 1 — EDA</a></li>
<li><a href="#task2">Task 2 — Forecasting</a></li>
<li><a href="#task3">Task 3 — Unsupervised</a></li>
<li><a href="#task4">Task 4 — AI Rule-based</a></li>
<li><a href="#files">Files & Data</a></li>
</ul>
</div>

<section id="task1">
<h2>Task 1 — Exploratory Data Analysis (EDA)</h2>
<p class="small">Time-series plots, missing/abnormal readings and hourly/day patterns.</p>
{task1_figures}
{task1_tables}
</section>

<section id="task2">
<h2>Task 2 — Forecasting (1-hour ahead)</h2>
<p class="small">Model performance and predicted vs actual plot.</p>
{task2_figures}
{task2_tables}
</section>

<section id="task3">
<h2>Task 3 — Unsupervised (Anomalies & Clusters)</h2>
<p class="small">Anomaly detection results and daily profile clusters.</p>
{task3_figures}
{task3_tables}
</section>

<section id="task4">
<h2>Task 4 — AI Rule-based Outputs</h2>
<p class="small">Auto-generated usage category and suggestion example.</p>
{task4_tables}
</section>

<section id="files">
<h2>Files & Raw Outputs</h2>
<p class="small">All generated figures and CSV output files are available in <code>outputs/</code>.</p>
<ul>
{file_list}
</ul>
</section>

<footer>
<p>Report generated automatically by <code>src/generate_report.py</code>. If figures are missing, run the pipeline to create outputs first.</p>
</footer>
</div>
</body>
</html>\"\"\"

def make_img_html(fname, caption):
    rel = os.path.relpath(fname, REPORT_PATH.parent)
    return f'<div class=\"figure\"><img src=\"{html.escape(rel)}\" alt=\"{html.escape(caption)}\"><div class=\"caption\">{html.escape(caption)}</div></div>'

def make_table_html(csv_path, title, max_rows=50):
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        return f'<div class=\"small\">Could not read table {html.escape(str(csv_path))}: {html.escape(str(e))}</div>'
    # shorten
    df_show = df.head(max_rows).copy()
    # convert to HTML table
    table_html = df_show.to_html(classes='table', index=False, escape=True)
    return f'<h3>{html.escape(title)}</h3><div class=\"table-wrap\">{table_html}</div>'

def collect_files():
    figs = {}
    for key, fname in EXPECTED_FIGS.items():
        p = FIG_DIR / fname
        # also try to find any file that contains the part of the name
        if not p.exists():
            # try glob search
            gl = list(FIG_DIR.glob(f'*{fname.split(\".\")[0]}*.png'))
            p = gl[0] if gl else None
        if p and p.exists():
            figs[key] = p
    tables = {}
    for key, fname in EXPECTED_TABLES.items():
        p = TABLE_DIR / fname
        if not p.exists():
            # try glob
            gl = list(TABLE_DIR.glob(f'*{fname.split(\".\")[0]}*.csv'))
            p = gl[0] if gl else None
        if p and p.exists():
            tables[key] = p
    # collect any other files for file list
    all_files = list(FIG_DIR.glob('*.png')) + list(TABLE_DIR.glob('*.csv'))
    return figs, tables, all_files

def build_sections(figs, tables):
    # Task1
    t1_figs_html = ''
    for key in ['Task1_time_series','Task1_hourly_pattern','Task1_hourday_heatmap']:
        if key in figs:
            t1_figs_html += make_img_html(figs[key], key.replace('_',' '))
    t1_tables_html = ''
    for key in ['abnormal_readings','hourly_avg','hourday_pivot']:
        if key in tables:
            t1_tables_html += make_table_html(tables[key], key)
    # Task2
    t2_figs_html = ''
    if 'Task2_actual_vs_pred' in figs:
        t2_figs_html += make_img_html(figs['Task2_actual_vs_pred'], 'Actual vs Predicted (RF)')
    t2_tables_html = ''
    if 'forecast_predictions' in tables:
        t2_tables_html += make_table_html(tables['forecast_predictions'], 'Forecast Predictions (sample)')
    # Task3
    t3_figs_html = ''
    for key in ['Task3_anomalies','Task3_daily_clusters']:
        if key in figs:
            t3_figs_html += make_img_html(figs[key], key.replace('_',' '))
    t3_tables_html = ''
    for key in ['anomaly_flags','daily_profile_clusters']:
        if key in tables:
            t3_tables_html += make_table_html(tables[key], key)
    # Task4
    t4_tables_html = ''
    if 'ai_example_output' in tables:
        t4_tables_html += make_table_html(tables['ai_example_output'], 'AI Example Output')
    if 'monthly_means' in tables:
        t4_tables_html += make_table_html(tables['monthly_means'], 'Monthly Means')
    return t1_figs_html, t1_tables_html, t2_figs_html, t2_tables_html, t3_figs_html, t3_tables_html, t4_tables_html

def build_file_list(all_files):
    items = []
    for f in all_files:
        rel = os.path.relpath(f, REPORT_PATH.parent)
        items.append(f'<li><a href=\"{html.escape(rel)}\">{html.escape(rel)}</a></li>')
    return '\n'.join(items)

def main(run_pipeline_flag=False, data_path=None, out_path=None):
    if run_pipeline_flag:
        if not HAVE_PIPELINE:
            print(\"Pipeline not importable; cannot run it. Please ensure src package is available.\")
        else:
            print(\"Running pipeline before generating report (this may take a while)...\")
            pipeline_main.run_pipeline(data_path or str(ROOT/'data'/'household_power_consumption.txt'))

    figs, tables, all_files = collect_files()
    t1_figs, t1_tables, t2_figs, t2_tables, t3_figs, t3_tables, t4_tables = build_sections(figs, tables)
    file_list_html = build_file_list(all_files)

    # Build mapping for placeholders we will substitute
    mapping = {
        'generated': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S'),
        'task1_figures': t1_figs or '<div class=\"small\">No Task 1 figures found.</div>',
        'task1_tables': t1_tables or '<div class=\"small\">No Task 1 tables found.</div>',
        'task2_figures': t2_figs or '<div class=\"small\">No Task 2 figure found.</div>',
        'task2_tables': t2_tables or '<div class=\"small\">No Task 2 tables found.</div>',
        'task3_figures': t3_figs or '<div class=\"small\">No Task 3 figures found.</div>',
        'task3_tables': t3_tables or '<div class=\"small\">No Task 3 tables found.</div>',
        'task4_tables': t4_tables or '<div class=\"small\">No Task 4 outputs found.</div>',
        'file_list': file_list_html or '<li>No files found in outputs/</li>'
    }

    # To avoid interpreting CSS braces in HTML_TEMPLATE we first protect our placeholders,
    # then escape all braces, and restore placeholders back, then format.
    tpl = HTML_TEMPLATE
    # protect placeholders
    for k in mapping.keys():
        tpl = tpl.replace('{' + k + '}', f'<<<{k}>>>')
    # escape all remaining braces
    tpl = tpl.replace('{', '{{').replace('}', '}}')
    # restore our placeholders (still single-braced)
    for k in mapping.keys():
        tpl = tpl.replace(f'<<<{k}>>>', '{' + k + '}')
    # finally format safely
    html_out = tpl.format(**mapping)

    out_file = Path(out_path) if out_path else REPORT_PATH
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(html_out, encoding='utf8')
    print('Wrote report to:', str(out_file))
    return out_file

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Generate HTML report from outputs/')
    parser.add_argument('--run_pipeline', action='store_true', help='Run pipeline before generating report')
    parser.add_argument('--data_path', type=str, help='Path to data file (used if --run_pipeline)')
    parser.add_argument('--out', type=str, help='Output HTML path (default outputs/report.html)')
    args = parser.parse_args()
    main(run_pipeline_flag=args.run_pipeline, data_path=args.data_path, out_path=args.out)
"@

Set-Content -Path .\src\generate_report.py -Value $fixed -Force
Write-Output "Updated src\generate_report.py (fixed CSS brace formatting)."
