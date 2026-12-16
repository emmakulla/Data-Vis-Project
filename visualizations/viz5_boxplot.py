# %%
import pandas as pd
import numpy as np
import altair as alt

# %%
df = pd.read_csv("~/desktop/AI Survey.csv")
df.head()

# %%
for i, col in enumerate(df.columns):
    print(i, col)

# %%
plot6_df = df.iloc[:, [6, 17, 8]].copy()

plot6_df.columns = [
    'Weekly_Hours',
    'Attitude',
    'Reliance',
]

plot6_df.head()

# %%
plot6_df['Weekly_Hours'] = plot6_df['Weekly_Hours'].str.strip()

plot6_df['Attitude'] = pd.to_numeric(
    plot6_df['Attitude'], errors='coerce'
)

plot6_df['Reliance'] = pd.to_numeric(
    plot6_df['Reliance'], errors='coerce'
)

plot6_df = plot6_df.dropna(
    subset=['Weekly_Hours', 'Attitude']
)

plot6_df.shape

# %%
plot6_df['Weekly_Hours'].value_counts()

# %%
plot6_df.groupby('Weekly_Hours')['Attitude'].describe()

# %%
boxplot = alt.Chart(plot6_df).mark_boxplot(
    size=45,
    extent=1.5
).encode(
    x=alt.X(
        'Weekly_Hours:O',
        title='Weekly AI Usage (Hours)',
        axis=alt.Axis(labelAngle=0)
    ),
    y=alt.Y(
        'Attitude:Q',
        title='Overall Attitude Toward AI (1–10)',
        scale=alt.Scale(domain=[1, 10]),
        axis=alt.Axis(values=list(range(1, 11)))
    )
).properties(
    title='AI Attitude Across Weekly AI Usage Groups',
    width=650,
    height=400
)

boxplot

# %%
hours_order = ['0-10', '10-20', '20-30', '30-40', '40+']

# Create box plot
boxplot = alt.Chart(plot6_df).mark_boxplot(
    size=50,
    extent=1.5,
    box=alt.MarkConfig(
        color='#8074AD',
        stroke='#54278F',
        strokeWidth=1
    ),
    median=alt.MarkConfig(
        color='white',
        strokeWidth=2.5
    ),
    rule=alt.MarkConfig(
        color='#514365',
        strokeWidth=1.2
    ),
    outliers=alt.MarkConfig(
        color='#54278F',
        size=35,
        opacity=0.8
    )
).encode(
    x=alt.X(
        'Weekly_Hours:O',
        title='Weekly AI Usage (Hours)',
        sort=hours_order,
        axis=alt.Axis(labelAngle=0)
    ),
    y=alt.Y(
        'Attitude:Q',
        title='Overall Attitude Toward AI (1–10)',
        scale=alt.Scale(domain=[1, 10], nice=False),
        axis=alt.Axis(
            values=list(range(1, 11)),
            format='d',
            labelOverlap=False,
            grid=True,
            gridColor='#E5E1ED',
            gridOpacity=0.8
        )
    )
)

# Add hover tooltip
hover = alt.Chart(plot6_df).transform_aggregate(
    n='valid(Attitude)',
    median='median(Attitude)',
    q1='q1(Attitude)',
    q3='q3(Attitude)',
    groupby=['Weekly_Hours']
).mark_bar(
    opacity=0,
    size=50
).encode(
    x=alt.X(
        'Weekly_Hours:O',
        title='Weekly AI Usage (Hours)',
        sort=hours_order,
        axis=alt.Axis(labelAngle=0)
    ),
    y=alt.Y(
        'q1:Q',
        title='Overall Attitude Toward AI (1–10)',
        scale=alt.Scale(domain=[1, 10], nice=False),
        axis=alt.Axis(
            values=list(range(1, 11)),
            format='d',
            labelOverlap=False,
            grid=True,
            gridColor='#E5E1ED',
            gridOpacity=0.8
        )
    ),
    y2=alt.Y2('q3:Q'),
    tooltip=[
        alt.Tooltip(
            'Weekly_Hours:O',
            title='Weekly AI Usage (Hours)'
        ),
        alt.Tooltip(
            'n:Q',
            title='Number of Students',
            format='d'
        ),
        alt.Tooltip(
            'median:Q',
            title='Median Attitude',
            format='.1f'
        ),
        alt.Tooltip(
            'q1:Q',
            title='Q1 (25th Percentile)',
            format='.1f'
        ),
        alt.Tooltip(
            'q3:Q',
            title='Q3 (75th Percentile)',
            format='.1f'
        )
    ]
)

plot6 = alt.layer(
    boxplot,
    hover
).properties(
    title='AI Attitude Across Weekly AI Usage Groups',
    width=650,
    height=400,
    autosize=alt.AutoSizeParams(
        type='pad',
        contains='content'
    )
).configure_view(
    stroke=None
).configure_axis(
    labelFontSize=12,
    titleFontSize=13,
    titlePadding=12
).configure_title(
    fontSize=16,
    anchor='middle',
    offset=15
)

plot6

# %%
plot6.save('Attitude_and_Weekly_Usage.html')

# %%
import os
print(os.path.abspath('Attitude_and_Weekly_Usage.html'))

# %%



