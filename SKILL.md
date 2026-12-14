---
name: company-intelligence
description: |
  دراسة استخباراتية احترافية شاملة لأي شركة بناءً على أي مدخل (اسم، رابط، إيميل، صورة، صفحة تواصل، منتج).
  استخدم هذه الماهرة عند أي طلب لمعلومات عن شركة أو مؤسسة أو علامة تجارية، يشمل:
  دراسة شركة، البحث عن شركة، من هم، شو يشتغلوا، مين أصحاب الشركة، عدد الموظفين، رأس المال،
  المنتجات، الصادرات، الواردات، السجل التجاري، الشهادات، الحسابات البنكية، وسائل التواصل، الإيميلات.
  الإخراج النهائي ملف PDF احترافي بالعربية مع روابط فعّالة وتنسيق راقٍ.
  يجب تفعيل هذه الماهرة دائماً عند أي ذكر لبحث عن شركة حتى لو لم يقل المستخدم "ماهرة" أو "skill".
---

# Company Intelligence Skill — دراسة استخباراتية للشركات

## حدود الاستعمال
- للشركات والمؤسسات بس، ومن مصادر عامة منشورة (Impressum، السجل التجاري، موقع الشركة، صفحاتها). ما بتنعمل دراسة عن شخص عادي ولا بتنجمع بيانات خاصة لأفراد.
- أي معلومة بتنكتب مع مصدرها، وما بتنخمّن.

## الهدف
تقرير PDF احترافي عربي عن أي شركة، شامل لكل التفاصيل العلنية، مع روابط فعّالة وبدون أي اختلاق للمعلومات.

---

## المرحلة 1 — تحديد هوية الشركة

| نوع المدخل | الإجراء |
|-----------|---------|
| رابط موقع | `web_fetch` للموقع مباشرة + استخراج الـ Impressum/Contact |
| اسم شركة | `web_search "[اسم]" official` ثم تحديد الموقع الرسمي |
| إيميل | استخراج النطاق (domain) والبحث عنه |
| صورة | استخدم vision لاستخراج الشعار/الاسم/الباركود ثم ابحث |

---

## المرحلة 2 — بحث عميق متعدد المحاور

نفّذ **كل** هذه البحوث (لا تتجاهل أياً منها):

### 2.1 — صفحات الشركة الداخلية (الأهم)
هذه الصفحات تحوي 80% من المعلومات الحساسة (الإيميلات، الهواتف، البنوك، السجل):

```
web_fetch [موقع الشركة]/impressum
web_fetch [موقع الشركة]/imprint
web_fetch [موقع الشركة]/about
web_fetch [موقع الشركة]/about-us
web_fetch [موقع الشركة]/contact
web_fetch [موقع الشركة]/kontakt
web_fetch [موقع الشركة]/اتصل-بنا
web_fetch [موقع الشركة]/agb
web_fetch [موقع الشركة]/datenschutz
web_fetch [موقع الشركة]/legal
web_fetch [موقع الشركة]/terms
web_fetch [موقع الشركة]/privacy
web_fetch [موقع الشركة]/iletisim   (تركية)
web_fetch [موقع الشركة]/hakkimizda (تركية)
```

**جرّب كل النسخ اللغوية** للموقع — أحياناً النسخة الألمانية فيها بيانات السجل والنسخة العربية فيها أرقام واتساب.

### 2.2 — التذييل (Footer) والصفحات القانونية
**اقرأ كامل تذييل الموقع** — معظم الشركات تحط فيه:
- العنوان الكامل
- الإيميل والهاتف
- روابط وسائل التواصل
- IBAN/SWIFT (شائع في ألمانيا وتركيا)
- أرقام التسجيل

### 2.3 — وسائل التواصل (بحوث منفصلة)
```
"[شركة]" site:linkedin.com/company
"[شركة]" site:instagram.com
"[شركة]" site:tiktok.com
"[شركة]" site:facebook.com
"[شركة]" site:youtube.com
"[شركة]" site:x.com OR site:twitter.com
"[شركة]" site:xing.com
"[شركة]" site:pinterest.com
"[شركة]" linktr.ee OR beacons.ai OR bio.link   (مجمّعات الروابط)
"[شركة]" "wa.me" OR "whatsapp.com"             (واتساب)
"[شركة]" "t.me/" OR telegram                    (تيليغرام)
```

### 2.4 — السجلات الرسمية والمالية
حسب الدولة:

