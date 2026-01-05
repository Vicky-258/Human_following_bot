from setuptools import find_packages, setup

package_name = 'lidar_demo'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='shiva',
    maintainer_email='shiva@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
        'fake_lidar = lidar_demo.fake_lidar:main',
        'lidar_safety_node = lidar_demo.lidar_safety_node:main',
	'supervisor = lidar_demo.supervisor_node:main',
	'perception = lidar_demo.lidar_perception_node:main',
	'obstacle_detector = lidar_demo.obstacle_detector:main',
        ],
    },
)
