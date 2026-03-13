#!/usr/bin/env python3
"""
Lead Scorer — Solar Energy Sales | Erbil, Kurdistan Region of Iraq
Implements Solar BANT scoring — مبني على واقع سوق أربيل.

Solar BANT (بدلاً من Generic BANT):
  B — Budget:    تكلفة الديزل الشهرية (مو funding rounds)
  A — Authority: وصول للمالك / CFO / مدير العمليات
  N — Need:      ساعات الانقطاع + مساحة السطح + اعتماد على الديزل
  T — Timeline:  الصيف / بناء جديد / مولد قديم / استعجال واضح

Usage:
    python3 lead_scorer.py <input.json>
    python3 lead_scorer.py --demo
    python3 lead_scorer.py --format json <input.json>

Input JSON schema: see DEMO_DATA at bottom of file.
"""

import argparse
import json
import sys
from datetime import date


# ---------------------------------------------------------------------------
# Erbil Market Constants — ثوابت سوق أربيل
# ---------------------------------------------------------------------------

ERBIL = {
    "sun_hours_daily":          5.8,    # ساعات شمس فعلية/يوم
    "system_cost_per_kwp":      850,    # دولار/kWp — تكلفة EPC كاملة
    "diesel_price_per_liter":   0.65,   # دولار/لتر — السوق المحلي
    "diesel_kwh_per_liter":     3.0,    # kWh/لتر — كفاءة مولد متوسط
    "diesel_kwh_cost":          0.27,   # دولار/kWh — تكلفة ديزل شاملة (وقود+صيانة)
    "ppa_rate":                 0.12,   # دولار/kWh — سعر PPA
    "govt_kwh_cost":            0.04,   # دولار/kWh — كهرباء حكومية مدعومة
    "savings_factor":           0.65,   # 65% من تكلفة الطاقة يُوفَّر
    "m2_per_kwp":               6.5,    # م² لكل kWp
}

# حد أدنى للتأهل
MIN_DIESEL_MONTHLY   = 500    # دولار/شهر — أقل من هذا ROI طويل جداً
MIN_ROOF_M2          = 50     # م² — أقل من هذا لا نظام مجدي
MIN_OUTAGE_HOURS     = 4      # ساعة/يوم — أقل من هذا حاجة منخفضة

# معاملات القطاع — بعض القطاعات أحوج وأسرع قراراً
SECTOR_MULTIPLIER = {
    "hospital": 1.15,   # حرج للحياة — أعلى أولوية
    "hotel":    1.10,   # عمليات 24/7 — نزلاء لا يتحملون انقطاعاً
    "oil":      1.10,   # مواقع نائية — اعتماد كامل على الديزل
    "factory":  1.05,   # سطح كبير — استهلاك عالٍ
    "mall":     1.05,   # استهلاك عالٍ — صورة العلامة التجارية
    "office":   1.00,
    "farm":     1.00,
    "other":    1.00,
}


# ---------------------------------------------------------------------------
# Solar BANT — كل بُعد 0-25، المجموع 0-100
# ---------------------------------------------------------------------------

def score_budget(sig):
    """B — الميزانية (0-25): كم يصرف على الطاقة شهرياً؟"""
    score = 0
    diesel = sig.get("diesel_cost_monthly", 0)
    elect  = sig.get("electricity_bill_monthly", 0)
    total  = sig.get("total_energy_cost_monthly", 0) or (diesel + elect)

    # تكلفة الطاقة الكلية — المؤشر الرئيسي
    if   total >= 15_000: score += 18   # ROI < سنتين — أولوية قصوى
    elif total >= 5_000:  score += 14   # ROI 2-3 سنوات — ممتاز
    elif total >= 2_000:  score += 10   # ROI 3-4 سنوات — جيد
    elif total >= 1_000:  score += 6    # حدّي — PPA أفضل
    elif total >= 500:    score += 3    # صغير — PPA فقط
    # أقل من 500: لا يستحق متابعة EPC

    # نسبة الاعتماد على الديزل — كلما أعلى = تكلفة أعلى = ROI أفضل
    diesel_ratio = diesel / total if total > 0 else 0
    if   diesel_ratio >= 0.70: score += 5
    elif diesel_ratio >= 0.40: score += 3

    # جاهزية الاستثمار
    if sig.get("can_invest_upfront"):  score += 2
    if sig.get("prefers_zero_capex"):  score += 1   # PPA يحل المشكلة

    return min(score, 25)


