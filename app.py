from flask import Flask, jsonify, render_template, request
import pandas as pd
import numpy as np

from flask import send_file
import io

app = Flask(__name__)

df = None
df_clean = None


@app.route('/')
def home():
    return render_template('index.html')


# 📥 تحميل البيانات من الرابط الافتراضي
@app.route('/api/load')
def load_data():
    global df
    url = "https://raw.githubusercontent.com/jbrownlee/Datasets/master/pima-indians-diabetes.csv"
    cols = ["Pregnancies", "Glucose", "BloodPressure", "SkinThickness",
            "Insulin", "BMI", "DiabetesPedigreeFunction", "Age", "Outcome"]
    df = pd.read_csv(url, names=cols)
    rows, cols_count = df.shape
    first5 = df.head().to_html(classes='table table-sm table-bordered', index=False)
    last5 = df.tail().to_html(classes='table table-sm table-bordered', index=False)
    text = f"✅ تم التحميل بنجاح!\n📊 الأبعاد: {rows} صف × {cols_count} عمود"
    return jsonify({"text": text, "first5": first5, "last5": last5})


# 📥 تحميل البيانات من رابط مخصص
@app.route('/api/load-url', methods=['POST'])
def load_data_url():
    global df
    data = request.get_json()
    url = data.get('url')
    if not url:
        return jsonify({"error": "الرابط فارغ"})

    if 'drive.google.com' in url and '/view' in url:
        file_id = url.split('/d/')[1].split('/')[0]
        url = f"https://drive.google.com/uc?export=download&id={file_id}"

    try:
        for sep in [',', ';', '\t']:
            for enc in ['utf-8', 'utf-8-sig', 'latin1']:
                try:
                    df = pd.read_csv(url, sep=sep, encoding=enc)
                    if 'Outcome' in df.columns or len(df.columns) >= 9:
                        break
                except:
                    continue
            if df is not None and len(df) > 0:
                break

        if 'Outcome' not in df.columns:
            cols = ["Pregnancies", "Glucose", "BloodPressure", "SkinThickness",
                    "Insulin", "BMI", "DiabetesPedigreeFunction", "Age", "Outcome"]
            df = pd.read_csv(url, names=cols)

        rows, cols_count = df.shape
        first5 = df.head().to_html(classes='table table-sm table-bordered', index=False)
        last5 = df.tail().to_html(classes='table table-sm table-bordered', index=False)
        text = f"✅ تم التحميل بنجاح!\n📊 الأبعاد: {rows} صف × {cols_count} عمود"
        return jsonify({"text": text, "first5": first5, "last5": last5})
    except Exception as e:
        return jsonify({"error": f"خطأ: {str(e)}\n💡 تأكد أن الرابط تحميل مباشر وليس معاينة"})


# 📥 تحميل البيانات من ملف محلي
@app.route('/api/load-file', methods=['POST'])
def load_data_file():
    global df
    if 'file' not in request.files:
        return jsonify({"error": "لم يتم اختيار ملف"})

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "اسم الملف فارغ"})

    if file and file.filename.endswith('.csv'):
        try:
            df = pd.read_csv(file)
            if 'Outcome' not in df.columns:
                return jsonify({"error": "الملف يجب أن يحتوي على عمود 'Outcome'"})

            rows, cols_count = df.shape
            first5 = df.head().to_html(classes='table table-sm table-bordered', index=False)
            last5 = df.tail().to_html(classes='table table-sm table-bordered', index=False)
            text = f"✅ تم تحميل الملف بنجاح!\n📊 الأبعاد: {rows} صف × {cols_count} عمود"
            return jsonify({"text": text, "first5": first5, "last5": last5})
        except Exception as e:
            return jsonify({"error": f"خطأ في قراءة الملف: {str(e)}"})

    return jsonify({"error": "يرجى اختيار ملف بصيغة CSV"})


# 🔍 فحص القيم المفقودة
@app.route('/api/missing')
def check_missing():
    global df
    if df is None:
        return jsonify({"error": "يجب تحميل البيانات أولاً"})

    zero_cols = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
    missing_data = []
    for col in zero_cols:
        count = int((df[col] == 0).sum())
        percentage = round((count / len(df)) * 100, 2)
        missing_data.append({"col": col, "count": count, "pct": f"{percentage}%"})

    table_html = '<table class="table table-bordered table-hover"><thead class="table-primary"><tr><th>المتغير</th><th>عدد القيم المفقودة (0)</th><th>النسبة</th></tr></thead><tbody>'
    for row in missing_data:
        table_html += f"<tr><td>{row['col']}</td><td>{row['count']}</td><td>{row['pct']}</td></tr>"
    table_html += '</tbody></table>'

    total = sum(r['count'] for r in missing_data)
    return jsonify({"table": table_html, "summary": f"📊 إجمالي القيم المفقودة: {total} قيمة"})


