# Eshet Tours — Regression Tests



## סקירה כללית

מערכת בדיקות רגרסיה אוטומטיות לאתר **Eshet Tours** (`stage.eshet.com`).
הבדיקות מכסות את כל תהליך ההזמנה מקצה לקצה — מדף תוצאות החיפוש, דרך מילוי פרטי נוסעים, מעבר בין כל השלבים בטופס ההזמנה, ועד הגעה ל-iframe של התשלום (Pelecard).

**טכנולוגיות:** Python 3.12 · Playwright · pytest · Allure Report

---

## מבנה הפרויקט

```
regression_tests/
├── config.py                  # הגדרות (URL, timeout, headless)
├── conftest.py                # fixtures של Playwright + הקלטת וידאו + צילומי מסך
├── pytest.ini                 # הגדרות pytest + markers
├── requirements.txt           # תלויות Python
├── .env                       # משתני סביבה
│
├── helpers/
│   ├── date_helper.py         # חישוב תאריכי חיפוש דינמיים (יום ראשון + 4 לילות)
│   ├── url_builder.py         # בניית URL לכל סוג מוצר ותצורת נוסעים
│   └── booking_flow.py        # לוגיקה משותפת: מילוי טפסים, assertions, צילומי מסך
│
├── tests/
│   ├── test_single/           # בדיקות יחיד (מבוגר 1)
│   │   ├── test_organized.py
│   │   ├── test_vacation_packages.py
│   │   ├── test_flight_hotel.py
│   │   ├── test_flights.py
│   │   ├── test_internal_flights.py
│   │   ├── test_hotels_abroad.py
│   │   └── test_domestic_hotels.py
│   │
│   └── test_family/           # בדיקות משפחה (2 מבוגרים + ילד + תינוק)
│       ├── test_organized.py
│       ├── test_vacation_packages.py
│       ├── test_flight_hotel.py
│       ├── test_flights.py
│       ├── test_internal_flights.py
│       ├── test_hotels_abroad.py
│       └── test_domestic_hotels.py
│
├── allure-results/            # תוצאות Allure (נוצר אוטומטית)
└── test-videos/               # קבצי וידאו (נוצר אוטומטית)
```

---

## רשימת הבדיקות — 42 תרחישים

כל סוג מוצר נבדק עם **3 פוזיציות** (`first`, `middle`, `last`) x **2 תצורות נוסעים** (יחיד / משפחה) = **6 בדיקות** לכל סוג מוצר.

### סוגי מוצרים (7)

| # | סוג מוצר | marker | תיאור |
|---|----------|--------|-------|
| 1 | **מאורגנים** | `organized` | טיולים מאורגנים — חיפוש לפי נושא, ללא תאריכים |
| 2 | **חבילות נופש** | `packages` | חבילות טיסה+מלון עם תאריכי deals קבועים |
| 3 | **טיסה ומלון** | `flight_hotel` | חיפוש דינמי של טיסה + מלון בנפרד |
| 4 | **טיסות** | `flights` | טיסות בינלאומיות (TLV-LON / TLV-AMS) |
| 5 | **טיסות פנים** | `internal_flights` | טיסות פנים ארציות (TLV-ETM) |
| 6 | **מלונות חו"ל** | `hotels` | מלונות בחו"ל (ללא טיסה) |
| 7 | **מלונות פנים (דומסטי)** | `domestic` | מלונות בארץ |

### תצורות נוסעים (2)

| תצורה | marker | פירוט |
|--------|--------|-------|
| **יחיד** | `single` | מבוגר אחד (1 adult) |
| **משפחה** | `family` | 2 מבוגרים + ילד (גיל 6) + תינוק (גיל 1) |

### פירוט כל 42 הבדיקות

#### יחיד (21 בדיקות)

