import math
import unittest
from datetime import date

import obstetric_dating as od


class DatingTests(unittest.TestCase):
    def test_naegele_28(self):
        self.assertEqual(od.edd_from_lmp("2026-01-01"), date(2026, 10, 8))

    def test_naegele_cycle_adjust(self):
        self.assertEqual(od.edd_from_lmp("2026-01-01", 32), date(2026, 10, 12))
        self.assertEqual(od.edd_from_lmp("2026-01-01", 25), date(2026, 10, 5))

    def test_conception(self):
        self.assertEqual(od.edd_from_conception("2026-01-15"), od.edd_from_lmp("2026-01-01"))
        self.assertEqual(od.conception_from_edd("2026-10-08"), date(2026, 1, 15))

    def test_ivf(self):
        self.assertEqual(od.edd_from_ivf_transfer("2026-02-01", 3), date(2026, 10, 22))
        self.assertEqual(od.edd_from_ivf_transfer("2026-02-01", 5), date(2026, 10, 20))
        self.assertEqual(od.edd_from_ivf_transfer("2026-02-01", 6), date(2026, 10, 19))
        # Day-5 embryo is 5 days past fertilization, so retrieval + 266 == transfer + 261
        self.assertEqual(od.edd_from_egg_retrieval("2026-01-27"), od.edd_from_ivf_transfer("2026-02-01", 5))
        with self.assertRaises(ValueError):
            od.edd_from_ivf_transfer("2026-02-01", 4)

    def test_leap_day(self):
        self.assertEqual(od.edd_from_lmp("2027-06-01"), date(2028, 3, 7))

    def test_gestational_age(self):
        ga = od.gestational_age_from_lmp("2026-01-01", "2026-03-12")
        self.assertEqual((ga.weeks, ga.extra_days, ga.trimester), (10, 0, 1))
        self.assertEqual(str(od.gestational_age_from_edd("2026-10-08", "2026-10-08")), "40+0")
        self.assertEqual(od.gestational_age_from_edd("2026-10-08", "2026-06-01").trimester, 2)

    def test_fertile_window(self):
        fw = od.fertile_window("2026-01-01", 28)
        self.assertEqual(fw.ovulation, date(2026, 1, 15))
        self.assertEqual((fw.window_start, fw.window_end), (date(2026, 1, 10), date(2026, 1, 15)))
        fw = od.fertile_window("2026-01-01", 30, 13)
        self.assertEqual(fw.ovulation, date(2026, 1, 18))
        self.assertEqual(fw.next_period, date(2026, 1, 31))

    def test_hcg(self):
        self.assertAlmostEqual(od.hcg_doubling_time_hours(100, 200, 48), 48.0)
        self.assertAlmostEqual(od.hcg_doubling_time_hours(120, 260, 48), 43.03, places=1)
        self.assertLess(od.hcg_doubling_time_hours(500, 300, 48), 0)
        self.assertTrue(math.isinf(od.hcg_doubling_time_hours(500, 500, 48)))
        self.assertAlmostEqual(od.hcg_percent_change_48h(100, 200, 48), 100.0)
        self.assertAlmostEqual(od.hcg_percent_change_48h(100, 150, 24), 125.0)


if __name__ == "__main__":
    unittest.main()
