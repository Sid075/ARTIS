import time, rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, Bool
class SafetyNode(Node):
    def __init__(self):
        super().__init__('artis_safety'); self.declare_parameter('stop_distance_m',.20); self.declare_parameter('sensor_timeout_s',.75)
        self.distance=None; self.last=0.0; self.pub=self.create_publisher(Bool,'/inspection/obstacle_detected',10)
        self.create_subscription(Float32,'/ultrasonic/distance',self.cb,10); self.timer=self.create_timer(.1,self.evaluate)
        self.get_logger().info('Safety active: invalid/stale distance means STOP')
    def cb(self,m): self.distance=float(m.data); self.last=time.monotonic()
    def evaluate(self):
        stale=time.monotonic()-self.last>float(self.get_parameter('sensor_timeout_s').value)
        invalid=self.distance is None or self.distance<=0
        obstacle=stale or invalid or self.distance<float(self.get_parameter('stop_distance_m').value)
        m=Bool(); m.data=obstacle; self.pub.publish(m)
def main(args=None):
    rclpy.init(args=args); n=SafetyNode()
    try: rclpy.spin(n)
    except KeyboardInterrupt: pass
    finally: n.destroy_node(); rclpy.shutdown()