**ألمانيا:**
- `unternehmensregister.de` — السجل التجاري الرسمي
- `handelsregister.de` — قيد الشركات
- `bundesanzeiger.de` — التقارير المالية والإعلانات الرسمية
- `northdata.de` — ملخصات بيانات الشركات
- `moneyhouse.de` — معلومات مالية إضافية

**تركيا:**
- `ticaretsicil.gov.tr` — السجل التجاري التركي
- `ticaret.gov.tr` — وزارة التجارة
- `mersis.ticaret.gov.tr` — رقم MERSIS

**دول الخليج:**
- `mc.gov.sa` (السعودية)
- `economy.gov.ae` (الإمارات)
- وزارة التجارة لكل دولة

**دولي:**
- `opencorporates.com` — قاعدة بيانات شركات عالمية
- `dnb.com` — Dun & Bradstreet (DUNS)
- `gs1.org/services/verified-by-gs1` — التحقق من GLN/GS1
- `crunchbase.com` — شركات تقنية وتمويل
- `europages.com` / `kompass.com` — أدلة B2B

### 2.5 — معلومات بنكية وضريبية
```
"[شركة]" IBAN
"[شركة]" "Bankverbindung" OR "Kontoverbindung"   (ألماني)
"[شركة]" "banka hesap" OR "banka bilgileri"      (تركي)
"[شركة]" SWIFT OR BIC
"[شركة]" Steuernummer OR USt-IdNr OR VAT
"[شركة]" Vergi Numarası                          (تركي)
```

### 2.6 — التشغيل والمنتجات
```
"[شركة]" CEO OR founder OR Geschäftsführer OR sahibi OR kurucu
"[شركة]" employees OR Mitarbeiter OR çalışan sayısı
"[شركة]" revenue OR Umsatz OR turnover OR ciro
"[شركة]" ISO 9001 OR ISO 14001 OR CE certificate
"[شركة]" catalog OR Katalog OR katalog filetype:pdf
"[شركة]" import OR export OR Lieferant OR ihracat OR ithalat
"[شركة]" reviews OR Bewertungen OR yorumlar OR Glassdoor OR Kununu
```

### 2.7 — الموقع الجغرافي
- ابحث عن العنوان في `maps.google.com`
- استخرج الإحداثيات (lat, lng) إن أمكن
- ابحث عن الفروع: `"[شركة]" branches OR Filialen OR şubeleri`

---

## المرحلة 3 — جمع البيانات في القاموس

اجمع كل البيانات في dict منظّم. **لا تكتب التقرير كنص** — اجمعه كـ Python dict ثم مرّره للدالة في المرحلة 4.

```python
report = {
    "company_name": "...",
    "input_source": "...",   # ما أدخله المستخدم
    "report_date": "2026-05-07",

    "overview": {
        "official_name": "",
        "legal_form": "",
        "founded_year": "",
        "country": "",
        "headquarters": "",
        "website": "",
        "primary_email": "",
        "primary_phone": "",
    },

    "owners": [
        {"name": "", "role": "", "source": ""},
    ],

    "employees": {
        "count": "",
        "source": "",
        "named_employees": [],   # قائمة بأسماء موظفين موثقين علناً
    },

    "financials": [
        {"field": "رأس المال", "value": "", "year": "", "source": ""},
        {"field": "الإيرادات السنوية", "value": "", "year": "", "source": ""},
    ],

    "registrations": [
        {"type": "السجل التجاري", "value": "", "source": ""},
        {"type": "Steuernummer / VAT", "value": "", "source": ""},
        {"type": "DUNS", "value": "", "source": ""},
        {"type": "GLN / GS1", "value": "", "source": ""},
        {"type": "ISO Certificates", "value": "", "source": ""},
    ],

    "business": {
        "main_activity": "",
        "products_services": "",
        "industry": "",
        "target_markets": "",
    },

    "import_export": {
        "export_countries": "",
        "import_countries": "",
        "registered_as": "",
    },

    "products": {
        "list": "",
        "catalogs": [
            {"name": "", "url": ""},  # روابط PDF كتالوجات
        ],
        "approximate_count": "",
    },

    "social_media": [
        {"platform": "Instagram", "handle": "", "url": "", "followers": ""},
        {"platform": "TikTok",    "handle": "", "url": "", "followers": ""},
        {"platform": "LinkedIn",  "handle": "", "url": "", "followers": ""},
        {"platform": "Facebook",  "handle": "", "url": "", "followers": ""},
        {"platform": "YouTube",   "handle": "", "url": "", "followers": ""},
        {"platform": "X/Twitter", "handle": "", "url": "", "followers": ""},
    ],

    "contact": {
        "official_email": "",
        "sales_email": "",
        "support_email": "",
        "additional_emails": [],
        "phones": [
            {"label": "هاتف رئيسي", "number": "", "international": ""},
            # international: مثل "+90 536 029 3256" بصيغة E.164
        ],
        "whatsapp": "",   # رقم بدون + للاستخدام في wa.me
        "telegram": "",
        "fax": "",
    },

    "location": {
        "full_address": "",
        "city": "",
        "state": "",
        "country": "",
        "postal_code": "",
        "lat": "",
        "lng": "",
        "branches": [
            {"name": "", "address": "", "phone": ""},
        ],
    },

    "banking": [
        {"bank_name": "", "iban": "", "bic_swift": "", "currency": ""},
    ],

    "additional": "",   # نص حر لأي معلومة إضافية مهمة

    "sources": [
        # كل رابط استخدمته في البحث
    ],
}
```

