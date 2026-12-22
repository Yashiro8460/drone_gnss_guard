# Copyright 2026 Takumi Yashiro
# SPDX-License-Identifier: BSD-3-Clause

import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import NavSatFix
from std_msgs.msg import Float64

from drone_gnss_guard.geo import bearing_deg, haversine_m


class GnssGuard(Node):
    def __init__(self):
        super().__init__('gnss_guard')
        self.home = None
        self.distance_pub = self.create_publisher(
            Float64, '~/distance_from_home', 10)
        self.bearing_pub = self.create_publisher(
            Float64, '~/bearing_to_home', 10)
        self.create_subscription(NavSatFix, 'fix', self.fix_callback, 10)
        self.get_logger().info('GNSSの位置情報を待っています')

    def fix_callback(self, msg):
        if msg.status.status < 0:
            self.get_logger().warning('測位できていない位置情報を無視しました')
            return
        if not math.isfinite(msg.latitude) or not math.isfinite(msg.longitude):
            self.get_logger().warning('緯度経度が数値ではないため無視しました')
            return
        if not -90.0 <= msg.latitude <= 90.0:
            self.get_logger().warning('緯度が範囲外のため無視しました')
            return
        if not -180.0 <= msg.longitude <= 180.0:
            self.get_logger().warning('経度が範囲外のため無視しました')
            return

        if self.home is None:
            self.home = (msg.latitude, msg.longitude)
            self.get_logger().info(
                f'ホームを設定しました: {msg.latitude}, {msg.longitude}')

        home_lat, home_lon = self.home
        distance = haversine_m(
            home_lat, home_lon, msg.latitude, msg.longitude)
        bearing = bearing_deg(
            msg.latitude, msg.longitude, home_lat, home_lon)

        self.distance_pub.publish(Float64(data=distance))
        self.bearing_pub.publish(Float64(data=bearing))


def main(args=None):
    rclpy.init(args=args)
    node = GnssGuard()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()