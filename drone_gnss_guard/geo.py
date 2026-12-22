# Copyright 2026 Takumi Yashiro
# SPDX-License-Identifier: BSD-3-Clause

"""Geographic calculations for the GNSS guard.

Kept free of ROS imports so the maths can be tested on its own,
without starting a node.
"""

import math

EARTH_RADIUS_M = 6371000.0


def haversine_m(lat1_deg, lon1_deg, lat2_deg, lon2_deg):
    """Distance in metres between two latitude/longitude points."""
    phi1 = math.radians(lat1_deg)
    phi2 = math.radians(lat2_deg)
    d_phi = math.radians(lat2_deg - lat1_deg)
    d_lambda = math.radians(lon2_deg - lon1_deg)

    a = (
        math.sin(d_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2.0) ** 2
    )
    return 2.0 * EARTH_RADIUS_M * math.asin(math.sqrt(a))


def bearing_deg(from_lat_deg, from_lon_deg, to_lat_deg, to_lon_deg):
    """Initial bearing from one point to another.

    Returns degrees clockwise from north: north is 0, east is 90,
    south is 180 and west is 270.
    """
    phi1 = math.radians(from_lat_deg)
    phi2 = math.radians(to_lat_deg)
    d_lambda = math.radians(to_lon_deg - from_lon_deg)

    y = math.sin(d_lambda) * math.cos(phi2)
    x = (
        math.cos(phi1) * math.sin(phi2)
        - math.sin(phi1) * math.cos(phi2) * math.cos(d_lambda)
    )
    return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0
