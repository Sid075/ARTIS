import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    home=os.path.expanduser('~'); model=os.path.join(home,'artis_ws','models','rail_crack.pt'); detections=os.path.join(home,'artis_ws','detections')
    os.makedirs(detections,exist_ok=True)
    return LaunchDescription([
        DeclareLaunchArgument('start_motors',default_value='false',description='Enable GPIO motor controller only after wiring/safety validation'),
        DeclareLaunchArgument('start_inspection',default_value='false',description='Start timed inspection cycle only after validation'),
        Node(package='artis_hardware',executable='camera_publisher',name='artis_camera',output='screen',parameters=[{'device':'/dev/video0','width':640,'height':480,'fps':10.0}]),
        Node(package='artis_hardware',executable='ultrasonic_node',output='screen'),
        Node(package='artis_hardware',executable='vibration_node',output='screen'),
        Node(package='artis_imu',executable='imu_node',output='screen'),
        Node(package='artis_safety',executable='safety_node',output='screen',parameters=[{'stop_distance_m':0.20,'sensor_timeout_s':0.75}]),
        Node(package='artis_gps_sim',executable='gps_sim_node',output='screen'),
        Node(package='artis_perception',executable='crack_detection',output='screen',parameters=[{'model_path':model,'confidence_threshold':0.25,'save_dir':detections}]),
        Node(package='artis_dashboard',executable='dashboard',output='screen'),
        Node(package='artis_hardware',executable='motor_controller',output='screen',condition=IfCondition(LaunchConfiguration('start_motors'))),
        Node(package='artis_inspection',executable='inspection_cycle',output='screen',condition=IfCondition(LaunchConfiguration('start_inspection')),parameters=[{'enabled':True}]),
    ])
