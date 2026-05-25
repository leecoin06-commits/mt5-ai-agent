# وكيل MT5 للذكاء الاصطناعي

<div dir="rtl">

اربط وكيلك الذكي بـ **MetaTrader 5** لتنفيذ الصفقات تلقائياً، سحب البيانات الحية، وتحليل أداء الحساب بمعايير احترافية.

[English README](README.md) | **العربية**

---

## ما هذا المشروع؟

هذا مستودع مفتوح المصدر يتيح لأي مطور أو باحث في الذكاء الاصطناعي ربط وكيله (AI Agent) بحساب MetaTrader 5 الحقيقي بخطوات بسيطة.

كل ما تحتاجه:
- رقم حساب MT5
- كلمة المرور
- اسم سيرفر الوسيط (Broker)

---

## الميزات الرئيسية

| الميزة | الوصف |
|--------|-------|
| **بيانات حية** | قراءة التيكات (Ticks)، الشموع (OHLCV)، ومعلومات الأزواج |
| **تنفيذ صفقات** | أوامر فورية (Market)، أوامر معلقة (Limit/Stop)، إدارة المراكز |
| **تحليل الحساب** | Profit Factor، Win Rate، Max Drawdown، Sharpe Ratio، Expectancy |
| **مخاطر الهامش** | حساب نقطة Margin Call و Stop Out بدقة |
| **تحليل الهيدج** | اكتشاف الصفقات المتعاكسة والتعرض الصافي الحقيقي |
| **متعدد المنصات** | يعمل على Windows (مباشر) و Linux عبر Wine |

---

## البداية السريعة

### 1. استنساخ المستودع

```bash
git clone https://github.com/leecoin06-commits/mt5-ai-agent.git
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
# رقم حسابك في MT5
MT5_LOGIN=12345678

# كلمة المرور
MT5_PASSWORD=***

# اسم سيرفر الوسيط (مثال: Exness-MT5Real35)
MT5_SERVER=Exness-MT5Real35

# اختياري: فقط للـ Wine/Linux
# مسار ملف terminal64.exe داخل Wine
MT5_TERMINAL_PATH=C:\MetaTrader5\terminal64.exe
```

### 4. التشغيل

```bash
python scripts/run_trader.py
```

---

## هيكل الملفات

```
mt5-ai-agent/
├── src/
│   ├── mt5_controller.py          # الوحدة الأساسية للتحكم
│   ├── account_analyzer.py        # تحليل أداء الحساب
│   ├── margin_calculator.py       # حساب مخاطر الهامش
│   └── open_positions_analyzer.py # تحليل الهيدج
├── scripts/
│   └── run_trader.py              # مثال للتشغيل
├── docs/
│   ├── setup.md                   # دليل إعداد (إنجليزي)
│   └── setup_ar.md                # دليل إعداد (عربي)
├── README.md                      # شرح رئيسي (إنجليزي)
├── README_AR.md                   # شرح رئيسي (عربي) ← أنت هنا
├── .env.example                   # قالب بيانات الاعتماد
└── requirements.txt               # المتطلبات
```

---

## التثبيت

### Windows (مباشر)

