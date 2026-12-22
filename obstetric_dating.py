"""
Obstetric dating formulas (Python 3, standard library only).

Implements the calendar-based dating conventions commonly used in obstetrics:
  * Naegele's rule with cycle-length adjustment
  * Conception / ovulation dating (+266 days)
  * IVF embryo-transfer dating (Day-3 +263, Day-5 +261, Day-6 +260)
  * Gestational age and trimester from an EDD or LMP
  * Cycle-length / luteal-phase adjusted ovulation and fertile-window estimation
  * hCG doubling time and 48-hour percentage rise

Reference implementations and interactive calculators: https://pregcalc.com/

These are estimates for education and software development. Clinical dating is
confirmed by ultrasound; this module is not medical advice.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Optional, Union

DateLike = Union[date, str]

GESTATION_FROM_LMP_DAYS = 280   # 40 weeks from LMP (Naegele)
GESTATION_FROM_CONCEPTION_DAYS = 266  # 38 weeks from fertilization
AVERAGE_CYCLE_DAYS = 28
DEFAULT_LUTEAL_DAYS = 14
SPERM_SURVIVAL_DAYS = 5

IVF_DAYS_TO_EDD = {
    2: 264,
    3: 263,
    5: 261,
    6: 260,
}


def _d(value: DateLike) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))


def _check_cycle(cycle_length: int) -> None:
    if not 20 <= cycle_length <= 45:
        raise ValueError("cycle_length should be between 20 and 45 days")


# ---------------------------------------------------------------- due dates

def edd_from_lmp(lmp: DateLike, cycle_length: int = AVERAGE_CYCLE_DAYS) -> date:
    """Naegele's rule: EDD = LMP + 280 days + (cycle_length - 28).

    A longer cycle means later ovulation, so the EDD moves later by the same
    number of days; a shorter cycle moves it earlier.
    """
    _check_cycle(cycle_length)
    return _d(lmp) + timedelta(days=GESTATION_FROM_LMP_DAYS + cycle_length - AVERAGE_CYCLE_DAYS)


def edd_from_conception(conception: DateLike) -> date:
    """EDD = conception (fertilization) date + 266 days."""
    return _d(conception) + timedelta(days=GESTATION_FROM_CONCEPTION_DAYS)


def conception_from_edd(edd: DateLike) -> date:
    """Estimated conception date = EDD - 266 days."""
    return _d(edd) - timedelta(days=GESTATION_FROM_CONCEPTION_DAYS)


def lmp_equivalent_from_edd(edd: DateLike) -> date:
    """LMP-equivalent date = EDD - 280 days (useful for IVF pregnancies)."""
    return _d(edd) - timedelta(days=GESTATION_FROM_LMP_DAYS)


def edd_from_ivf_transfer(transfer: DateLike, embryo_day: int) -> date:
    """IVF dating from embryo transfer.

    embryo_day is the embryo's age in days at transfer (2, 3, 5 or 6).
    EDD = transfer date + (266 - embryo_day).
    Day-3 -> +263, Day-5 -> +261, Day-6 -> +260.
    """
    if embryo_day not in IVF_DAYS_TO_EDD:
        raise ValueError("embryo_day must be one of 2, 3, 5, 6")
    return _d(transfer) + timedelta(days=IVF_DAYS_TO_EDD[embryo_day])


def edd_from_egg_retrieval(retrieval: DateLike) -> date:
    """EDD = egg retrieval (fertilization) date + 266 days."""
    return edd_from_conception(retrieval)


# ----------------------------------------------------------- gestational age

@dataclass(frozen=True)
class GestationalAge:
    days: int

    @property
    def weeks(self) -> int:
        return self.days // 7

    @property
    def extra_days(self) -> int:
        return self.days % 7

    @property
    def trimester(self) -> Optional[int]:
        if self.days < 0:
            return None
        if self.weeks < 14:
            return 1  # weeks 0-13
        if self.weeks < 28:
            return 2  # weeks 14-27
        return 3      # weeks 28+

    def __str__(self) -> str:
        return f"{self.weeks}+{self.extra_days}"


def gestational_age_from_edd(edd: DateLike, on: Optional[DateLike] = None) -> GestationalAge:
    """GA (days) = 280 - (EDD - date). Works for any dating method."""
    on = _d(on) if on else date.today()
    return GestationalAge(GESTATION_FROM_LMP_DAYS - (_d(edd) - on).days)


def gestational_age_from_lmp(lmp: DateLike, on: Optional[DateLike] = None,
                            cycle_length: int = AVERAGE_CYCLE_DAYS) -> GestationalAge:
    """GA on a given date, using cycle-adjusted LMP dating."""
    return gestational_age_from_edd(edd_from_lmp(lmp, cycle_length), on)


# ---------------------------------------------------- ovulation / fertility

@dataclass(frozen=True)
class FertileWindow:
    cycle_start: date
    ovulation: date
    window_start: date
    window_end: date
    next_period: date


def estimate_ovulation(lmp: DateLike, cycle_length: int = AVERAGE_CYCLE_DAYS,
                      luteal_length: int = DEFAULT_LUTEAL_DAYS) -> date:
    """Ovulation = LMP + cycle_length - luteal_length.

    The luteal phase is relatively constant (about 12-16 days), while the
    follicular phase varies, so ovulation is estimated backwards from the
    expected next period.
    """
    _check_cycle(cycle_length)
    if not 9 <= luteal_length <= 17:
        raise ValueError("luteal_length should be between 9 and 17 days")
    return _d(lmp) + timedelta(days=cycle_length - luteal_length)


def fertile_window(lmp: DateLike, cycle_length: int = AVERAGE_CYCLE_DAYS,
                   luteal_length: int = DEFAULT_LUTEAL_DAYS) -> FertileWindow:
    """Six-day fertile window: the 5 days before ovulation plus ovulation day."""
    start = _d(lmp)
    ov = estimate_ovulation(start, cycle_length, luteal_length)
    return FertileWindow(
        cycle_start=start,
        ovulation=ov,
        window_start=ov - timedelta(days=SPERM_SURVIVAL_DAYS),
        window_end=ov,
        next_period=start + timedelta(days=cycle_length),
    )


def conception_from_lmp(lmp: DateLike, cycle_length: int = AVERAGE_CYCLE_DAYS,
                        luteal_length: int = DEFAULT_LUTEAL_DAYS) -> date:
    """Estimated conception date from LMP (approx. ovulation day)."""
    return estimate_ovulation(lmp, cycle_length, luteal_length)


# ----------------------------------------------------------------- hCG

def hcg_doubling_time_hours(hcg1: float, hcg2: float, hours_between: float) -> float:
    """Doubling time (hours) = (dt_hours * ln 2) / ln(hcg2 / hcg1).

    Returns a negative value when hCG is falling.
    """
    if hcg1 <= 0 or hcg2 <= 0:
        raise ValueError("hCG values must be positive")
    if hours_between <= 0:
        raise ValueError("hours_between must be positive")
    if hcg1 == hcg2:
        return math.inf
    return hours_between * math.log(2) / math.log(hcg2 / hcg1)


def hcg_percent_change_48h(hcg1: float, hcg2: float, hours_between: float) -> float:
    """Percentage change normalised to 48 hours: ((hcg2/hcg1) ** (48/dt) - 1) * 100."""
    if hcg1 <= 0 or hcg2 <= 0 or hours_between <= 0:
        raise ValueError("hCG values and interval must be positive")
    return ((hcg2 / hcg1) ** (48.0 / hours_between) - 1.0) * 100.0


if __name__ == "__main__":
    lmp = "2026-01-01"
    print("EDD (28-day cycle):", edd_from_lmp(lmp))
    print("EDD (32-day cycle):", edd_from_lmp(lmp, 32))
    print("EDD from conception 2026-01-15:", edd_from_conception("2026-01-15"))
    print("IVF Day-5 transfer 2026-02-01:", edd_from_ivf_transfer("2026-02-01", 5))
    print("IVF Day-3 transfer 2026-02-01:", edd_from_ivf_transfer("2026-02-01", 3))
    fw = fertile_window(lmp, 30, 14)
    print("Fertile window (30-day cycle):", fw.window_start, "to", fw.window_end, "ovulation", fw.ovulation)
    print("GA on 2026-03-12:", gestational_age_from_lmp(lmp, "2026-03-12"))
    print("hCG doubling (120 -> 260 in 48h): %.1f h" % hcg_doubling_time_hours(120, 260, 48))
