from setuptools import setup
p='artis_hardware'
setup(name=p,version='0.1.0',packages=[p],data_files=[('share/ament_index/resource_index/packages',['resource/'+p]),('share/'+p,['package.xml'])],install_requires=['setuptools'],zip_safe=True,entry_points={'console_scripts':['camera_publisher = artis_hardware.camera_publisher:main','ultrasonic_node = artis_hardware.ultrasonic_node:main','vibration_node = artis_hardware.vibration_node:main','motor_controller = artis_hardware.motor_controller:main']})
