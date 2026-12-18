import json,time
from pathlib import Path
import cv2,rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image,NavSatFix
from std_msgs.msg import String
from cv_bridge import CvBridge
class Detector(Node):
 def __init__(self):
  super().__init__('artis_crack_detection'); self.declare_parameter('model_path',str(Path.home()/'artis_ws/models/rail_crack.pt')); self.declare_parameter('confidence_threshold',.25); self.declare_parameter('save_dir',str(Path.home()/'artis_ws/detections'))
  self.bridge=CvBridge(); self.gps=None; self.last=0.; self.outdir=Path(self.get_parameter('save_dir').value); self.outdir.mkdir(parents=True,exist_ok=True)
  try:
   from ultralytics import YOLO; self.model=YOLO(str(Path(self.get_parameter('model_path').value).expanduser()))
  except Exception as e: self.model=None; self.get_logger().error(f'Model load failed: {e}')
  self.pub=self.create_publisher(String,'/inspection/defect_alert',10); self.create_subscription(Image,'/camera/image_raw',self.frame,10); self.create_subscription(NavSatFix,'/gps/fix',self.gps_cb,10)
  self.get_logger().warning('AI reports suspected defects only; GPS may be simulated')
 def gps_cb(self,m): self.gps={'latitude':m.latitude,'longitude':m.longitude,'source':'SIMULATED_OR_CONFIGURED'}
 def frame(self,m):
  if self.model is None:return
  try:
   frame=self.bridge.imgmsg_to_cv2(m,desired_encoding='bgr8'); result=self.model.predict(frame,conf=float(self.get_parameter('confidence_threshold').value),verbose=False)[0]
   if not len(result.boxes) or time.monotonic()-self.last<1:return
   self.last=time.monotonic(); annotated=result.plot(); now=time.time(); name=f"defect_{time.strftime('%Y%m%d_%H%M%S')}_{int(now%1*1e6):06d}.jpg"; cv2.imwrite(str(self.outdir/name),annotated)
   det=[{'class':self.model.names[int(b.cls[0])],'confidence':round(float(b.conf[0]),4)} for b in result.boxes]
   msg=String(); msg.data=json.dumps({'timestamp':time.strftime('%Y-%m-%dT%H:%M:%S'),'type':'suspected_rail_defect','image_path':str(self.outdir/name),'detections':det,'gps':self.gps,'gps_source':'SIMULATED_OR_CONFIGURED'}); self.pub.publish(msg)
  except Exception as e:self.get_logger().warning(f'Perception failed: {e}')
def main(args=None):
 rclpy.init(args=args); n=Detector()
 try:rclpy.spin(n)
 except KeyboardInterrupt:pass
 finally:n.destroy_node();rclpy.shutdown()
