# Copyright 2026 Takumi Yashiro
# SPDX-License-Identifier: BSD-3-Clause

"""Tests for the distance and bearing calculations."""

import unittest

from drone_gnss_guard.geo import bearing_deg, haversine_m


class TestHaversine(unittest.TestCase):
    def test_same_point_is_zero(self):
        self.assertAlmostEqual(
            haversine_m(35.0, 140.0, 35.0, 140.0), 0.0, places=6
        )

    def test_one_degree_of_latitude(self):
        # One degree of latitude is about 111.2 km.
        distance = haversine_m(35.0, 140.0, 36.0, 140.0)
        self.assertAlmostEqual(distance, 111195.0, delta=50.0)

    def test_short_distance(self):
        # 0.001 degrees of latitude is about 111 m.
        distance = haversine_m(35.0, 140.0, 35.001, 140.0)
        self.assertAlmostEqual(distance, 111.2, delta=1.0)


class TestBearing(unittest.TestCase):
    def test_due_north(self):
        self.assertAlmostEqual(
            bearing_deg(35.0, 140.0, 36.0, 140.0), 0.0, delta=0.1
        )

    def test_due_east(self):
        self.assertAlmostEqual(
            bearing_deg(35.0, 140.0, 35.0, 141.0), 90.0, delta=1.0
        )

    def test_due_south(self):
        self.assertAlmostEqual(
            bearing_deg(35.0, 140.0, 34.0, 140.0), 180.0, delta=0.1
        )

    def test_due_west(self):
        self.assertAlmostEqual(
            bearing_deg(35.0, 140.0, 35.0, 139.0), 270.0, delta=1.0
        )


if __name__ == "__main__":
    unittest.main()