| בדיקה | קובץ | מה נבדק |
|-------|------|---------|
| מאורגנים x first/middle/last | `test_single/test_organized.py` | חיפוש טיולים מאורגנים -> בחירת טיול -> דף פרטי הטיול -> לחיצה על "הזמינו" -> טופס הזמנה -> תשלום |
| חבילות נופש x first/middle/last | `test_single/test_vacation_packages.py` | חיפוש חבילות -> בחירת חבילה -> בדיקת WAF -> דף פרטים -> הזמנה -> תשלום |
| טיסה ומלון x first/middle/last | `test_single/test_flight_hotel.py` | חיפוש דינמי טיסה+מלון -> בחירת חבילה -> בדיקת WAF -> הזמנה -> תשלום |
| טיסות x first/middle/last | `test_single/test_flights.py` | חיפוש טיסות -> בחירת טיסה -> הזמנה -> תשלום |
| טיסות פנים x first/middle/last | `test_single/test_internal_flights.py` | חיפוש טיסות פנים -> בחירת טיסה -> הזמנה -> תשלום |
| מלונות חו"ל x first/middle/last | `test_single/test_hotels_abroad.py` | חיפוש מלונות -> בחירת מלון (טאב חדש) -> לחיצה על "הזמינו" -> טופס הזמנה -> תשלום |
| מלונות פנים x first/middle/last | `test_single/test_domestic_hotels.py` | חיפוש מלונות פנים -> לחיצה על "הזמינו" -> טופס הזמנה -> תשלום |

#### משפחה (21 בדיקות)

| בדיקה | קובץ | מה נבדק |
|-------|------|---------|
| מאורגנים x first/middle/last | `test_family/test_organized.py` | כמו יחיד + מילוי 4 נוסעים + תאריכי לידה לילד ותינוק |
| חבילות נופש x first/middle/last | `test_family/test_vacation_packages.py` | כמו יחיד + 4 נוסעים + תאריכי לידה + בדיקת WAF |
| טיסה ומלון x first/middle/last | `test_family/test_flight_hotel.py` | כמו יחיד + 4 נוסעים + תאריכי לידה + בדיקת WAF |
| טיסות x first/middle/last | `test_family/test_flights.py` | כמו יחיד + 4 נוסעים + תאריכי לידה |
| טיסות פנים x first/middle/last | `test_family/test_internal_flights.py` | כמו יחיד + 4 נוסעים + תאריכי לידה |
| מלונות חו"ל x first/middle/last | `test_family/test_hotels_abroad.py` | כמו יחיד + retry עד +-5 מלונות שכנים אם אין כפתור הזמנה למשפחה |
| מלונות פנים x first/middle/last | `test_family/test_domestic_hotels.py` | כמו יחיד + 4 נוסעים + תאריכי לידה |

---

## זרימת בדיקה (Flow)

כל בדיקה עוברת את אותם שלבים עיקריים:

```
1. פתיחת דף תוצאות חיפוש
   +-- assert: URL תקין
   +-- סגירת popup (אם קיים)
   +-- screenshot: search_results

2. בחירת תוצאה (first / middle / last)
   +-- assert: לפחות 3 תוצאות
   +-- scroll לתוצאה הנבחרת
   +-- לחיצה על כפתור הפעולה

3. דף פרטי המוצר
   +-- screenshot: detail_page
   +-- assert: כפתור "הזמינו" נראה
   +-- [WAF retry אם חסום]
   +-- לחיצה על "הזמינו"

4. טופס הזמנה — שלב 1: פרטי נוסעים
   +-- assert: URL מכיל /Order
   +-- screenshot: order_page_loaded
   +-- מילוי שם פרטי + שם משפחה + מגדר (כל נוסע)
   +-- מילוי טלפון + אימייל (נוסע ראשון)
   +-- מילוי תאריכי לידה (ילד + תינוק — דרך react-datepicker)
   +-- assert: כל השדות מולאו
   +-- screenshot: passengers_filled
   +-- סימון checkboxes
   +-- assert: אין שגיאות validation
   +-- לחיצה על "המשיכו"

5. טופס הזמנה — שלב 2: תוספות ושידרוגים
   +-- screenshot: additions_section
   +-- לחיצה על "המשיכו" (דילוג)

6. טופס הזמנה — שלב 3: פרטי תשלום
   +-- assert: "בחרו מספר תשלומים" נראה
   +-- screenshot: payment_section_opened
   +-- בחירת מספר תשלומים
   +-- screenshot: installments_selected
   +-- לחיצה על כפתור כרטיס אשראי
   +-- screenshot: credit_card_clicked
   +-- assert: iframe תשלום (Pelecard) נטען
   +-- screenshot: payment_iframe_final
```

