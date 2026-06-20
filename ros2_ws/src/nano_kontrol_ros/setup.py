from setuptools import find_packages, setup

package_name = 'nano_kontrol_ros'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ilia',
    maintainer_email='ilia@example.com',
    description='Publishes Korg nanoKONTROL2 MIDI events as ROS 2 topic messages.',
    license='GPL-3.0-or-later',
    entry_points={
        'console_scripts': [
            'nano_kontrol_publisher = nano_kontrol_ros.nano_kontrol_publisher:main',
        ],
    },
)
