import time, rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, String
from geometry_msgs.msg import Twist
class InspectionCycle(Node):
    """Timed movement estimate. It does not measure distance; encoders are not present."""
    def __init__(self):
        super().__init__('artis_inspection_cycle')
        self.declare_parameter('enabled',False); self.declare_parameter('step_distance_m',.05); self.declare_parameter('estimated_speed_mps',.05)
        self.declare_parameter('pause_seconds',3.0); self.declare_parameter('max_step_seconds',1.0); self.declare_parameter('safety_timeout_s',.5)
        self.obstacle=True; self.last_safety=0.; self.state='DISABLED'; self.deadline=0.; self.step=0
        self.cmd=self.create_publisher(Twist,'/cmd_vel',10); self.status=self.create_publisher(String,'/inspection/cycle_status',10)
        self.create_subscription(Bool,'/inspection/obstacle_detected',self.safe,10); self.timer=self.create_timer(.05,self.tick)
        self.stop(); self.get_logger().warning('Inspection cycle disabled by default. Validate motors and safety before enabling.')
    def safe(self,m): self.obstacle=bool(m.data); self.last_safety=time.monotonic()
    def stop(self): self.cmd.publish(Twist())
    def state_msg(self,s): m=String(); m.data=s; self.status.publish(m)
    def tick(self):
        now=time.monotonic()
        if not bool(self.get_parameter('enabled').value): self.stop(); self.state='DISABLED'; self.state_msg(self.state); return
        if self.obstacle or now-self.last_safety>float(self.get_parameter('safety_timeout_s').value):
            self.stop(); self.state='SAFETY_STOP'; self.state_msg(self.state); return
        duration=min(float(self.get_parameter('step_distance_m').value)/max(.01,float(self.get_parameter('estimated_speed_mps').value)),float(self.get_parameter('max_step_seconds').value))
        if self.state in ('DISABLED','SAFETY_STOP','PAUSE'):
            if self.state=='PAUSE' and now<self.deadline: self.stop(); return
            self.state='MOVE'; self.deadline=now+duration
        if self.state=='MOVE':
            if now>=self.deadline:
                self.stop(); self.step+=1; self.state='PAUSE'; self.deadline=now+float(self.get_parameter('pause_seconds').value)
            else:
                m=Twist(); m.linear.x=.05; self.cmd.publish(m)
        self.state_msg(self.state)
def main(args=None):
    rclpy.init(args=args); n=InspectionCycle()
    try: rclpy.spin(n)
    except KeyboardInterrupt: pass
    finally: n.stop(); n.destroy_node(); rclpy.shutdown()
