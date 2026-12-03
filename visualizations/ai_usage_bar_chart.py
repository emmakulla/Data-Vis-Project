"""Build the weekly AI usage bar chart from the survey CSV."""


import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve

import altair as alt
import pandas as pd


HOUR_RANGES = ["0–10", "10–20", "20–30", "30–40", "40+"]
HOUR_LABELS = dict(zip(["0-10", "10-20", "20-30", "30-40", "40 +"], HOUR_RANGES))
FIELD_GROUPS = {
    "College of Science": "Science & Health Sciences",
    "Bouvé College of Health Sciences": "Science & Health Sciences",
    "College of Arts and Science (UVA)": "College of Arts, Media and Design, CAMD",
    "College of Communication": "College of Arts, Media and Design, CAMD",
    "Finance": "D'Amore-McKim School of Business",
    "Uconn School of Business": "D'Amore-McKim School of Business",
}
EXCLUDED_FIELDS = {"Immerse", "CMNS"}


BACKGROUND = "#FAF9FD"
INK = "#211B32"
MUTED = "#565067"
GRID = "#E3DFEB"
FONT = "Poppins"
FONT_SOURCE = "https://raw.githubusercontent.com/google/fonts/main/ofl/poppins"
FONT_WEIGHTS = {"Regular": 400, "SemiBold": 600, "Bold": 700}
HOUR_COLORS = ["#E4DDF5", "#C3AEE8", "#9878D2", "#724DB3", "#4A2B79"]


def style_chart(chart):
    return (
        chart.properties(
            background=BACKGROUND,
            padding={"left": 28, "right": 28, "top": 24, "bottom": 24},
        )
        .configure_view(stroke=None)
        .configure_title(
            font=FONT, fontSize=30, fontWeight="bold", color=INK,
            subtitleFont=FONT, subtitleFontSize=13, subtitleColor=MUTED,
            subtitlePadding=9, subtitleLineHeight=19, offset=22,
        )
        .configure_axis(
            labelFont=FONT, labelFontSize=13, labelColor=INK,
            titleFont=FONT, titleFontSize=13, titleColor=MUTED,
            titlePadding=14, labelPadding=8, domain=False, ticks=False,
            gridColor=GRID, gridDash=[2, 4],
        )
        .configure_legend(
            labelFont=FONT, labelFontSize=13, labelColor=INK,
            titleFont=FONT, titleFontSize=13, titleColor=MUTED,
            symbolType="square", symbolSize=125, columnPadding=18,
            titlePadding=7, offset=16,
        )
    )


def question(responses, number):
    return responses.loc[:, responses.columns.str.startswith(f"{number}.")].squeeze(axis=1)


def usage_chart(responses):
    usage = pd.DataFrame({
        "field": question(responses, "Q4").str.strip(),
        "hours": question(responses, "Q6").str.strip().map(HOUR_LABELS),
    }).dropna()
    usage = usage.loc[~usage["field"].isin(EXCLUDED_FIELDS)].copy()
    usage["field"] = usage["field"].replace(FIELD_GROUPS)
    field_sizes = usage.groupby("field").size().sort_values(ascending=False, kind="stable")
    field_labels = {field: f"{field} (n={n})" for field, n in field_sizes.items()}
    usage = usage.groupby(["field", "hours"]).size().rename("students").reset_index()
    usage["share"] = usage["students"] / usage["field"].map(field_sizes)
    usage["field"] = usage["field"].map(field_labels)
    usage["hour_order"] = usage["hours"].map({label: i for i, label in enumerate(HOUR_RANGES)})
    chart = (
        alt.Chart(usage)
        .mark_bar(size=20, stroke=BACKGROUND, strokeWidth=1)
        .encode(
            x=alt.X("share:Q", title="Share of respondents within each field",
                    stack="zero", scale=alt.Scale(domain=[0, 1]),
                    axis=alt.Axis(format=".0%", tickCount=6, grid=True)),
            y=alt.Y("field:N", title=None, sort=list(field_labels.values()),
                    axis=alt.Axis(labelLimit=410)),
            color=alt.Color("hours:N", title="Hours per week",
                            scale=alt.Scale(domain=HOUR_RANGES, range=HOUR_COLORS),
                            legend=alt.Legend(orient="top", direction="horizontal", columns=5)),
            order=alt.Order("hour_order:Q", sort="ascending"),
        )
        .properties(
            width=485, height=alt.Step(29),
            title=alt.Title("Weekly AI use by field of study",
                            subtitle=f"Self-reported usage ranges across {field_sizes.sum()} respondents",
                            anchor="start"),
        )
    )
    return style_chart(chart)


def export_chart(chart, font_dir):
    import vl_convert

    vl_convert.register_font_directory(str(font_dir))
    chart.save("weekly_ai_usage.png", scale_factor=2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--font-dir", type=Path, help="Use local Poppins TTF files and OFL.txt instead of downloading them.")
    args = parser.parse_args()
    chart = usage_chart(pd.read_csv(args.csv_path))
    if args.font_dir:
        export_chart(chart, args.font_dir)
    else:
        with TemporaryDirectory() as directory:
            font_dir = Path(directory)
            for filename in [*(f"Poppins-{name}.ttf" for name in FONT_WEIGHTS), "OFL.txt"]:
                urlretrieve(f"{FONT_SOURCE}/{filename}", font_dir / filename)
            export_chart(chart, font_dir)
