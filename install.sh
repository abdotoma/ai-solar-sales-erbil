#!/bin/bash
# ============================================================================
# فريق مبيعات الطاقة الشمسية — مثبّت السكيلز لـ Claude Code
# Solar Energy Sales Team — Claude Code Skills Installer
# أربيل، إقليم كردستان العراق | Erbil, Kurdistan Region of Iraq
# 
# 15 Skills · 5 Agents · 5 Scripts · EPC & PPA
# ============================================================================
set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
ORANGE='\033[0;33m'
NC='\033[0m'

echo ""
echo -e "${ORANGE}╔══════════════════════════════════════════════════════════════╗${NC}"
echo -e "${ORANGE}║                                                              ║${NC}"
echo -e "${ORANGE}║${NC}   ${CYAN}☀ فريق مبيعات الطاقة الشمسية — Claude Code${NC}              ${ORANGE}║${NC}"
echo -e "${ORANGE}║${NC}   ${GREEN}Solar Sales Agent · Erbil · EPC & PPA${NC}                    ${ORANGE}║${NC}"
echo -e "${ORANGE}║${NC}   ${GREEN}15 Skills · 5 Agents · 5 Scripts · PDF Reports${NC}           ${ORANGE}║${NC}"
echo -e "${ORANGE}║                                                              ║${NC}"
echo -e "${ORANGE}╚══════════════════════════════════════════════════════════════╝${NC}"
echo ""

# ---------------------------------------------------------------------------
# Detect source directory — must run from project root
# ---------------------------------------------------------------------------
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ ! -d "$SCRIPT_DIR/sales" ] || [ ! -d "$SCRIPT_DIR/skills" ]; then
    echo -e "${RED}خطأ: شغّل install.sh من داخل مجلد solar-sales-agent${NC}"
    echo -e "${RED}Error: Run install.sh from inside the solar-sales-agent directory${NC}"
    echo ""
    echo "  cd solar-sales-agent"
    echo "  bash install.sh"
    exit 1
fi

SOURCE_DIR="$SCRIPT_DIR"
echo -e "${GREEN}المصدر / Source:${NC} $SOURCE_DIR"
echo ""

# ---------------------------------------------------------------------------
# Target directories
# ---------------------------------------------------------------------------
SKILLS_DIR="$HOME/.claude/skills"
AGENTS_DIR="$HOME/.claude/agents"

# ---------------------------------------------------------------------------
# Check for Claude Code
# ---------------------------------------------------------------------------
echo -e "${BLUE}التحقق من المتطلبات / Checking prerequisites...${NC}"
if command -v claude &>/dev/null; then
    echo -e "  ${GREEN}✓${NC} Claude Code موجود / found"
else
    echo -e "  ${YELLOW}⚠${NC} Claude Code CLI غير موجود (السكيلز ستُثبَّت على أي حال)"
fi

# ---------------------------------------------------------------------------
# Create directories
# ---------------------------------------------------------------------------
echo -e "${BLUE}إنشاء المجلدات / Creating directories...${NC}"

mkdir -p "$SKILLS_DIR/sales/scripts"
mkdir -p "$SKILLS_DIR/sales/templates"
mkdir -p "$AGENTS_DIR"

echo -e "  ${GREEN}✓${NC} $SKILLS_DIR/sales/scripts"
echo -e "  ${GREEN}✓${NC} $AGENTS_DIR"

# ---------------------------------------------------------------------------
# Install main skill orchestrator
# ---------------------------------------------------------------------------
echo ""
echo -e "${BLUE}تثبيت المنسّق الرئيسي / Installing orchestrator...${NC}"

INSTALL_COUNT=0

if [ -f "$SOURCE_DIR/sales/SKILL.md" ]; then
    cp "$SOURCE_DIR/sales/SKILL.md" "$SKILLS_DIR/sales/SKILL.md"
    echo -e "  ${GREEN}✓${NC} sales (المنسّق الرئيسي / orchestrator)"
    INSTALL_COUNT=$((INSTALL_COUNT + 1))
else
    echo -e "  ${RED}✗${NC} sales/SKILL.md غير موجود — تحقق من المجلد"
fi

# ---------------------------------------------------------------------------
# Install 15 sub-skills
# ---------------------------------------------------------------------------
echo ""
echo -e "${BLUE}تثبيت السكيلز الفرعية / Installing sub-skills...${NC}"

declare -A SKILL_LABELS
SKILL_LABELS["sales-prospect"]="تحليل العميل الكامل (5 وكلاء)"
SKILL_LABELS["sales-research"]="بحث الشركة والاستهلاك"
SKILL_LABELS["sales-qualify"]="تأهيل Solar BANT"
SKILL_LABELS["sales-outreach"]="تسلسل التواصل (3 لغات)"
SKILL_LABELS["sales-followup"]="المتابعة الذكية"
SKILL_LABELS["sales-prep"]="تحضير الاجتماع"
SKILL_LABELS["sales-proposal"]="عروض EPC و PPA"
SKILL_LABELS["sales-objections"]="معالجة الاعتراضات (12 اعتراض)"
SKILL_LABELS["sales-icp"]="ملف العميل المثالي"
SKILL_LABELS["sales-competitors"]="الاستخبارات التنافسية"
SKILL_LABELS["sales-report"]="تقرير Pipeline"
SKILL_LABELS["sales-report-pdf"]="تقرير PDF احترافي"
SKILL_LABELS["sales-roi"]="حساب العائد على الاستثمار"
SKILL_LABELS["sales-survey"]="المسح الميداني"

