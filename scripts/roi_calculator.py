#!/usr/bin/env python3
"""
Solar ROI Calculator for Erbil, Kurdistan Region of Iraq
حاسبة العائد على الاستثمار - الطاقة الشمسية - أربيل

Usage:
    python roi_calculator.py --consumption 50000 --diesel-hours 14 --generator-kva 200
    python roi_calculator.py --interactive
"""

import argparse
import json
from datetime import datetime

# ===== ثوابت السوق الأربيلي =====
ERBIL_MARKET = {
    "sun_hours_daily": 5.8,          # متوسط ساعات الشمس الفعّالة يومياً في أربيل
    "sun_hours_annual": 2800,         # إجمالي ساعات الشمس السنوية
    "panel_degradation_rate": 0.005,  # معدل تدهور الأداء السنوي (0.5%)
    "system_lifetime_years": 25,      # العمر الافتراضي للنظام
    "govt_electricity_price": 0.04,   # سعر الكهرباء الحكومية $/kWh (مدعوم)
    "diesel_price_per_liter": 0.65,   # سعر الديزل في أربيل $/لتر
    "generator_efficiency": 3.0,      # kWh لكل لتر ديزل (مولد متوسط)
    "generator_maintenance_pct": 0.15, # نسبة الصيانة من تكلفة الوقود
    "solar_cost_per_kwp": 850,        # تكلفة النظام الشمسي $/kWp (EPC كامل في أربيل)
    "ppa_rate_per_kwh": 0.12,         # سعر PPA المقترح $/kWh
    "annual_electricity_increase": 0.05, # معدل ارتفاع أسعار الطاقة سنوياً
}


def calculate_diesel_cost(generator_kva: float, hours_per_day: float) -> dict:
    """
    حساب تكلفة تشغيل المولد يومياً وشهرياً وسنوياً
    """
    # استهلاك الوقود: مولد عادي يستهلك ~0.27 لتر/kWh
    fuel_consumption_per_hour = generator_kva * 0.27  # لتر/ساعة عند حمل 75%
    daily_fuel_liters = fuel_consumption_per_hour * hours_per_day
    monthly_fuel_liters = daily_fuel_liters * 30
    annual_fuel_liters = daily_fuel_liters * 365

    fuel_cost_monthly = monthly_fuel_liters * ERBIL_MARKET["diesel_price_per_liter"]
    maintenance_cost_monthly = fuel_cost_monthly * ERBIL_MARKET["generator_maintenance_pct"]
    total_monthly = fuel_cost_monthly + maintenance_cost_monthly

    kwh_from_generator_monthly = (
        generator_kva * 0.75 * hours_per_day * 30  # 75% load factor
    )

    return {
        "generator_kva": generator_kva,
        "hours_per_day": hours_per_day,
        "daily_fuel_liters": round(daily_fuel_liters, 1),
        "monthly_fuel_liters": round(monthly_fuel_liters, 1),
        "fuel_cost_monthly": round(fuel_cost_monthly, 0),
        "maintenance_cost_monthly": round(maintenance_cost_monthly, 0),
        "total_monthly": round(total_monthly, 0),
        "total_annual": round(total_monthly * 12, 0),
        "kwh_monthly": round(kwh_from_generator_monthly, 0),
        "effective_cost_per_kwh": round(total_monthly / kwh_from_generator_monthly, 3) if kwh_from_generator_monthly > 0 else 0,
    }


def calculate_solar_system(monthly_consumption_kwh: float, coverage_pct: float = 0.70) -> dict:
    """
    حساب حجم النظام الشمسي المطلوب وتكلفته
    """
    target_monthly_kwh = monthly_consumption_kwh * coverage_pct
    target_annual_kwh = target_monthly_kwh * 12

    # حجم النظام = الإنتاج السنوي / ساعات الشمس السنوية
    system_kwp = target_annual_kwh / ERBIL_MARKET["sun_hours_annual"]

    # تكلفة النظام
    epc_cost = system_kwp * ERBIL_MARKET["solar_cost_per_kwp"]

    # مساحة السطح المطلوبة: ~6.5 م² لكل kWp
    roof_area_m2 = system_kwp * 6.5

    return {
        "system_kwp": round(system_kwp, 1),
        "monthly_production_kwh": round(target_monthly_kwh, 0),
        "annual_production_kwh": round(target_annual_kwh, 0),
        "coverage_percentage": coverage_pct * 100,
        "epc_total_cost": round(epc_cost, 0),
        "roof_area_required_m2": round(roof_area_m2, 0),
        "number_of_panels_approx": round(system_kwp / 0.55, 0),  # افتراض 550W/لوح
    }


