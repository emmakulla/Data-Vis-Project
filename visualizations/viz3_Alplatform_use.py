# %%
import pandas as pd
import numpy as np
import altair as alt

# %%
df = pd.read_csv("~/desktop/AI Survey.csv")
df.head()

# %%
plot5_df = df.iloc[:, [5, 7]].copy()

plot5_df.columns = [
    'AI_Platform',
    'Purpose',
]

plot5_df.head()

# %%
plot5_df['AI_Platform'].unique()

# %%
plot5_df['Purpose'].unique()

# %%
# Data Cleaning
plot5_df['Purpose'] = (
    plot5_df['Purpose']
    .str.replace(r'\([^)]*\)', '', regex=True)
    .str.strip()
)

plot5_df['Purpose'].unique()

# %%
plot5_df['Student_ID'] = range(len(plot5_df))

plot5_df.head()

# %%
plot5_df['AI_Platform'] = (
    plot5_df['AI_Platform'].str.split(',')
)

plot5_df['Purpose'] = (
    plot5_df['Purpose'].str.split(',')
)

plot5_df.head()

# %%
plot5_long = plot5_df.explode('AI_Platform').explode('Purpose')

plot5_long['AI_Platform'] = plot5_long['AI_Platform'].str.strip()
plot5_long['Purpose'] = plot5_long['Purpose'].str.strip()

plot5_long.head(10)

# %%
plot5_counts = (
    plot5_long.groupby(['AI_Platform', 'Purpose'])['Student_ID']
    .nunique()
    .reset_index(name='Count')
)

plot5_counts.head(10)

# %%
plot5_long = plot5_long[
    ~(
        (
            (plot5_long['AI_Platform'] == 'I do not use AI tools') &
            (plot5_long['Purpose'] != 'I do not use AI')
        ) |
        (
            (plot5_long['AI_Platform'] != 'I do not use AI tools') &
            (plot5_long['Purpose'] == 'I do not use AI')
        )
    )
].copy()

# %%
plot5_counts = (
    plot5_long.groupby(['AI_Platform', 'Purpose'])['Student_ID']
    .nunique()
    .reset_index(name='Count')
)

plot5_counts

# %%
platforms = [
    'ChatGPT',
    'Claude',
    'Gemini',
    'Microsoft Copilot',
    'DeepSeek'
]

purposes = [
    'Academic work',
    'Career-related tasks',
    'Creative projects',
    'Entertainment',
    'Personal tasks & Everyday Problem-Solving'
]

colors = [
    '#54278F',
    '#8074AD',
    '#B19CD9',
    '#D8B4E2',
    '#C77DBB'
]

# Remove non-AI users
plot5_data = plot5_counts[
    (plot5_counts['AI_Platform'].isin(platforms)) &
    (plot5_counts['Purpose'].isin(purposes))
].copy()

# Calculate the percentage of reported purposes
plot5_data['Percentage'] = (
    plot5_data['Count'] /
    plot5_data.groupby('AI_Platform')['Count'].transform('sum')
)

# Set the stacking order
plot5_data['Purpose_Order'] = plot5_data['Purpose'].map(
    {purpose: i for i, purpose in enumerate(purposes)}
)

plot5 = alt.Chart(plot5_data).mark_bar(
    stroke='white',
    strokeWidth=0.8
).encode(
    x=alt.X(
        'Percentage:Q',
        stack='zero',
        title='Percentage of Reported AI Usage Purposes',
        axis=alt.Axis(format='%'),
        scale=alt.Scale(domain=[0, 1])
    ),
    y=alt.Y(
        'AI_Platform:N',
        title='AI Platform',
        sort=platforms
    ),
    color=alt.Color(
        'Purpose:N',
        title='Purpose of AI Use',
        scale=alt.Scale(
            domain=purposes,
            range=colors
        ),
        legend=alt.Legend(
            orient='bottom',
            columns=2,
            labelLimit=400
        )
    ),
    order=alt.Order(
        'Purpose_Order:Q',
        sort='ascending'
    ),
    tooltip=[
        alt.Tooltip(
            'AI_Platform:N',
            title='AI Platform'
        ),
        alt.Tooltip(
            'Purpose:N',
            title='Purpose'
        ),
        alt.Tooltip(
            'Count:Q',
            title='Number of Students'
        ),
        alt.Tooltip(
            'Percentage:Q',
            title='Percentage of Reported Purposes',
            format='.1%'
        )
    ]
).properties(
    title='Distribution of AI Usage Purposes by Platform',
    width=650,
    height=300
)

plot5

# %%
plot5.save('AIplatforms&use.html')

# %%
import os
print(os.path.abspath('AIplatforms&use.html'))

# %%



