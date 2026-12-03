"""
VISUALIZATION 8 -- Bar charts filtered by sentiment (INTERACTIVE)

Interactions:
  1. Radio buttons filter all six panels to one sentiment group (Positive / Neutral / Negative / All)
  2. Hovering a bar highlights it and dims the rest of that panel
  3. Tooltips show the exact % and number of students
A grey tick on every bar marks the value for ALL students, so you can see how the
selected group differs from everyone else.

Run:  python viz8_bars_by_sentiment.py
Out:  viz8_bars_by_sentiment.html / .json / .png
"""
import os
import re
import altair as alt
import pandas as pd

# ---------------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------------
CSV_PATH = "survey_responses.csv"
SENTIMENT_COL = ("Q18. Overall, how positive or negative is your attitude toward AI TODAY? "
                 "(1 = Very Negative - 10 = Very Positive)")


def sentiment_group(score):
    if score <= 4:
        return "Negative"
    if score <= 6:
        return "Neutral"
    return "Positive"


GROUP_LABELS = {"Negative": "Negative (1–4)", "Neutral": "Neutral (5–6)", "Positive": "Positive (7–10)"}
GROUP_COLORS = {"All": "#2e4057", "Positive": "#2a9d8f", "Neutral": "#e9a03b", "Negative": "#d1495b"}

HOURS_COL = "Q6. Approximately how many hours per week do you spend using AI tools?"
PURPOSE_COL = "Q7. For what purposes do you primarily use AI? Select up to 2"
RELIANCE_COL = "Q8. How reliant do you consider yourself on AI? (1 = Not reliant - 5 = Extremely reliant)"
PCT_COL = "Q9. Approximately what percentage of your recent school assignments involved AI assistance?"
EXCITE_COL = "Q14. What excites you most about AI?"
CONCERN_COL = "Q15. What concerns you most about AI? (Select up to 3)"

# Multi-select options: text the cell starts with -> short label for the chart
PURPOSE_OPTS = {
    "Academic work": "Academic work",
    "Career-related tasks": "Career tasks",
    "Personal tasks & Everyday Problem-Solving": "Personal / everyday tasks",
    "Creative projects": "Creative projects",
    "Entertainment": "Entertainment",
    "I do not use AI": "I don't use AI",
}
EXCITE_OPTS = {
    "Saving time": "Saving time",
    "Making learning easier": "Making learning easier",
    "Improving productivity": "Improving productivity",
    "Helping with difficult concepts": "Help with difficult concepts",
    "Supporting creativity": "Supporting creativity",
    "Future career opportunities": "Career opportunities",
    "Nothing in particular": "Nothing in particular",
}
CONCERN_OPTS = {
    "Losing critical-thinking skills": "Losing critical thinking",
    "Becoming too dependent on AI": "Becoming too dependent",
    "Job loss in my future field": "Job loss in my field",
    "Privacy and data security": "Privacy & data security",
    "Accuracy and misinformation": "Accuracy & misinformation",
    "Loss of creative fields": "Loss of creative fields",
    "Academic integrity and cheating": "Academic integrity",
    "Its rapid pace of development": "Rapid pace of development",
    "Nothing in particular": "Nothing in particular",
}
HOURS_ORDER = ["0-10", "10-20", "20-30", "30-40", "40+"]
PCT_ORDER = ["0-10%", "10-20%", "20-30%", "30-40%", "40-50%", "50%+"]
# ---------------------------------------------------------------------------


def parse_multi(cell, options):
    """Split a Google Forms checkbox answer into known options (+ 'Other' for write-ins)."""
    if pd.isna(cell):
        return []
    text, found = str(cell), []
    for key, label in options.items():
        if key in text:
            found.append(label)
            text = text.replace(key, "")
    # whatever is left (besides punctuation / option tails) is a write-in
    leftover = re.sub(r"\([^)]*\)|[,.\s]|etc|&", "", text)
    if len(leftover) > 3:
        found.append("Other")
    return found


