"""
build_pdf.py — مولّد PDF احترافي لتقارير الشركات
يستخدم WeasyPrint مع تنسيق RTL كامل وروابط فعّالة.
"""

import os
import re
import html as html_lib
from datetime import datetime
from weasyprint import HTML


# ============================================================================
# مساعدات
# ============================================================================

def esc(text):
    """تأمين النص للـ HTML."""
    if text is None or text == "":
        return ""
    return html_lib.escape(str(text))


def na(value, fallback="—"):
    """عرض قيمة فارغة كـ — بشكل أنيق."""
    if value is None or str(value).strip() == "":
        return f'<span class="empty">{fallback}</span>'
    return esc(value)


def make_link(url, label=None, classname=""):
    """إنشاء رابط فعّال."""
    if not url:
        return f'<span class="empty">—</span>'
    label = label or url
    cls = f' class="{classname}"' if classname else ""
    return f'<a href="{esc(url)}"{cls}>{esc(label)}</a>'


def phone_to_e164(phone):
    """تحويل رقم هاتف إلى صيغة E.164 (للاستخدام في tel:)."""
    if not phone:
        return ""
    cleaned = re.sub(r'[^\d+]', '', str(phone))
    if not cleaned.startswith('+'):
        if cleaned.startswith('00'):
            cleaned = '+' + cleaned[2:]
        elif len(cleaned) > 9:
            cleaned = '+' + cleaned
    return cleaned


def make_phone_link(phone, display=None):
    """رابط هاتف فعّال."""
    if not phone:
        return f'<span class="empty">—</span>'
    e164 = phone_to_e164(phone)
    label = display or phone
    return f'<a href="tel:{esc(e164)}" class="ltr"><span class="icon">📞</span> {esc(label)}</a>'


def make_email_link(email):
    """رابط إيميل فعّال."""
    if not email:
        return f'<span class="empty">—</span>'
    return f'<a href="mailto:{esc(email)}" class="ltr"><span class="icon">✉</span> {esc(email)}</a>'


def make_whatsapp_link(number):
    """رابط واتساب فعّال."""
    if not number:
        return f'<span class="empty">—</span>'
    digits = re.sub(r'[^\d]', '', str(number))
    return f'<a href="https://wa.me/{digits}" class="ltr"><span class="icon">💬</span> +{esc(digits)}</a>'


def make_maps_link(lat, lng, label=None):
    """رابط Google Maps فعّال."""
    if not lat or not lng:
        return ""
    label = label or f"{lat}, {lng}"
    return f'<a href="https://maps.google.com/?q={esc(lat)},{esc(lng)}" class="ltr"><span class="icon">📍</span> {esc(label)}</a>'


# أيقونات منصات التواصل (Unicode + ألوان)
PLATFORM_META = {
    "Instagram": {"icon": "📷", "color": "#E4405F"},
    "TikTok":    {"icon": "🎵", "color": "#000000"},
    "LinkedIn":  {"icon": "💼", "color": "#0A66C2"},
    "Facebook":  {"icon": "👥", "color": "#1877F2"},
    "YouTube":   {"icon": "▶",  "color": "#FF0000"},
    "X/Twitter": {"icon": "𝕏",  "color": "#000000"},
    "Twitter":   {"icon": "𝕏",  "color": "#000000"},
    "Xing":      {"icon": "💼", "color": "#006567"},
    "Pinterest": {"icon": "📌", "color": "#BD081C"},
    "Telegram":  {"icon": "✈",  "color": "#0088CC"},
}


# ============================================================================
# توليد أقسام التقرير
# ============================================================================

def section_overview(data):
    o = data.get("overview", {})
    rows = [
        ("الاسم الرسمي",    na(o.get("official_name"))),
        ("الشكل القانوني",   na(o.get("legal_form"))),
        ("سنة التأسيس",      na(o.get("founded_year"))),
        ("بلد التأسيس",      na(o.get("country"))),
        ("المقر الرئيسي",    na(o.get("headquarters"))),
        ("الموقع الإلكتروني", make_link(o.get("website"), o.get("website"))    if o.get("website") else na("")),
        ("البريد الرسمي",     make_email_link(o.get("primary_email"))           if o.get("primary_email") else na("")),
        ("الهاتف الرئيسي",    make_phone_link(o.get("primary_phone"))           if o.get("primary_phone") else na("")),
    ]
    body = "".join(f"<tr><th>{esc(k)}</th><td>{v}</td></tr>" for k, v in rows)
    return f"""
    <section>
      <h2>① نظرة عامة</h2>
      <table class="kv">{body}</table>
    </section>
    """