---

## Assertions — רשימה מלאה

הבדיקות כוללות assertions בכל שלב:

| שלב | Assertion | הודעת שגיאה |
|-----|-----------|-------------|
| דף חיפוש | URL מכיל את סוג המוצר | `Wrong URL: {url}` |
| תוצאות | לפחות 3 תוצאות | `Expected >= 3, got {n}` |
| דף פרטים | כפתור "הזמינו" נראה | `'הזמינו' button not found` |
| WAF | הדף לא חסום אחרי retry | `Page still WAF-blocked after retry` |
| טופס הזמנה | URL מכיל `/Order` | `Not on order page: {url}` |
| שם פרטי | ערך שווה ל-"Andrey" | `FirstName0: expected 'Andrey', got '{val}'` |
| שם משפחה | ערך שווה ל-"Misnikov" | `LastName0: expected 'Misnikov', got '{val}'` |
| מגדר | שדה לא ריק | `Gender0 not selected` |
| טלפון | ערך שווה ל-"3214424" | `Phone: expected '3214424', got '{val}'` |
| אימייל | ערך שווה ל-"misnikovqa@gmail.com" | `Email: expected '...', got '{val}'` |
| תאריך לידה | כל השדות מולאו | `Birth date [{i}] is empty` |
| checkboxes | קיימים בדף | `No approval checkbox labels found` |
| validation | אין שגיאות | `Validation errors before continue: [...]` |
| כפתור המשך | "המשיכו" נראה | `'המשיכו' button not visible` |
| תשלום | "בחרו מספר תשלומים" נראה | `Payment section did not open` |
| תשלומים | אפשרות נבחרה | `No installment option was available` |
| כרטיס אשראי | כפתור נמצא | `'.credit-card-form-button' not found` |
| iframe | iframe תשלום נטען | `Payment iframe did not load` |

---

## ראיות (Evidence) — צילומי מסך + וידאו

### צילומי מסך (Screenshots)

צילומי מסך מצורפים לדוח Allure **בכל שלב מרכזי**:

| שם צילום | מתי |
|----------|-----|
| `search_results_{n}_items` | אחרי טעינת תוצאות חיפוש |
| `detail_page` / `tour_detail_page` / `hotel_detail_page` | אחרי פתיחת דף פרטי מוצר |
| `waf_blocked` | כשדף חסום על ידי WAF (לפני retry) |
| `order_page_loaded` | בכניסה לטופס הזמנה |
| `passengers_filled` | אחרי מילוי כל פרטי הנוסעים |
| `before_continue_to_{section}` | לפני לחיצה על "המשיכו" |
| `after_continue_to_{section}` | אחרי לחיצה על "המשיכו" |
| `additions_section` | בשלב תוספות ושידרוגים |
| `payment_section_opened` | בכניסה לשלב תשלום |
| `installments_selected` | אחרי בחירת מספר תשלומים |
| `credit_card_clicked` | אחרי לחיצה על כפתור כרטיס אשראי |
| `payment_iframe_final` | צילום סופי — iframe תשלום נטען |
| `failure_screenshot_main` | צילום אוטומטי בכישלון (כל הטאבים) |

### וידאו (Video Recording)

כל בדיקה מוקלטת בוידאו (1920x1080, פורמט WebM):

