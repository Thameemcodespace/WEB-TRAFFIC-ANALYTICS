
import os
import io
import uuid
import numpy as np
import pandas as pd
from flask import Flask, request, render_template_string, send_file

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "uploads"
os.makedirs("uploads", exist_ok=True)

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>WEBINSIGHT | Traffic Analytics</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f4f6fb;color:#172033;font-family:Arial,sans-serif}
header{background:#111b35;color:white;padding:25px 6%;display:flex;justify-content:space-between;align-items:center}
header h1{margin:0;font-size:26px;letter-spacing:2px}
header span{color:#aab8d5;font-size:12px}
main{max-width:1200px;margin:35px auto;padding:0 20px}
.hero{background:linear-gradient(120deg,#172b55,#5268c9);color:white;padding:35px;border-radius:18px;margin-bottom:25px}
.hero h2{font-size:30px;margin:0 0 10px}
.hero p{color:#dce5ff}
.card{background:white;padding:24px;border-radius:15px;box-shadow:0 4px 18px #1720330c;margin-bottom:22px}
button,.btn{background:#4058ca;color:white;border:0;padding:13px 20px;border-radius:8px;cursor:pointer;font-weight:bold;text-decoration:none}
input[type=file]{margin:15px 0;max-width:100%}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:15px;margin:20px 0}
.metric{background:white;padding:22px;border-radius:13px;box-shadow:0 4px 15px #1720330b}
.metric small{color:#69758c}.metric h2{font-size:28px;margin:12px 0 0;color:#4058ca}
h3{margin-top:0}
.charts{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.chart{background:white;border-radius:14px;padding:15px;min-width:0}
table{width:100%;border-collapse:collapse}
th,td{text-align:left;padding:12px;border-bottom:1px solid #edf0f5}
th{background:#f5f7fc}
.note{color:#68748b;font-size:13px;line-height:1.6}
.error{background:#fff0f0;color:#b42318;padding:15px;border-radius:8px}
@media(max-width:750px){.grid{grid-template-columns:repeat(2,1fr)}.charts{grid-template-columns:1fr}header{display:block}}
</style>
</head>
<body>
<header><h1>WEBINSIGHT</h1><span>SMART WEB TRAFFIC ANALYTICS PLATFORM</span></header>
<main>
<div class="hero">
<h2>Understand Every Visitor Journey.</h2>
<p>Analyse website traffic, visitor engagement, session duration and user navigation patterns.</p>
</div>

<div class="card">
<h3>Upload Website Traffic Dataset</h3>
<p class="note">Upload a CSV or Excel file. For best results, include session_id, user_id, page, timestamp, duration_seconds and source columns.</p>
<form method="POST" action="/analyse" enctype="multipart/form-data">
<input type="file" name="dataset" accept=".csv,.xlsx,.xls" required>
<br><button type="submit">Analyse Dataset</button>
</form>
<form method="POST" action="/demo">
<button type="submit">Explore Demo Analytics</button>
</form>
{% if error %}<p class="error">{{error}}</p>{% endif %}
</div>

{% if data %}
<h2>Website Traffic Overview</h2>
<p class="note">Analysis of {{filename}} · {{rows}} records</p>
<div class="grid">
<div class="metric"><small>Page Views</small><h2>{{pageviews}}</h2></div>
<div class="metric"><small>Unique Visitors</small><h2>{{visitors}}</h2></div>
<div class="metric"><small>Total Sessions</small><h2>{{sessions}}</h2></div>
<div class="metric"><small>Average Session Duration</small><h2>{{duration}} sec</h2></div>
<div class="metric"><small>Bounce Rate</small><h2>{{bounce}}%</h2></div>
<div class="metric"><small>Exit Rate</small><h2>{{exit}}%</h2></div>
<div class="metric"><small>Pages per Session</small><h2>{{pages_session}}</h2></div>
<div class="metric"><small>Traffic Sources</small><h2>{{sources}}</h2></div>
</div>

<div class="charts">
<div class="chart"><div id="pages"></div></div>
<div class="chart"><div id="sources"></div></div>
<div class="chart"><div id="journey"></div></div>
<div class="chart"><div id="devices"></div></div>
</div>

<div class="card">
<h3>Top Pages</h3>
<table><tr><th>Page</th><th>Views</th><th>Share</th></tr>
{% for p in top_pages %}<tr><td>{{p[0]}}</td><td>{{p[1]}}</td><td>{{p[2]}}%</td></tr>{% endfor %}
</table>
</div>
<div class="card">
<h3>User Journey</h3>
<p class="note">Most common navigation sequences, ordered by timestamp when available.</p>
{% for j in journeys %}<p>{{j}}</p>{% endfor %}
</div>
<div class="card">
<h3>Insights & Recommendations</h3>
{% for r in recommendations %}<p>✓ {{r}}</p>{% endfor %}
</div>
<div class="card">
<h3>Download Your Results</h3>
<a class="btn" href="/download">Download Analysis CSV</a>
<p class="note">Metrics are descriptive. Bounce and exit rates are estimates based on the available session and page data.</p>
</div>
{% endif %}
</main>
{% if data %}
<script>
const pageLabels={{page_labels|tojson}};
const pageValues={{page_values|tojson}};
const sourceLabels={{source_labels|tojson}};
const sourceValues={{source_values|tojson}};
const journeyLabels={{journey_labels|tojson}};
const journeyValues={{journey_values|tojson}};
const deviceLabels={{device_labels|tojson}};
const deviceValues={{device_values|tojson}};
const layout={margin:{t:45,l:35,r:15,b:65},paper_bgcolor:"white",plot_bgcolor:"white",font:{color:"#26334d"}};
Plotly.newPlot("pages",[{x:pageLabels,y:pageValues,type:"bar",marker:{color:"#5268c9"}}],{...layout,title:"Page Views",xaxis:{automargin:true}}, {responsive:true});
Plotly.newPlot("sources",[{labels:sourceLabels,values:sourceValues,type:"pie",hole:.45}],{...layout,title:"Traffic Sources"}, {responsive:true});
Plotly.newPlot("journey",[{x:journeyLabels,y:journeyValues,type:"bar",marker:{color:"#20a58b"}}],{...layout,title:"Popular Journey Pages",xaxis:{automargin:true}}, {responsive:true});
Plotly.newPlot("devices",[{labels:deviceLabels,values:deviceValues,type:"pie"}],{...layout,title:"Device Breakdown"}, {responsive:true});
</script>
{% endif %}
</body></html>
"""

last_result = None

def analyse(df, filename):
    global last_result
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    if df.empty:
        raise ValueError("The uploaded dataset is empty.")

    def find(names):
        mapping = {c.lower().replace("_","").replace(" ",""): c for c in df.columns}
        for name in names:
            key = name.lower().replace("_","").replace(" ","")
            if key in mapping:
                return mapping[key]
        return None

    session_col = find(["session_id","session","visit_id"])
    user_col = find(["user_id","visitor_id","customer_id"])
    page_col = find(["page","page_url","url","page_path"])
    time_col = find(["timestamp","datetime","event_time","date"])
    duration_col = find(["duration_seconds","session_duration","duration","time_on_page"])
    source_col = find(["source","traffic_source","channel","referrer"])
    device_col = find(["device","device_type"])
    event_col = find(["event_type","event","action"])

    if not page_col:
        raise ValueError("Page column not found. Please include a column named page, page_url, URL or page_path.")

    df[page_col] = df[page_col].fillna("Unknown").astype(str)
    df["_session"] = df[session_col].fillna("Unknown").astype(str) if session_col else "Session-1"
    df["_user"] = df[user_col].fillna("Unknown").astype(str) if user_col else df["_session"]

    if time_col:
        df["_time"] = pd.to_datetime(df[time_col], errors="coerce")
        df = df.sort_values("_time", na_position="last")

    sessions = max(1, df["_session"].nunique())
    visitors = max(1, df["_user"].nunique())
    pageviews = len(df)

    if duration_col:
        durations = pd.to_numeric(df[duration_col], errors="coerce").dropna()
        avg_duration = round(float(durations.mean()), 1) if len(durations) else 0
    else:
        avg_duration = 0

    pages_per_session = round(pageviews / sessions, 2)
    session_counts = df.groupby("_session").size()
    bounce_rate = round(float((session_counts == 1).mean() * 100), 2)
    exit_rate = round(float((session_counts == 1).sum() / pageviews * 100), 2)

    page_counts = df[page_col].value_counts()
    top_pages = [[str(k), int(v), round(v / pageviews * 100, 1)] for k,v in page_counts.head(10).items()]

    source_counts = df[source_col].fillna("Unknown").astype(str).value_counts() if source_col else pd.Series({"Unknown":pageviews})
    device_counts = df[device_col].fillna("Unknown").astype(str).value_counts() if device_col else pd.Series({"Unknown":pageviews})

    journey_counts = df.groupby("_session")[page_col].apply(lambda x: " → ".join(x.astype(str).tolist()[:5]))
    popular_journeys = journey_counts.value_counts().head(5)

    # Most common page order across all sessions
    ordered_pages = df.groupby(page_col).size().sort_values(ascending=False).head(8)

    recommendations = []
    if bounce_rate > 50:
        recommendations.append("Bounce rate is high. Improve landing-page relevance, loading speed and calls to action.")
    else:
        recommendations.append("Continue monitoring landing-page performance and visitor engagement.")
    if avg_duration and avg_duration < 60:
        recommendations.append("Average session duration is short. Improve content quality and internal navigation.")
    if pages_per_session < 2:
        recommendations.append("Visitors view few pages per session. Add relevant internal links and recommended content.")
    if top_pages:
        recommendations.append("Review the most visited pages and make important conversion actions easy to find.")
    if source_col:
        recommendations.append("Compare traffic sources to identify channels that bring engaged visitors.")
    else:
        recommendations.append("Add a traffic source or referrer column to compare acquisition channels.")
    if not duration_col:
        recommendations.append("Add session duration or time-on-page data for accurate engagement measurement.")
    if not session_col:
        recommendations.append("Add session_id values to calculate reliable session-level bounce and journey metrics.")

    result = {
        "data": True, "filename": filename, "rows": pageviews,
        "pageviews": pageviews, "visitors": visitors, "sessions": sessions,
        "duration": avg_duration, "bounce": bounce_rate, "exit": exit_rate,
        "pages_session": pages_per_session, "sources": int(len(source_counts)),
        "top_pages": top_pages,
        "journeys": [f"{k} ({v} sessions)" for k,v in popular_journeys.items()] or ["No journeys available."],
        "recommendations": recommendations,
        "page_labels": list(ordered_pages.index.astype(str)),
        "page_values": [int(x) for x in ordered_pages.values],
        "source_labels": list(source_counts.index.astype(str)),
        "source_values": [int(x) for x in source_counts.values],
        "journey_labels": list(popular_journeys.index.astype(str)),
        "journey_values": [int(x) for x in popular_journeys.values],
        "device_labels": list(device_counts.index.astype(str)),
        "device_values": [int(x) for x in device_counts.values]
    }
    last_result = df
    return result

def demo_data():
    rng = np.random.default_rng(42)
    pages = ["/home","/products","/pricing","/blog","/contact","/checkout"]
    sources = ["Google","Direct","Social Media","Referral"]
    devices = ["Mobile","Desktop","Tablet"]
    rows = []
    for s in range(1,301):
        user = f"USER-{rng.integers(1,220):03d}"
        count = int(rng.integers(1,6))
        start = pd.Timestamp("2026-11-01") + pd.Timedelta(minutes=int(rng.integers(0,40000)))
        path = ["/home"] + list(rng.choice(pages[1:], size=count-1, replace=True))
        for i,page in enumerate(path):
            rows.append({
                "session_id":f"SESSION-{s:04d}",
                "user_id":user,
                "page":page,
                "timestamp":start + pd.Timedelta(minutes=i*2),
                "duration_seconds":int(rng.integers(10,240)),
                "source":rng.choice(sources),
                "device":rng.choice(devices)
            })
    return pd.DataFrame(rows)

@app.route("/")
def home():
    return render_template_string(HTML, data=False, error=None)

@app.route("/demo", methods=["POST"])
def demo():
    try:
        df = demo_data()
        result = analyse(df, "Built-in demo dataset (synthetic)")
        return render_template_string(HTML, error=None, **result)
    except Exception as e:
        return render_template_string(HTML, data=False, error=str(e))

@app.route("/analyse", methods=["POST"])
def upload():
    try:
        file = request.files.get("dataset")
        if not file or not file.filename:
            raise ValueError("Please choose a CSV or Excel file.")
        name = file.filename
        ext = os.path.splitext(name)[1].lower()
        if ext == ".csv":
            df = pd.read_csv(file)
        elif ext in [".xlsx", ".xls"]:
            df = pd.read_excel(file)
        else:
            raise ValueError("Please upload a CSV or Excel file.")
        result = analyse(df, name)
        return render_template_string(HTML, error=None, **result)
    except Exception as e:
        return render_template_string(HTML, data=False, error=str(e))

@app.route("/download")
def download():
    global last_result
    if last_result is None:
        return "Please analyse a dataset first.", 400
    output = io.BytesIO()
    last_result.to_csv(output, index=False)
    output.seek(0)
    return send_file(output, mimetype="text/csv", as_attachment=True, download_name="web_traffic_analysis.csv")

if __name__ == "__main__":
    app.run(debug=True)