def calculate_roi(
    monthly_consumption_kwh: float,
    govt_electricity_monthly_kwh: float,
    generator_kva: float,
    generator_hours_per_day: float,
    coverage_pct: float = 0.70,
) -> dict:
    """
    الحساب الكامل للعائد على الاستثمار
    """
    # 1. تكاليف الطاقة الحالية
    diesel = calculate_diesel_cost(generator_kva, generator_hours_per_day)
    govt_cost_monthly = govt_electricity_monthly_kwh * ERBIL_MARKET["govt_electricity_price"]
    total_energy_cost_monthly = diesel["total_monthly"] + govt_cost_monthly

    # 2. حجم النظام الشمسي
    solar = calculate_solar_system(monthly_consumption_kwh, coverage_pct)

    # 3. الوفورات مع النظام الشمسي
    # الطاقة الشمسية تغني عن الديزل أولاً (الأغلى)
    solar_monthly_kwh = solar["monthly_production_kwh"]
    diesel_kwh_monthly = diesel["kwh_monthly"]

    if solar_monthly_kwh <= diesel_kwh_monthly:
        diesel_savings_monthly = solar_monthly_kwh * diesel["effective_cost_per_kwh"]
        govt_savings_monthly = 0
    else:
        diesel_savings_monthly = diesel_kwh_monthly * diesel["effective_cost_per_kwh"]
        remaining_solar = solar_monthly_kwh - diesel_kwh_monthly
        govt_savings_monthly = min(remaining_solar, govt_electricity_monthly_kwh) * ERBIL_MARKET["govt_electricity_price"]

    total_monthly_savings = diesel_savings_monthly + govt_savings_monthly
    total_annual_savings = total_monthly_savings * 12

    # 4. فترة الاسترداد
    if total_annual_savings > 0:
        payback_years = solar["epc_total_cost"] / total_annual_savings
    else:
        payback_years = 99

    # 5. حساب 25 سنة
    cumulative_savings = []
    cumulative = -solar["epc_total_cost"]  # الاستثمار الأولي سالب
    annual_savings_year = total_annual_savings

    for year in range(1, 26):
        # أسعار الطاقة ترتفع سنوياً
        annual_savings_year *= (1 + ERBIL_MARKET["annual_electricity_increase"])
        # الألواح تتدهور قليلاً كل سنة
        degradation_factor = (1 - ERBIL_MARKET["panel_degradation_rate"]) ** year
        year_savings = annual_savings_year * degradation_factor
        cumulative += year_savings
        cumulative_savings.append({
            "year": year,
            "annual_savings": round(year_savings, 0),
            "cumulative": round(cumulative, 0),
        })

    total_20yr_savings = sum(y["annual_savings"] for y in cumulative_savings[:20])
    total_25yr_savings = sum(y["annual_savings"] for y in cumulative_savings)
    net_profit_25yr = total_25yr_savings - solar["epc_total_cost"]
    roi_25yr = (net_profit_25yr / solar["epc_total_cost"]) * 100 if solar["epc_total_cost"] > 0 else 0

    # 6. تحليل PPA
    ppa_monthly_cost = solar_monthly_kwh * ERBIL_MARKET["ppa_rate_per_kwh"]
    ppa_monthly_savings = total_energy_cost_monthly - (total_energy_cost_monthly - diesel_savings_monthly - govt_savings_monthly) - ppa_monthly_cost + total_monthly_savings - ppa_monthly_cost

    return {
        "summary": {
            "current_energy_cost_monthly": round(total_energy_cost_monthly, 0),
            "current_energy_cost_annual": round(total_energy_cost_monthly * 12, 0),
            "solar_system_kwp": solar["system_kwp"],
            "epc_investment": solar["epc_total_cost"],
            "monthly_savings_epc": round(total_monthly_savings, 0),
            "annual_savings_epc": round(total_annual_savings, 0),
            "payback_years": round(payback_years, 1),
            "roi_25_years_pct": round(roi_25yr, 0),
            "net_profit_25_years": round(net_profit_25yr, 0),
            "ppa_monthly_cost": round(ppa_monthly_cost, 0),
            "ppa_monthly_savings_vs_current": round(total_monthly_savings - ppa_monthly_cost, 0),
        },
        "diesel_analysis": diesel,
        "solar_system": solar,
        "yearly_projections": cumulative_savings,
        "market_assumptions": ERBIL_MARKET,
    }


