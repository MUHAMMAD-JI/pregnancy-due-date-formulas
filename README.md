# Pregnancy Due Date & Obstetric Dating Formulas

Clean, dependency-free **Python** and **JavaScript** implementations of the calendar-based
dating formulas used in obstetrics: Naegele's rule with cycle-length adjustment, conception
dating, IVF embryo-transfer dating, gestational age, cycle-adjusted ovulation and fertile
window estimation, and hCG doubling time.

Maintained alongside the free calculators at **[PregCalc](https://pregcalc.com/)**, which
implement the same formulas in the browser.

> **Medical disclaimer:** These formulas produce *estimates* for education, software
> development and planning. They are not medical advice or a diagnosis. Only about 1 in 20
> babies is born on the estimated due date, and a first-trimester ultrasound is the clinical
> standard for dating a pregnancy. Always confirm dates with a qualified clinician.

## Free embeddable due date calculator widget

A self-contained, dependency-free **pregnancy due date and gestational age calculator widget**
that midwife, doula, childbirth-education and parenting sites can embed with one `<iframe>`.
It supports the last menstrual period with cycle-length adjustment, a conception date, and
IVF Day 3 / Day 5 embryo transfers, and shows gestational age, pregnancy week and trimester.

- Live preview and copy-paste embed codes: **[widget showcase](https://muhammad-ji.github.io/pregnancy-due-date-formulas/embed/)**
- Widget file: [`embed/due-date-widget.html`](embed/due-date-widget.html) ([live](https://muhammad-ji.github.io/pregnancy-due-date-formulas/embed/due-date-widget.html))
- Widget tests: `node tests/test-widget.js`

```html
<iframe src="https://muhammad-ji.github.io/pregnancy-due-date-formulas/embed/due-date-widget.html" title="Pregnancy Due Date Calculator by PregCalc" width="100%" height="640" style="border:0;max-width:560px;" loading="lazy"></iframe>
<p style="font-size:13px;">Due date calculator by <a href="https://pregcalc.com/due-date-calculator/">PregCalc</a></p>
```

## Contents

| File | Description |
| --- | --- |
| `obstetric_dating.py` | Python 3 module (standard library only) |
| `obstetric-dating.js` | JavaScript module (CommonJS + browser global, UTC-safe dates) |
| `test_obstetric_dating.py` | Python unit tests (`python3 -m unittest`) |
| `test_obstetric_dating.js` | JavaScript tests (`node test_obstetric_dating.js`) |

## Formulas

### 1. Naegele's rule (LMP), adjusted for cycle length

```
EDD = LMP + 280 days + (cycle length − 28)
```

Pregnancy is dated from the first day of the last menstrual period (LMP). The classic rule
assumes a 28-day cycle with ovulation on day 14. If the cycle is longer, ovulation is usually
later, so the due date moves later by the same number of days (and earlier for shorter cycles).

*Example:* LMP 1 Jan 2026, 28-day cycle → **8 Oct 2026**. With a 32-day cycle → **12 Oct 2026**.

Interactive version: [due date calculator](https://pregcalc.com/due-date-calculator/).

### 2. Conception / ovulation dating

```
EDD = conception date + 266 days
Conception date ≈ EDD − 266 days
```

266 days (38 weeks) is the typical interval from fertilization to the due date.

### 3. IVF embryo-transfer dating

```
EDD = transfer date + (266 − embryo age in days)
Day-3 (cleavage-stage) transfer: EDD = transfer date + 263 days
Day-5 (blastocyst) transfer:    EDD = transfer date + 261 days
Day-6 (blastocyst) transfer:    EDD = transfer date + 260 days
Egg retrieval / fertilization:  EDD = retrieval date + 266 days
```

Because the embryo's age at transfer is known exactly, IVF dating does not depend on cycle
length. The LMP-equivalent date (EDD − 280 days) is handy for forms that ask for an LMP.

*Example:* Day-5 transfer on 1 Feb 2026 → **20 Oct 2026**; Day-3 transfer on the same day → **22 Oct 2026**.

Interactive version: [IVF due date calculator](https://pregcalc.com/ivf-due-date-calculator/).

### 4. Gestational age

```
GA (days) = 280 − (EDD − today)      →  weeks = GA ÷ 7,  extra days = GA mod 7
```

Trimesters: first = weeks 0–13, second = weeks 14–27, third = weeks 28 onward.

### 5. Ovulation and fertile window (cycle-length and luteal-phase adjusted)

```
Ovulation day   = LMP + cycle length − luteal phase length   (default luteal phase 14 days)
Fertile window  = ovulation day − 5  …  ovulation day        (6 days)
Next period     = LMP + cycle length
```

The luteal phase (ovulation to next period) is fairly constant at about 12–16 days, while the
follicular phase varies, so counting back from the next expected period is more reliable than
assuming "day 14". Sperm can survive up to about 5 days, and the egg about 12–24 hours, which
gives a fertile window of roughly six days.

*Example:* LMP 1 Jan 2026, 30-day cycle, 14-day luteal phase → ovulation **17 Jan 2026**,
fertile window **12–17 Jan 2026**.

Interactive versions: [ovulation calculator](https://pregcalc.com/ovulation-calculator/).

### 6. hCG doubling time

```
Doubling time (hours) = (Δt hours × ln 2) ÷ ln(hCG₂ ÷ hCG₁)
48-hour change (%)    = ((hCG₂ ÷ hCG₁) ^ (48 ÷ Δt) − 1) × 100
```

Serial beta-hCG results are most informative when draws are about 48–72 hours apart. The trend
must be interpreted by a clinician together with ultrasound and symptoms.

*Example:* 120 → 260 mIU/mL over 48 hours → doubling time ≈ **43.0 hours**.

Interactive version: [hCG doubling time calculator](https://pregcalc.com/hcg-doubling-time-calculator/).

## Usage

### Python

```python
import obstetric_dating as od

print(od.edd_from_lmp("2026-01-01"))                 # 2026-10-08
print(od.edd_from_lmp("2026-01-01", cycle_length=32))  # 2026-10-12
print(od.edd_from_conception("2026-01-15"))          # 2026-10-08
print(od.edd_from_ivf_transfer("2026-02-01", 5))     # 2026-10-20
print(od.gestational_age_from_lmp("2026-01-01", "2026-03-12"))  # 10+0

fw = od.fertile_window("2026-01-01", cycle_length=30)
print(fw.window_start, fw.window_end)                 # 2026-01-12 2026-01-17

print(round(od.hcg_doubling_time_hours(120, 260, 48), 1))  # 43.0
```

### JavaScript

```js
const od = require('./obstetric-dating.js');

od.iso(od.eddFromLmp('2026-01-01', 32));        // '2026-10-12'
od.iso(od.eddFromIvfTransfer('2026-02-01', 3)); // '2026-10-22'
od.gestationalAgeFromLmp('2026-01-01', '2026-03-12').label; // '10+0'
od.iso(od.fertileWindow('2026-01-01', 30).ovulation);       // '2026-01-17'
```

In the browser, include `obstetric-dating.js` with a `<script>` tag and use `window.ObstetricDating`.

## Running the tests

```bash
python3 -m unittest -v test_obstetric_dating
node test_obstetric_dating.js
```

## References

- American College of Obstetricians and Gynecologists (ACOG). Committee Opinion No. 700:
  *Methods for Estimating the Due Date* (2017).
- Naegele F.C. (1812). Rule of adding 7 days to the LMP and subtracting 3 months.
- Wilcox A.J., Weinberg C.R., Baird D.D. (1995). Timing of sexual intercourse in relation to
  ovulation. *New England Journal of Medicine*, 333(23), 1517–1521.
- Barnhart K.T. et al. Symptomatic patients with an early viable intrauterine pregnancy:
  hCG curves redefined. *Obstetrics & Gynecology* (2004).

## Related calculators

- [PregCalc home](https://pregcalc.com/)
- [Due date calculator](https://pregcalc.com/due-date-calculator/)
- [IVF due date calculator](https://pregcalc.com/ivf-due-date-calculator/)
- [Ovulation calculator](https://pregcalc.com/ovulation-calculator/)
- [hCG doubling time calculator](https://pregcalc.com/hcg-doubling-time-calculator/)

## License

MIT — see [LICENSE](LICENSE).
