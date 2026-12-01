import pandas as pd
import altair as alt
from pathlib import Path
folder = Path(__file__).resolve().parent
data = pd.read_csv(folder / 'heatmap_data.csv')
years = ['All'] + data.Year.unique().tolist()
hours = ['0-10','10-20','20-30','30-40','40+']
selected = alt.param(name='SelectedYear', value='All', bind=alt.binding_select(options=years, name='Academic year: '))
base = alt.Chart(data).transform_filter((selected == 'All') | (alt.datum.Year == selected)).transform_aggregate(Count='sum(Students)', groupby=['Hours','Attitude']).encode(x=alt.X('Attitude:O',title='Current AI attitude (1 = negative, 10 = positive)',sort=list(range(1,11)),axis=alt.Axis(labelAngle=0)),y=alt.Y('Hours:O',title='Weekly AI usage (hours)',sort=hours))
maximum = int(data.groupby(['Hours','Attitude']).Students.sum().max())
cells = base.mark_rect(stroke='white',strokeWidth=2).encode(color=alt.Color('Count:Q',title='Students',scale=alt.Scale(domain=[0,maximum],range=['#f4effb','#59429b'])),tooltip=['Attitude:O','Hours:O','Count:Q'])
labels = base.mark_text(fontSize=13).encode(text='Count:Q',color=alt.condition(alt.datum.Count >= maximum/2,alt.value('white'),alt.value('#30234d')))
chart = (cells+labels).add_params(selected).properties(width=520,height=260,title='AI attitude and weekly usage').configure_view(stroke=None)
chart.save(str(folder / 'heatmap.html'))
