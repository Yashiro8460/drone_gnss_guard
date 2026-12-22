# Copyright 2026 Takumi Yashiro
# SPDX-License-Identifier: BSD-3-Clause

from setuptools import find_packages, setup

package_name = 'drone_gnss_guard'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Takumi Yashiro',
    maintainer_email='takumi8460@gmail.com',
    description=(
        'Safety monitor that watches GNSS fixes for a drone and '
        'reports distance from home, bearing back home, and '
        'geofence state.'
    ),
    license='BSD-3-Clause',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            # The gnss_guard node is added in the next step.
        ],
    },
)
