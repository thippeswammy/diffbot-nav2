#!/usr/bin/env python3
"""Send one Nav2 goal in the map frame: ros2 run diffbot_navigation send_goal.py [x y]"""
import sys

import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from rclpy.parameter import Parameter


def main():
    rclpy.init()
    args = rclpy.utilities.remove_ros_args(sys.argv)[1:]
    x, y = (float(args[0]), float(args[1])) if len(args) >= 2 else (2.0, 0.0)

    navigator = BasicNavigator()
    if not any('use_sim_time' in arg for arg in sys.argv):   # follow /clock unless told otherwise
        navigator.set_parameters([Parameter('use_sim_time', Parameter.Type.BOOL, True)])

    goal = PoseStamped()
    goal.header.frame_id = 'map'
    goal.header.stamp = navigator.get_clock().now().to_msg()
    goal.pose.position.x = x
    goal.pose.position.y = y
    goal.pose.orientation.w = 1.0

    print(f'Sending goal: x={x}, y={y}')
    navigator.goToPose(goal)
    while not navigator.isTaskComplete():
        pass

    result = navigator.getResult()
    print({TaskResult.SUCCEEDED: 'Goal succeeded!', TaskResult.CANCELED: 'Goal was canceled!'}.get(
        result, 'Goal failed!'))
    rclpy.shutdown()
    sys.exit(0 if result == TaskResult.SUCCEEDED else 1)


if __name__ == '__main__':
    main()
