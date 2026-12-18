import time,rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
try: from smbus2 import SMBus
except ImportError: from smbus import SMBus
class ImuNode(Node):
 def __init__(self):
  super().__init__('artis_imu_node'); self.bus=SMBus(1); self.addr=0x68; self.bus.write_byte_data(self.addr,0x6B,0); time.sleep(.1)
  self.pub=self.create_publisher(Imu,'/imu/data_raw',10); self.timer=self.create_timer(.02,self.tick); self.get_logger().info('MPU6050 publishing raw IMU at 50 Hz')
 def word(self,r):
  v=(self.bus.read_byte_data(self.addr,r)<<8)|self.bus.read_byte_data(self.addr,r+1); return v-65536 if v>=32768 else v
 def tick(self):
  try:
   m=Imu();m.header.stamp=self.get_clock().now().to_msg();m.header.frame_id='imu_link'
   m.linear_acceleration.x=self.word(0x3b)/16384*9.80665;m.linear_acceleration.y=self.word(0x3d)/16384*9.80665;m.linear_acceleration.z=self.word(0x3f)/16384*9.80665
   m.angular_velocity.x=self.word(0x43)/131*.0174533;m.angular_velocity.y=self.word(0x45)/131*.0174533;m.angular_velocity.z=self.word(0x47)/131*.0174533;self.pub.publish(m)
  except Exception as e:self.get_logger().warning(f'MPU6050 read failed: {e}')
 def destroy_node(self):self.bus.close();super().destroy_node()
def main(args=None):
 rclpy.init(args=args);n=ImuNode()
 try:rclpy.spin(n)
 except KeyboardInterrupt:pass
 finally:n.destroy_node();rclpy.shutdown()