**قاعدة:** أي حقل ما لقيت له معلومة موثوقة، اتركه فارغاً (`""`) — الكود سيعرضه كـ "لم يتوفر".

---

## المرحلة 4 — توليد PDF احترافي

استخدم WeasyPrint (HTML→PDF) لأنها:
- تدعم RTL+LTR mixing بشكل صحيح (الأرقام والإيميلات بالاتجاه الصحيح)
- تدعم الروابط الفعّالة (مثل tel:, mailto:, https:)
- تنتج تنسيقاً احترافياً مع CSS كامل

### تثبيت المتطلبات
```bash
pip install weasyprint --break-system-packages
apt-get install -y fonts-noto-core 2>/dev/null
```

### توليد الـ PDF

استخدم السكربت في `references/build_pdf.py`. مثال الاستخدام:

```python
import sys
sys.path.insert(0, '/path/to/skill')
from references.build_pdf import build_company_pdf

build_company_pdf(report, '/mnt/user-data/outputs/company_report.pdf')
```

ثم قدّم الملف:
```python
# present_files(['/mnt/user-data/outputs/company_report.pdf'])
```

---

## قواعد صارمة (لا استثناء)

1. **لا اختلاق:** أي معلومة لم تثبت من مصدر علني = حقل فارغ. ممنوع التخمين.
2. **مصدر لكل رقم حساس:** أي رقم مالي، اسم مالك، رقم تسجيل — يُذكر مصدره.
3. **التعارض:** إذا اختلف مصدران، اذكر كليهما ووضّح التعارض.
4. **هواتف بصيغة دولية:** كل رقم هاتف يُحفظ بصيغة E.164 (`+90 536 029 3256`) مع رابط `tel:`.
5. **الإيميلات تكون روابط `mailto:`** ثم تظهر في الـ PDF كـ links فعّالة.
6. **الواتساب:** خزّن الرقم بدون `+` ولا مسافات (مثل `905360293256`) لاستخدامه في `https://wa.me/905360293256`.
7. **العناوين:** خزّنها كـ string + إحداثيات (lat, lng) منفصلة، الـ PDF سيولّد رابط Google Maps تلقائياً.
8. **اللغة:** التقرير دائماً بالعربية، حتى لو كل المصادر بلغات أخرى.

---

## ملاحظات تشغيلية

- **عمق البحث:** اقرأ صفحات Impressum والـ Footer دائماً — هذي مفتاح كل شيء (إيميلات، هواتف، بنوك، أرقام تسجيل).
- **شركات صغيرة:** قد لا تتوفر أرقام مالية رسمية — هذا طبيعي ومقبول.
- **شركات خاصة غير مدرجة:** الإيرادات نادراً ما تُنشر — لا تخمّن.
- **النسخ اللغوية:** الموقع الألماني/التركي قد يحوي معلومات أكثر من الإنجليزي.
- **الصور المُدخَلة:** استخدم vision لاستخراج اسم/شعار/باركود ثم ابحث.
- **الكتالوجات PDF:** إذا وجدت روابط PDF لكتالوجات، احفظ الرابط المباشر — قابل للنقر في التقرير.

---

## بنية الملفات

```
company-intelligence/
├── SKILL.md                    (هذا الملف)
└── references/
    └── build_pdf.py            (مولّد PDF احترافي)
```

اقرأ `references/build_pdf.py` فقط عند الحاجة لتعديل تنسيق PDF.
