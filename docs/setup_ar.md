# دليل الإعداد

## Windows (مباشر)

1. ثبّت Python 3.11+ من [python.org](https://python.org)
2. ثبّت MetaTrader 5 من وسيطك
3. افتح الطرفية وشغّل:
   ```bash
   pip install -r requirements.txt
   ```
4. أنشئ `.env` من `.env.example`
5. شغّل أي سكريبت:
   ```bash
   python scripts/run_trader.py
   ```

---

## Linux عبر Wine (خادم بدون واجهة)

هذا الإعداد المُستخدم على خوادم Linux بدون واجهة رسومية.

### المتطلبات الأساسية

```bash
sudo apt-get update
sudo apt-get install -y wine xvfb
```

### الخطوة 1: تثبيت MetaTrader 5 داخل Wine

حمّل مثبت MT5 وشغّله:

```bash
WINEPREFIX=/root/.wine-mt5-5 wine mt5setup.exe
```

أو انسخ مجلد MT5 المحمول (portable) إلى `/root/.wine-mt5-5/drive_c/MetaTrader5/`.

### الخطوة 2: تثبيت Python داخل Wine

حمّل Python المحمول لنظام Windows (مثلاً 3.11.9):

```bash
cd /tmp
wget https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip
unzip python-3.11.9-embed-amd64.zip -d /root/.wine-mt5-5/drive_c/python311
```

فعّل site-packages:

```bash
sed -i 's/#import site/import site/' /root/.wine-mt5-5/drive_c/python311/python311._pth
```

ثبّت pip:

```bash
wget https://bootstrap.pypa.io/get-pip.py -O /root/.wine-mt5-5/drive_c/python311/get-pip.py
wine /root/.wine-mt5-5/drive_c/python311/python.exe /root/.wine-mt5-5/drive_c/python311/get-pip.py
```

### الخطوة 3: تثبيت الحزم

```bash
wine /root/.wine-mt5-5/drive_c/python311/Scripts/pip.exe install MetaTrader5 pandas
```

**مشكلة معروفة**: `numpy 2.x` قد يفشل على Wine بسبب `ucrtbase.dll.crealf`. أنزّل الإصدار:

```bash
wine /root/.wine-mt5-5/drive_c/python311/Scripts/pip.exe install numpy==1.26.4 --force-reinstall --no-deps
```

### الخطوة 4: تشغيل Xvfb (شاشة افتراضية)

```bash
Xvfb :1 -screen 0 1280x800x24 -ac +extension GLX +render -noreset &
```

### الخطوة 5: تشغيل تيرمنال MT5

```bash
DISPLAY=:1 WINEPREFIX=/root/.wine-mt5-5 wine /root/.wine-mt5-5/drive_c/MetaTrader5/terminal64.exe /portable &
```

انتظر 60-90 ثانية حتى يكتمل تحميل MT5.

### الخطوة 6: تشغيل السكريبتات

```bash
export DISPLAY=:1
export WINEPREFIX=/root/.wine-mt5-5
wine /root/.wine-mt5-5/drive_c/python311/python.exe scripts/run_trader.py
```

---

## حل المشاكل

### "Authorization failed"

- تأكد من صحة بيانات الاعتماد في `.env`
- بعض الوسطاء يقفلون الحساب مؤقتاً بعد عدة محاولات فاشلة
- انتظر 5-10 دقائق وأعد المحاولة

### "Unimplemented function ucrtbase.dll.crealf"

- أنزّل numpy إلى 1.26.4 كما هو موضح أعلاه

### واجهة MT5 لا تظهر

- تأكد من تشغيل Xvfb: `ps aux | grep Xvfb`
- استخدم `DISPLAY=:1` عند تشغيل MT5

### السكريبت لا يجد التيرمنال

- عيّن `MT5_TERMINAL_PATH` في `.env`
- للـ Wine: `MT5_TERMINAL_PATH=C:\MetaTrader5\terminal64.exe`

---

## الخطوات التالية

- راجع `README_AR.md` لأمثلة الاستخدام
- راجع `src/` لوثائق الوحدات
- اختبر على حساب تجريبي قبل التداول الحقيقي
