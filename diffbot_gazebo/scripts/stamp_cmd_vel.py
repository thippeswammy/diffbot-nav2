#!/usr/bin/env python3
"""Add a timestamp to velocity commands.

Jazzy's diff_drive_controller only accepts TwistStamped, while Nav2, the teleop
scripts and twist_mux here send plain Twist. Not started on Humble.
"""
import rclpy
from geometry_msgs.msg import Twist, TwistStamped
from rclpy.node import Node


class StampCmdVel(Node):
    def __init__(self):
        super().__init__('stamp_cmd_vel')
        self.publisher = self.create_publisher(TwistStamped, '/diff_cont/cmd_vel', 10)
        self.create_subscription(Twist, '/cmd_vel_mux', self.forward, 10)

    def forward(self, twist):
        stamped = TwistStamped()
        stamped.header.stamp = self.get_clock().now().to_msg()
        stamped.header.frame_id = 'base_link'
        stamped.twist = twist
        self.publisher.publish(stamped)


def main():
    rclpy.init()
    try:
        rclpy.spin(StampCmdVel())
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
