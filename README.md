# فريق مبيعات الطاقة الشمسية بالذكاء الاصطناعي
# AI Solar Sales Team — EPC & PPA | Erbil, Kurdistan Region of Iraq

نظام ذكاء اصطناعي متخصص لمبيعات أنظمة الطاقة الشمسية في أربيل — يعمل داخل Claude Code.

---

## المشكلة التي يحلّها

| المشكلة | الحقيقة |
|--------|--------|
| انقطاع الكهرباء | 8-18 ساعة يومياً في أربيل |
| تكلفة الديزل | $500 - $50,000 شهرياً حسب حجم المنشأة |
| أشعة الشمس | 2,800-3,000 ساعة/سنة — من أفضل مناطق الشرق الأوسط |
| السوق | مرحلة النمو المبكر = فرصة تنافسية ضخمة |

---

## الأوامر المتاحة

| الأمر | الوصف | الملف الناتج |
|-------|-------|-------------|
| `/sales prospect <عميل>` | تحليل كامل — 5 وكلاء موازيون | PROSPECT-ANALYSIS.md |
| `/sales quick <عميل>` | لمحة سريعة 60 ثانية | طرفية |
| `/sales research <عميل>` | بحث الشركة والاستهلاك | COMPANY-RESEARCH.md |
| `/sales qualify <عميل>` | تأهيل Solar BANT | LEAD-QUALIFICATION.md |
| `/sales contacts <عميل>` | صانعو القرار | DECISION-MAKERS.md |
| `/sales outreach <عميل>` | رسائل عربي/كردي/إنجليزي | OUTREACH-SEQUENCE.md |
| `/sales followup <عميل>` | رسائل المتابعة | FOLLOWUP-SEQUENCE.md |
| `/sales prep <عميل>` | تحضير الاجتماع | MEETING-PREP.md |
| `/sales proposal <عميل> epc\|ppa` | عرض EPC أو PPA | CLIENT-PROPOSAL.md |
| `/sales objections <موضوع>` | دليل الاعتراضات | OBJECTION-PLAYBOOK.md |
| `/sales icp <وصف>` | ملف العميل المثالي | IDEAL-CUSTOMER-PROFILE.md |
| `/sales competitors <منطقة>` | استخبارات تنافسية | COMPETITIVE-INTEL.md |
| `/sales roi <عميل>` | حساب العائد والاسترداد | ROI-ANALYSIS.md |
| `/sales survey <عميل>` | تنظيم المسح الميداني | SITE-SURVEY.md |
| `/sales report` | تقرير خط الأنابيب | SALES-REPORT.md |
| `/sales report-pdf` | تقرير PDF | SALES-REPORT-*.pdf |

---

## هيكل المشروع

```
ai-sales-team-solar-erbil/
│
├── sales/SKILL.md                    ← المنسق الرئيسي (جميع الأوامر)
│
├── agents/                           ← 5 وكلاء موازيون
│   ├── sales-company.md              ← بحث الشركة + استهلاك الطاقة (25%)
│   ├── sales-contacts.md             ← صانعو القرار في أربيل (20%)
│   ├── sales-opportunity.md          ← Solar BANT + EPC/PPA (25%)
│   ├── sales-competitive.md          ← المنافسون في السوق المحلي (15%)
│   └── sales-strategy.md             ← تواصل بـ3 لغات + واتساب (15%)
│
├── skills/                           ← 15 مهارة فرعية
│   ├── sales-prospect/               ← منسق التحليل الكامل
│   ├── sales-research/               ← بحث الشركة
│   ├── sales-qualify/                ← Solar BANT
│   ├── sales-contacts/               ← صانعو القرار
│   ├── sales-outreach/               ← رسائل التواصل
│   ├── sales-followup/               ← رسائل المتابعة
│   ├── sales-prep/                   ← تحضير الاجتماعات
│   ├── sales-proposal/               ← عروض EPC & PPA
│   ├── sales-objections/             ← دليل الاعتراضات
│   ├── sales-icp/                    ← ملف العميل المثالي
│   ├── sales-competitors/            ← استخبارات السوق
│   ├── sales-report/                 ← تقرير خط الأنابيب
│   ├── sales-report-pdf/             ← تقرير PDF
│   ├── solar-roi/                    ← حاسبة العائد 🆕
│   └── solar-survey/                 ← المسح الميداني 🆕
│
├── scripts/
│   ├── analyze_prospect.py
│   ├── lead_scorer.py
│   ├── contact_finder.py
│   ├── generate_pdf_report.py
│   └── roi_calculator.py             ← حاسبة ROI مخصصة لأربيل 🆕
│
├── templates/
│   ├── outreach-cold.md              ← 5 رسائل واتساب (عربي/كردي/إنجليزي)
│   ├── outreach-warm.md              ← رسائل دافئة بالمعرفة المشتركة
│   ├── outreach-referral.md          ← رسائل الإحالة
│   ├── meeting-prep.md               ← قالب تحضير الاجتماع
│   ├── proposal-template.md          ← عرض EPC & PPA كامل 🔄
│   └── objection-playbook.md         ← 15 اعتراض بسياق أربيل 🔄
│
└── install.sh / uninstall.sh
```

---

## مثال سريع

```
> /sales prospect "فندق كرملس أربيل"

تشغيل 5 وكلاء موازيين...
  ✓ بحث الشركة           — تكلفة طاقة ~$18,000/شهر
  ✓ صانعو القرار          — المالك: [الاسم] | واتساب متاح
  ✓ تقييم الفرصة (BANT)  — 82/100 | EPC موصى به
  ✓ التحليل التنافسي     — لا منافس حالي
  ✓ استراتيجية التواصل   — واتساب + رسائل عربية جاهزة

┌─────────────────────────────────────────┐
│  درجة العميل: 84/100                    │
│  التصنيف: A — عميل قوي                 │
│  نموذج العقد: EPC                       │
│  الوفر المتوقع: ~$12,000/شهر           │
│  فترة الاسترداد: ~2.1 سنة              │
└─────────────────────────────────────────┘

الرسالة الافتتاحية جاهزة للنسخ واللصق ⬇️
```

---

## التثبيت

```bash
git clone https://github.com/zubair-trabzada/ai-sales-team-claude.git
cd ai-sales-team-claude
./install.sh
pip install -r requirements.txt --break-system-packages
```

---

**MIT License** · مخصص لسوق الطاقة الشمسية في أربيل، كردستان العراق
