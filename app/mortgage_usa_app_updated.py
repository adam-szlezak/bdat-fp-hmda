"""Mortgage USA: Streamlit dashboard for the HMDA 2025 mortgage denial analysis.

Reads the CSV/JSON exports from Notebook 01 (data/processed) and Notebook 02
(results/modeling_2025_final). No database connection is needed to run it.

Run from the project root:
    streamlit run app/mortgage_usa_app_updated.py
"""

from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# Folder paths, built from this file's location so the app works from any directory
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'processed'
RESULTS = ROOT / 'results' / 'modeling_2025_final'

# Browser tab title/icon and a wide layout to give the charts more room
st.set_page_config(page_title='Mortgage USA', page_icon='🏛️', layout='wide')
# Custom CSS for the navy-and-white colour theme
st.markdown("""<style>
.stApp {background:#eff3f7;color:#142b43;}
[data-testid="stSidebar"] {background:#192b42;}
[data-testid="stSidebar"] * {color:#e3edf7 !important;}
[data-testid="stMetric"] {background:white;padding:18px;border-radius:12px;}
h1,h2,h3 {color:#142b43;}
</style>""", unsafe_allow_html=True)
# Sidebar navigation: each item in PAGES is one section of the dashboard
PAGES=['Overview','Geography','Denial Reasons','Financial Analysis','Demographics','Machine Learning','Model Insights','Methodology','Hypothetical Scenario']
st.sidebar.title('🏛️ Mortgage USA')
st.sidebar.caption('Mortgage Lending Intelligence & Analytics')
page=st.sidebar.radio('WORKSPACE',PAGES)
st.sidebar.caption('HMDA • 2025 • United States')

# Page heading (the first page gets a longer title)
st.title(page if page!='Overview' else 'National Overview')

# --- Helper functions ---

# Load a CSV as text and cache it. "stamp" is the file's modified time,
# so the cache refreshes automatically when an export is updated.
@st.cache_data
def csv(path, stamp):
    return pd.read_csv(path, dtype=str, keep_default_na=False)

# Read one export file, or show a warning and return an empty table if it is missing
def read(folder,name):
    p=folder/name
    if not p.exists():
        st.warning(f'Missing export: {name}'); return pd.DataFrame()
    return csv(str(p),p.stat().st_mtime_ns).copy()

# Convert the listed columns from text to numbers (bad values become NaN)
def numeric(df,cols):
    for c in cols:
        if c in df: df[c]=pd.to_numeric(df[c],errors='coerce')
    return df

# Apply the same clean styling to every chart, then draw it full width
def chart(fig):
    fig.update_layout(template='plotly_white',margin=dict(l=15,r=15,t=45,b=20),paper_bgcolor='white')
    st.plotly_chart(fig,use_container_width=True)

# Load a "denial_by_<dimension>.csv" file with its count and rate columns as numbers
def group(dim):
    return numeric(read(DATA,f'denial_by_{dim}.csv'),['applications','denied','denial_rate_pct'])

# Dropdown that lets the user show all categories, the top 10 or the bottom 10
def ranked(d, metric, key):
    options=['All','Top 10','Bottom 10']
    mode=st.selectbox('Show categories',options,key=key)
    d=d.sort_values(metric,ascending=(mode=='Bottom 10'))
    return d if mode=='All' else d.head(10)