# 🧹 تنظيف البيانات
@app.route('/api/clean')
def clean_data():
    global df, df_clean
    if df is None:
        return jsonify({"msg": "يجب تحميل البيانات أولاً"})

    df_clean = df.copy()
    zero_cols = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
    df_clean[zero_cols] = df_clean[zero_cols].replace(0, np.nan)

    for col in zero_cols:
        df_clean[col] = df_clean.groupby("Outcome")[col].transform(lambda x: x.fillna(x.median()))

    for col in ["Glucose", "BloodPressure", "Insulin", "BMI"]:
        Q1, Q3 = df_clean[col].quantile([0.25, 0.75])
        IQR = Q3 - Q1
        df_clean[col] = df_clean[col].clip(Q1 - 1.5 * IQR, Q3 + 1.5 * IQR)

    stats_html = df_clean.describe().round(2).to_html(classes='table table-sm table-bordered')
    return jsonify({"msg": "✅ تم تنظيف البيانات ومعالجة القيم المفقودة والمتطرفة بنجاح.", "stats": stats_html})


# 🔍 الاستكشاف
@app.route('/api/explore')
def explore():
    global df_clean
    if df_clean is None:
        return jsonify({"error": "يجب تنظيف البيانات أولاً"})

    age_stats = df_clean.groupby("Outcome")["Age"].agg(["mean", "std"]).round(2)
    age_html = f"""<table class="table table-bordered"><thead><tr><th>الحالة</th><th>المتوسط</th><th>الانحراف المعياري</th></tr></thead><tbody>
    <tr><td>غير مصاب (0)</td><td>{age_stats.loc[0, 'mean']}</td><td>{age_stats.loc[0, 'std']}</td></tr>
    <tr><td>مصاب (1)</td><td>{age_stats.loc[1, 'mean']}</td><td>{age_stats.loc[1, 'std']}</td></tr></tbody></table>"""

    bp_bmi = round(df_clean["BloodPressure"].corr(df_clean["BMI"]), 3)
    glu_ins = round(df_clean["Glucose"].corr(df_clean["Insulin"]), 3)
    rel_html = f"""<table class="table table-bordered"><thead><tr><th>المتغيران</th><th>معامل الارتباط</th></tr></thead><tbody>
    <tr><td>ضغط الدم و BMI</td><td>{bp_bmi}</td></tr>
    <tr><td>الجلوكوز والأنسولين</td><td>{glu_ins}</td></tr></tbody></table>"""

    corr = df_clean.corr()["Outcome"].drop("Outcome").sort_values(ascending=False, key=abs)
    corr_html = """<table class="table table-bordered"><thead><tr><th>المتغير</th><th>الارتباط مع الإصابة</th></tr></thead><tbody>"""
    for k, v in corr.items():
        corr_html += f"<tr><td>{k}</td><td>{v:.3f}</td></tr>"
    corr_html += "</tbody></table>"

    ins_35 = df_clean[(df_clean["Pregnancies"] > 0) & (df_clean["Age"] > 35)]["Insulin"].mean()
    bp_non = df_clean[df_clean["Outcome"] == 0]["BloodPressure"]
    q_html = f"""<table class="table table-bordered"><thead><tr><th>السؤال</th><th>الإجابة</th></tr></thead><tbody>
    <tr><td>متوسط الأنسولين للحوامل > 35 سنة</td><td>{ins_35:.2f}</td></tr>
    <tr><td>أقل BMI للرجال المصابين</td><td>⚠️ البيانات خاصة بالنساء فقط، لا يمكن الإجابة.</td></tr>
    <tr><td>نطاق ضغط الدم للنساء غير المصابات</td><td>[{bp_non.min():.0f} - {bp_non.max():.0f}]</td></tr>
    <tr><td>نطاق ضغط الدم للرجال > 40</td><td>⚠️ البيانات خاصة بالنساء فقط، لا يمكن الإجابة.</td></tr></tbody></table>"""

    return jsonify({"age_table": age_html, "rel_table": rel_html, "corr_table": corr_html, "q_table": q_html})


# 📊 مسارات الرسوم البيانية
@app.route('/api/boxplot')
def boxplot():
    global df_clean
    if df_clean is None: return jsonify({"error": "no data"})
    non = df_clean[df_clean["Outcome"] == 0]["Age"].tolist()
    yes = df_clean[df_clean["Outcome"] == 1]["Age"].tolist()
    return jsonify({"non": non, "yes": yes})


