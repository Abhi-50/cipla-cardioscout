import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Cipla CardioScout", page_icon="🎯", layout="wide")

st.markdown("""
<style>
.stApp{background:#f4f8fc}
.hero{background:linear-gradient(135deg,#003f7d,#0872c9);color:white;padding:24px 30px;border-radius:0 0 14px 14px}
.hero h1{margin:0;font-size:28px}.hero p{margin:6px 0 0;opacity:.88}
.kpi{background:#fbfdff;border:1px solid #dce6f0;border-radius:11px;padding:14px}
.kpi b{font-size:24px;color:#122033}.kpi span{display:block;color:#65758b;font-size:11px}
.insight{background:#fff8e9;border:1px solid #f0d69b;padding:12px;border-radius:9px;font-size:12px;color:#70500e}
</style>
""", unsafe_allow_html=True)

st.markdown("""<div class="hero"><h1>Cipla CardioScout</h1>
<p>AI-enabled opportunity prioritization prototype • Cardiac market • 3–5 year horizon</p></div>""", unsafe_allow_html=True)

DEMO = pd.DataFrame([
["Hypertension FDCs (ARB + CCB)",92,14,8,62,91,88],
["Heart failure / ARNI",54,22,2,48,96,76],
["SGLT2-led cardio-renal combinations",63,25,4,55,98,81],
["Lipid-lowering combinations",77,12,5,72,87,78],
["Beta-blocker / chronic HF",61,7,13,70,69,92],
], columns=["Opportunity","Market","Growth","CiplaShare","Competition","Future","StrategicFit"])

def score_data(df,w):
    def norm(s):
        return pd.Series(50.0,index=s.index) if s.max()==s.min() else 100*(s-s.min())/(s.max()-s.min())
    mn=norm(df.Market); gn=norm(df.Growth); cn=norm(df.CiplaShare); comp=norm(df.Competition)
    attractiveness=.35*mn+.65*gn
    whitespace=100-comp
    rt=.55*cn+.45*df.StrategicFit
    total=sum(w) or 100
    score=w[0]/total*attractiveness+w[1]/total*df.Future+w[2]/total*whitespace+w[3]/total*rt
    o=df.copy(); o["Attractiveness"]=attractiveness;o["Whitespace"]=whitespace;o["RightToWin"]=rt;o["Score"]=score
    return o.sort_values("Score",ascending=False).reset_index(drop=True)

def load_csv(upload):
    if upload is None:return DEMO.copy()
    raw=pd.read_csv(upload)
    def find(keys):
        for c in raw.columns:
            if any(k in c.lower() for k in keys):return c
        return None
    name=find(["opportunity","segment","molecule","class"]) or raw.columns[0]
    market=find(["sales","market size","value","market"]); growth=find(["growth","cagr"])
    cipla=find(["cipla share","share"]); comp=find(["competition","compet"])
    future=find(["future","trend","potential"]); fit=find(["fit","strategic"])
    if not all([market,growth,cipla,comp]):
        st.error("CSV needs opportunity/name, market size, growth, Cipla share and competition columns.")
        return DEMO.copy()
    clean=lambda s:pd.to_numeric(s.astype(str).str.replace(r"[%₹,$]","",regex=True),errors="coerce")
    return pd.DataFrame({
        "Opportunity":raw[name].astype(str),"Market":clean(raw[market]),"Growth":clean(raw[growth]),
        "CiplaShare":clean(raw[cipla]),"Competition":clean(raw[comp]),
        "Future":clean(raw[future]) if future else 50,
        "StrategicFit":clean(raw[fit]) if fit else 50}).dropna(subset=["Market","Growth","CiplaShare","Competition"])

with st.sidebar:
    st.header("Agent controls")
    st.caption("Upload a CSV exported from the case spreadsheet. Demo values are illustrative and are NOT Cipla case data.")
    upload=st.file_uploader("Case CSV",type=["csv"])
    w1=st.number_input("Attractiveness",0,100,25); w2=st.number_input("Future potential",0,100,25)
    w3=st.number_input("Competitive whitespace",0,100,20); w4=st.number_input("Cipla right-to-win",0,100,30)
    run=st.button("Run prioritization",type="primary",use_container_width=True)
    st.markdown('<div class="insight"><b>Agent logic:</b> normalize market size, growth, Cipla share and competition; combine external trend signals and strategic fit; penalize high competition; surface trade-offs.</div>',unsafe_allow_html=True)

df=load_csv(upload)
if "result" not in st.session_state or run: st.session_state.result=score_data(df,[w1,w2,w3,w4])
out=st.session_state.result

cols=st.columns(4)
with cols[0]:st.markdown(f'<div class="kpi"><b>{len(out)}</b><span>opportunity spaces</span></div>',unsafe_allow_html=True)
with cols[1]:st.markdown(f'<div class="kpi"><b>{out.iloc[0].Score:.1f}</b><span>top score</span></div>',unsafe_allow_html=True)
with cols[2]:
    pri=int((out.Score>=max(70,out.iloc[1].Score if len(out)>1 else 70)).sum())
    st.markdown(f'<div class="kpi"><b>{pri}</b><span>recommended priorities</span></div>',unsafe_allow_html=True)
with cols[3]:
    gap=int(((out.Future>=85)&(out.CiplaShare<=5)).sum())
    st.markdown(f'<div class="kpi"><b>{gap}</b><span>underpenetrated spaces</span></div>',unsafe_allow_html=True)

st.subheader("Priority output")
st.caption("Replace demo values with the case dataset and cite every external-signal input before submission.")
show=out[["Opportunity","Market","Growth","CiplaShare","Competition","Future","RightToWin","Score"]].copy()
show.columns=["Opportunity","Market","Growth %","Cipla share %","Competition","Future","Right-to-win","Score"]
st.dataframe(show.style.format({"Market":"{:.0f}","Growth %":"{:.0f}%","Cipla share %":"{:.0f}%","Competition":"{:.0f}","Future":"{:.0f}","Right-to-win":"{:.0f}","Score":"{:.1f}"}),use_container_width=True,hide_index=True)

a=out.iloc[0]
left,right=st.columns(2)
with left:
    st.subheader("Why the winner?")
    st.write(f"**{a.Opportunity}** wins because it balances {a.Market:.0f} market attractiveness, {a.Growth:.0f}% growth, {a.Future:.0f}/100 future potential and a {a.RightToWin:.0f}/100 Cipla right-to-win. The agent does not automatically choose the fastest-growing market; it rewards sustainable fit.")
with right:
    st.subheader("Trade-off log")
    st.markdown("- **Size vs growth:** high-growth smaller spaces can outrank large slow spaces.\n- **Growth vs competition:** rapid growth is discounted when competitive crowding is high.\n- **Attractiveness vs right-to-win:** a large opportunity can remain a “build” rather than “prioritize” if Cipla's starting position is weak.\n- **Underpenetrated:** high future score + low Cipla share flags capability-building targets.")

st.caption("Prototype for case-competition demonstration. External-signal inputs should be refreshed with cited sources before submission.")