# Standard breakdown view for one dimension: ranked bar chart plus the full table
def breakdown(dim):
    d=group(dim)
    if d.empty:return
    key=d.columns[0]
    # Drop small groups (under 100 applications) so their rates are not misleading
    d=d[d.applications>=100].sort_values('applications',ascending=False)
    shown=ranked(d,'denial_rate_pct',f'rank_{dim}')
    fig=px.bar(shown,x='denial_rate_pct',y=key,orientation='h',custom_data=['applications','denied'],color_discrete_sequence=['#397e91'],labels={'denial_rate_pct':'Denial rate (%)',key:dim.replace('_',' ').title()})
    # Hover text showing the rate and the counts behind it
    fig.update_traces(hovertemplate='%{y}<br>Denial rate: %{x:.2f}%<br>Eligible applications: %{customdata[0]:,.0f}<br>Denied applications: %{customdata[1]:,.0f}<extra></extra>')
    # Keep the bars in the same order as the table
    fig.update_yaxes(categoryorder='array',categoryarray=shown[key].tolist(),autorange='reversed',dtick=1)
    if len(shown)>60:
        st.caption('Large category list: use Top 10 or Bottom 10 for a compact view.')
    # Grow the chart height with the number of bars, within limits
    fig.update_layout(height=max(350,min(1800,100+24*len(shown))))
    chart(fig)
    st.dataframe(d,use_container_width=True,hide_index=True)
    st.caption('Ranked by denial rate; groups with fewer than 100 eligible records excluded. Codes follow HMDA definitions.')


# --- Pages ---

# Overview: headline numbers, outcome split and denial rate by state
if page=='Overview':
    p=DATA/'summary.json'
    if not p.exists(): st.error('Copy Notebook 01 exports to data/processed.'); st.stop()
    s=json.loads(p.read_text())
    st.caption('Understanding mortgage lending outcomes across the United States')
    # Four headline metric cards
    for col,(label,val) in zip(st.columns(4), [('Total records',f"{s['records']:,}"),('Eligible applications',f"{s['eligible']:,}"),('Denied applications',f"{s['denied']:,}"),('National denial rate',f"{s['denial_rate_pct']:.2f}%")]): col.metric(label,val)
    # Donut chart of denied vs. not denied
    chart(px.pie(names=['Non-denied','Denied'],values=[s['eligible']-s['denied'],s['denied']],hole=.65,title='Eligible mortgage outcomes',color_discrete_sequence=['#397e91','#d1a052']))
    breakdown('source_state')
# Geography: state map plus state and county breakdowns
elif page=='Geography':
    d=group('source_state')
    if not d.empty:
        # Choropleth map shaded by denial rate (darker = higher)
        fig=px.choropleth(d,locations='source_state',locationmode='USA-states',scope='usa',color='denial_rate_pct',custom_data=['applications','denied','denial_rate_pct'],color_continuous_scale='Blues',labels={'denial_rate_pct':'Denial rate (%)'},title='Mortgage denial rates by state')
        fig.update_traces(hovertemplate='<b>State: %{location}</b><br>Eligible applications: %{customdata[0]:,.0f}<br>Denied applications: %{customdata[1]:,.0f}<br>Denial rate: %{customdata[2]:.2f}%<extra></extra>')
        fig.update_layout(coloraxis_colorbar=dict(title='Denial rate (%)',ticksuffix='%'))
        chart(fig)
        st.caption('Map legend: lighter blue indicates lower historical denial rates; darker blue indicates higher rates. Rates use eligible applications as the denominator.')
    breakdown('source_state')
    st.subheader('County analysis'); breakdown('county_code')
# Denial Reasons: what lenders reported when they denied an application
elif page=='Denial Reasons':
    d=numeric(read(DATA,'denial_reasons.csv'),['applications','pct_of_denied'])
    if not d.empty: chart(px.bar(ranked(d,'pct_of_denied','reason_rank').sort_values('pct_of_denied'),x='pct_of_denied',y='reason',orientation='h',hover_data=['applications'],color_discrete_sequence=['#397e91'],labels={'pct_of_denied':'Share of denied applications (%)','reason':'Denial reason','applications':'Applications'}))
    st.caption('Multiple reasons may be reported per denied application; percentages need not sum to 100%.')
    # Heatmap of which reasons tend to be reported together
    d=read(DATA,'reason_cooccurrence.csv')
    if not d.empty:
        z=d.set_index(d.columns[0]).apply(pd.to_numeric,errors='coerce'); chart(px.imshow(z,aspect='auto',color_continuous_scale='Blues',title='Reason co-occurrence counts'))
    # Reason table broken down by a chosen characteristic
    dim=st.selectbox('Reason breakdown',['source_state','derived_race','derived_ethnicity','income_bracket','debt_to_income_ratio'])
    d=read(DATA,f'reasons_by_{dim}.csv')
    if not d.empty: st.dataframe(d,use_container_width=True)
