import time, rclpy
from rclpy.node import Node
from std_msgs.msg import Bool
from geometry_msgs.msg import Twist
from gpiozero import PWMOutputDevice, OutputDevice
class MotorController(Node):
    def __init__(self):
        super().__init__('artis_motor_controller')
        self.declare_parameter('max_linear_speed',0.12); self.declare_parameter('max_turn_speed',0.2)
        self.ena=PWMOutputDevice(12,initial_value=0); self.in1=OutputDevice(5,initial_value=False); self.in2=OutputDevice(6,initial_value=False)
        self.in3=OutputDevice(13,initial_value=False); self.in4=OutputDevice(19,initial_value=False); self.enb=PWMOutputDevice(16,initial_value=0)
        self.obstacle=True; self.last_safety=0.0; self.cmd=Twist()
        self.create_subscription(Bool,'/inspection/obstacle_detected',self.safe,10); self.create_subscription(Twist,'/cmd_vel',self.command,10)
        self.timer=self.create_timer(.05,self.tick); self.stop(); self.get_logger().warning('Motor outputs stopped until fresh safety-clear data and command')
    def safe(self,m): self.obstacle=bool(m.data); self.last_safety=time.monotonic()
    def command(self,m): self.cmd=m
    def stop(self):
        self.ena.value=0; self.enb.value=0
        for p in (self.in1,self.in2,self.in3,self.in4): p.off()
    def side(self,s,a,b,en):
        if s>0: a.on(); b.off()
        elif s<0: a.off(); b.on()
        else: a.off(); b.off()
        en.value=min(1.0,abs(s))
    def tick(self):
        if self.obstacle or time.monotonic()-self.last_safety>.5: self.stop(); return
        ml=float(self.get_parameter('max_linear_speed').value); mt=float(self.get_parameter('max_turn_speed').value)
        linear=max(-ml,min(ml,self.cmd.linear.x)); angular=max(-mt,min(mt,self.cmd.angular.z))
        left=(linear-angular)/max(ml,.01); right=(linear+angular)/max(ml,.01); scale=max(1,abs(left),abs(right))
        self.side(left/scale,self.in1,self.in2,self.ena); self.side(right/scale,self.in3,self.in4,self.enb)
    def destroy_node(self):
        try:
            self.stop()
            for p in (self.ena,self.enb,self.in1,self.in2,self.in3,self.in4): p.close()
        finally: super().destroy_node()
def main(args=None):
    rclpy.init(args=args); n=MotorController()
    try: rclpy.spin(n)
    except KeyboardInterrupt: pass
    finally: n.destroy_node(); rclpy.shutdown()