def score_authority(sig):
    """A — صانع القرار (0-25): هل وصلنا للشخص الصح؟"""
    score = 0

    # في أربيل: المالك > CFO > مدير العمليات
    if sig.get("owner_identified"):       score += 15
    elif sig.get("cfo_identified"):       score += 10
    elif sig.get("operations_manager"):   score += 6

    # جودة الوصول
    if sig.get("direct_contact"):         score += 6   # واتساب مباشر
    elif sig.get("warm_intro_available"): score += 4   # تعريف عبر معرفة

    return min(score, 25)


def score_need(sig):
    """N — الحاجة (0-25): حدّة مشكلة الطاقة."""
    score = 0

    # ساعات الانقطاع — ألم قابل للقياس
    outage = sig.get("outage_hours_daily", 0)
    if   outage >= 14: score += 10   # أزمة حقيقية — أكثر شيوعاً في صيف أربيل
    elif outage >= 10: score += 8
    elif outage >= 6:  score += 6
    elif outage >= 4:  score += 4
    elif outage > 0:   score += 2

    # مساحة السطح — جدوى تقنية
    roof = sig.get("roof_area_m2", 0)
    if   roof >= 1000: score += 5
    elif roof >= 500:  score += 4
    elif roof >= 200:  score += 3
    elif roof >= 50:   score += 2

    # إشارات نوعية
    if sig.get("diesel_dependency"):  score += 3   # كل طاقته ديزل
    if sig.get("expressed_pain"):     score += 3   # قال بصراحة "عندنا مشكلة"
    if sig.get("operational_impact"): score += 2   # الانقطاع يضر الإيرادات
    if sig.get("has_existing_solar"): score -= 5   # عنده نظام — صعب البيع

    return min(score, 25)


def score_timeline(sig):
    """T — التوقيت (0-25): متى سيشتري؟"""
    score = 0

    # الصيف (مايو-أغسطس): أعلى استهلاك + أعلى ألم في أربيل
    if sig.get("summer_season"):            score += 8

    # فرص ذهبية
    if sig.get("new_construction"):         score += 8   # ابنِ من البداية بشمس
    elif sig.get("expansion_planned"):      score += 5   # توسعة = فرصة طبيعية

    # محفزات التحول
    if sig.get("diesel_contract_ending"):   score += 5   # نقطة تحوّل طبيعية
    if sig.get("generator_needs_replace"):  score += 4   # "استبدل أو اشتري شمس؟"
    if sig.get("expressed_urgency"):        score += 4   # قال صراحةً يريد يتحرك

    return min(score, 25)


# ---------------------------------------------------------------------------
# Grade + تحليل + توصيات
# ---------------------------------------------------------------------------

def grade(score):
    if score >= 90: return "A+"
    if score >= 75: return "A"
    if score >= 60: return "B"
    if score >= 40: return "C"
    return "D"


def contract_recommendation(budget_sig, total_score):
    """EPC أم PPA؟"""
    total  = budget_sig.get("total_energy_cost_monthly", 0) or \
             budget_sig.get("diesel_cost_monthly", 0)
    prefers_zero = budget_sig.get("prefers_zero_capex", False)
    can_invest   = budget_sig.get("can_invest_upfront", True)

    if prefers_zero or not can_invest:
        return "PPA", "العميل يفضل بدون دفع مسبق — PPA يحل المشكلة فوراً"
    if total >= 5_000:
        return "EPC", f"تكلفة الطاقة ${total:,}/شهر = ROI سريع جداً — EPC الأفضل"
    if total >= 2_000:
        return "EPC أو PPA", "كلا النموذجين مجديان — ناقش التدفق النقدي مع العميل"
    return "PPA", "اقترح PPA أولاً لخفض الحاجز المالي"


def action_recommendation(g, b, a, n, t):
    """توصية الإجراء التالي — مخصصة لسوق أربيل."""
    if g == "A+":
        if a >= 20:
            return "🔥 اتصل اليوم — صانع القرار محدد وجاهز. حضّر ROI قبل الاتصال."
        return "🔥 أولوية قصوى — ابحث عن رقم المالك فوراً وتواصل هذا الأسبوع."

    if g == "A":
        if n < 15:
            return "✅ قوي — ركّز على إبراز تكلفة الانقطاع على إيراداته."
        return "✅ قوي — جدّد اجتماعاً + مسح ميداني هذا الأسبوع."

    if g == "B":
        if b < 10:
            return "📊 ميزانية محدودة — ابدأ بـ PPA وأبرز الوفر الشهري الفوري."
        if a < 10:
            return "📊 وصول محدود — ابحث عن معرفة مشتركة تعرّفك على المالك."
        if t < 10:
            return "📊 لا استعجال — أرسل محتوى وفر + اسأل عن انتهاء عقد الديزل."
        return "📊 فرصة جيدة — ابدأ تسلسل التواصل هذا الأسبوع (/sales outreach)."

    if g == "C":
        return "🔄 فاتر — أرسل رسالة واحدة واحتفظ برقمه حتى الصيف القادم."

    return "⏸️ غير مناسب الآن — أضفه للتغذية بعيدة المدى. راجع بعد 90 يوماً."


