import json
from pathlib import Path
import lightgbm as lgb
import pandas as pd
import streamlit as st

HERE = Path(__file__).parent
st.set_page_config(page_title="كشف الاحتيال المالي", page_icon="💳", layout="centered")
st.markdown("""<style>
.stMain, .stMarkdown, .stAlert, label {direction: rtl; text-align: right;}
[data-testid="stMetric"] {direction: rtl; text-align: right;}
.stMain h1, .stMain li, .stMain ul {direction: rtl; text-align: right !important;}
[data-testid="stHeading"], [data-testid="stHeading"] * {text-align: right !important;}
</style>""", unsafe_allow_html=True)


@st.cache_resource
def load():
    meta = json.loads((HERE / "meta.json").read_text(encoding="utf-8"))
    # model_str avoids problems with Arabic letters in Windows folder names
    model = lgb.Booster(model_str=(HERE / "model.txt").read_text(encoding="utf-8"))
    return meta, model, pd.read_parquet(HERE / "samples.parquet")


meta, model, samples = load()
AR = {
    "TransactionAmt": "المبلغ", "ProductCD": "نوع المنتج", "card4": "شركة البطاقة",
    "card6": "نوع البطاقة", "P_emaildomain": "بريد المشتري", "DeviceType": "نوع الجهاز",
    "hour": "الساعة", "tx_1h": "عمليات سابقة بآخر ساعة",
    "tx_24h": "عمليات سابقة بآخر 24 ساعة", "avg_before": "متوسط المبلغ السابق",
    "amt_ratio": "المبلغ مقارنة بالمتوسط",
}


def encode(row):
    out = {}
    for f in meta["features"]:
        if f in meta["categories"]:
            cats = meta["categories"][f]
            out[f] = cats.index(row[f]) if row[f] in cats else cats.index("other")
        else:
            out[f] = float(row[f])
    return pd.DataFrame([out])[meta["features"]]


def show(row):
    x = encode(row)
    p = float(model.predict(x)[0])
    t = meta["threshold"]
    if p >= t:
        st.error(f"🚨 عملية مشبوهة: احتمال الاحتيال {p:.1%}")
    else:
        st.success(f"✅ عملية عادية: احتمال الاحتيال {p:.1%}")
    st.caption(f"النظام بيعطي إنذار إذا الاحتمال {t:.1%} أو أكثر.")
    contrib = model.predict(x, pred_contrib=True)[0][:-1]
    top = sorted(zip(meta["features"], contrib), key=lambda a: -abs(a[1]))[:4]
    st.markdown("**أهم العوامل بالقرار:**")
    for f, c in top:
        st.markdown(f"- {AR[f]}: {'رفع الخطر ⬆️' if c > 0 else 'خفّض الخطر ⬇️'}")
    return p >= t


st.title("💳 نظام كشف الاحتيال المالي")
manual, rand, perf = st.tabs(["إدخال عملية", "عملية من بيانات الاختبار", "أداء المودل"])

with manual:
    c1, c2 = st.columns(2)
    c = meta["categories"]
    row = {}
    row["TransactionAmt"] = c1.number_input("المبلغ (دولار)", 0.5, 30000.0, 100.0)
    row["ProductCD"] = c2.selectbox("نوع المنتج (رمز)", [v for v in c["ProductCD"] if v != "other"])
    row["card4"] = c1.selectbox("شركة البطاقة", c["card4"])
    row["card6"] = c2.selectbox("نوع البطاقة", c["card6"])
    row["P_emaildomain"] = c1.selectbox("بريد المشتري", c["P_emaildomain"])
    row["DeviceType"] = c2.selectbox("نوع الجهاز", c["DeviceType"])
    row["hour"] = c1.slider("ساعة العملية", 0, 23, 14)
    row["avg_before"] = c2.number_input("متوسط مبلغ العمليات السابقة", 0.5, 30000.0, 100.0)
    row["tx_1h"] = c1.number_input("عمليات سابقة بآخر ساعة", 0, 5000, 0)
    row["tx_24h"] = c2.number_input("عمليات سابقة بآخر 24 ساعة", 0, 50000, 5)
    row["amt_ratio"] = row["TransactionAmt"] / row["avg_before"]
    if row["tx_24h"] < row["tx_1h"]:
        st.warning("عمليات آخر 24 ساعة لازم تكون أكثر من أو تساوي عمليات آخر ساعة.")
    elif st.button("افحص العملية", type="primary"):
        show(row)

with rand:
    st.write("عمليات حقيقية ما شافها المودل وقت التدريب.")
    kind = st.radio("اختار من", ["كل العمليات", "عمليات الاحتيال بس"], horizontal=True)
    if st.button("اسحب عملية عشوائية", type="primary"):
        pool = samples if kind == "كل العمليات" else samples[samples["isFraud"] == 1]
        r = pool.sample(1).iloc[0].to_dict()
        st.table(pd.DataFrame({"القيمة": {AR[f]: (f"{r[f]:.2f}" if isinstance(r[f], float) else str(r[f]))
                                          for f in meta["features"]}}))
        flagged = show(r)
        st.info("الإجابة الحقيقية: " + ("احتيال" if r["isFraud"] else "عملية عادية"))
        st.write("المودل جاوب صح ✔️" if flagged == bool(r["isFraud"]) else "المودل أخطأ بهاي العملية ❌")

with perf:
    m = meta["metrics"]
    a, b, d = st.columns(3)
    a.metric("Precision", f"{m['precision']:.1%}")
    b.metric("Recall", f"{m['recall']:.1%}")
    d.metric("PR-AUC", f"{m['pr_auc']:.3f}")
    st.write(f"نسبة الاحتيال ببيانات الاختبار: {m['fraud_rate']:.2%} (هاي قيمة PR-AUC لمودل عشوائي).")
    st.write(f"من {m['n_fraud']:,} عملية احتيال، المودل كشف {m['tp']:,} وفاته {m['fn']:,}. "
             f"والإنذارات الكاذبة: {m['fp']:,}.")
