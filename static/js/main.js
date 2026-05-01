let currentChart = null;

function destroyChart() {
    if (currentChart) { currentChart.destroy(); currentChart = null; }
}

function loadData() {
    const url = document.getElementById("urlInput").value.trim();
    const output = document.getElementById("loadOut");

    if (!url) {
        output.innerText = "❌ يرجى إدخال رابط الملف أولاً";
        return;
    }

    output.innerText = "⏳ جاري التحميل من الرابط...";

    fetch('/api/load-url', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: url })
    })
    .then(r => r.json())
    .then(d => {
        if (d.error) {
            output.innerText = "❌ " + d.error;
            document.getElementById("first5Cont").style.display = "none";
            document.getElementById("last5Cont").style.display = "none";
        } else {
            output.innerText = d.text;
            document.getElementById("first5Table").innerHTML = d.first5;
            document.getElementById("last5Table").innerHTML = d.last5;
            document.getElementById("first5Cont").style.display = "block";
            document.getElementById("last5Cont").style.display = "block";
        }
    })
    .catch(err => {
        output.innerText = "❌ فشل الاتصال: " + err.message;
    });
}

function loadDataFile(){
    const fileInput = document.getElementById("csvFile");
    const output = document.getElementById("loadOut");

    if(!fileInput.files[0]){
        output.innerText = "❌ يرجى اختيار ملف أولاً";
        return;
    }

    output.innerText = "⏳ جاري رفع الملف...";

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    fetch('/api/load-file', {
        method: 'POST',
        body: formData
    })
    .then(r => r.json())
    .then(d => {
        if(d.error){
            output.innerText = "❌ " + d.error;
            document.getElementById("first5Cont").style.display = "none";
            document.getElementById("last5Cont").style.display = "none";
        } else {
            output.innerText = d.text;
            document.getElementById("first5Table").innerHTML = d.first5;
            document.getElementById("last5Table").innerHTML = d.last5;
            document.getElementById("first5Cont").style.display = "block";
            document.getElementById("last5Cont").style.display = "block";
        }
    })
    .catch(err => {
        output.innerText = "❌ فشل الاتصال: " + err.message;
    });
}

function checkMissing(){
    document.getElementById("cleanOut").innerText = "⏳ جاري الفحص...";
    fetch('/api/missing')
    .then(r=>r.json())
    .then(d=>{
        if(d.error){
            document.getElementById("cleanOut").innerText = "❌ " + d.error;
            document.getElementById("missingContainer").style.display = "none";
        } else {
            document.getElementById("cleanOut").innerText = "📋 نتائج الفحص:";
            document.getElementById("missingTable").innerHTML = d.table;
            document.getElementById("missingSummary").innerText = d.summary;
            document.getElementById("missingContainer").style.display = "block";
        }
    });
}

function cleanData() {
    document.getElementById("cleanOut").innerText = "⏳ جاري التنظيف...";
    fetch('/api/clean')
    .then(r => r.json())
    .then(d => {
        document.getElementById("cleanOut").innerText = d.msg;
        if(d.stats){
            document.getElementById("statsTable").innerHTML = d.stats;
            document.getElementById("statsCont").style.display = "block";
        }
    });
}

function runExplore() {
    fetch('/api/explore')
    .then(r => r.json())
    .then(d => {
        if(d.error) { alert(d.error); return; }
        document.getElementById("ageTable").innerHTML = d.age_table;
        document.getElementById("ageCont").style.display = "block";
        document.getElementById("relTable").innerHTML = d.rel_table;
        document.getElementById("relCont").style.display = "block";
        document.getElementById("corrTable").innerHTML = d.corr_table;
        document.getElementById("corrCont").style.display = "block";
        document.getElementById("qTable").innerHTML = d.q_table;
        document.getElementById("qCont").style.display = "block";
    });
}

