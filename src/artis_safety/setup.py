from setuptools import setup
p='artis_safety'
setup(name=p,version='0.1.0',packages=[p],data_files=[('share/ament_index/resource_index/packages',['resource/'+p]),('share/'+p,['package.xml'])],install_requires=['setuptools'],zip_safe=True,entry_points={'console_scripts':['safety_node = artis_safety.safety_node:main']})
