# Copyright 2026 Takumi Yashiro
# SPDX-License-Identifier: BSD-3-Clause

import time
import unittest

import rclpy
from rclpy.executors import SingleThreadedExecutor
from rclpy.node import Node
from rclpy.parameter import Parameter
from sensor_msgs.msg import NavSatFix
from std_msgs.msg import Float64, String
from std_srvs.srv import Trigger

from drone_gnss_guard.gnss_guard import GnssGuard


class TestGnssGuard(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.guard = GnssGuard()
        cls.tester = Node('gnss_guard_tester')
        cls.executor = SingleThreadedExecutor()
        cls.executor.add_node(cls.guard)
        cls.executor.add_node(cls.tester)

        cls.statuses = []
        cls.distances = []
        cls.fix_pub = cls.tester.create_publisher(NavSatFix, 'fix', 10)
        cls.tester.create_subscription(
            String, '/gnss_guard/status',
            lambda msg: cls.statuses.append(msg.data), 10)
        cls.tester.create_subscription(
            Float64, '/gnss_guard/distance_from_home',
            lambda msg: cls.distances.append(msg.data), 10)
        cls.reset_client = cls.tester.create_client(
            Trigger, '/gnss_guard/reset_home')

    @classmethod
    def tearDownClass(cls):
        cls.executor.shutdown()
        cls.tester.destroy_node()
        cls.guard.destroy_node()
        rclpy.shutdown()

    def spin_until(self, condition, timeout_sec=5.0):
        deadline = time.time() + timeout_sec
        while time.time() < deadline:
            if condition():
                return True
            self.executor.spin_once(timeout_sec=0.05)
        return condition()

    def publish_fix(self, latitude, altitude=10.0):
        msg = NavSatFix()
        msg.status.status = 0
        msg.status.service = 1
        msg.latitude = latitude
        msg.longitude = 139.0
        msg.altitude = altitude
        self.fix_pub.publish(msg)

    def publish_until_status(self, latitude, expected, expected_distance):
        self.statuses.clear()
        self.distances.clear()

        def check():
            self.publish_fix(latitude)
            return (
                expected in self.statuses
                and any(
                    abs(distance - expected_distance) < 0.5
                    for distance in self.distances)
                )
        
        self.assertTrue(
            self.spin_until(check),
            f'{expected} が出なかった: {self.statuses}')

    def test_status_flow(self):
        self.publish_until_status(35.0, 'OK', 0.0)
        self.assertAlmostEqual(self.distances[-1], 0.0, places=3)

        self.publish_until_status(35.001, 'WARNING', 111.2)
        self.assertAlmostEqual(self.distances[-1], 111.2, delta=0.5)

        self.assertTrue(self.reset_client.wait_for_service(timeout_sec=5.0))
        future = self.reset_client.call_async(Trigger.Request())
        self.assertTrue(self.spin_until(lambda: future.done()))
        self.assertTrue(future.result().success)
        self.publish_until_status(35.001, 'OK', 0.0)

        self.guard.set_parameters([
            Parameter('fix_timeout_sec', Parameter.Type.DOUBLE, 0.2)])
        self.statuses.clear()
        self.assertTrue(
            self.spin_until(lambda: 'GNSS_LOST' in self.statuses))


if __name__ == '__main__':
    unittest.main()