def section_owners(data):
    owners = data.get("owners", [])
    if not owners or all(not o.get("name") for o in owners):
        return f"""
        <section>
          <h2>② الملاك والإدارة</h2>
          <p class="empty-block">لم تتوفر معلومات موثقة عن الملاك أو الإدارة.</p>
        </section>
        """

    rows = ""
    for o in owners:
        if not o.get("name"):
            continue
        src = make_link(o.get("source"), "المصدر") if o.get("source") else na("")
        rows += f"<tr><td>{esc(o.get('name',''))}</td><td>{esc(o.get('role',''))}</td><td>{src}</td></tr>"

    return f"""
    <section>
      <h2>② الملاك والإدارة</h2>
      <table class="data">
        <thead><tr><th>الاسم</th><th>المنصب</th><th>المصدر</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </section>
    """


def section_employees(data):
    e = data.get("employees", {})
    count = e.get("count", "")
    src = e.get("source", "")
    named = e.get("named_employees", [])

    parts = []
    if count:
        src_part = f' <span class="src">(المصدر: {make_link(src, "رابط")})</span>' if src and src.startswith("http") else (f' <span class="src">(المصدر: {esc(src)})</span>' if src else "")
        parts.append(f'<p><strong>العدد:</strong> {esc(count)}{src_part}</p>')
    else:
        parts.append('<p class="empty-block">لم يتوفر عدد الموظفين.</p>')

    if named:
        items = "".join(f"<li>{esc(n)}</li>" for n in named if n)
        if items:
            parts.append(f'<p><strong>أسماء موثقة علناً:</strong></p><ul class="bullet">{items}</ul>')

    return f"""
    <section>
      <h2>③ الموظفون</h2>
      {''.join(parts)}
    </section>
    """


def section_financials(data):
    fin = data.get("financials", [])
    valid = [f for f in fin if f.get("value")]

    if not valid:
        return """
        <section>
          <h2>④ المعلومات المالية</h2>
          <p class="empty-block">المعلومات المالية غير متوفرة علناً (طبيعي للشركات الخاصة غير المدرجة).</p>
        </section>
        """

    rows = ""
    for f in valid:
        src = make_link(f.get("source"), "رابط") if f.get("source", "").startswith("http") else esc(f.get("source", ""))
        rows += f"<tr><td>{esc(f.get('field',''))}</td><td>{esc(f.get('value',''))}</td><td>{esc(f.get('year',''))}</td><td>{src or '—'}</td></tr>"

    return f"""
    <section>
      <h2>④ المعلومات المالية</h2>
      <table class="data">
        <thead><tr><th>البند</th><th>القيمة</th><th>السنة</th><th>المصدر</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </section>
    """


def section_registrations(data):
    regs = data.get("registrations", [])
    valid = [r for r in regs if r.get("value")]

    if not valid:
        return """
        <section>
          <h2>⑤ التسجيلات والشهادات</h2>
          <p class="empty-block">لم تُعثر على تسجيلات رسمية موثقة علناً.</p>
        </section>
        """

    rows = ""
    for r in valid:
        src = make_link(r.get("source"), "رابط") if r.get("source", "").startswith("http") else esc(r.get("source", ""))
        rows += f'<tr><td>{esc(r.get("type",""))}</td><td class="ltr-cell">{esc(r.get("value",""))}</td><td>{src or "—"}</td></tr>'

    return f"""
    <section>
      <h2>⑤ التسجيلات والشهادات الرسمية</h2>
      <table class="data">
        <thead><tr><th>النوع</th><th>الرقم / التفاصيل</th><th>المصدر</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </section>
    """