// 📊 ترتيب المرضى حسب الجلوكوز (من الأقل للأعلى)
function sortGlucose(){
    document.getElementById("advancedResults").style.display = "none";
    fetch('/api/sort-glucose')
    .then(r => r.json())
    .then(d => {
        if(d.error){ alert("❌ " + d.error); return; }
        document.getElementById("advancedTable").innerHTML = d.table;
        document.getElementById("advancedDesc").innerText = `✅ تم عرض أول 20 مريض مرتبين حسب الجلوكوز من الأقل للأعلى (من أصل ${d.count} مريض)`;
        document.getElementById("advancedResults").style.display = "block";
    });
}

// 👥 تصنيف حسب الفئة العمرية
function classifyAge(){
    document.getElementById("advancedResults").style.display = "none";
    fetch('/api/classify-age')
    .then(r => r.json())
    .then(d => {
        if(d.error){ alert("❌ " + d.error); return; }
        document.getElementById("advancedTable").innerHTML = d.table;
        document.getElementById("advancedDesc").innerText = "✅ التصنيف: شباب (< 40 سنة) | كبار السن (≥ 40 سنة)";
        document.getElementById("advancedResults").style.display = "block";
    });
}

// ⚖️ تصنيف حسب مؤشر كتلة الجسم
function classifyBMI(){
    document.getElementById("advancedResults").style.display = "none";
    fetch('/api/classify-bmi')
    .then(r => r.json())
    .then(d => {
        if(d.error){ alert("❌ " + d.error); return; }
        document.getElementById("advancedTable").innerHTML = d.table;
        document.getElementById("advancedDesc").innerText = "✅ التصنيف: وزن مثالي (18.5-25) | زيادة وزن (25-30) | سمنة مفرطة (≥30)";
        document.getElementById("advancedResults").style.display = "block";
    });
}

function getSummary() {
    document.getElementById("summaryStatsCont").style.display = "none";
    document.getElementById("summaryRecCont").style.display = "none";

    fetch('/api/summary')
    .then(r => r.json())
    .then(d => {
        if(d.stats_table){
            document.getElementById("summaryStatsTable").innerHTML = d.stats_table;
            document.getElementById("summaryStatsCont").style.display = "block";
        }
        if(d.rec_table){
            document.getElementById("summaryRecTable").innerHTML = d.rec_table;
            document.getElementById("summaryRecCont").style.display = "block";
        }
    });
}

// 📤 تصدير إلى Excel
function exportExcel(){
    // فتح الرابط في نافذة جديدة لتحميل الملف
    window.open('/api/export/excel', '_blank');
}

// 📄 تصدير إلى PDF
function exportPDF(){
    window.open('/api/export/pdf', '_blank');
}

// 📊 دوال الرسوم البيانية
function plotBox() {
    destroyChart();
    fetch('/api/boxplot')
    .then(r => r.json())
    .then(d => {
        if(d.error) { alert("يرجى تحميل البيانات أولاً"); return; }
        const calcStats = arr => {
            let s = [...arr].sort((a,b)=>a-b);
            let n = s.length;
            return { min: s[0], max: s[n-1], q1: s[Math.floor(n*0.25)], median: s[Math.floor(n*0.5)], q3: s[Math.floor(n*0.75)] };
        };
        let nonS = calcStats(d.non), yesS = calcStats(d.yes);

        const ctx = document.getElementById('chart').getContext('2d');
        currentChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['غير مصاب', 'مصاب'],
                datasets: [{ label: 'الوسيط', data: [nonS.median, yesS.median], backgroundColor: ['#bdc3c7', '#20A8E0'], borderColor: ['#7f8c8d', '#1a8ab8'], borderWidth: 2 }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: { display: true, text: 'توزيع العمر حسب الإصابة', font: {size: 16} },
                    tooltip: { callbacks: { afterLabel: function(ctx) { let s = ctx.dataIndex === 0 ? nonS : yesS; return `Min: ${s.min}\nQ1: ${s.q1}\nMedian: ${s.median}\nQ3: ${s.q3}\nMax: ${s.max}`; } } }
                },
                scales: { y: { title: { display: true, text: 'العمر' } } }
            }
        });
        document.getElementById("plotDesc").style.display = "block";
        document.getElementById("plotDesc").innerText = "📌 نعم، يظهر من الرسم أن الوسيط والعمر الأعلى يميلان للمصابين، مما يشير لزيادة احتمالية الإصابة مع التقدم في العمر.";
    });
}