def format_report(data: dict, client_name: str = "العميل") -> str:
    """
    تنسيق التقرير كنص markdown
    """
    s = data["summary"]
    d = data["diesel_analysis"]
    sol = data["solar_system"]

    report = f"""# تقرير تحليل الجدوى المالية — الطاقة الشمسية
# ROI Analysis Report — Solar Energy System

**العميل / Client:** {client_name}
**التاريخ / Date:** {datetime.now().strftime("%Y-%m-%d")}
**الموقع / Location:** أربيل، إقليم كردستان العراق

---

## ملخص تنفيذي

| المقياس | القيمة |
|--------|--------|
| تكلفة الطاقة الحالية | **${s['current_energy_cost_monthly']:,.0f}/شهر** |
| حجم النظام الشمسي المقترح | **{sol['system_kwp']} kWp** |
| تكلفة نظام EPC الكاملة | **${s['epc_investment']:,.0f}** |
| الوفر الشهري (EPC) | **${s['monthly_savings_epc']:,.0f}/شهر** |
| الوفر السنوي (EPC) | **${s['annual_savings_epc']:,.0f}/سنة** |
| **فترة الاسترداد** | **{s['payback_years']} سنوات** |
| صافي الربح على 25 سنة | **${s['net_profit_25_years']:,.0f}** |
| العائد على الاستثمار (25 سنة) | **{s['roi_25_years_pct']:.0f}%** |

---

## تحليل تكاليف الطاقة الحالية

### المولد الديزل
| البند | القيمة |
|-------|--------|
| قدرة المولد | {d['generator_kva']} kVA |
| ساعات التشغيل اليومية | {d['hours_per_day']} ساعة |
| استهلاك الوقود الشهري | {d['monthly_fuel_liters']:,.0f} لتر |
| تكلفة الوقود الشهرية | ${d['fuel_cost_monthly']:,.0f} |
| تكلفة الصيانة الشهرية | ${d['maintenance_cost_monthly']:,.0f} |
| **إجمالي تكلفة المولد الشهرية** | **${d['total_monthly']:,.0f}** |
| التكلفة الفعلية لكل kWh | ${d['effective_cost_per_kwh']:.3f} |

---

## مواصفات النظام الشمسي المقترح

| البند | القيمة |
|-------|--------|
| قدرة النظام | {sol['system_kwp']} kWp |
| الإنتاج الشهري المتوقع | {sol['monthly_production_kwh']:,.0f} kWh |
| الإنتاج السنوي المتوقع | {sol['annual_production_kwh']:,.0f} kWh |
| نسبة تغطية الاستهلاك | {sol['coverage_percentage']:.0f}% |
| مساحة السطح المطلوبة | ~{sol['roof_area_required_m2']} م² |
| عدد الألواح التقريبي | ~{sol['number_of_panels_approx']:.0f} لوح (550W) |

---

## مقارنة خيارات التعاقد

### خيار 1: EPC (شراء النظام)
- **التكلفة الأولية:** ${s['epc_investment']:,.0f}
- **الوفر الشهري:** ${s['monthly_savings_epc']:,.0f}
- **فترة الاسترداد:** {s['payback_years']} سنوات
- **الربح الصافي بعد 25 سنة:** ${s['net_profit_25_years']:,.0f}

### خيار 2: PPA (دفع لكل kWh)
- **الدفعة المقدمة:** رمزية (تأمين فقط)
- **الفاتورة الشهرية:** ${s['ppa_monthly_cost']:,.0f}
- **الوفر الشهري الفوري مقارنة بالوضع الحالي:** ${s['ppa_monthly_savings_vs_current']:,.0f}
- **سعر الكهرباء الشمسية:** ${ERBIL_MARKET['ppa_rate_per_kwh']}/kWh (مقابل ${d['effective_cost_per_kwh']:.3f}/kWh للديزل)

---

## توقعات التدفق النقدي (EPC) — 10 سنوات أولى

| السنة | الوفر السنوي | الرصيد التراكمي |
|-------|------------|----------------|"""

    for proj in data["yearly_projections"][:10]:
        status = "✅ استُرد" if proj["cumulative"] >= 0 else "📊"
        report += f"\n| {proj['year']} | ${proj['annual_savings']:,.0f} | ${proj['cumulative']:,.0f} {status} |"

    report += f"""

---

## افتراضات الحساب

| المعامل | القيمة | المصدر |
|--------|--------|--------|
| متوسط ساعات الشمس اليومية | {ERBIL_MARKET['sun_hours_daily']} ساعة | قياسات أربيل |
| سعر الديزل | ${ERBIL_MARKET['diesel_price_per_liter']}/لتر | السوق المحلي |
| كفاءة المولد | {ERBIL_MARKET['generator_efficiency']} kWh/لتر | معيار الصناعة |
| تكلفة النظام الشمسي | ${ERBIL_MARKET['solar_cost_per_kwp']}/kWp | تكلفة EPC كاملة في أربيل |
| معدل ارتفاع أسعار الطاقة | {ERBIL_MARKET['annual_electricity_increase']*100:.0f}%/سنة | توقع محافظ |
| معدل تدهور الألواح | {ERBIL_MARKET['panel_degradation_rate']*100:.1f}%/سنة | ضمان المصنّع |

---

*تقرير صادر تلقائياً بواسطة Solar ROI Calculator — أربيل، كردستان العراق*
*هذا تقدير مبدئي. الأرقام الدقيقة تتطلب مسحاً ميدانياً.*
"""
    return report


