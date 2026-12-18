# A.R.T.I.S. source bundle — ROS 2 Jazzy / Raspberry Pi 5

This bundle is a structured implementation based on the project details shared in the conversation. It is not a byte-for-byte export of the existing `~/artis_ws` repository. Back up your current workspace before merging.

## Safety first
- Motor controller and inspection cycle are disabled by default.
- Do not power the motor battery until L298N wiring, the suspected left motor solder joint, common ground, ENA/ENB jumper configuration, and a physical stop method are checked.
- Timed movement only estimates 5 cm; without wheel encoders it cannot guarantee actual distance.
- Missing/stale/invalid ultrasonic data is treated as an obstacle.
- HC-SR04 ECHO must be level-shifted to 3.3 V for Raspberry Pi GPIO.
- GPS simulator output is explicitly simulated. AI outputs are suspected defects, not confirmed cracks.

## Layout
`src/` contains eight ROS 2 Python packages: `artis_hardware`, `artis_imu`, `artis_safety`, `artis_gps_sim`, `artis_perception`, `artis_inspection`, `artis_dashboard`, and `artis_bringup`.

## Install dependencies
```bash
sudo apt update
sudo apt install -y python3-flask python3-gpiozero python3-opencv python3-smbus2 i2c-tools python3-colcon-common-extensions
source /opt/ros/jazzy/setup.bash
cd ~/artis_ws
colcon build --symlink-install
source install/setup.bash
```
Copy your existing model to `~/artis_ws/models/rail_crack.pt` and ensure your `~/artis_venv` has `ultralytics` installed. ROS 2 Python imports must be available to the model venv; use a separate ROS bridge process if your venv cannot import `rclpy`/`cv_bridge`.

## Start monitoring only
```bash
source /opt/ros/jazzy/setup.bash
source ~/artis_ws/install/setup.bash
ros2 launch artis_bringup artis_full.launch.py
```
Open `http://localhost:5000` in the Raspberry Pi browser. The default launch does not start the motor controller or inspection cycle.

Only after the hardware and safety behavior have been verified should you consider launching with `start_motors:=true`. The inspection cycle has a separate `enabled` parameter and must be deliberately configured; this source bundle is not a safety certification.