def pct_bin(v):
    """Q9 mixes ranges ('20-30%') with bare numbers ('60') -- put everything in the same bins."""
    s = str(v).replace(" ", "")
    if s in {"50%+", "0-10%", "10-20%", "20-30%", "30-40%", "40-50%"}:
        return s
    x = float(s.rstrip("%"))
    for lo, label in [(50, "50%+"), (40, "40-50%"), (30, "30-40%"), (20, "20-30%"), (10, "10-20%")]:
        if x >= lo:
            return label
    return "0-10%"


df = pd.read_csv(CSV_PATH).reset_index(names="rid")
df = df.dropna(subset=[SENTIMENT_COL])
df["group"] = df[SENTIMENT_COL].astype(int).map(sentiment_group)

QUESTIONS = [
    # (panel title, list-of-answers per respondent, fixed order or None = sort by popularity)
    ("Hours per week using AI tools",
     df[HOURS_COL].str.replace(" ", "").map(lambda v: [v] if isinstance(v, str) else []), HOURS_ORDER),
    ("Main purposes for using AI (pick up to 2)",
     df[PURPOSE_COL].map(lambda c: parse_multi(c, PURPOSE_OPTS)), None),
    ("Self-rated reliance on AI (1 = not reliant, 10 = extremely)",
     df[RELIANCE_COL].map(lambda v: [str(int(v))] if pd.notna(v) else []), [str(i) for i in range(1, 11)]),
    ("Share of recent assignments that used AI",
     df[PCT_COL].map(lambda v: [pct_bin(v)] if pd.notna(v) else []), PCT_ORDER),
    ("What excites students most about AI",
     df[EXCITE_COL].map(lambda c: parse_multi(c, EXCITE_OPTS)), None),
    ("What concerns students most about AI (pick up to 3)",
     df[CONCERN_COL].map(lambda c: parse_multi(c, CONCERN_OPTS)), None),
]

# Build one tidy table: question x answer x group -> count, % of group
rows = []
for qi, (title, answers, order) in enumerate(QUESTIONS):
    long = pd.DataFrame({"rid": df["rid"], "group": df["group"], "answer": answers}).explode("answer")
    answered = long.dropna(subset=["answer"])
    n_by_group = answered.groupby("group")["rid"].nunique().to_dict()
    n_by_group["All"] = answered["rid"].nunique()
    counts = answered.groupby(["group", "answer"]).size()
    all_counts = answered.groupby("answer").size()
    if order is None:  # categorical: most popular overall first, "Other" last
        order = sorted(all_counts.index, key=lambda a: (a == "Other", -all_counts[a]))
    for rank, ans in enumerate(order):
        all_pct = all_counts.get(ans, 0) / n_by_group["All"]
        for grp in ["All", "Positive", "Neutral", "Negative"]:
            c = all_counts.get(ans, 0) if grp == "All" else counts.get((grp, ans), 0)
            n = n_by_group.get(grp, 0)
            rows.append(dict(q=qi, question=title, answer=ans, rank=rank, group=grp,
                             count=int(c), n=n, pct=c / n if n else 0, pct_all=all_pct))
data = pd.DataFrame(rows)
group_n = data.groupby("group")["n"].max().to_dict()  # respondents per group (for radio labels)

# ---------------------------------------------------------------------------
# Chart
# ---------------------------------------------------------------------------
radio_opts = ["All", "Positive", "Neutral", "Negative"]
radio_labels = [f"All students (n={group_n['All']})"] + \
               [f"{GROUP_LABELS[g]} (n={group_n[g]})" for g in radio_opts[1:]]
sentiment = alt.param(
    name="sentiment", value=os.environ.get("PREVIEW_GROUP", "All"),
    bind=alt.binding_radio(options=radio_opts, labels=radio_labels,
                           name="Show students whose attitude toward AI today is: "))

