import json,threading,time
from collections import deque
from pathlib import Path
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool,Float32,String
from sensor_msgs.msg import Imu,NavSatFix,Image
from flask import Flask,jsonify,send_file,abort,Response
app=Flask(__name__); folder=Path.home()/'artis_ws/detections'; lock=threading.Lock()
data={'frames':0,'alert':None,'image':None,'distance':None,'vibration':None,'obstacle':None,'imu':None,'gps':None,'seen':{},'events':deque(maxlen=20),'cycle':'unknown'}
def event(s):
 with lock:data['events'].appendleft({'time':time.strftime('%H:%M:%S'),'message':str(s)[:180]})
class DashboardNode(Node):
 def __init__(self):
  super().__init__('artis_dashboard');self.create_subscription(Image,'/camera/image_raw',self.camera,10);self.create_subscription(String,'/inspection/defect_alert',self.alert,10);self.create_subscription(Float32,'/ultrasonic/distance',self.distance,10);self.create_subscription(Bool,'/inspection/vibration_detected',self.vibration,10);self.create_subscription(Bool,'/inspection/obstacle_detected',self.obstacle,10);self.create_subscription(Imu,'/imu/data_raw',self.imu,10);self.create_subscription(NavSatFix,'/gps/fix',self.gps,10);self.create_subscription(String,'/inspection/cycle_status',self.cycle,10);event('Dashboard ROS 2 bridge started')
 def mark(self,k):
  with lock:data['seen'][k]=time.time()
 def camera(self,m):
  with lock:data['frames']+=1;data['seen']['Camera']=time.time()
 def alert(self,m):
  try:d=json.loads(m.data)
  except Exception:d={'message':m.data}
  name=Path(d.get('image_path','')).name
  with lock:data['alert']=d;data['seen']['AI']=time.time();data['image']=name if name and (folder/name).is_file() else data['image']
  event('AI suspected-defect alert')
 def distance(self,m):
  with lock:data['distance']=float(m.data);data['seen']['Ultrasonic']=time.time()
 def vibration(self,m):
  with lock:data['vibration']=bool(m.data);data['seen']['Vibration']=time.time()
 def obstacle(self,m):
  with lock:data['obstacle']=bool(m.data);data['seen']['Safety']=time.time()
 def imu(self,m):
  with lock:data['imu']=[round(m.linear_acceleration.x,2),round(m.linear_acceleration.y,2),round(m.linear_acceleration.z,2)];data['seen']['IMU']=time.time()
 def gps(self,m):
  with lock:data['gps']=[round(m.latitude,6),round(m.longitude,6)];data['seen']['GPS']=time.time()
 def cycle(self,m):
  with lock:data['cycle']=m.data;data['seen']['Inspection cycle']=time.time()