@app.route('/api/bar_bmi')
def bar_bmi():
    global df_clean
    if df_clean is None: return jsonify({"error": "no data"})
    bmi = df_clean.groupby("Outcome")["BMI"].mean()
    return jsonify({"non": round(bmi[0], 2), "yes": round(bmi[1], 2)})


@app.route('/api/line_glu_bmi')
def line_glu_bmi():
    global df_clean
    if df_clean is None: return jsonify({"error": "no data"})
    sample = df_clean.sample(200, random_state=42)
    points = sample[["BMI", "Glucose"]].values.tolist()
    z = np.polyfit(sample["BMI"], sample["Glucose"], 1)
    p = np.poly1d(z)
    line_pts = [[min(sample["BMI"]), p(min(sample["BMI"]))], [max(sample["BMI"]), p(max(sample["BMI"]))]]
    return jsonify({"points": points, "line": line_pts})


# 📋 الملخص
@app.route('/api/summary')
def summary():
    global df_clean
    if df_clean is None:
        return jsonify({"text": "يجب تنظيف البيانات أولاً"})

    total = len(df_clean)
    diabetic = df_clean[df_clean["Outcome"] == 1].shape[0]
    non_diabetic = total - diabetic
    diabetic_pct = round((diabetic / total) * 100, 1)
    non_diabetic_pct = round((non_diabetic / total) * 100, 1)

    age_s = df_clean.groupby("Outcome")["Age"].mean().round(2)
    bmi_s = df_clean.groupby("Outcome")["BMI"].mean().round(2)

    stats_table = f"""
    <table class="table table-bordered">
        <thead class="table-primary">
            <tr><th colspan="3">📊 ملخص تحليل بيانات السكري</th></tr>
        </thead>
        <tbody>
            <tr><td>إجمالي السجلات</td><td colspan="2">{total}</td></tr>
            <tr><td>المصابات</td><td>{diabetic}</td><td>({diabetic_pct}%)</td></tr>
            <tr><td>غير المصابات</td><td>{non_diabetic}</td><td>({non_diabetic_pct}%)</td></tr>  
            <tr><td rowspan="2">متوسط العمر</td><td style="color:#27ae60;font-weight: bold;">غير مصاب</td><td style="color:#27ae60;font-weight: bold;">{age_s[0]}</td></tr>
            <tr><td style="color:#dc3545; font-weight: bold;">مصاب</td><td style="color:#dc3545; font-weight: bold;">{age_s[1]}</td></tr>
            <tr><td rowspan="2">متوسط BMI</td><td style="color:#27ae60;font-weight: bold;">غير مصاب</td><td style="color:#27ae60;font-weight: bold;">{bmi_s[0]}</td></tr>
            <tr><td style="color:#dc3545;font-weight: bold;">مصاب</td><td style="color:#dc3545; font-weight: bold;">{bmi_s[1]}</td></tr>
        </tbody>
    </table>"""

    recommendations_table = """
    <table class="table table-bordered">
        <thead class="table-success">
            <tr><th>✅ التوصيات الرئيسية</th></tr>
        </thead>
        <tbody>
            <tr><td>• مراقبة الجلوكوز</td></tr>
            <tr><td>• الحفاظ على وزن صحي</td></tr>
            <tr><td>• الفحص الدوري بعد سن 35</td></tr>
        </tbody>
    </table>"""

    return jsonify({"stats_table": stats_table, "rec_table": recommendations_table})