panels = []
for qi, (title, _, _) in enumerate(QUESTIONS):
    d = data[data.q == qi]
    xmax = min(1.0, d["pct"].max() * 1.15)
    hover = alt.selection_point(name=f"hover{qi}", on="pointerover", clear="pointerout",
                                fields=["answer"], empty=False)
    base = alt.Chart(d).transform_filter(alt.datum.group == sentiment).encode(
        y=alt.Y("answer:N", sort=d.sort_values("rank")["answer"].unique().tolist(), title=None,
                axis=alt.Axis(labelLimit=190, minExtent=190, labelFontSize=11, ticks=False, domain=False)))
    x = alt.X("pct:Q", title="% of students in group",
              scale=alt.Scale(domain=[0, xmax]), axis=alt.Axis(format="%", tickCount=4, grid=True))
    tooltip = [alt.Tooltip("answer:N", title="Answer"),
               alt.Tooltip("group:N", title="Group"),
               alt.Tooltip("pct:Q", title="% of group", format=".0%"),
               alt.Tooltip("count:Q", title="Students"),
               alt.Tooltip("n:Q", title="Students in group"),
               alt.Tooltip("pct_all:Q", title="% of ALL students", format=".0%")]
    bars = base.mark_bar(cornerRadiusEnd=3, height={"band": 0.75}).encode(
        x=x,
        color=alt.Color("group:N", legend=None,
                        scale=alt.Scale(domain=list(GROUP_COLORS), range=list(GROUP_COLORS.values()))),
        opacity=alt.condition(hover, alt.value(1), alt.value(0.75)),
        stroke=alt.condition(hover, alt.value("#222"), alt.value(None)),
        tooltip=tooltip,
    ).add_params(hover)
    labels = base.transform_calculate(
        lx="datum.group == 'All' ? datum.pct : max(datum.pct, datum.pct_all)"
    ).mark_text(align="left", dx=5, fontSize=10, color="#333").encode(
        x="lx:Q", text=alt.Text("pct:Q", format=".0%"))
    baseline = base.mark_tick(color="#444", thickness=2, size=14).encode(
        x="pct_all:Q", tooltip=tooltip,
        opacity=alt.condition(alt.datum.group == "All", alt.value(0), alt.value(1)))
    panels.append(alt.layer(bars, baseline, labels).properties(
        title=alt.Title(title, fontSize=13, anchor="start"), width=270,
        height=alt.Step(20)))

chart = (
    alt.vconcat(*[alt.hconcat(panels[i], panels[i + 1], spacing=40) for i in range(0, 6, 2)],
                spacing=28)
    .add_params(sentiment)
    .properties(title=alt.Title(
        "How do AI usage, reliance, excitement and concerns differ by attitude toward AI?",
        subtitle=["Pick a sentiment group with the buttons below. Grey ticks mark the value for all "
                  "students. Hover a bar for exact numbers.",
                  "Multi-select questions can add up to more than 100%."],
        fontSize=17, subtitleColor="#555", anchor="start", offset=12))
    .configure(background="transparent", font="system-ui, sans-serif")
    .configure_view(stroke=None)
    .properties(usermeta={"embedOptions": {"actions": False}})
    .configure_axis(labelColor="#333", titleColor="#555", gridColor="#eee")
)

chart.save(f"viz8_bars_by_sentiment{'_' + os.environ['PREVIEW_GROUP'] if 'PREVIEW_GROUP' in os.environ else ''}.png", scale_factor=2)
if "PREVIEW_GROUP" in os.environ:
    raise SystemExit  # preview only -- don't overwrite the HTML
chart.save("viz8_bars_by_sentiment.html", inline=True)
# style the radio buttons to match the website, and stack them under the chart
_css = """<head>
<style>
  #vis.vega-embed { display: block !important; }
  .vega-bindings { font-family: system-ui, sans-serif; font-size: 14px; color: #20243d; margin: 10px 0 0 4px; }
  .vega-bind-name { font-weight: 600; margin-right: 6px; }
  .vega-bind-radio label { margin-right: 14px; cursor: pointer; }
  .vega-bind-radio input { accent-color: #51468d; cursor: pointer; }
</style>"""
_h = open("viz8_bars_by_sentiment.html", encoding="utf-8").read()
_i = _h.index("<head>")  # the real <head> at the top of the file
_h = _h[:_i] + _css + _h[_i + len("<head>"):]
open("viz8_bars_by_sentiment.html", "w", encoding="utf-8").write(_h)
chart.save("viz8_bars_by_sentiment.json")
print(group_n)
print(data[data.group == "All"][["question", "answer", "count", "pct"]].to_string(index=False))