def quick_roi(budget_sig, need_sig):
    """تقدير ROI سريع بثوابت أربيل."""
    diesel = budget_sig.get("diesel_cost_monthly", 0)
    elect  = budget_sig.get("electricity_bill_monthly", 0)
    total  = budget_sig.get("total_energy_cost_monthly", 0) or (diesel + elect)
    roof   = need_sig.get("roof_area_m2", 0)

    if total <= 0:
        return None

    # حجم النظام من تكلفة الديزل
    if diesel > 0:
        monthly_kwh = diesel / (ERBIL["diesel_price_per_liter"] / ERBIL["diesel_kwh_per_liter"])
        kwp = monthly_kwh / (ERBIL["sun_hours_daily"] * 30)
    else:
        kwp = total / 80  # تقدير احتياطي

    # تقييد بمساحة السطح
    if roof > 0:
        max_kwp = roof / ERBIL["m2_per_kwp"]
        kwp = min(kwp, max_kwp)

    epc           = kwp * ERBIL["system_cost_per_kwp"]
    monthly_save  = total * ERBIL["savings_factor"]
    payback       = epc / (monthly_save * 12) if monthly_save > 0 else 0
    net_10yr      = monthly_save * 12 * 10 - epc
    ppa_monthly   = kwp * ERBIL["sun_hours_daily"] * 30 * ERBIL["ppa_rate"]

    return {
        "system_kwp":       round(kwp, 1),
        "epc_cost":         round(epc, -2),
        "monthly_savings":  round(monthly_save, -1),
        "payback_years":    round(payback, 1),
        "net_10yr":         round(net_10yr, -2),
        "ppa_monthly":      round(ppa_monthly, -1),
    }


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------

def score_lead(data):
    company = data.get("company", "غير محدد")
    sector  = data.get("sector", "other")

    budget    = data.get("budget_signals", {})
    authority = data.get("authority_signals", {})
    need      = data.get("need_signals", {})
    timeline  = data.get("timeline_signals", {})

    b = score_budget(budget)
    a = score_authority(authority)
    n = score_need(need)
    t = score_timeline(timeline)

    raw   = b + a + n + t
    multi = SECTOR_MULTIPLIER.get(sector, 1.0)
    total = min(round(raw * multi), 100)

    g = grade(total)
    contract, c_reason = contract_recommendation(budget, total)
    action = action_recommendation(g, b, a, n, t)
    roi    = quick_roi(budget, need)

    breakdown = {
        "budget":    {"score": b, "max": 25, "label": "الميزانية"},
        "authority": {"score": a, "max": 25, "label": "صانع القرار"},
        "need":      {"score": n, "max": 25, "label": "الحاجة"},
        "timeline":  {"score": t, "max": 25, "label": "التوقيت"},
    }
    weakest = min(breakdown.items(), key=lambda x: x[1]["score"])

    return {
        "company":              company,
        "sector":               sector,
        "solar_bant_score":     total,
        "grade":                g,
        "bant_breakdown":       breakdown,
        "weakest_dimension":    weakest[0],
        "weakest_label":        weakest[1]["label"],
        "weakest_score":        weakest[1]["score"],
        "recommended_contract": contract,
        "contract_reason":      c_reason,
        "recommended_action":   action,
        "roi_estimate":         roi,
        "scored_at":            str(date.today()),
    }


# ---------------------------------------------------------------------------
# Markdown report formatter
# ---------------------------------------------------------------------------