def section_business(data):
    b = data.get("business", {})
    rows = [
        ("المجال الرئيسي",   na(b.get("main_activity"))),
        ("المنتجات / الخدمات", na(b.get("products_services"))),
        ("القطاع الصناعي",   na(b.get("industry"))),
        ("الأسواق المستهدفة", na(b.get("target_markets"))),
    ]
    body = "".join(f"<tr><th>{esc(k)}</th><td>{v}</td></tr>" for k, v in rows)
    return f"""
    <section>
      <h2>⑥ النشاط التجاري</h2>
      <table class="kv">{body}</table>
    </section>
    """


def section_import_export(data):
    ie = data.get("import_export", {})
    rows = [
        ("بلدان التصدير",       na(ie.get("export_countries"))),
        ("بلدان الاستيراد",      na(ie.get("import_countries"))),
        ("التسجيل كمصدّر/مستورد", na(ie.get("registered_as"))),
    ]
    body = "".join(f"<tr><th>{esc(k)}</th><td>{v}</td></tr>" for k, v in rows)
    return f"""
    <section>
      <h2>⑦ الاستيراد والتصدير</h2>
      <table class="kv">{body}</table>
    </section>
    """


def section_products(data):
    p = data.get("products", {})
    parts = []

    if p.get("list"):
        parts.append(f'<p><strong>المنتجات/الخدمات:</strong> {esc(p["list"])}</p>')
    if p.get("approximate_count"):
        parts.append(f'<p><strong>العدد التقريبي:</strong> {esc(p["approximate_count"])}</p>')

    catalogs = p.get("catalogs", [])
    valid_cats = [c for c in catalogs if c.get("url")]
    if valid_cats:
        items = "".join(
            f'<li>{make_link(c["url"], c.get("name") or "تنزيل الكتالوج (PDF)", "catalog-link")}</li>'
            for c in valid_cats
        )
        parts.append(f'<p><strong>الكتالوجات:</strong></p><ul class="bullet">{items}</ul>')

    if not parts:
        parts.append('<p class="empty-block">لم تتوفر تفاصيل عن المنتجات أو الكتالوجات.</p>')

    return f"""
    <section>
      <h2>⑧ المنتجات والكتالوجات</h2>
      {''.join(parts)}
    </section>
    """


def section_social(data):
    socials = data.get("social_media", [])
    valid = [s for s in socials if s.get("url") or s.get("handle")]

    if not valid:
        return """
        <section>
          <h2>⑨ وسائل التواصل الاجتماعي</h2>
          <p class="empty-block">لم تُعثر على حسابات تواصل اجتماعي رسمية للشركة.</p>
        </section>
        """

    cards = ""
    for s in valid:
        platform = s.get("platform", "")
        meta = PLATFORM_META.get(platform, {"icon": "🌐", "color": "#666666"})
        url = s.get("url", "")
        handle = s.get("handle", "")
        followers = s.get("followers", "")

        if url:
            link_html = f'<a href="{esc(url)}" class="ltr">{esc(handle or url)}</a>'
        else:
            link_html = f'<span class="ltr">{esc(handle or "—")}</span>'
        followers_html = f'<span class="badge">{esc(followers)} متابع</span>' if followers else ""

        cards += f"""
        <div class="social-card" style="border-right-color: {meta['color']};">
          <div class="social-platform"><span class="social-icon">{meta['icon']}</span> {esc(platform)}</div>
          <div class="social-handle">{link_html}</div>
          <div class="social-meta">{followers_html}</div>
        </div>
        """

    return f"""
    <section>
      <h2>⑨ وسائل التواصل الاجتماعي</h2>
      <div class="social-grid">{cards}</div>
    </section>
    """


def section_contact(data):
    c = data.get("contact", {})
    rows = []

    if c.get("official_email"):
        rows.append(("البريد الرسمي", make_email_link(c["official_email"])))
    if c.get("sales_email"):
        rows.append(("بريد المبيعات", make_email_link(c["sales_email"])))
    if c.get("support_email"):
        rows.append(("بريد الدعم", make_email_link(c["support_email"])))

    for em in (c.get("additional_emails") or []):
        if em:
            rows.append(("بريد إضافي", make_email_link(em)))

    for ph in (c.get("phones") or []):
        if ph.get("number") or ph.get("international"):
            display = ph.get("international") or ph.get("number")
            rows.append((ph.get("label") or "هاتف", make_phone_link(ph.get("international") or ph.get("number"), display)))

    if c.get("whatsapp"):
        rows.append(("واتساب", make_whatsapp_link(c["whatsapp"])))
    if c.get("telegram"):
        tg = c["telegram"].lstrip('@')
        rows.append(("تيليغرام", make_link(f"https://t.me/{tg}", f"@{tg}", "ltr")))
    if c.get("fax"):
        rows.append(("فاكس", f'<span class="ltr">{esc(c["fax"])}</span>'))

    if not rows:
        return """
        <section>
          <h2>⑩ معلومات الاتصال</h2>
          <p class="empty-block">لم تُعثر على معلومات اتصال موثقة.</p>
        </section>
        """

    body = "".join(f"<tr><th>{esc(k)}</th><td>{v}</td></tr>" for k, v in rows)
    return f"""
    <section>
      <h2>⑩ معلومات الاتصال الكاملة</h2>
      <table class="kv">{body}</table>
    </section>
    """


