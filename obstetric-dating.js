/**
 * Obstetric dating formulas (JavaScript, no dependencies; works in Node and browsers).
 *
 * - Naegele's rule with cycle-length adjustment
 * - Conception / ovulation dating (+266 days)
 * - IVF embryo-transfer dating (Day-3 +263, Day-5 +261, Day-6 +260)
 * - Gestational age and trimester
 * - Cycle-length / luteal-phase adjusted ovulation and fertile window
 * - hCG doubling time and 48-hour percentage rise
 *
 * Interactive calculators: https://pregcalc.com/
 * Estimates only; clinical dating is confirmed by ultrasound. Not medical advice.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.ObstetricDating = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const DAY_MS = 86400000;
  const GESTATION_FROM_LMP_DAYS = 280;
  const GESTATION_FROM_CONCEPTION_DAYS = 266;
  const AVERAGE_CYCLE_DAYS = 28;
  const DEFAULT_LUTEAL_DAYS = 14;
  const SPERM_SURVIVAL_DAYS = 5;
  const IVF_DAYS_TO_EDD = { 2: 264, 3: 263, 5: 261, 6: 260 };

  // Dates are handled as UTC midnight so results never shift with time zones or DST.
  function toDate(value) {
    if (value instanceof Date) {
      return new Date(Date.UTC(value.getFullYear(), value.getMonth(), value.getDate()));
    }
    const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(value));
    if (!m) throw new Error('Use YYYY-MM-DD or a Date: ' + value);
    return new Date(Date.UTC(+m[1], +m[2] - 1, +m[3]));
  }
  function addDays(d, n) { return new Date(d.getTime() + n * DAY_MS); }
  function diffDays(a, b) { return Math.round((a.getTime() - b.getTime()) / DAY_MS); }
  function iso(d) { return d.toISOString().slice(0, 10); }

  function checkCycle(c) {
    if (!(c >= 20 && c <= 45)) throw new Error('cycleLength should be between 20 and 45 days');
  }

  /** Naegele's rule: LMP + 280 + (cycleLength - 28). */
  function eddFromLmp(lmp, cycleLength = AVERAGE_CYCLE_DAYS) {
    checkCycle(cycleLength);
    return addDays(toDate(lmp), GESTATION_FROM_LMP_DAYS + cycleLength - AVERAGE_CYCLE_DAYS);
  }
  /** Conception date + 266. */
  function eddFromConception(conception) {
    return addDays(toDate(conception), GESTATION_FROM_CONCEPTION_DAYS);
  }
  function conceptionFromEdd(edd) {
    return addDays(toDate(edd), -GESTATION_FROM_CONCEPTION_DAYS);
  }
  function lmpEquivalentFromEdd(edd) {
    return addDays(toDate(edd), -GESTATION_FROM_LMP_DAYS);
  }
  /** IVF: transfer date + (266 - embryoDay). Day-3 +263, Day-5 +261. */
  function eddFromIvfTransfer(transfer, embryoDay) {
    if (!(embryoDay in IVF_DAYS_TO_EDD)) throw new Error('embryoDay must be 2, 3, 5 or 6');
    return addDays(toDate(transfer), IVF_DAYS_TO_EDD[embryoDay]);
  }
  function eddFromEggRetrieval(retrieval) { return eddFromConception(retrieval); }

  /** Gestational age in days = 280 - (EDD - date). */
  function gestationalAgeFromEdd(edd, on = new Date()) {
    const days = GESTATION_FROM_LMP_DAYS - diffDays(toDate(edd), toDate(on));
    const weeks = Math.floor(days / 7);
    const extraDays = ((days % 7) + 7) % 7;
    let trimester = null;
    if (days >= 0) trimester = weeks < 14 ? 1 : weeks < 28 ? 2 : 3;
    return { days, weeks, extraDays, trimester, label: weeks + '+' + extraDays };
  }
  function gestationalAgeFromLmp(lmp, on = new Date(), cycleLength = AVERAGE_CYCLE_DAYS) {
    return gestationalAgeFromEdd(eddFromLmp(lmp, cycleLength), on);
  }

  /** Ovulation = LMP + cycleLength - lutealLength. */
  function estimateOvulation(lmp, cycleLength = AVERAGE_CYCLE_DAYS, lutealLength = DEFAULT_LUTEAL_DAYS) {
    checkCycle(cycleLength);
    if (!(lutealLength >= 9 && lutealLength <= 17)) throw new Error('lutealLength should be between 9 and 17 days');
    return addDays(toDate(lmp), cycleLength - lutealLength);
  }
  /** Six-day fertile window: 5 days before ovulation through ovulation day. */
  function fertileWindow(lmp, cycleLength = AVERAGE_CYCLE_DAYS, lutealLength = DEFAULT_LUTEAL_DAYS) {
    const start = toDate(lmp);
    const ovulation = estimateOvulation(lmp, cycleLength, lutealLength);
    return {
      cycleStart: start,
      ovulation,
      windowStart: addDays(ovulation, -SPERM_SURVIVAL_DAYS),
      windowEnd: ovulation,
      nextPeriod: addDays(start, cycleLength),
    };
  }

  /** Doubling time (h) = (dtHours * ln 2) / ln(hcg2 / hcg1). Negative if falling. */
  function hcgDoublingTimeHours(hcg1, hcg2, hoursBetween) {
    if (!(hcg1 > 0) || !(hcg2 > 0)) throw new Error('hCG values must be positive');
    if (!(hoursBetween > 0)) throw new Error('hoursBetween must be positive');
    if (hcg1 === hcg2) return Infinity;
    return (hoursBetween * Math.LN2) / Math.log(hcg2 / hcg1);
  }
  /** Percentage change normalised to 48 hours. */
  function hcgPercentChange48h(hcg1, hcg2, hoursBetween) {
    if (!(hcg1 > 0) || !(hcg2 > 0) || !(hoursBetween > 0)) throw new Error('inputs must be positive');
    return (Math.pow(hcg2 / hcg1, 48 / hoursBetween) - 1) * 100;
  }

  return {
    GESTATION_FROM_LMP_DAYS, GESTATION_FROM_CONCEPTION_DAYS, IVF_DAYS_TO_EDD,
    toDate, iso, addDays,
    eddFromLmp, eddFromConception, conceptionFromEdd, lmpEquivalentFromEdd,
    eddFromIvfTransfer, eddFromEggRetrieval,
    gestationalAgeFromEdd, gestationalAgeFromLmp,
    estimateOvulation, fertileWindow,
    hcgDoublingTimeHours, hcgPercentChange48h,
  };
});