1. ثبّت **Python 3.11+** من [python.org](https://python.org)
2. ثبّت **MetaTrader 5** من وسيطك (Broker)
3. افتح **Command Prompt** وشغّل:
   ```bash
   pip install -r requirements.txt
   ```
4. أنشئ ملف `.env` ببياناتك (انظر أعلاه)
5. شغّل السكريبتات:
   ```bash
   python scripts/run_trader.py
   ```

### Linux عبر Wine (خادم VPS بدون واجهة)

هذا الإعداد المُستخدم على خوادم Linux بدون واجهة رسومية (مثل السيرفرات السحابية).

اتبع دليلنا التفصيلي: [**دليل إعداد Wine**](docs/setup_ar.md)

الخطوات المختصرة:
1. ثبّت **Wine** و **Xvfb** (شاشة افتراضية)
2. ثبّت **MetaTrader 5** داخل Wine
3. ثبّت **Python** داخل بيئة Wine
4. ثبّت حزمة `MetaTrader5` في Python الخاص بـ Wine
5. أنشئ `.env` وشغّل السكريبتات عبر `wine python.exe`

---

## الشرح التفصيلي للوحدات

### `src/mt5_controller.py` — وحدة التحكم الأساسية

هذه الوحدة تحتوي على الفئة `MT5Controller` التي توفر كل ما تحتاجه للتفاعل مع MT5:

```python
from src.mt5_controller import MT5Controller

controller = MT5Controller()
controller.connect()

# قراءة معلومات الحساب
info = controller.get_account_info()

# قراءة الصفقات المفتوحة
positions = controller.get_open_positions()

# تنفيذ صفقة شراء
result = controller.buy_market("EURUSD", 0.1, sl=1.0500, tp=1.0700)

# إغلاق صفقة
controller.close_position(ticket=123456)

# الحصول على تيك حي
tick = controller.get_tick("GBPJPY")

# الحصول على شموع تاريخية
rates = controller.get_rates("EURUSD", timeframe=mt5.TIMEFRAME_H1, count=100)

controller.shutdown()
```

### `src/account_analyzer.py` — تحليل أداء الحساب

تحليل شامل لتاريخ الصفقات المغلقة مع مؤشرات احترافية:

- **Net Profit**: صافي الربح الكلي
- **Profit Factor**: إجمالي الأرباح ÷ إجمالي الخسائر
- **Win Rate**: نسبة الصفقات الرابحة
- **Risk/Reward**: متوسط الربح ÷ متوسط الخسارة
- **Expectancy**: الربح المتوقع لكل صفقة
- **Max Drawdown**: أقصى انخفاض من القمة
- **Sharpe Ratio**: مقياس العائد مقابل المخاطرة

### `src/margin_calculator.py` — حساب مخاطر الهامش

يحسب:
- **Margin Call**: عند أي نقطة يتم إصدار التحذير
- **Stop Out**: عند أي نقطة يتم تصفية المراكز
- **التعرض الصافي** لكل زوج بعد طرح الهيدج

### `src/open_positions_analyzer.py` — تحليل الهيدج

يكشف:
- الصفقات المتعاكسة (BUY مقابل SELL لنفس الزوج)
- التعرض الصافي الحقيقي بعد طرح الهيدج
- نسبة الهيدج في المحفظة
- الأزواج الأكثر خطراً

---

## السكريبتات الجاهزة

| السكريبت | الوصف |
|----------|-------|
| `scripts/run_trader.py` | مثال عملي: الاتصال، قراءة البيانات، عرض حالة الحساب |
| `src/mt5_controller.py` | الفئة الأساسية: اتصال، تداول، قراءة بيانات، إدارة مراكز |
| `src/account_analyzer.py` | تحليل تاريخي كامل مع مؤشرات احترافية |
| `src/margin_calculator.py` | حساب مخاطر الهامش (Margin Call / Stop Out) |
| `src/open_positions_analyzer.py` | كشف الهيدج وتحليل التعرض الصافي |

---

## تحذيرات السلامة

> **تحذير**: هذه الأداة تتحكم بحساب تداول **حقيقي** بأموال **حقيقية**.
>
> ⚠️ اختبر **بشكل مكثف** على حساب **تجريبي** أولاً  
> ⚠️ لا ترفع ملف `.env` أو بيانات الاعتماد إلى GitHub  
> ⚠️ استخدم `close_all_positions()` بحذر شديد — قد تُغلق كل صفقاتك فوراً  
> ⚠️ استراتيجيات Grid/Martingale قد تمحو الحساب بسرعة حتى مع هامش مرتفع

---

## الإعداد عبر متغيرات البيئة

تُقرأ جميع بيانات الاعتماد من متغيرات البيئة (عبر ملف `.env`):

| المتغير | مطلوب | الوصف |
|---------|-------|-------|
| `MT5_LOGIN` | نعم | رقم الحساب (مثال: 256336854) |
| `MT5_PASSWORD` | نعم | كلمة المرور |
| `MT5_SERVER` | نعم | اسم سيرفر الوسيط (مثال: Exness-MT5Real35) |
| `MT5_TERMINAL_PATH` | Linux فقط | مسار `terminal64.exe` داخل Wine |

---

## المساهمة

نرحب بالمساهمات! إذا أضفت تحسيناً أو لغة جديدة:

1. Fork المستودع
2. أنشئ فرعاً جديداً: `git checkout -b feature/التحسين`
3. Commit التغييرات: `git commit -am 'إضافة تحسين'`
4. Push للفرع: `git push origin feature/التحسين`
5. افتح Pull Request

---

## الترخيص

MIT License — الاستخدام على مسؤوليتك الخاصة.

هذا البرنامج مُقدّم لأغراض **تعليمية وبحثية**. المؤلفون غير مسؤولين عن أي خسائر تداول.

---

<div align="center">

**هل أعجبك المشروع؟** ⭐ امنحه نجمة على GitHub!

</div>

</div>
