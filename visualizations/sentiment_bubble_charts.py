    ]


def sentiment_chart(responses):
    counts = sentiment_counts(responses)
    packed = pd.DataFrame([
        record
        for _, period_counts in counts.groupby("period")
        for record in pack_bubbles(period_counts)
    ])
    packed["label"] = packed["sentiment"].str.capitalize()
    packed["score"] = packed["sentiment"].map(SENTIMENT_SCORES).fillna(0)
    packed["area"] = packed["radius"].pow(2) * 4
    width = int(2 * (packed["x"].abs() + packed["radius"]).max()) + 12
    height = int(2 * (packed["y"].abs() + packed["radius"]).max()) + 12
    period = alt.param(
        name="period",
        value="Today",
        bind=alt.binding_select(options=list(PERIOD_QUESTIONS), name="Time period "),
    )
    base = alt.Chart(packed).encode(
        x=alt.X("x:Q", scale=alt.Scale(domain=[-width / 2, width / 2], nice=False), axis=None),
        y=alt.Y("y:Q", scale=alt.Scale(domain=[-height / 2, height / 2], nice=False), axis=None),
        tooltip=[
            alt.Tooltip("label:N", title="Sentiment"),
            alt.Tooltip("mentions:Q", title="Mentions", format="d"),
            alt.Tooltip("period:N", title="Time period"),
        ],
    )
    bubbles = base.mark_circle(opacity=1).encode(
        size=alt.Size("area:Q", scale=None, legend=None),
        color=alt.Color(
            "score:Q", title="Sentiment tone",
            scale=alt.Scale(domain=[-2, -1, 0, 1, 2], range=SENTIMENT_COLORS),
            legend=alt.Legend(
                type="gradient", orient="top", direction="horizontal",
                gradientLength=300, values=[-2, 0, 2],
                labelExpr="datum.value < 0 ? 'Negative' : datum.value > 0 ? 'Positive' : 'Neutral / unclear'",
            ),
        ),
    )
    labels = base.mark_text(font=FONT, fontSize=11, fontWeight=600, dy=-8, color=INK).encode(
        text="label:N",
    )
    totals = base.mark_text(font=FONT, fontSize=11, dy=9, color=INK).encode(
        text=alt.Text("mentions:Q", format="d"),
    )
    chart = (
        alt.layer(bubbles, labels, totals)
        .add_params(period)
        .transform_filter(alt.datum.period == period)
        .properties(
            width=width, height=height,
            title=alt.Title(
                "How students feel about AI",
                subtitle="Larger bubbles mean more mentions. Words appear after two or more mentions.",
                anchor="start",
            ),
        )
    )
    return style_chart(chart)


def export_chart(bubbles, font_dir):
    import vl_convert

    vl_convert.register_font_directory(str(font_dir))
    font_faces = []
    for name, weight in FONT_WEIGHTS.items():
        font_bytes = (font_dir / f"Poppins-{name}.ttf").read_bytes()
        data = b64encode(font_bytes).decode("ascii")
        font_faces.append(
            f"@font-face {{ font-family: Poppins; font-weight: {weight}; "
            f"src: url(data:font/ttf;base64,{data}) format('truetype'); }}"
        )
    license_text = (font_dir / "OFL.txt").read_text(encoding="utf-8")
    extra_head = f"<!--\n{license_text}\n-->\n<style>{''.join(font_faces)}</style>\n{BUBBLE_PAGE_CSS}"

    bubble_path = Path("ai_sentiment_bubbles.html")
    bubbles.save(bubble_path, inline=True, embed_options={"actions": False, "renderer": "svg"})
    html = bubble_path.read_text(encoding="utf-8")
    head, closing_head, body = html.rpartition("\n</head>")
    embed = "vegaEmbed('#vis', spec, embedOpt)"
    before, _, after = body.rpartition(embed)
    font_loads = ", ".join(f"document.fonts.load('{weight} 15px Poppins')" for weight in FONT_WEIGHTS.values())
    body = f"{before}Promise.all([{font_loads}]).then(() => {embed}){after}"
    bubble_path.write_text(f"{head}{extra_head}{closing_head}{body}", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--font-dir", type=Path, help="Use local Poppins TTF files and OFL.txt instead of downloading them.")
    args = parser.parse_args()
    chart = sentiment_chart(pd.read_csv(args.csv_path))
    if args.font_dir:
        export_chart(chart, args.font_dir)
    else:
        with TemporaryDirectory() as directory:
            font_dir = Path(directory)
            for filename in [*(f"Poppins-{name}.ttf" for name in FONT_WEIGHTS), "OFL.txt"]:
                urlretrieve(f"{FONT_SOURCE}/{filename}", font_dir / filename)
            export_chart(chart, font_dir)