# Financial Analysis and Demographics share one layout, only the dimensions differ
elif page in ['Financial Analysis','Demographics']:
    dims=['income_bracket','debt_to_income_ratio','loan_amount_band','ltv_band','loan_type','loan_purpose','occupancy_type','lien_status'] if page=='Financial Analysis' else ['derived_race','derived_ethnicity','derived_sex','applicant_age']
    breakdown(st.selectbox('Dimension',dims))
    st.caption('Unadjusted historical associations, not causal effects or lending recommendations.')
# Machine Learning: compare the trained models on validation data
elif page=='Machine Learning':
    d=numeric(read(RESULTS,'model_comparison.csv'),['roc_auc','accuracy','precision','recall','f1','brier','average_precision'])
    if not d.empty:
        st.dataframe(d,hide_index=True,use_container_width=True)
        shown=ranked(d,'roc_auc','ml_rank')
        chart(px.bar(shown,x='model',y=['roc_auc','f1','recall'],barmode='group',labels={'model':'Model','value':'Score','variable':'Metric'}))
        # Pick out the model with the best ROC-AUC for the written summary
        leader=d.loc[d.roc_auc.idxmax()]
        st.markdown(f"**Interpretation:** {leader['model']} has the highest validation ROC-AUC ({leader['roc_auc']:.4f}). ROC-AUC measures discrimination, recall measures the share of actual denials detected, and F1 balances precision and recall. Higher is better for these metrics.")
    # ROC and precision-recall curves for every model
    for file,x,y,title in [('roc_curves.csv','fpr','tpr','Validation ROC'),('precision_recall_curves.csv','recall','precision','Validation precision–recall')]:
        d=numeric(read(RESULTS,file),[x,y]);
        if not d.empty:
            chart(px.line(d,x=x,y=y,color='model',title=title))
            st.markdown('**Interpretation:** '+('ROC curves closer to the upper-left corner indicate better discrimination across thresholds.' if x=='fpr' else 'Precision–recall curves show the trade-off between detecting denials and avoiding false alarms. Higher curves are generally preferable for this minority class.'))
    # How F1, recall and precision change as the decision threshold moves
    d=numeric(read(RESULTS,'threshold_analysis.csv'),['threshold','f1','recall','precision'])
    if not d.empty:
        m=st.selectbox('Threshold analysis model',d.model.unique()); chart(px.line(d[d.model==m].sort_values('threshold'),x='threshold',y=['f1','recall','precision']))
    st.markdown('**Threshold interpretation:** Lower thresholds generally increase recall at the cost of precision. F1 helps identify a balance on validation data.')
    st.caption('Model selection and threshold optimization use validation data. Numerical credit scores are not available in public HMDA data; reported denial reasons are excluded from prediction to avoid leakage.')
