#!/usr/bin/env bash
set -euo pipefail

repo_dir=/workspaces/nanoKontroller
ws_dir=${repo_dir}/ros2_ws

# Colcon setup files contain absolute paths. Rebuild inside the devcontainer so
# a checkout copied from the host never keeps stale install/setup.* paths.
rm -rf "${ws_dir}/build" "${ws_dir}/install" "${ws_dir}/log"

set +u
source /opt/ros/${ROS_DISTRO}/setup.bash
set -u
source /opt/nanoKontroller-venv/bin/activate

cd "${ws_dir}"
python -m colcon build --symlink-install

echo
echo "ROS 2 workspace built inside the devcontainer."
echo "Zsh terminals auto-source ROS, the venv, and ros2_ws/install/setup.zsh."
echo "Run: ros2 run nano_kontrol_ros nano_kontrol_publisher"
echo "Echo: ros2 topic echo /nano_kontrol/events"