- קבצי וידאו נשמרים בתיקייה `test-videos/`
- הוידאו מצורף אוטומטית לדוח Allure בסוף כל בדיקה
- שם הצרופה: `video_tab_{i}` (עבור כל טאב שנפתח)

---

## התקנה

### דרישות מקדימות

- Python 3.12+
- Node.js (עבור Playwright browsers)
- Allure CLI (עבור צפייה בדוחות)

### שלבי התקנה

```bash
# 1. שכפול הפרויקט
git clone <repo-url>
cd regression_tests

# 2. יצירת סביבה וירטואלית
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# 3. התקנת תלויות Python
pip install -r requirements.txt

# 4. התקנת דפדפנים של Playwright
playwright install chromium

# 5. התקנת Allure CLI (דרך Scoop / Chocolatey / brew)
scoop install allure          # Windows (Scoop)
# choco install allure        # Windows (Chocolatey)
# brew install allure         # Mac
```

---

## הגדרות (Configuration)

### קובץ `.env`

```env
BASE_URL=https://stage.eshet.com    # כתובת האתר לבדיקה
HEADLESS=false                       # true = בלי חלון דפדפן, false = עם חלון
SEARCH_TIMEOUT=60000                 # timeout לטעינת תוצאות חיפוש (מילישניות)
PAGE_TIMEOUT=30000                   # timeout כללי לפעולות בדף (מילישניות)
```

| משתנה | ברירת מחדל | תיאור |
|-------|-----------|-------|
| `BASE_URL` | `https://stage.eshet.com` | כתובת בסיס לאתר הנבדק |
| `HEADLESS` | `false` | הרצה ללא חלון דפדפן (מומלץ `true` ב-CI) |
| `SEARCH_TIMEOUT` | `60000` | זמן המתנה לטעינת תוצאות חיפוש (ms) |
| `PAGE_TIMEOUT` | `30000` | timeout ברירת מחדל לכל פעולת Playwright (ms) |

### קובץ `pytest.ini`

```ini
[pytest]
addopts = --alluredir=allure-results --clean-alluredir
```

- `--alluredir=allure-results` — תיקיית פלט לתוצאות Allure
- `--clean-alluredir` — ניקוי תוצאות ישנות בכל הרצה

### Markers

| Marker | תיאור |
|--------|-------|
| `single` | בדיקות יחיד (מבוגר אחד) |
| `family` | בדיקות משפחה (2 מבוגרים + ילד + תינוק) |
| `organized` | מאורגנים |
| `flights` | טיסות בינלאומיות |
| `hotels` | מלונות חו"ל |
| `packages` | חבילות נופש |
| `domestic` | מלונות פנים |
| `flight_hotel` | טיסה + מלון |
| `internal_flights` | טיסות פנים |

---

## הרצת בדיקות

### הרצת כל הבדיקות

```bash
python -m pytest
```

### הרצה לפי סוג נוסעים

```bash
# כל בדיקות יחיד (21 בדיקות)
python -m pytest -m single

# כל בדיקות משפחה (21 בדיקות)
python -m pytest -m family
```

### הרצה לפי סוג מוצר

```bash
# מאורגנים בלבד (6 בדיקות: 3 יחיד + 3 משפחה)
python -m pytest -m organized

# מלונות חו"ל בלבד
python -m pytest -m hotels

# טיסות בלבד
python -m pytest -m flights

# חבילות נופש בלבד
python -m pytest -m packages

# מלונות פנים בלבד
python -m pytest -m domestic

# טיסה ומלון בלבד
python -m pytest -m flight_hotel

# טיסות פנים בלבד
python -m pytest -m internal_flights
```

### שילוב markers

```bash
# מאורגנים — רק יחיד
python -m pytest -m "single and organized"

# מלונות חו"ל — רק משפחה
python -m pytest -m "family and hotels"

# הכל חוץ מטיסות
python -m pytest -m "not flights and not internal_flights"
```

### הרצה לפי פוזיציה

