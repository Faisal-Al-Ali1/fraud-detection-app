# كشف الاحتيال المالي — Fraud Detection App

تطبيق **Streamlit** محلي بيفحص عملية شراء بالبطاقة وبيحكي إذا كانت **عادية** أو **مشبوهة**، وبيعرض احتمال الاحتيال مع أهم العوامل اللي أثّرت على القرار.

المودل **LightGBM** مدرّب على بيانات **IEEE-CIS Fraud Detection** من Kaggle، وبيستخدم 11 معلومة مفهومة بس.

## الملفات

| الملف | شو فيه |
|---|---|
| `app.py` | التطبيق (Streamlit) |
| `model.txt` | المودل المدرّب (LightGBM) |
| `meta.json` | الإعدادات: الميزات، الفئات، حد الإنذار، النتائج |
| `samples.parquet` | 5,000 عملية حقيقية من بيانات الاختبار للتجربة |
| `requirements.txt` | المكتبات المطلوبة |
| `setup_first_time.bat` | تثبيت المكتبات وتشغيل التطبيق (أول مرة) |
| `run.bat` | تشغيل التطبيق (المرات الجاية) |

> لا تعدّل `model.txt` و `meta.json` و `samples.parquet`.

## التشغيل على ويندوز

1. نزّل Python 3.14 من <https://www.python.org/downloads/windows> واختار **Windows installer (64-bit)**.
2. فعّل **Add python.exe to PATH** واضغط **Install Now**.
3. افتح `setup_first_time.bat` (أول مرة بس)، وبعدها افتح `run.bat`.
4. المتصفح بيفتح على `http://localhost:8501`.

### التشغيل اليدوي (أي نظام)

```bash
pip install -r requirements.txt
streamlit run app.py
```

## العملية الجاهزة للتجربة

لازم تطلع **52.4% عملية مشبوهة**:

| الخانة | القيمة |
|---|---|
| المبلغ | 300 |
| نوع المنتج | W |
| شركة البطاقة | discover |
| نوع البطاقة | debit |
| بريد المشتري | gmail.com |
| نوع الجهاز | mobile |
| الساعة | 7 |
| متوسط المبلغ السابق | 100 |
| عمليات بآخر ساعة | 0 |
| عمليات بآخر 24 ساعة | 5 |

## نتائج المودل

الاختبار على 88,581 عملية ما شافها المودل وقت التدريب، منها 3,083 احتيال. حد الإنذار **2.9%**.

| المقياس | النتيجة |
|---|---|
| Recall | 70.0% (كشف 2,159 وفاته 924) |
| Precision | 8.5% |
| الإنذارات الكاذبة | 23,336 |
| PR-AUC | 0.176 (مقابل 0.035 للتخمين العشوائي) |
| الخسارة بدون مودل | 469,609 دولار |
| الخسارة مع المودل | 264,478 دولار (أقل بـ 44%) |

## النشر على Streamlit Community Cloud (اختياري)

التطبيق بيشتغل محلياً بدون نت. إذا بدك رابط أونلاين:

1. خلّي المستودع **Public** من Settings → Danger Zone → Change visibility.
2. افتح <https://share.streamlit.io> وسجّل دخول بحساب GitHub.
3. **Create app** → Deploy a public app from GitHub → اختار المستودع و `app.py`.

## البيانات

بيانات المشروع من مسابقة [IEEE-CIS Fraud Detection](https://www.kaggle.com/c/ieee-fraud-detection) على Kaggle. ملف `samples.parquet` عيّنة صغيرة للتجربة المحلية بس.
