import pandas as pd, plotly.express as px, streamlit as st
st.set_page_config(page_title='Zippto Night Owl', layout='wide')

@st.cache_data
def load():
    o = pd.read_parquet('data/orders_margin.parquet')
    o['band'] = pd.cut(o.hr, [-1,3,9,15,21,23], labels=['00-04 night','06-10','10-16','16-22','22-24']).astype(str)
    o['week'] = o.week.astype(str).str[:10]
    o['grp'] = o.grp.fillna('unassigned')
    return o

def kpis(d):
    n = d.groupby('customer_id').size()
    return {'orders': len(d), 'gmv': d.gmv.sum(), 'aov': d.gmv.mean(), 'margin_per_order': d.cm.mean(),
            'repeat_pct': 100*(n >= 2).mean() if len(n) else 0, 'on_time_pct': 100*d.on_time.mean()}

o = load()
st.title('Zippto Night Owl')
f = o
with st.sidebar:
    for label, col in [('City','city'), ('Hour band (IST)','band'), ('Week starting','week'), ('Experiment group','grp')]:
        sel = st.multiselect(label, sorted(o[col].unique()), help='Empty = all')
        if sel: f = f[f[col].isin(sel)]
    since = st.checkbox('Since night launch only (28 Sep)', value=True)
    if since: f = f[f.since_launch]
if f.empty:
    st.warning('No orders match these filters.'); st.stop()

k = kpis(f)
for c, (label, val) in zip(st.columns(6), [('Delivered orders', f"{k['orders']:,}"), ('GMV', f"₹{k['gmv']/1e5:,.1f} L"),
        ('AOV', f"₹{k['aov']:,.0f}"), ('Margin / order', f"₹{k['margin_per_order']:,.2f}"),
        ('Repeat rate', f"{k['repeat_pct']:.1f}%"), ('On-time', f"{k['on_time_pct']:.1f}%")]):
    c.metric(label, val)
st.caption('Margin is before refunds. Night store cost (₹2,300 per store-night) is shared over that store-night’s orders; filtered views carry their share. '
           'Repeat rate = customers with 2+ orders within the current filter. Night promise is 15 min, day is 10.')

metric = st.selectbox('Trend metric', list(k))
t = pd.DataFrame([{'week': w, 'daypart': p, **kpis(g)} for (w, p), g in f.groupby(['week','daypart'])])
st.plotly_chart(px.line(t, x='week', y=metric, color='daypart', markers=True), width='stretch')

if (f.daypart == 'night').any():
    st.subheader('Night orders per assigned user, by week')
    w = pd.read_csv('outputs/weekly_lift.csv')
    st.plotly_chart(px.line(w, x='start', y=['control','free'], markers=True), width='stretch')
    st.caption('All cities, all assigned users (not affected by filters).')

st.subheader('Drill down: city → store → week → orders')
city = st.selectbox('City', ['All'] + sorted(f.city.unique()))
level, d = 'city', f
if city != 'All':
    level, d = 'store_id', f[f.city == city]
    store = st.selectbox('Store', ['All'] + sorted(d.store_id.unique()))
    if store != 'All':
        level, d = 'week', d[d.store_id == store]
        week = st.selectbox('Week', ['All'] + sorted(d.week.unique()))
        if week != 'All':
            level, d = None, d[d.week == week]
if level:
    st.dataframe(pd.DataFrame([{level: key, **kpis(g)} for key, g in d.groupby(level)]).round(2), hide_index=True, width='stretch')
else:
    st.dataframe(d[['order_id','ts_ist','daypart','grp','gmv','net_revenue','rider_cost','packaging','store_cost','cm','delivered_minutes','promised_minutes']].round(2),
                 hide_index=True, width='stretch')