# Model Insights: detailed results for the final model
elif page=='Model Insights':
    for file in ['final_model_metrics.csv','feature_importance.csv','confusion_matrix.csv','calibration.csv','subgroup_metrics.csv']:
        st.subheader(file.removesuffix('.csv').replace('_',' ').title()); d=read(RESULTS,file)
        if d.empty: continue
        # Feature importance: how much ROC-AUC drops when each feature is shuffled
        if file=='feature_importance.csv':
            d=numeric(d,['importance'])
            shown=ranked(d,'importance','importance_rank')
            chart(px.bar(shown.sort_values('importance'),x='importance',y='variable',orientation='h',labels={'importance':'Decrease in ROC-AUC','variable':'Feature'}))
        # Calibration: predicted probability vs. what actually happened
        if file=='calibration.csv': chart(px.line(numeric(d,['mean_predicted_probability','observed_denial_fraction']),x='mean_predicted_probability',y='observed_denial_fraction',markers=True))
        st.dataframe(d,hide_index=True,use_container_width=True)
        # A short plain-language note under each table
        notes={'final_model_metrics.csv':'Compare validation and reused-test results at each threshold. The reused test is supplementary, not a fresh independent holdout.', 'feature_importance.csv':'A larger decrease in ROC-AUC after shuffling a feature indicates greater reliance on that feature. This is not a causal effect or individual denial reason.', 'confusion_matrix.csv':'True positives are correctly detected denials; false negatives are missed denials. False positives are non-denied applications classified as denied.', 'calibration.csv':'Predicted probabilities close to observed fractions indicate better calibration. Deviations indicate over- or underestimation.', 'subgroup_metrics.csv':'Compare recall and false-positive rates across groups, considering group sizes. Differences alone do not establish discrimination or fairness.'}
        st.markdown('**Interpretation:** '+notes[file])
    st.caption('Subgroup metrics are descriptive audits, not proof of fairness.')
# Methodology: data scope, pipeline and known limitations
elif page=='Methodology':
    st.markdown('**Architecture:** PostgreSQL → Notebook 01 national aggregates → Notebook 02 modeling → CSV/JSON artifacts → Streamlit. Power BI is a separate reporting deliverable.')
    st.markdown('**Scope:** 2025 HMDA; eligible outcomes 1, 2 and 3; denial is outcome 3. Non-denial includes approved but not accepted. Modeling uses a 200,000-record block-based sample. No causal or individual eligibility conclusions. Marginal exports do not support joint filtering.')
    st.markdown('**Credit score limitation:** Public HMDA data does not provide numerical credit scores. Credit history is a reported denial reason, not a predecision model feature.')
    for file in ['sample_quality.csv','sample_associations.csv']:
        st.subheader(file); st.dataframe(read(DATA,file),use_container_width=True)
# Hypothetical Scenario: compare the historical denial rates of two groups side by side.
# This is educational only. It does not predict whether a person would be approved.
else:
    st.info('Educational hypothetical scenario: compare historical group rates, not personal eligibility or approval predictions. No personal information is requested or saved.')
    dim=st.selectbox('Scenario characteristic',['income_bracket','debt_to_income_ratio','ltv_band','loan_amount_band','loan_type','loan_purpose'])
    d=group(dim)
    if not d.empty:
        # Keep groups with at least 100 applications and index them by category name
        d=d[d.applications>=100].set_index(d.columns[0]); choices=list(d.index)
        if not choices: st.stop()
        # Two columns, one scenario per column, each with a gauge and the counts behind it
        a,b=st.columns(2)
        for i,col in enumerate([a,b]):
            with col:
                choice=st.selectbox(f'Hypothetical scenario {i+1}',choices,index=min(i,len(choices)-1),key=f'scenario{i}')
                r=d.loc[choice]; rate=float(r.denial_rate_pct)
                chart(go.Figure(go.Indicator(mode='gauge+number',value=rate,number={'suffix':'%'},title={'text':'Historical group denial rate'},gauge={'axis':{'range':[0,100]},'bar':{'color':'#397e91'}})))
                st.metric('Historical eligible records',f'{int(r.applications):,}')
                st.metric('Historical denied records',f'{int(r.denied):,}')
        st.caption('Each gauge describes a single historical group. Differences are unadjusted and do not estimate the effect of changing a personal financial characteristic.')
        # National denial reasons shown for context only
        st.subheader('Historical reported denial reasons')
        reasons=numeric(read(DATA,'denial_reasons.csv'),['pct_of_denied'])
        if not reasons.empty: chart(px.bar(ranked(reasons,'pct_of_denied','scenario_reason_rank').sort_values('pct_of_denied'),x='pct_of_denied',y='reason',orientation='h'))
        st.caption('National reasons are not explanations for either hypothetical profile.')
