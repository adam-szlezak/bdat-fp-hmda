from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'processed'
RESULTS = ROOT / 'results' / 'modeling_2025_final'
st.set_page_config(page_title='Mortgage USA', page_icon='🏛️', layout='wide')
st.markdown("""<style>
.stApp {background:#eff3f7;color:#142b43;}
[data-testid="stSidebar"] {background:#192b42;}
[data-testid="stSidebar"] * {color:#e3edf7 !important;}
[data-testid="stMetric"] {background:white;padding:18px;border-radius:12px;}
h1,h2,h3 {color:#142b43;}
</style>""", unsafe_allow_html=True)
PAGES=['Overview','Geography','Denial Reasons','Financial Analysis','Demographics','Machine Learning','Model Insights','Methodology','Hypothetical Scenario']
st.sidebar.title('🏛️ Mortgage USA')
st.sidebar.caption('Mortgage Lending Intelligence & Analytics')
page=st.sidebar.radio('WORKSPACE',PAGES)
st.sidebar.caption('HMDA • 2025 • United States')
st.title(page if page!='Overview' else 'National Overview')

@st.cache_data
def csv(path, stamp):
    return pd.read_csv(path, dtype=str, keep_default_na=False)

def read(folder,name):
    p=folder/name
    if not p.exists():
        st.warning(f'Missing export: {name}'); return pd.DataFrame()
    return csv(str(p),p.stat().st_mtime_ns).copy()

def numeric(df,cols):
    for c in cols:
        if c in df: df[c]=pd.to_numeric(df[c],errors='coerce')
    return df

def chart(fig):
    fig.update_layout(template='plotly_white',margin=dict(l=15,r=15,t=45,b=20),paper_bgcolor='white')
    st.plotly_chart(fig,use_container_width=True)

def group(dim):
    return numeric(read(DATA,f'denial_by_{dim}.csv'),['applications','denied','denial_rate_pct'])

def breakdown(dim):
    d=group(dim)
    if d.empty:return
    key=d.columns[0]
    d=d[d.applications>=100].sort_values('applications',ascending=False)
    chart(px.bar(d.head(30),x='denial_rate_pct',y=key,orientation='h',hover_data=['applications','denied'],color_discrete_sequence=['#397e91'],labels={'denial_rate_pct':'Denial rate (%)',key:'Category'}))
    st.dataframe(d,use_container_width=True,hide_index=True)
    st.caption('Chart: up to 30 largest groups with at least 100 eligible records. Codes follow HMDA definitions.')

if page=='Overview':
    p=DATA/'summary.json'
    if not p.exists(): st.error('Copy Notebook 01 exports to data/processed.'); st.stop()
    s=json.loads(p.read_text())
    st.caption('Understanding mortgage lending outcomes across the United States')
    for col,(label,val) in zip(st.columns(4), [('Total records',f"{s['records']:,}"),('Eligible applications',f"{s['eligible']:,}"),('Denied applications',f"{s['denied']:,}"),('National denial rate',f"{s['denial_rate_pct']:.2f}%")]): col.metric(label,val)
    chart(px.pie(names=['Non-denied','Denied'],values=[s['eligible']-s['denied'],s['denied']],hole=.65,title='Eligible mortgage outcomes',color_discrete_sequence=['#397e91','#d1a052']))
    breakdown('source_state')
elif page=='Geography':
    d=group('source_state')
    if not d.empty:
        chart(px.choropleth(d,locations='source_state',locationmode='USA-states',scope='usa',color='denial_rate_pct',hover_data=['applications','denied'],color_continuous_scale='Blues'))
    breakdown('source_state')
    st.subheader('County analysis'); breakdown('county_code')
elif page=='Denial Reasons':
    d=numeric(read(DATA,'denial_reasons.csv'),['applications','pct_of_denied'])
    if not d.empty: chart(px.bar(d.sort_values('pct_of_denied'),x='pct_of_denied',y='reason',orientation='h',hover_data=['applications'],color_discrete_sequence=['#397e91']))
    st.caption('Multiple reasons may be reported per denied application; percentages need not sum to 100%.')
    d=read(DATA,'reason_cooccurrence.csv')
    if not d.empty:
        z=d.set_index(d.columns[0]).apply(pd.to_numeric,errors='coerce'); chart(px.imshow(z,aspect='auto',color_continuous_scale='Blues',title='Reason co-occurrence counts'))
    dim=st.selectbox('Reason breakdown',['source_state','derived_race','derived_ethnicity','income_bracket','debt_to_income_ratio'])
    d=read(DATA,f'reasons_by_{dim}.csv')
    if not d.empty: st.dataframe(d,use_container_width=True)