def section_location(data):
    loc = data.get("location", {})
    parts = []

    if loc.get("full_address"):
        parts.append(f'<p><strong>العنوان الكامل:</strong> {esc(loc["full_address"])}</p>')

    geo_rows = []
    for label, key in [("المدينة", "city"), ("الولاية/المنطقة", "state"), ("الدولة", "country"), ("الرمز البريدي", "postal_code")]:
        if loc.get(key):
            geo_rows.append((label, esc(loc[key])))

    if loc.get("lat") and loc.get("lng"):
        geo_rows.append(("الإحداثيات", f'<span class="ltr">{esc(loc["lat"])}, {esc(loc["lng"])}</span>'))
        geo_rows.append(("خرائط Google", make_maps_link(loc["lat"], loc["lng"], "فتح الموقع على الخريطة")))

    if geo_rows:
        body = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in geo_rows)
        parts.append(f'<table class="kv">{body}</table>')

    branches = loc.get("branches", [])
    valid_branches = [b for b in branches if b.get("address") or b.get("name")]
    if valid_branches:
        rows = ""
        for b in valid_branches:
            ph = make_phone_link(b.get("phone")) if b.get("phone") else "—"
            rows += f"<tr><td>{esc(b.get('name',''))}</td><td>{esc(b.get('address',''))}</td><td>{ph}</td></tr>"
        parts.append(f"""
        <h3 class="sub">الفروع</h3>
        <table class="data">
          <thead><tr><th>الفرع</th><th>العنوان</th><th>الهاتف</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
        """)

    if not parts:
        parts.append('<p class="empty-block">لم يتوفر عنوان دقيق للشركة.</p>')

    return f"""
    <section>
      <h2>⑪ الموقع الجغرافي</h2>
      {''.join(parts)}
    </section>
    """


def section_banking(data):
    banks = data.get("banking", [])
    valid = [b for b in banks if b.get("iban") or b.get("bank_name")]

    if not valid:
        return """
        <section>
          <h2>⑫ المعلومات البنكية</h2>
          <p class="empty-block">المعلومات البنكية غير متوفرة (يتم نشرها عادةً للشركات B2B في صفحات Impressum/AGB).</p>
        </section>
        """

    rows = ""
    for b in valid:
        rows += f"""<tr>
            <td>{esc(b.get('bank_name',''))}</td>
            <td class="ltr-cell">{esc(b.get('iban',''))}</td>
            <td class="ltr-cell">{esc(b.get('bic_swift',''))}</td>
            <td>{esc(b.get('currency',''))}</td>
        </tr>"""

    return f"""
    <section>
      <h2>⑫ المعلومات البنكية</h2>
      <table class="data">
        <thead><tr><th>البنك</th><th>IBAN</th><th>BIC / SWIFT</th><th>العملة</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </section>
    """


def section_additional(data):
    additional = data.get("additional", "")
    if not additional or not additional.strip():
        return ""
    paragraphs = "".join(f"<p>{esc(p.strip())}</p>" for p in additional.split('\n') if p.strip())
    return f"""
    <section>
      <h2>⑬ معلومات إضافية</h2>
      {paragraphs}
    </section>
    """


def section_sources(data):
    sources = data.get("sources", [])
    valid = [s for s in sources if s]
    if not valid:
        return ""
    items = "".join(f'<li>{make_link(s, s, "src-link")}</li>' for s in valid)
    return f"""
    <section>
      <h2>⑭ المصادر المُستخدمة</h2>
      <ol class="sources">{items}</ol>
    </section>
    """