SKILLS=(
    sales-prospect
    sales-research
    sales-qualify
    sales-outreach
    sales-followup
    sales-prep
    sales-proposal
    sales-objections
    sales-icp
    sales-competitors
    sales-report
    sales-report-pdf
    sales-roi
    sales-survey
)

for skill in "${SKILLS[@]}"; do
    if [ -f "$SOURCE_DIR/skills/$skill/SKILL.md" ]; then
        mkdir -p "$SKILLS_DIR/$skill"
        cp "$SOURCE_DIR/skills/$skill/SKILL.md" "$SKILLS_DIR/$skill/SKILL.md"
        echo -e "  ${GREEN}✓${NC} $skill — ${SKILL_LABELS[$skill]}"
        INSTALL_COUNT=$((INSTALL_COUNT + 1))
    else
        echo -e "  ${YELLOW}⚠${NC} $skill — لم يُعثَر عليه في المصدر"
    fi
done

# ---------------------------------------------------------------------------
# Install 5 agents (parallel subagents for /sales prospect)
# ---------------------------------------------------------------------------
echo ""
echo -e "${BLUE}تثبيت الوكلاء الموازيين / Installing parallel agents...${NC}"

AGENT_COUNT=0
declare -A AGENT_LABELS
AGENT_LABELS["sales-company"]="بحث الشركة وتكلفة الطاقة (25%)"
AGENT_LABELS["sales-contacts"]="صانعو القرار وجهات الاتصال (20%)"
AGENT_LABELS["sales-opportunity"]="تقييم الفرصة Solar BANT (25%)"
AGENT_LABELS["sales-competitive"]="التحليل التنافسي (15%)"
AGENT_LABELS["sales-strategy"]="استراتيجية التواصل (15%)"

AGENTS=(
    sales-company
    sales-contacts
    sales-opportunity
    sales-competitive
    sales-strategy
)

for agent in "${AGENTS[@]}"; do
    if [ -f "$SOURCE_DIR/agents/$agent.md" ]; then
        cp "$SOURCE_DIR/agents/$agent.md" "$AGENTS_DIR/$agent.md"
        echo -e "  ${GREEN}✓${NC} $agent — ${AGENT_LABELS[$agent]}"
        AGENT_COUNT=$((AGENT_COUNT + 1))
    else
        echo -e "  ${YELLOW}⚠${NC} $agent — لم يُعثَر عليه"
    fi
done

# ---------------------------------------------------------------------------
# Install Python scripts
# ---------------------------------------------------------------------------
echo ""
echo -e "${BLUE}تثبيت سكريبتات Python / Installing scripts...${NC}"

SCRIPT_COUNT=0
declare -A SCRIPT_LABELS
SCRIPT_LABELS["roi_calculator.py"]="حاسبة ROI — ثوابت سوق أربيل مدمجة"
SCRIPT_LABELS["generate_pdf_report.py"]="مولد تقارير PDF — 6 صفحات احترافية"
SCRIPT_LABELS["analyze_prospect.py"]="محلل الموقع الإلكتروني للعملاء"
SCRIPT_LABELS["lead_scorer.py"]="مسجّل درجات العملاء المحتملين"
SCRIPT_LABELS["contact_finder.py"]="كاشف صانعي القرار"

