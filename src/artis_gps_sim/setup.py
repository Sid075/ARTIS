from setuptools import setup
p='artis_gps_sim'
setup(name=p,version='0.1.0',packages=[p],data_files=[('share/ament_index/resource_index/packages',['resource/'+p]),('share/'+p,['package.xml'])],install_requires=['setuptools'],zip_safe=True,entry_points={'console_scripts':['gps_sim_node = artis_gps_sim.gps_sim_node:main']})