# ❓ أسئلة تفاعلية
@app.route('/api/questions')
def get_questions():
    questions_table = """
    <table class="table table-bordered">
        <thead class="table-primary">
            <tr><th>❓ الأسئلة التفاعلية</th></tr>
        </thead>
        <tbody>
            <tr><td>1. ما هو المتغير الأكثر ارتباطًا بالإصابة بمرض السكري حسب التحليل؟</td></tr>
            <tr><td>2. لماذا استبدلنا القيم الصفرية بالوسيط (Median) وليس المتوسط (Mean)؟</td></tr>
            <tr><td>3. ما الفرق بين Boxplot و Bar Chart في هذا التحليل؟</td></tr>
            <tr><td>4. لماذا لا يمكن الإجابة على أسئلة تتعلق بـ 'الرجال' في هذه البيانات؟</td></tr>
        </tbody>
    </table>"""

    answers_table = """
    <table class="table table-bordered">
        <thead class="table-success">
            <tr><th>✅ الإجابات</th></tr>
        </thead>
        <tbody>
            <tr><td>1. مستوى الجلوكوز في الدم (Glucose) هو الأكثر ارتباطًا، حيث أظهر أعلى معامل ارتباط مع متغير Outcome.</td></tr>
            <tr><td>2. الوسيط أكثر مقاومة للقيم المتطرفة من المتوسط، مما يحافظ على توزيع البيانات الأصلي ويقلل من تأثير القيم الشاذة على النتائج.</td></tr>
            <tr><td>3. Boxplot يُظهر توزيع البيانات والقيم المتطرفة والربيعيات (مثل توزيع العمر)، بينما Bar Chart يُقارن المتوسطات بين فئتين (مثل متوسط BMI للمصابين وغير المصابين).</td></tr>
            <tr><td>4. مجموعة البيانات هذه (Pima Indians Diabetes) خاصة بنساء مجتمع البيما الهندي فقط، لذا لا توجد بيانات عن الرجال ولا يمكن تعميم النتائج عليهم.</td></tr>
        </tbody>
    </table>"""

    return jsonify({"questions_table": questions_table, "answers_table": answers_table})


# ⚙️ العمليات المتقدمة: ترتيب حسب الجلوكوز
@app.route('/api/sort-glucose')
def sort_by_glucose():
    global df_clean
    if df_clean is None:
        return jsonify({"error": "يجب تنظيف البيانات أولاً"})

    sorted_df = df_clean.sort_values("Glucose", ascending=True)
    display_cols = ["Glucose", "Age", "BMI", "Outcome"]
    table_html = sorted_df[display_cols].head(20).to_html(classes='table table-sm table-bordered table-striped',
                                                          index=False)
    return jsonify({"table": table_html, "count": len(sorted_df)})


# ⚙️ العمليات المتقدمة: تصنيف حسب العمر
@app.route('/api/classify-age')
def classify_by_age():
    global df_clean
    if df_clean is None:
        return jsonify({"error": "يجب تنظيف البيانات أولاً"})

    df_age = df_clean.copy()
    df_age['الفئة_العمرية'] = df_age['Age'].apply(lambda x: 'شباب' if x < 40 else 'كبار السن')

    age_stats = df_age.groupby('الفئة_العمرية').agg({
        'Age': ['count', 'mean', 'min', 'max'],
        'Outcome': 'mean'
    }).round(2)

    table_html = """<table class="table table-bordered"><thead class="table-primary">
    <tr><th>الفئة</th><th>العدد</th><th>متوسط العمر</th><th>أدنى عمر</th><th>أعلى عمر</th><th>نسبة الإصابة</th></tr></thead><tbody>"""

    for cat in ['شباب', 'كبار السن']:
        if cat in age_stats.index:
            count = int(age_stats.loc[cat, ('Age', 'count')])
            mean = age_stats.loc[cat, ('Age', 'mean')]
            min_a = int(age_stats.loc[cat, ('Age', 'min')])
            max_a = int(age_stats.loc[cat, ('Age', 'max')])
            outcome_pct = round(age_stats.loc[cat, ('Outcome', 'mean')] * 100, 1)
            table_html += f"<tr><td>{cat}</td><td>{count}</td><td>{mean}</td><td>{min_a}</td><td>{max_a}</td><td>{outcome_pct}%</td></tr>"

    table_html += "</tbody></table>"
    return jsonify({"table": table_html})


# ⚙️ العمليات المتقدمة: تصنيف حسب BMI
@app.route('/api/classify-bmi')
def classify_by_bmi():
    global df_clean
    if df_clean is None:
        return jsonify({"error": "يجب تنظيف البيانات أولاً"})

    df_bmi = df_clean.copy()

    def bmi_category(bmi):
        if pd.isna(bmi): return 'غير محدد'
        if bmi < 18.5:
            return 'نحافة'
        elif bmi < 25:
            return 'وزن مثالي'
        elif bmi < 30:
            return 'زيادة وزن'
        else:
            return 'سمنة مفرطة'

    df_bmi['فئة_الوزن'] = df_bmi['BMI'].apply(bmi_category)

    bmi_stats = df_bmi.groupby('فئة_الوزن').agg({
        'BMI': ['count', 'mean', 'min', 'max'],
        'Outcome': 'mean',
        'Glucose': 'mean'
    }).round(2)

    table_html = """<table class="table table-bordered"><thead class="table-success">
    <tr><th>فئة الوزن</th><th>العدد</th><th>متوسط BMI</th><th>النطاق</th><th>نسبة الإصابة</th><th>متوسط الجلوكوز</th></tr></thead><tbody>"""

    categories_order = ['نحافة', 'وزن مثالي', 'زيادة وزن', 'سمنة مفرطة', 'غير محدد']
    for cat in categories_order:
        if cat in bmi_stats.index:
            count = int(bmi_stats.loc[cat, ('BMI', 'count')])
            mean = bmi_stats.loc[cat, ('BMI', 'mean')]
            min_v = round(bmi_stats.loc[cat, ('BMI', 'min')], 1)
            max_v = round(bmi_stats.loc[cat, ('BMI', 'max')], 1)
            outcome_pct = round(bmi_stats.loc[cat, ('Outcome', 'mean')] * 100, 1)
            glu_mean = round(bmi_stats.loc[cat, ('Glucose', 'mean')], 1)
            table_html += f"<tr><td>{cat}</td><td>{count}</td><td>{mean}</td><td>{min_v}-{max_v}</td><td>{outcome_pct}%</td><td>{glu_mean}</td></tr>"

    table_html += "</tbody></table>"
    return jsonify({"table": table_html})