for script in "$SOURCE_DIR"/scripts/*.py; do
    if [ -f "$script" ]; then
        filename=$(basename "$script")
        cp "$script" "$SKILLS_DIR/sales/scripts/"
        echo -e "  ${GREEN}✓${NC} $filename — ${SCRIPT_LABELS[$filename]:-سكريبت مساعد}"
        SCRIPT_COUNT=$((SCRIPT_COUNT + 1))
    fi
done

# ---------------------------------------------------------------------------
# Install templates
# ---------------------------------------------------------------------------
echo ""
echo -e "${BLUE}تثبيت القوالب / Installing templates...${NC}"

TEMPLATE_COUNT=0
for template in "$SOURCE_DIR"/templates/*.md; do
    if [ -f "$template" ]; then
        cp "$template" "$SKILLS_DIR/sales/templates/"
        echo -e "  ${GREEN}✓${NC} $(basename "$template")"
        TEMPLATE_COUNT=$((TEMPLATE_COUNT + 1))
    fi
done

# ---------------------------------------------------------------------------
# Check Python dependencies
# ---------------------------------------------------------------------------
echo ""
echo -e "${BLUE}التحقق من بيئة Python / Checking Python environment...${NC}"

if command -v python3 &>/dev/null; then
    PY_VER=$(python3 --version 2>&1)
    echo -e "  ${GREEN}✓${NC} Python 3 موجود: $PY_VER"
else
    echo -e "  ${RED}✗${NC} Python 3 غير موجود — مطلوب للسكريبتات"
fi

if python3 -c "import reportlab" 2>/dev/null; then
    RL_VER=$(python3 -c "import reportlab; print(reportlab.Version)" 2>/dev/null)
    echo -e "  ${GREEN}✓${NC} reportlab مثبت (v$RL_VER) — تقارير PDF جاهزة"
else
    echo -e "  ${YELLOW}⚠${NC} reportlab غير مثبت — مطلوب لتقارير PDF"
    echo -e "      ثبّته: ${CYAN}pip3 install reportlab${NC}"
fi

if python3 -c "import bs4" 2>/dev/null; then
    echo -e "  ${GREEN}✓${NC} beautifulsoup4 مثبت"
else
    echo -e "  ${YELLOW}⚠${NC} beautifulsoup4 غير مثبت (اختياري، يحسّن التحليل)"
    echo -e "      ثبّته: ${CYAN}pip3 install beautifulsoup4${NC}"
fi

# ---------------------------------------------------------------------------
# Quick test: roi_calculator
# ---------------------------------------------------------------------------
echo ""
echo -e "${BLUE}اختبار سريع / Quick test...${NC}"

ROI_SCRIPT="$SKILLS_DIR/sales/scripts/roi_calculator.py"
if [ -f "$ROI_SCRIPT" ]; then
    TEST_OUT=$(python3 "$ROI_SCRIPT" --consumption 50000 --diesel-hours 12 --generator-kva 150 --client "اختبار" 2>&1 | head -3)
    if [ $? -eq 0 ]; then
        echo -e "  ${GREEN}✓${NC} roi_calculator.py يعمل بنجاح"
    else
        echo -e "  ${YELLOW}⚠${NC} roi_calculator.py — تحقق يدوياً"
    fi
fi

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
echo ""
echo -e "${ORANGE}╔══════════════════════════════════════════════════════════════╗${NC}"
echo -e "${ORANGE}║  ✓ اكتمل التثبيت / Installation Complete!                  ║${NC}"
echo -e "${ORANGE}╚══════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "  ${CYAN}السكيلز / Skills:${NC}    $INSTALL_COUNT مثبّت  →  $SKILLS_DIR"
echo -e "  ${CYAN}الوكلاء / Agents:${NC}    $AGENT_COUNT مثبّتين →  $AGENTS_DIR"
echo -e "  ${CYAN}السكريبتات / Scripts:${NC} $SCRIPT_COUNT مثبّتة  →  $SKILLS_DIR/sales/scripts"
echo -e "  ${CYAN}القوالب / Templates:${NC}  $TEMPLATE_COUNT مثبّتة  →  $SKILLS_DIR/sales/templates"
echo ""

# ---------------------------------------------------------------------------
# Command reference (Arabic + English)
# ---------------------------------------------------------------------------
echo -e "${BLUE}مرجع الأوامر / Command Reference:${NC}"
echo ""
echo -e "  ${CYAN}/sales prospect <اسم_العميل>${NC}     تحليل كامل (5 وكلاء موازيون)"
echo -e "  ${CYAN}/sales quick <اسم_العميل>${NC}        لمحة سريعة 60 ثانية"
echo -e "  ${CYAN}/sales research <اسم_العميل>${NC}     بحث الشركة والاستهلاك الكهربائي"
echo -e "  ${CYAN}/sales qualify <اسم_العميل>${NC}      تأهيل Solar BANT"
echo -e "  ${CYAN}/sales contacts <اسم_العميل>${NC}     تحديد صانعي القرار"
echo -e "  ${CYAN}/sales outreach <اسم_العميل>${NC}     تسلسل رسائل التواصل (3 لغات)"
echo -e "  ${CYAN}/sales followup <اسم_العميل>${NC}     رسائل المتابعة"
echo -e "  ${CYAN}/sales prep <اسم_العميل>${NC}         التحضير للاجتماع"
echo -e "  ${CYAN}/sales proposal <عميل> epc|ppa${NC}   عرض EPC أو PPA احترافي"
echo -e "  ${CYAN}/sales objections <موضوع>${NC}        معالجة الاعتراضات"
echo -e "  ${CYAN}/sales icp <وصف>${NC}                 ملف العميل المثالي"
echo -e "  ${CYAN}/sales competitors <عميل>${NC}        استخبارات تنافسية"
echo -e "  ${CYAN}/sales roi <اسم_العميل>${NC}          حساب العائد على الاستثمار"
echo -e "  ${CYAN}/sales survey <اسم_العميل>${NC}       طلب وتنظيم المسح الميداني"
echo -e "  ${CYAN}/sales report${NC}                    تقرير Pipeline (Markdown)"
echo -e "  ${CYAN}/sales report-pdf${NC}                تقرير Pipeline (PDF احترافي)"
echo ""
echo -e "  ${YELLOW}ابدأ بـ:${NC} ${CYAN}/sales prospect \"فندق روتانا أربيل\"${NC}"
echo ""
