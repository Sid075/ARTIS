import cv2, rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
class CameraPublisher(Node):
    def __init__(self):
        super().__init__('artis_camera')
        self.declare_parameter('device','/dev/video0'); self.declare_parameter('width',640); self.declare_parameter('height',480); self.declare_parameter('fps',10.0)
        self.bridge=CvBridge(); self.pub=self.create_publisher(Image,'/camera/image_raw',10)
        self.cap=cv2.VideoCapture(str(self.get_parameter('device').value),cv2.CAP_V4L2)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH,int(self.get_parameter('width').value)); self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT,int(self.get_parameter('height').value))
        if not self.cap.isOpened(): raise RuntimeError('Could not open camera')
        self.timer=self.create_timer(1/max(1.0,float(self.get_parameter('fps').value)),self.tick)
    def tick(self):
        ok,frame=self.cap.read()
        if ok: self.pub.publish(self.bridge.cv2_to_imgmsg(frame,encoding='bgr8'))
    def destroy_node(self): self.cap.release(); super().destroy_node()
def main(args=None):
    rclpy.init(args=args); n=CameraPublisher()
    try: rclpy.spin(n)
    except KeyboardInterrupt: pass
    finally: n.destroy_node(); rclpy.shutdown()
