# وكيل MT5 للذكاء الاصطناعي

اربط وكيلك الذكي بـ MetaTrader 5 لتنفيذ الصفقات تلقائياً، سحب البيانات الحية، وتحليل أداء الحساب بمعايير احترافية.

---

## الميزات

- **بيانات حية**: قراءة التيكات، الشموع، ومعلومات الأزواج
- **تنفيذ صفقات**: أوامر فورية، أوامر معلقة، إدارة المراكز
- **تحليل الحساب**: Profit Factor، Win Rate، Drawdown، Sharpe Ratio، Expectancy
- **مخاطر الهامش**: حساب نقطة Margin Call و Stop Out
- **تحليل الهيدج**: اكتشاف الصفقات المتعاكسة والتعرض الصافي
- **متعدد المنصات**: يعمل على Windows (مباشر) و Linux عبر Wine

---

## البداية السريعة

### 1. استنساخ المستودع

```bash
git clone https://github.com/YOUR_USERNAME/mt5-ai-agent.git
cd mt5-ai-agent
```

### 2. تثبيت المتطلبات

```bash
pip install -r requirements.txt
```

### 3. إعداد الحساب

انسخ ملف البيئة وأدخل بياناتك:

```bash
cp .env.example .env
```

عدّل `.env`:

```ini
MT5_LOGIN=12345678
MT5_PASSWORD=كلمة_المرور
MT5_SERVER=Exness-MT5Real35

# اختياري: فقط للـ Wine/Linux
MT5_TERMINAL_PATH=C:\MetaTrader5\terminal64.exe
```

### 4. التشغيل

```bash
python scripts/run_trader.py
```

---

## التثبيت

### Windows (مباشر)

1. ثبّت Python 3.11+
2. ثبّت MetaTrader 5 من وسيطك
3. شغّل `pip install -r requirements.txt`
4. أنشئ ملف `.env` ببياناتك
5. شغّل السكريبتات

### Linux (عبر Wine)

للخوادم بدون واجهة رسومية، اتبع [دليل إعداد Wine](docs/setup_ar.md).

الملخص:
1. ثبّت Wine و Xvfb
2. ثبّت MetaTrader 5 داخل Wine
3. ثبّت Python **داخل** بيئة Wine
4. ثبّت حزمة `MetaTrader5` في Python الخاص بـ Wine
5. أنشئ `.env` وشغّل السكريبتات عبر `wine python.exe`

---

## السكريبتات

| السكريبت | الوصف |
|----------|-------|
| `scripts/run_trader.py` | مثال: الاتصال، قراءة البيانات، عرض حالة الحساب |
| `src/mt5_controller.py` | الفئة الأساسية: اتصال، تداول، قراءة بيانات، إدارة مراكز |
| `src/account_analyzer.py` | تحليل تاريخي كامل مع مؤشرات احترافية |
| `src/margin_calculator.py` | حساب مخاطر الهامش (Margin Call / Stop Out) |
| `src/open_positions_analyzer.py` | كشف الهيدج وتحليل التعرض الصافي |

---

## تحذيرات السلامة

> **تحذير**: هذه الأداة تتحكم بحساب تداول **حقيقي** بأموال **حقيقية**.
>
> - اختبر **بشكل مكثف** على حساب **تجريبي** أولاً
> - لا ترفع ملف `.env` أو بيانات الاعتماد إلى Git
> - استخدم `close_all_positions()` بحذر شديد
> - استراتيجيات Grid/Martingale قد تمحو الحساب بسرعة

---

## الإعداد

تُقرأ جميع بيانات الاعتماد من متغيرات البيئة (عبر ملف `.env`):

| المتغير | مطلوب | الوصف |
|---------|-------|-------|
| `MT5_LOGIN` | نعم | رقم الحساب |
| `MT5_PASSWORD` | نعم | كلمة المرور |
| `MT5_SERVER` | نعم | اسم سيرفر الوسيط |
| `MT5_TERMINAL_PATH` | Linux فقط | مسار `terminal64.exe` داخل Wine |

---

## الترخيص

MIT License — الاستخدام على مسؤوليتك الخاصة.

هذا البرنامج مُقدّم لأغراض تعليمية وبحثية. المؤلفون غير مسؤولين عن أي خسائر تداول.