```bash
# רק first (7 בדיקות יחיד + 7 משפחה)
python -m pytest -k "first"

# רק middle
python -m pytest -k "middle"

# רק last
python -m pytest -k "last"
```

### הרצת קובץ בודד

```bash
# מאורגנים יחיד — כל 3 הפוזיציות
python -m pytest tests/test_single/test_organized.py

# מאורגנים יחיד — רק first
python -m pytest tests/test_single/test_organized.py -k "first"
```

### אפשרויות נוספות

```bash
# הצגת פלט מפורט
python -m pytest -v -s

# הרצה במצב headless (ללא חלון דפדפן)
HEADLESS=true python -m pytest

# עצירה בכישלון ראשון
python -m pytest -x

# הרצה ב-3 processes במקביל (דורש pytest-xdist)
python -m pytest -n 3
```

---

## צפייה בדוחות Allure

### יצירה ופתיחה של דוח

```bash
# אחרי הרצת בדיקות — יצירת דוח HTML ופתיחה בדפדפן
allure serve allure-results
```

### שמירת דוח כקבצי HTML

```bash
# יצירת דוח סטטי בתיקייה
allure generate allure-results -o allure-report --clean

# פתיחת הדוח
allure open allure-report
```

### מה נמצא בדוח

בדוח Allure תמצאו:

1. **סקירה כללית (Overview)** — אחוז הצלחה, מספר בדיקות שעברו/נכשלו
2. **גרפים (Graphs)** — חלוקה לפי features, stories, severity
3. **פירוט כל בדיקה** — עם steps מפורטים:
   - שם הצעד (בעברית)
   - צילום מסך בכל שלב (PNG)
   - וידאו מלא של הבדיקה (WebM)
   - הודעת שגיאה מפורטת בכישלון
4. **Features** — חלוקה לפי סוג מוצר (מאורגנים, טיסות, מלונות וכו')
5. **Stories** — חלוקה לפי תצורת נוסעים (יחיד / זוג + ילד + תינוק)

### דוגמה למבנה הדוח

```
Features:
+-- מאורגנים
|   +-- יחיד
|   |   +-- package first    PASS
|   |   +-- package middle   PASS
|   |   +-- package last     PASS
|   +-- זוג + ילד + תינוק
|       +-- package first    PASS
|       +-- package middle   FAIL (screenshot + video מצורפים)
|       +-- package last     PASS
+-- טיסות
|   +-- יחיד ...
|   +-- זוג + ילד + תינוק ...
+-- ...
```

---

## לוגיקת תאריכים

התאריכים מחושבים דינמית בכל הרצה:

- **תאריך כניסה (startdate):** יום ראשון הקרוב, 14-16 ימים מהיום
- **תאריך יציאה (enddate):** תאריך כניסה + 4 ימים (יום חמישי)
- **פורמט:** `DD.MM.YYYY`
- **מאורגנים** אינם משתמשים בתאריכים (חיפוש לפי נושא בלבד)

---

## טיפול מיוחד במקרי קצה

### WAF Blocking (חסימת Imperva)
חבילות נופש וטיסה+מלון עלולים להיחסם על ידי Imperva WAF. הבדיקה מזהה חסימה אוטומטית ומנסה תוצאה שכנה.

### מלונות חו"ל — משפחה
חלק מהמלונות לא תומכים בהזמנה למשפחה. הבדיקה מנסה עד +-5 מלונות שכנים עד שמוצאת מלון עם כפתור הזמנה.

### תאריכי לידה — react-datepicker
שדות תאריך לידה הם readonly (אי אפשר להקליד). הבדיקה בוחרת תאריך דרך ממשק הלוח:
- **ילד**: שנה מוקדמת ביותר מהרשימה
- **תינוק**: שנה מאוחרת ביותר מהרשימה
- הבדיקה סורקת את כל 12 החודשים עד שמוצאת יום שאינו מושבת

### Popup Overlay
חלונות popup נסגרים אוטומטית בתחילת כל בדיקה ובכל מעבר בין דפים.