def interactive_mode():
    """وضع الإدخال التفاعلي"""
    print("\n" + "="*60)
    print("🌞 حاسبة الطاقة الشمسية — أربيل، كردستان العراق")
    print("="*60 + "\n")

    client_name = input("اسم العميل / المنشأة: ").strip() or "عميل"
    
    try:
        monthly_consumption = float(input("الاستهلاك الشهري الإجمالي (kWh): "))
        govt_kwh = float(input("منه من الكهرباء الحكومية (kWh/شهر): "))
        generator_kva = float(input("قدرة المولد الرئيسي (kVA): "))
        generator_hours = float(input("ساعات تشغيل المولد يومياً: "))
        coverage = float(input("نسبة التغطية المطلوبة (مثال: 0.7 = 70%): ") or "0.7")
    except ValueError:
        print("خطأ في الإدخال. الرجاء إدخال أرقام صحيحة.")
        return

    print("\nجاري الحساب...")
    result = calculate_roi(monthly_consumption, govt_kwh, generator_kva, generator_hours, coverage)
    report = format_report(result, client_name)
    
    print(report)

    # حفظ التقرير
    filename = f"ROI-{client_name.replace(' ', '-')}-{datetime.now().strftime('%Y%m%d')}.md"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"\n✅ تم حفظ التقرير في: {filename}")

    # حفظ JSON
    json_filename = filename.replace(".md", ".json")
    with open(json_filename, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"✅ تم حفظ البيانات في: {json_filename}")


def main():
    parser = argparse.ArgumentParser(
        description="Solar ROI Calculator for Erbil, Iraq",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
أمثلة:
  python roi_calculator.py --consumption 50000 --govt-kwh 15000 --generator-kva 200 --diesel-hours 14
  python roi_calculator.py --interactive
  python roi_calculator.py --consumption 100000 --govt-kwh 30000 --generator-kva 500 --diesel-hours 16 --client "فندق برج أربيل" --coverage 0.8
        """
    )
    
    parser.add_argument("--consumption", type=float, help="الاستهلاك الشهري الإجمالي (kWh)")
    parser.add_argument("--govt-kwh", type=float, help="الاستهلاك من الكهرباء الحكومية (kWh/شهر)", default=0)
    parser.add_argument("--generator-kva", type=float, help="قدرة المولد (kVA)")
    parser.add_argument("--diesel-hours", type=float, help="ساعات تشغيل المولد يومياً")
    parser.add_argument("--coverage", type=float, default=0.70, help="نسبة التغطية الشمسية (0.0-1.0)")
    parser.add_argument("--client", type=str, default="العميل", help="اسم العميل")
    parser.add_argument("--interactive", action="store_true", help="وضع الإدخال التفاعلي")
    parser.add_argument("--output", type=str, help="اسم ملف الإخراج")

    args = parser.parse_args()

    if args.interactive:
        interactive_mode()
        return

    if not all([args.consumption, args.generator_kva, args.diesel_hours]):
        parser.print_help()
        print("\n⚠️  مطلوب: --consumption و --generator-kva و --diesel-hours")
        print("أو استخدم: --interactive")
        return

    result = calculate_roi(
        args.consumption,
        args.govt_kwh,
        args.generator_kva,
        args.diesel_hours,
        args.coverage,
    )

    report = format_report(result, args.client)
    print(report)

    output_file = args.output or f"ROI-{args.client.replace(' ', '-')}-{datetime.now().strftime('%Y%m%d')}.md"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"\n✅ تم حفظ التقرير في: {output_file}")


if __name__ == "__main__":
    main()