# ============================================================================
# CSS الاحترافي
# ============================================================================

CSS_STYLES = """
@page {
  size: A4;
  margin: 1.5cm 1.6cm 2cm 1.6cm;
  @bottom-center {
    content: "صفحة " counter(page) " من " counter(pages);
    font-family: 'Noto Sans Arabic', sans-serif;
    font-size: 9pt;
    color: #888;
  }
  @bottom-right {
    content: "تقرير استخباراتي — مُعد من مصادر علنية موثقة";
    font-family: 'Noto Sans Arabic', sans-serif;
    font-size: 8pt;
    color: #aaa;
  }
}

@page :first {
  margin: 0;
  background: linear-gradient(135deg, #0f3460 0%, #16213e 50%, #1a1a2e 100%);
  @bottom-center { content: ""; }
  @bottom-right { content: ""; }
}

* { box-sizing: border-box; }

body {
  font-family: 'Noto Sans Arabic', 'Arial', sans-serif;
  font-size: 10.5pt;
  line-height: 1.75;
  color: #1a1a2e;
  margin: 0;
}

/* ====== صفحة الغلاف ====== */
.cover {
  height: 27.7cm;     /* A4 height minus tiny safety */
  width: 100%;
  color: white;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 4cm 3cm;
  page-break-after: always;
}
.cover-top {
  font-size: 11pt;
  letter-spacing: 1px;
  opacity: 0.85;
  border-bottom: 2px solid rgba(255,255,255,0.3);
  padding-bottom: 12px;
}
.cover-main h1 {
  font-size: 36pt;
  font-weight: 800;
  margin: 0 0 12px 0;
  line-height: 1.2;
  letter-spacing: -1px;
  background: none;
  padding: 0;
  color: white;
}
.cover-main h1 .ltr-title {
  direction: ltr;
  unicode-bidi: bidi-override;
  display: block;
  text-align: right;
}
.cover-main .subtitle {
  font-size: 16pt;
  opacity: 0.9;
  font-weight: 300;
  margin-bottom: 30px;
}
.cover-source {
  background: rgba(255,255,255,0.08);
  border-right: 4px solid #f0c040;
  padding: 16px 20px;
  border-radius: 6px;
  margin-top: 30px;
}
.cover-source .label { font-size: 10pt; opacity: 0.7; margin-bottom: 4px; }
.cover-source .value { font-size: 13pt; font-weight: 600; word-break: break-all; }
.cover-bottom {
  font-size: 10pt;
  opacity: 0.7;
  display: flex;
  justify-content: space-between;
}

/* ====== الأقسام ====== */
section {
  margin-bottom: 18px;
  page-break-inside: avoid;
}

h2 {
  background: linear-gradient(90deg, #0f3460 0%, #16213e 100%);
  color: white;
  padding: 11px 18px;
  border-radius: 6px;
  font-size: 13pt;
  font-weight: 700;
  margin: 0 0 10px 0;
  border-right: 5px solid #f0c040;
}

h3.sub {
  font-size: 11.5pt;
  color: #0f3460;
  margin: 14px 0 8px 0;
  padding-right: 10px;
  border-right: 3px solid #0f3460;
}

p { margin: 6px 0; }

/* ====== جداول KV (مفتاح: قيمة) ====== */
table.kv {
  width: 100%;
  border-collapse: collapse;
  margin: 4px 0;
}
table.kv th {
  background: #f0f4f8;
  color: #0f3460;
  font-weight: 600;
  text-align: right;
  padding: 9px 14px;
  width: 32%;
  border-bottom: 1px solid #e0e6ed;
  vertical-align: middle;
}
table.kv td {
  padding: 9px 14px;
  border-bottom: 1px solid #e0e6ed;
  vertical-align: middle;
}
table.kv tr:last-child th, table.kv tr:last-child td { border-bottom: none; }

/* ====== جداول البيانات ====== */
table.data {
  width: 100%;
  border-collapse: collapse;
  margin: 4px 0;
  font-size: 10pt;
}
table.data thead th {
  background: #16213e;
  color: white;
  padding: 10px 12px;
  text-align: right;
  font-weight: 600;
}
table.data tbody td {
  padding: 9px 12px;
  border-bottom: 1px solid #eef1f5;
  vertical-align: middle;
}
table.data tbody tr:nth-child(even) td { background: #fafbfd; }
table.data tbody tr:hover td { background: #f0f6ff; }

/* ====== الروابط ====== */
a {
  color: #0066cc;
  text-decoration: none;
  border-bottom: 1px dotted #0066cc;
}
a.catalog-link { font-weight: 600; }
a.src-link { word-break: break-all; font-size: 9.5pt; }

/* ====== LTR للأرقام والإيميلات ====== */
.ltr {
  direction: ltr;
  unicode-bidi: bidi-override;
  display: inline-block;
}
.ltr-cell {
  direction: ltr;
  text-align: right;
  unicode-bidi: bidi-override;
}
.icon { display: inline-block; margin-left: 4px; }

/* ====== الفراغات والشارات ====== */
.empty { color: #b0b0b0; font-style: italic; }
.empty-block {
  background: #fafafa;
  padding: 12px 16px;
  border-radius: 4px;
  color: #888;
  border-right: 3px solid #ddd;
  font-size: 10pt;
}
.badge {
  background: #e8f0fe;
  color: #0066cc;
  padding: 2px 10px;
  border-radius: 12px;
  font-size: 9pt;
  font-weight: 600;
}
.src { font-size: 9pt; color: #666; }

/* ====== شبكة وسائل التواصل ====== */
.social-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px;
}
.social-card {
  background: #fafbfd;
  border: 1px solid #e8ecf1;
  border-right: 4px solid #666;
  border-radius: 6px;
  padding: 10px 14px;
}
.social-platform {
  font-weight: 700;
  font-size: 10.5pt;
  color: #0f3460;
  margin-bottom: 4px;
}
.social-icon { display: inline-block; margin-left: 6px; }
.social-handle { font-size: 10pt; word-break: break-all; }
.social-handle a { font-weight: 500; }
.social-meta { margin-top: 6px; }

/* ====== قوائم ====== */
ul.bullet { padding-right: 22px; margin: 6px 0; }
ul.bullet li { margin-bottom: 4px; }
ol.sources { padding-right: 22px; }
ol.sources li { margin-bottom: 4px; word-break: break-all; }

/* ====== كسر الصفحات ====== */
section { page-break-inside: avoid; }
h2 { page-break-after: avoid; }
table { page-break-inside: auto; }
tr { page-break-inside: avoid; page-break-after: auto; }
"""


