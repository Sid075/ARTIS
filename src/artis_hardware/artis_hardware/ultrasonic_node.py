import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
from gpiozero import DistanceSensor
class UltrasonicNode(Node):
    def __init__(self):
        super().__init__('artis_ultrasonic')
        self.sensor=DistanceSensor(echo=27,trigger=17,max_distance=2.0,queue_len=3)
        self.pub=self.create_publisher(Float32,'/ultrasonic/distance',10)
        self.timer=self.create_timer(.2,self.publish_distance)
        self.get_logger().info('HC-SR04 node initialized')
    def publish_distance(self):
        msg=Float32()
        try:
            d=float(self.sensor.distance); msg.data=d if 0<d<=2 else -1.0
        except Exception as e:
            msg.data=-1.0; self.get_logger().warning(f'Ultrasonic read failed: {e}')
        self.pub.publish(msg)
    def destroy_node(self): self.sensor.close(); super().destroy_node()
def main(args=None):
    rclpy.init(args=args); n=UltrasonicNode()
    try: rclpy.spin(n)
    except KeyboardInterrupt: pass
    finally: n.destroy_node(); rclpy.shutdown()
