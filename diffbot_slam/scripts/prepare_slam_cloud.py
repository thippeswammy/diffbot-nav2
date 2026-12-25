#!/usr/bin/env python3
"""Pass lidar scans on to lidarslam, without the floor and only once odometry has caught up.

lidarslam looks up odom -> base_link at the time of each scan. If that is not there yet, it
takes the odometry to be zero and its pose jumps back towards the start, so each scan is
held here until newer odometry has arrived.
"""
from collections import deque

import numpy as np
import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.time import Time
from sensor_msgs.msg import PointCloud2
from tf2_ros import Buffer, TransformException, TransformListener


class PrepareSlamCloud(Node):
    def __init__(self):
        super().__init__('prepare_slam_cloud')
        # height in the lidar's frame below which a point counts as floor
        self.floor_z = self.declare_parameter('floor_z', -0.22).value
        self.margin = Duration(seconds=self.declare_parameter('odom_margin', 0.04).value)
        self.waiting = deque(maxlen=20)
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.publisher = self.create_publisher(PointCloud2, 'output', qos_profile_sensor_data)
        self.create_subscription(PointCloud2, 'input', lambda cloud: self.waiting.append(cloud), qos_profile_sensor_data)
        self.create_timer(0.02, self.forward)

    def forward(self):
        while self.waiting:
            try:
                latest = self.buffer.lookup_transform('odom', 'base_link', Time())
            except TransformException:
                return
            if Time.from_msg(latest.header.stamp) < Time.from_msg(self.waiting[0].header.stamp) + self.margin:
                return
            self.publisher.publish(self.without_floor(self.waiting.popleft()))

    def without_floor(self, cloud):
        z = next(field for field in cloud.fields if field.name == 'z')
        points = np.frombuffer(bytes(cloud.data), np.uint8).reshape(-1, cloud.point_step)
        heights = points[:, z.offset:z.offset + 4].copy().view(np.float32).ravel()
        kept = points[np.isfinite(heights) & (heights > self.floor_z)]
        cloud.height, cloud.width, cloud.row_step = 1, len(kept), len(kept) * cloud.point_step
        cloud.data = kept.tobytes()
        return cloud


def main():
    rclpy.init()
    try:
        rclpy.spin(PrepareSlamCloud())
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
