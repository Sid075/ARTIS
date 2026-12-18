import rclpy
from rclpy.node import Node
from sensor_msgs.msg import NavSatFix, NavSatStatus
class GpsSim(Node):
    def __init__(self):
        super().__init__('artis_gps_sim'); self.pub=self.create_publisher(NavSatFix,'/gps/fix',10); self.i=0
        self.timer=self.create_timer(1.0,self.tick); self.get_logger().warning('SIMULATED GPS ACTIVE — not real GPS data')
    def tick(self):
        m=NavSatFix(); m.header.stamp=self.get_clock().now().to_msg(); m.header.frame_id='gps_link'
        m.status.status=NavSatStatus.STATUS_FIX; m.status.service=NavSatStatus.SERVICE_GPS
        m.latitude=9.093705+(self.i%100)*.000001; m.longitude=76.491639+(self.i%100)*.000001; m.altitude=0.0; self.i+=1; self.pub.publish(m)
def main(args=None):
    rclpy.init(args=args); n=GpsSim()
    try: rclpy.spin(n)
    except KeyboardInterrupt: pass
    finally: n.destroy_node(); rclpy.shutdown()