# ============================================================================
# الدالة الرئيسية
# ============================================================================

def build_company_pdf(data, output_path):
    """
    بناء PDF احترافي من بيانات الشركة.

    data: dict بالشكل المحدد في SKILL.md
    output_path: المسار الكامل للحفظ (مثل /mnt/user-data/outputs/report.pdf)
    """
    company_name = data.get("company_name", "شركة غير محددة")
    input_source = data.get("input_source", "")
    report_date = data.get("report_date") or datetime.now().strftime("%Y-%m-%d")

    # لف الاسم باتجاه LTR إذا كان لاتينياً (لتجنب انفلات النقاط/الأقواس)
    is_latin_name = bool(re.search(r'[A-Za-z]', company_name)) and not bool(re.search(r'[\u0600-\u06FF]', company_name))
    if is_latin_name:
        company_name_html = f'<span class="ltr-title">{esc(company_name)}</span>'
    else:
        company_name_html = esc(company_name)

    # الغلاف
    cover_html = f"""
    <div class="cover">
      <div class="cover-top">تقرير استخباراتي • Company Intelligence Report</div>
      <div class="cover-main">
        <h1>{company_name_html}</h1>
        <div class="subtitle">دراسة شاملة من مصادر علنية موثقة</div>
        <div class="cover-source">
          <div class="label">مصدر البحث</div>
          <div class="value">{esc(input_source) if input_source else '—'}</div>
        </div>
      </div>
      <div class="cover-bottom">
        <div>تاريخ التقرير: {esc(report_date)}</div>
        <div>سرّي ومُعد للاستخدام الداخلي</div>
      </div>
    </div>
    """

    # المحتوى
    content_html = "".join([
        section_overview(data),
        section_owners(data),
        section_employees(data),
        section_financials(data),
        section_registrations(data),
        section_business(data),
        section_import_export(data),
        section_products(data),
        section_social(data),
        section_contact(data),
        section_location(data),
        section_banking(data),
        section_additional(data),
        section_sources(data),
    ])

    full_html = f"""<!DOCTYPE html>
<html dir="rtl" lang="ar">
<head>
<meta charset="utf-8">
<title>تقرير {esc(company_name)}</title>
<style>{CSS_STYLES}</style>
</head>
<body>
{cover_html}
{content_html}
</body>
</html>
"""

    # توليد PDF
    HTML(string=full_html).write_pdf(output_path)

    return output_path


