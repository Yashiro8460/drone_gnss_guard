# Copyright 2026 Takumi Yashiro
# SPDX-License-Identifier: BSD-3-Clause

import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import NavSatFix
from std_msgs.msg import Float64, Bool, String
from std_srvs.srv import Trigger

from drone_gnss_guard.geo import bearing_deg, haversine_m


class GnssGuard(Node):
    def __init__(self):
        super().__init__('gnss_guard')
        self.home = None
        self.home_altitude = None
        self.inside_geofence = True
        self.last_status = None
        self.last_position = None
        self.last_fix_time = None
        self.declare_parameter('max_distance_m', 100.0)
        self.declare_parameter('max_relative_altitude_m', 50.0)
        self.declare_parameter('warning_ratio', 0.8)
        self.declare_parameter('hysteresis', 5.0)
        self.declare_parameter('fix_timeout_sec', 3.0)
        self.distance_pub = self.create_publisher(
            Float64, '~/distance_from_home', 10)
        self.bearing_pub = self.create_publisher(
            Float64, '~/bearing_to_home', 10)
        self.status_pub = self.create_publisher(String, '~/status', 10)
        self.inside_pub = self.create_publisher(
            Bool, '~/inside_geofence', 10)
        self.create_subscription(NavSatFix, 'fix', self.fix_callback, 10)
        self.create_service(Trigger, '~/reset_home', self.set_home_callback)
        self.create_timer(0.5, self.timer_callback)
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

        self.last_position = (
        msg.latitude, msg.longitude, msg.altitude)
        self.last_fix_time = self.get_clock().now()

        if self.home is None:
            self.home = (msg.latitude, msg.longitude)
            self.home_altitude = msg.altitude
            self.get_logger().info(
                f'ホームを設定しました: {msg.latitude}, {msg.longitude}')
            

        home_lat, home_lon = self.home
        distance = haversine_m(
            home_lat, home_lon, msg.latitude, msg.longitude)
        bearing = bearing_deg(
            msg.latitude, msg.longitude, home_lat, home_lon)

        self.distance_pub.publish(Float64(data=distance))
        self.bearing_pub.publish(Float64(data=bearing))

        max_distance = self.get_parameter('max_distance_m').value
        max_altitude = self.get_parameter('max_relative_altitude_m').value
        warning_ratio = self.get_parameter('warning_ratio').value
        hysteresis = self.get_parameter('hysteresis').value

        if distance >= max_distance:
            self.inside_geofence = False
        elif distance <= max_distance - hysteresis:
            self.inside_geofence = True

        relative_altitude = None
        if math.isfinite(msg.altitude) and math.isfinite(self.home_altitude):
            relative_altitude = msg.altitude - self.home_altitude

        warning = distance >= max_distance * warning_ratio 
        if relative_altitude is not None:
            warning = warning or(
                relative_altitude >= max_altitude * warning_ratio)
        status = 'WARNING' if warning else 'OK'

        self.status_pub.publish(String(data=status))
        self.inside_pub.publish(Bool(data=self.inside_geofence))

        if status != self.last_status:
            if status == 'WARNING':
                self.get_logger().warning(
                    f'警告: ホームからの距離が{distance:.1f}m離れています')
            else:
                self.get_logger().info('通常の範囲に戻りました')
                self.last_status = status

    def set_home_callback(self, request, response):
        if self.last_position is None:
            response.success = False
            response.message = '位置情報がまだ取得されていません'
            return response

        latitude, longitude, altitude = self.last_position
        self.home = (latitude, longitude)
        self.home_altitude = altitude
        self.inside_geofence = True
        self.last_status = None
        response.success = True
        response.message = '今の位置をホームに設定しました'
        self.get_logger().info(response.message)
        return response

    def timer_callback(self):
        if self.last_fix_time is None:
            status = 'NO_HOME'
        else:
            elapsed = (self.get_clock().now() - self.last_fix_time).nanoseconds / 1e9
            timeout = self.get_parameter('fix_timeout_sec').value
            if elapsed <= timeout:
                return
            status = 'GNSS_LOST'

        self.status_pub.publish(String(data=status))
        if status != self.last_status:
            if status ==  'GNSS_LOST':
                self.get_logger().warning('位置情報が止まっています')
            self.last_status = status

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