# 📤 تصدير البيانات إلى Excel
@app.route('/api/export/excel')
def export_excel():
    global df_clean
    if df_clean is None:
        return jsonify({"error": "يجب تنظيف البيانات أولاً"})

    # إنشاء ملف Excel في الذاكرة
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df_clean.to_excel(writer, sheet_name='البيانات_النظيفة', index=False)

        # إضافة ورقة للإحصائيات
        df_clean.describe().round(2).to_excel(writer, sheet_name='الإحصائيات')

        # إضافة ورقة للارتباطات
        df_clean.corr().round(3).to_excel(writer, sheet_name='الارتباطات')

    output.seek(0)

    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name='diabetes_analysis.xlsx'
    )


# 📄 تصدير الملخص إلى PDF
@app.route('/api/export/pdf')
def export_pdf():
    global df_clean
    if df_clean is None:
        return jsonify({"error": "يجب تنظيف البيانات أولاً"})

    try:
        from fpdf import FPDF
    except ImportError:
        return jsonify({"error": "يرجى تثبيت مكتبة fpdf: pip install fpdf"})

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    # دعم العربية يتطلب مكتبة إضافية، لذا نستخدم النصوص الإنجليزية أو نكتب بالعربي كـ Unicode
    # للحل البسيط: نكتب العناوين بالعربي والقيم بالأرقام

    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "Diabetes Analysis Report", ln=True, align='C')
    pdf.ln(5)

    pdf.set_font("Arial", size=11)

    # الإحصائيات الأساسية
    total = len(df_clean)
    diabetic = df_clean[df_clean["Outcome"] == 1].shape[0]
    non_diabetic = total - diabetic

    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Summary Statistics:", ln=True)
    pdf.set_font("Arial", size=10)
    pdf.cell(0, 6, f"Total Records: {total}", ln=True)
    pdf.cell(0, 6, f"Diabetic: {diabetic} ({diabetic / total * 100:.1f}%)", ln=True)
    pdf.cell(0, 6, f"Non-Diabetic: {non_diabetic} ({non_diabetic / total * 100:.1f}%)", ln=True)
    pdf.ln(3)

    # متوسطات حسب الإصابة
    age_s = df_clean.groupby("Outcome")["Age"].mean().round(2)
    bmi_s = df_clean.groupby("Outcome")["BMI"].mean().round(2)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Average by Outcome:", ln=True)
    pdf.set_font("Arial", size=10)
    pdf.cell(0, 6, f"Age - Non-Diabetic: {age_s[0]}, Diabetic: {age_s[1]}", ln=True)
    pdf.cell(0, 6, f"BMI - Non-Diabetic: {bmi_s[0]}, Diabetic: {bmi_s[1]}", ln=True)
    pdf.ln(3)

    # التوصيات
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Recommendations:", ln=True)
    pdf.set_font("Arial", size=10)
    pdf.cell(0, 6, "- Monitor glucose levels regularly", ln=True)
    pdf.cell(0, 6, "- Maintain a healthy BMI (18.5-24.9)", ln=True)
    pdf.cell(0, 6, "- Regular checkups after age 35", ln=True)

    # حفظ الملف في الذاكرة
    output = io.BytesIO()
    pdf_bytes = pdf.output(dest='S').encode('latin-1', 'ignore')
    output.write(pdf_bytes)
    output.seek(0)

    return send_file(
        output,
        mimetype='application/pdf',
        as_attachment=True,
        download_name='diabetes_summary.pdf'
    )

if __name__ == '__main__':
    app.run(debug=True)