# ============================================================================
# مثال للاختبار
# ============================================================================

if __name__ == "__main__":
    # بيانات تجريبية للتأكد من جودة الإخراج
    sample = {
        "company_name": "Beispiel Maschinenbau GmbH & Co. KG",
        "input_source": "https://www.example-maschinenbau.de",
        "report_date": "2026-05-07",
        "overview": {
            "official_name": "Beispiel Maschinenbau GmbH & Co. KG",
            "legal_form": "SE & Co. KG",
            "founded_year": "1935",
            "country": "ألمانيا",
            "headquarters": "Musterstadt",
            "website": "https://www.example-maschinenbau.de",
            "primary_email": "info@example-maschinenbau.de",
            "primary_phone": "+49 30 0000000",
        },
        "owners": [
            {"name": "Erika Beispiel", "role": "المدير التنفيذي (الرئيس)", "source": "https://www.example-maschinenbau.de/unternehmen/impressum.html"},
            {"name": "Max Muster", "role": "Geschäftsführer", "source": "https://www.example-maschinenbau.de/unternehmen/impressum.html"},
            {"name": "Jana Probe", "role": "Geschäftsführer", "source": "https://www.example-maschinenbau.de/unternehmen/impressum.html"},
        ],
        "registrations": [
            {"type": "السجل التجاري (HRB)", "value": "Musterstadt HRB 000000", "source": "https://www.example-maschinenbau.de/unternehmen/impressum.html"},
            {"type": "VAT (USt-IdNr)", "value": "DE 000000000", "source": "Impressum"},
            {"type": "GLN", "value": "0000000000000", "source": "Impressum"},
            {"type": "WEEE", "value": "DE00000000", "source": "Impressum"},
        ],
        "social_media": [
            {"platform": "Instagram", "handle": "@example", "url": "https://instagram.com/example", "followers": "180K"},
            {"platform": "LinkedIn", "handle": "Example", "url": "https://linkedin.com/company/example", "followers": "250K"},
            {"platform": "YouTube", "handle": "Example Worldwide", "url": "https://youtube.com/@example", "followers": "85K"},
            {"platform": "Facebook", "handle": "Example", "url": "https://facebook.com/example", "followers": "1.2M"},
        ],
        "contact": {
            "official_email": "info@example-maschinenbau.de",
            "phones": [
                {"label": "هاتف رئيسي", "international": "+49 30 0000000"},
                {"label": "خدمة العملاء", "international": "+49 30 0000001"},
            ],
            "whatsapp": "",
            "fax": "+49 30 0000002",
        },
        "location": {
            "full_address": "Musterstraße 1, 12345 Musterstadt, Deutschland",
            "city": "Musterstadt",
            "country": "ألمانيا",
            "postal_code": "12345",
            "lat": "48.8783",
            "lng": "9.4055",
        },
        "business": {
            "main_activity": "تصنيع أنظمة التنظيف الاحترافية والمنزلية",
            "products_services": "غسالات ضغط عالي، مكانس كهربائية، آلات تنظيف صناعية، روبوتات",
            "industry": "الأجهزة الصناعية والاستهلاكية",
            "target_markets": "أكثر من 80 دولة حول العالم",
        },
        "sources": [
            "https://www.example-maschinenbau.de/unternehmen/impressum.html",
            "https://de.wikipedia.org/wiki/K%C3%A4rcher_(Unternehmen)",
            "https://www.example-maschinenbau.de/unternehmen.html",
        ],
    }

    out = build_company_pdf(sample, "/tmp/sample_report.pdf")
    print(f"تم: {out}")
