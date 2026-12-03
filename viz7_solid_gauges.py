"""
VISUALIZATION 7 -- Solid gauge series (STATIC)
"What % of students in each Northeastern college feel unclear about AI expectations?"

Run:  python viz7_solid_gauges.py
Out:  viz7_solid_gauges.html / .json / .png
"""
import math
import altair as alt
import pandas as pd

# ---------------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------------
CSV_PATH = "survey_responses.csv"
UNI_COL = "Q1. Which university do you currently attend?"
COLLEGE_COL = "Q4. Which college or academic field are you currently studying in? (choose the primary college)"
CLEAR_COL = ("Q16. How strongly do you resonate with the following statement: "
             "My professors have clear and consistent expectations on AI usage?")
CONFUSED_COL = ("Q17. How strongly do you resonate with the following statement: "
                "I am confused on when and for what purpose I am allowed to use AI in my classes.")

# A student counts as "unclear" if they DISAGREE that expectations are clear (Q16)
# OR AGREE that they are confused about when they may use AI (Q17).
NOT_CLEAR = {"Disagree", "Strongly disagree"}
CONFUSED = {"Agree", "Strongly agree"}

MIN_RESPONSES = 3  # hide colleges with fewer responses (a % from 1-2 people is misleading)
SHORT_NAMES = {
    "Khoury College of Computer Sciences": "Khoury",
    "D'Amore-McKim School of Business": "D'Amore-McKim",
    "College of Engineering": "Engineering",
    "College of Science": "Science",
    "College of Social Sciences and Humanities, CSSH": "CSSH",
    "Bouvé College of Health Sciences": "Bouvé",
    "College of Arts, Media and Design, CAMD": "CAMD",
    "College of Professional Studies": "Professional Studies",
}
GAUGE_COLOR = "#d1495b"    # colleges
OVERALL_COLOR = "#2e4057"  # "All NU students" baseline
TRACK_COLOR = "#e6e6e6"
# ---------------------------------------------------------------------------

df = pd.read_csv(CSV_PATH)
df = df[df[UNI_COL].str.strip() == "Northeastern University"].copy()
df["unclear"] = df[CLEAR_COL].isin(NOT_CLEAR) | df[CONFUSED_COL].isin(CONFUSED)
df["college"] = df[COLLEGE_COL].map(SHORT_NAMES)
df = df.dropna(subset=["college"])  # drops write-ins that aren't an NU college

g = df.groupby("college")["unclear"].agg(n="size", n_unclear="sum").reset_index()
hidden = g[g["n"] < MIN_RESPONSES]
g = g[g["n"] >= MIN_RESPONSES].copy()
g["pct"] = g["n_unclear"] / g["n"]
g = g.sort_values("pct", ascending=False)

overall = pd.DataFrame([{"college": "All NU students", "n": len(df),
                         "n_unclear": int(df["unclear"].sum())}])
overall["pct"] = overall["n_unclear"] / overall["n"]
g = pd.concat([overall, g], ignore_index=True)

# 240-degree gauge: from -120 deg (bottom-left) to +120 deg (bottom-right)
SPAN = math.radians(240)
START = -SPAN / 2
g["start"] = START
g["end_track"] = START + SPAN
g["end_value"] = START + SPAN * g["pct"]
g["label"] = (g["pct"] * 100).round().astype(int).astype(str) + "%"
g["sub"] = g["n_unclear"].astype(int).astype(str) + " of " + g["n"].astype(str) + " students"
order = g["college"].tolist()

CY = 72  # vertical centre of each gauge (px)
base = alt.Chart().encode(theta=alt.Theta("start:Q", scale=None), y=alt.value(CY))
ARC = dict(innerRadius=48, outerRadius=64, cornerRadius=8)
track = base.mark_arc(color=TRACK_COLOR, **ARC).encode(theta2="end_track:Q")
value = base.mark_arc(**ARC).encode(
    theta2="end_value:Q",
    color=alt.condition(alt.datum.college == "All NU students",
                        alt.value(OVERALL_COLOR), alt.value(GAUGE_COLOR)))
big = alt.Chart().mark_text(fontSize=24, fontWeight="bold", dy=-4, color="#222").encode(
    text="label:N", y=alt.value(CY))
small = alt.Chart().mark_text(fontSize=10, dy=18, color="#666").encode(
    text="sub:N", y=alt.value(CY))

note = f"Northeastern respondents only. Not shown (fewer than {MIN_RESPONSES} responses): " + \
       (", ".join(f"{r.college} (n={r.n})" for r in hidden.itertuples()) or "none")

chart = (
    alt.layer(track, value, big, small, data=g)
    .properties(width=150, height=110)
    .facet(
        facet=alt.Facet("college:N", sort=order,
                        header=alt.Header(title=None, labelFontSize=13, labelFontWeight="bold")),
        columns=4, spacing=20,
    )
    .properties(title=alt.Title(
        "Who feels unclear about AI expectations in their classes?",
        subtitle=["% of students who disagree that professors' AI expectations are clear, "
                  "or agree they are confused about when AI is allowed",
                  note],
        fontSize=17, subtitleColor="#555", anchor="start"))
    .configure(background="transparent", font="system-ui, sans-serif")
    .configure_view(stroke=None)
    .properties(usermeta={"embedOptions": {"actions": False}})
)

chart.save("viz7_solid_gauges.html", inline=True)
chart.save("viz7_solid_gauges.json")
chart.save("viz7_solid_gauges.png", scale_factor=2)
print(g[["college", "n", "n_unclear", "label"]].to_string(index=False))
print(note)
