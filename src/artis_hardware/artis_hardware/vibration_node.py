import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool
from gpiozero import DigitalInputDevice
class VibrationNode(Node):
    def __init__(self):
        super().__init__('artis_vibration'); self.sensor=DigitalInputDevice(23,pull_up=False,bounce_time=.05)
        self.pub=self.create_publisher(Bool,'/inspection/vibration_detected',10); self.timer=self.create_timer(.05,self.tick)
    def tick(self):
        m=Bool(); m.data=bool(self.sensor.value); self.pub.publish(m)
    def destroy_node(self): self.sensor.close(); super().destroy_node()
def main(args=None):
    rclpy.init(args=args); n=VibrationNode()
    try: rclpy.spin(n)
    except KeyboardInterrupt: pass
    finally: n.destroy_node(); rclpy.shutdown()