def format_markdown(r):
    g = r["grade"]
    g_emoji = {"A+": "🔥", "A": "✅", "B": "📊", "C": "🔄", "D": "⏸️"}.get(g, "")
    roi = r.get("roi_estimate")

    lines = [
        "# تقييم العميل المحتمل — Solar BANT",
        f"**الشركة:** {r['company']}",
        f"**القطاع:** {r['sector']}",
        f"**التاريخ:** {r['scored_at']}",
        f"**السوق:** أربيل، إقليم كردستان العراق",
        "",
        "---",
        "",
        f"## الدرجة الإجمالية: {r['solar_bant_score']}/100 — {g_emoji} درجة {g}",
        "",
        "| البُعد | الدرجة | التقييم |",
        "|--------|--------|---------|",
    ]

    for dim, val in r["bant_breakdown"].items():
        s = val["score"]
        bar = "█" * (s // 5) + "░" * ((25 - s) // 5)
        flag = " ← أضعف نقطة" if dim == r["weakest_dimension"] else ""
        lines.append(f"| {val['label']} | {s}/25 | {bar}{flag} |")

    lines += [
        "",
        f"**ركّز على:** {r['weakest_label']} ({r['weakest_score']}/25) لرفع الدرجة",
        "",
        "---",
        "",
        f"## العقد المقترح: {r['recommended_contract']}",
        f"> {r['contract_reason']}",
        "",
        "## الإجراء التالي",
        f"> {r['recommended_action']}",
    ]

    if roi:
        lines += [
            "",
            "---",
            "",
            "## تقدير ROI السريع",
            "",
            "| المقياس | القيمة |",
            "|--------|--------|",
            f"| حجم النظام | {roi['system_kwp']} kWp |",
            f"| تكلفة EPC | ${roi['epc_cost']:,} |",
            f"| الوفر الشهري | ${roi['monthly_savings']:,}/شهر |",
            f"| فترة الاسترداد | {roi['payback_years']} سنوات |",
            f"| صافي الوفر (10 سنوات) | ${roi['net_10yr']:,} |",
            f"| فاتورة PPA الشهرية | ${roi['ppa_monthly']:,}/شهر |",
            "",
            f"*للأرقام الدقيقة: `/sales roi \"{r['company']}\"`*",
        ]

    lines += [
        "",
        "---",
        f"*Solar BANT Scorer — أربيل، كردستان | {r['scored_at']}*",
    ]

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Demo data — عينة واقعية من أربيل
# ---------------------------------------------------------------------------

DEMO_DATA = {
    "company": "فندق كارفان أربيل",
    "sector": "hotel",
    "budget_signals": {
        "diesel_cost_monthly":        12000,
        "electricity_bill_monthly":    1500,
        "total_energy_cost_monthly":  13500,
        "can_invest_upfront":          True,
        "prefers_zero_capex":         False,
    },
    "authority_signals": {
        "owner_identified":    True,
        "cfo_identified":     False,
        "operations_manager":  True,
        "direct_contact":      True,
        "warm_intro_available":False,
    },
    "need_signals": {
        "outage_hours_daily":   14,
        "generator_kva":       400,
        "roof_area_m2":       1200,
        "diesel_dependency":   True,
        "has_existing_solar": False,
        "expressed_pain":      True,
        "operational_impact":  True,
    },
    "timeline_signals": {
        "summer_season":           False,
        "new_construction":        False,
        "diesel_contract_ending":   True,
        "generator_needs_replace":  True,
        "expansion_planned":       False,
        "expressed_urgency":        True,
    },
}


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Solar BANT Lead Scorer — أربيل، كردستان العراق",
        epilog="python3 lead_scorer.py prospect.json  |  python3 lead_scorer.py --demo",
    )
    parser.add_argument("input_file", nargs="?", help="ملف JSON للعميل")
    parser.add_argument("--demo",   action="store_true", help="تشغيل بيانات تجريبية")
    parser.add_argument("--format", choices=["json", "markdown"], default="markdown")
    args = parser.parse_args()

    if args.demo:
        data = DEMO_DATA
    elif args.input_file:
        try:
            with open(args.input_file, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            print(f"خطأ: الملف غير موجود: {args.input_file}", file=sys.stderr)
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"خطأ: JSON غير صالح: {e}", file=sys.stderr)
            sys.exit(1)
    elif not sys.stdin.isatty():
        try:
            data = json.load(sys.stdin)
        except json.JSONDecodeError as e:
            print(f"خطأ: JSON غير صالح من stdin: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        print("Solar BANT Lead Scorer — أربيل، كردستان العراق")
        print("الاستخدام:")
        print("  python3 lead_scorer.py <input.json>")
        print("  python3 lead_scorer.py --demo")
        sys.exit(0)

    result = score_lead(data)

    if args.format == "json":
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(format_markdown(result))


if __name__ == "__main__":
    main()