elif page in ['Financial Analysis','Demographics']:
    dims=['income_bracket','debt_to_income_ratio','loan_amount_band','ltv_band','loan_type','loan_purpose','occupancy_type','lien_status'] if page=='Financial Analysis' else ['derived_race','derived_ethnicity','derived_sex','applicant_age']
    breakdown(st.selectbox('Dimension',dims))
    st.caption('Unadjusted historical associations, not causal effects or lending recommendations.')
elif page=='Machine Learning':
    d=numeric(read(RESULTS,'model_comparison.csv'),['roc_auc','accuracy','precision','recall','f1','brier','average_precision'])
    if not d.empty:
        st.dataframe(d,hide_index=True,use_container_width=True); chart(px.bar(d,x='model',y=['roc_auc','f1','recall'],barmode='group'))
    for file,x,y,title in [('roc_curves.csv','fpr','tpr','Validation ROC'),('precision_recall_curves.csv','recall','precision','Validation precision–recall')]:
        d=numeric(read(RESULTS,file),[x,y]);
        if not d.empty: chart(px.line(d,x=x,y=y,color='model',title=title))
    d=numeric(read(RESULTS,'threshold_analysis.csv'),['threshold','f1','recall','precision'])
    if not d.empty:
        m=st.selectbox('Threshold analysis model',d.model.unique()); chart(px.line(d[d.model==m].sort_values('threshold'),x='threshold',y=['f1','recall','precision']))
    st.caption('Model selection and threshold optimization use validation data.')
elif page=='Model Insights':
    for file in ['final_model_metrics.csv','feature_importance.csv','confusion_matrix.csv','calibration.csv','subgroup_metrics.csv']:
        st.subheader(file.removesuffix('.csv').replace('_',' ').title()); d=read(RESULTS,file)
        if d.empty: continue
        if file=='feature_importance.csv': chart(px.bar(numeric(d,['importance']).sort_values('importance'),x='importance',y='variable',orientation='h'))
        if file=='calibration.csv': chart(px.line(numeric(d,['mean_predicted_probability','observed_denial_fraction']),x='mean_predicted_probability',y='observed_denial_fraction',markers=True))
        st.dataframe(d,hide_index=True,use_container_width=True)
    st.caption('Subgroup metrics are descriptive audits, not proof of fairness.')
elif page=='Methodology':
    st.markdown('**Architecture:** PostgreSQL → Notebook 01 national aggregates → Notebook 02 modeling → CSV/JSON artifacts → Streamlit. Power BI is a separate reporting deliverable.')
    st.markdown('**Scope:** 2025 HMDA; eligible outcomes 1, 2 and 3; denial is outcome 3. Non-denial includes approved but not accepted. Modeling uses a 200,000-record block-based sample. No causal or individual eligibility conclusions. Marginal exports do not support joint filtering.')
    for file in ['sample_quality.csv','sample_associations.csv']:
        st.subheader(file); st.dataframe(read(DATA,file),use_container_width=True)
else:
    st.info('Educational hypothetical scenario: compare historical group rates, not personal eligibility or approval predictions. No personal information is requested or saved.')
    dim=st.selectbox('Scenario characteristic',['income_bracket','debt_to_income_ratio','ltv_band','loan_amount_band','loan_type','loan_purpose'])
    d=group(dim)
    if not d.empty:
        d=d[d.applications>=100].set_index(d.columns[0]); choices=list(d.index)
        if not choices: st.stop()
        a,b=st.columns(2)
        for i,col in enumerate([a,b]):
            with col:
                choice=st.selectbox(f'Hypothetical scenario {i+1}',choices,index=min(i,len(choices)-1),key=f'scenario{i}')
                r=d.loc[choice]; rate=float(r.denial_rate_pct)
                chart(go.Figure(go.Indicator(mode='gauge+number',value=rate,number={'suffix':'%'},title={'text':'Historical group denial rate'},gauge={'axis':{'range':[0,100]},'bar':{'color':'#397e91'}})))
                st.metric('Historical eligible records',f'{int(r.applications):,}')
                st.metric('Historical denied records',f'{int(r.denied):,}')
        st.caption('Each gauge describes a single historical group. Differences are unadjusted and do not estimate the effect of changing a personal financial characteristic.')
        st.subheader('Historical reported denial reasons')
        reasons=numeric(read(DATA,'denial_reasons.csv'),['pct_of_denied'])
        if not reasons.empty: chart(px.bar(reasons.sort_values('pct_of_denied'),x='pct_of_denied',y='reason',orientation='h'))
        st.caption('National reasons are not explanations for either hypothetical profile.')