PAGE='''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>A.R.T.I.S.</title><style>body{margin:0;background:#0b1220;color:#e8f0fa;font:15px system-ui}header{padding:20px;background:#111d2d}h1{color:#45d8c4;margin:0}.muted{color:#9aafc5;font-size:12px}main{padding:18px}.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.two{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:12px}.card{background:#121e2e;border:1px solid #29394e;border-radius:12px;padding:16px;min-width:0}.value{font-size:21px;font-weight:bold;margin:8px 0}.good{color:#45d8c4}.warn{color:#ffc766}img{max-width:100%;max-height:350px}li{margin:8px 0;overflow-wrap:anywhere}@media(max-width:800px){.grid{grid-template-columns:1fr 1fr}.two{grid-template-columns:1fr}}</style></head><body><header><h1>A.R.T.I.S.</h1><p class="muted">RAILWAY INSPECTION · LIVE LOCAL DASHBOARD</p></header><main><div class="grid"><div class="card">CAMERA<div class="value" id="camera">WAITING</div><span id="frames" class="muted"></span></div><div class="card">AI<div class="value" id="ai">WAITING</div>Suspected defects</div><div class="card">ULTRASONIC<div class="value" id="distance">—</div><span id="obstacle"></span></div><div class="card">VIBRATION<div class="value" id="vibration">—</div></div></div><div class="two"><div class="card"><h3>Latest suspected-defect image</h3><div id="photo" class="muted">No image yet</div><pre id="alert" style="white-space:pre-wrap"></pre></div><div class="card"><h3>Component health</h3><div id="health"></div><p>IMU: <b id="imu">—</b></p><p>GPS: <b id="gps">SIMULATED —</b></p><p>Cycle: <b id="cycle">Disabled</b></p><p class="warn">Motor enable is not controlled by this dashboard.</p></div></div><div class="two"><div class="card"><h3>Recent events</h3><ul id="events"></ul></div><div class="card"><h3>Workflow</h3><p>Slow move → stop → image/AI → report → wait → repeat.</p><p class="muted">Movement is disabled by default. Distance is estimated without encoders. GPS is simulated. Detections are not confirmed cracks.</p></div></div></main><script>let last='';async function refresh(){try{let d=await(await fetch('/api',{cache:'no-store'})).json(),on=k=>d.seen[k]&&Date.now()/1000-d.seen[k]<5;document.getElementById('camera').textContent=on('Camera')?'ONLINE':'WAITING';document.getElementById('frames').textContent='Frames: '+d.frames;document.getElementById('ai').textContent=on('AI')?'ALERTS RECEIVED':'WAITING';document.getElementById('distance').textContent=d.distance===null?'—':d.distance.toFixed(2)+' m';document.getElementById('obstacle').textContent=d.obstacle===null?'Safety unavailable':d.obstacle?'STOP: OBSTACLE':'Path reported clear';document.getElementById('vibration').textContent=d.vibration===null?'WAITING':d.vibration?'VIBRATION DETECTED':'No vibration';document.getElementById('imu').textContent=d.imu?d.imu.join(', '):'Waiting';document.getElementById('gps').textContent=d.gps?d.gps.join(', ')+' (SIMULATED)':'SIMULATED — waiting';document.getElementById('cycle').textContent=d.cycle;document.getElementById('alert').textContent=d.alert?JSON.stringify(d.alert,null,2):'No alert';document.getElementById('health').innerHTML=Object.entries(d.seen).map(([k,t])=>'<p>'+k+': <b class="'+(Date.now()/1000-t<5?'good':'warn')+'">'+(Date.now()/1000-t<5?'ONLINE':'STALE')+'</b></p>').join('');if(d.image&&d.image!==last){last=d.image;let im=document.createElement('img');im.src='/image?t='+Date.now();document.getElementById('photo').replaceChildren(im)}document.getElementById('events').innerHTML=d.events.map(e=>'<li><span class="muted">'+e.time+'</span> '+e.message.replaceAll('&','&amp;').replaceAll('<','&lt;')+'</li>').join('')}catch(e){document.getElementById('ai').textContent='BACKEND DISCONNECTED'}}refresh();setInterval(refresh,2000)</script></body></html>'''
@app.get('/')
def home():return Response(PAGE,mimetype='text/html')
@app.get('/api')
def api():
 with lock:return jsonify({'frames':data['frames'],'alert':data['alert'],'image':data['image'],'distance':data['distance'],'vibration':data['vibration'],'obstacle':data['obstacle'],'imu':data['imu'],'gps':data['gps'],'seen':dict(data['seen']),'events':list(data['events']),'cycle':data['cycle']})
@app.get('/image')
def image():
 with lock:name=data['image']
 if not name:abort(404)
 p=folder/Path(name).name
 if not p.is_file():abort(404)
 return send_file(p)
def main():
 rclpy.init();n=DashboardNode();threading.Thread(target=rclpy.spin,args=(n,),daemon=True).start()
 try:app.run(host='0.0.0.0',port=5000,debug=False,use_reloader=False)
 finally:n.destroy_node();rclpy.shutdown()
if __name__=='__main__':main()