function plotBar() {
    destroyChart();
    fetch('/api/bar_bmi')
    .then(r => r.json())
    .then(d => {
        if(d.error) { alert("يرجى تحميل البيانات أولاً"); return; }
        const ctx = document.getElementById('chart').getContext('2d');
        currentChart = new Chart(ctx, {
            type: 'bar',
            data: { labels: ['غير مصاب', 'مصاب'], datasets: [{ label: 'متوسط BMI', data: [d.non, d.yes], backgroundColor: ['#bdc3c7', '#20A8E0'] }] },
            options: { responsive: true, plugins: { title: { display: true, text: 'متوسط BMI حسب الإصابة', font: {size: 16} } }, scales: { y: { beginAtZero: true, title: { display: true, text: 'BMI' } } } }
        });
        document.getElementById("plotDesc").style.display = "block";
        document.getElementById("plotDesc").innerText = "📌 البيانات خاصة بالنساء فقط. يظهر أن المصابات لديهن متوسط BMI أعلى، مما يشير لعلاقة إيجابية بين كتلة الجسم والإصابة.";
    });
}

function plotLine() {
    destroyChart();
    fetch('/api/line_glu_bmi')
    .then(r => r.json())
    .then(d => {
        if(d.error) { alert("يرجى تحميل البيانات أولاً"); return; }
        const ctx = document.getElementById('chart').getContext('2d');
        currentChart = new Chart(ctx, {
            type: 'scatter',
            data: {
                datasets: [{ label: 'بيانات العينة', data: d.points.map(p => ({x: p[0], y: p[1]})), backgroundColor: 'rgba(32,168,224,0.4)' },
                           { label: 'خط الاتجاه', data: d.line.map(p => ({x: p[0], y: p[1]})), type: 'line', borderColor: 'red', borderWidth: 2, fill: false, pointRadius: 0 }]
            },
            options: { responsive: true, plugins: { title: { display: true, text: 'العلاقة بين BMI والجلوكوز', font: {size: 16} } }, scales: { x: { title: { display: true, text: 'BMI' } }, y: { title: { display: true, text: 'Glucose' } } } }
        });
        document.getElementById("plotDesc").style.display = "block";
        document.getElementById("plotDesc").innerText = "📌 علاقة طردية إيجابية: كلما زاد مؤشر كتلة الجسم (BMI)، يميل مستوى الجلوكوز للارتفاع، مما يزيد خطر الإصابة بالسكري.";
    });
}

function showQuestions() {
    document.getElementById("questionsTableCont").style.display = "none";
    document.getElementById("answersTableCont").style.display = "none";

    fetch('/api/questions')
    .then(r => r.json())
    .then(d => {
        if(d.questions_table){
            document.getElementById("questionsTable").innerHTML = d.questions_table;
            document.getElementById("questionsTableCont").style.display = "block";
        }
    });
}

function showAnswers() {
    document.getElementById("answersTableCont").style.display = "none";

    fetch('/api/questions')
    .then(r => r.json())
    .then(d => {
        // عرض جدول الأسئلة إذا لم يكن معروضاً
        if(d.questions_table && document.getElementById("questionsTableCont").style.display === "none"){
            document.getElementById("questionsTable").innerHTML = d.questions_table;
            document.getElementById("questionsTableCont").style.display = "block";
        }
        // عرض جدول الإجابات
        if(d.answers_table){
            document.getElementById("answersTable").innerHTML = d.answers_table;
            document.getElementById("answersTableCont").style.display = "block";
        }
    });
}