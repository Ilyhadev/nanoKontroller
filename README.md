nanoKontroller
==============

A small Linux toolset for a Korg nanoKONTROL2.

The repo contains two paths:

* `nanoKontroller`: a plain terminal MIDI monitor.
* `ros2_ws/src/nano_kontrol_ros`: a ROS 2 publisher that emits nanoKONTROL2 events on a topic.

The ROS 2 path is intended to run in the included VS Code devcontainer. That keeps ROS Jazzy, Python, ALSA/MIDI dependencies, and shell setup in one reproducible place.

Plain Terminal Monitor
======================

Requirements
------------

* Python 3
* `mido`
* `python-rtmidi`
* ALSA sequencer support

Usage
-----

List available MIDI input ports:

```sh
python3 nanoKontroller --list-ports
```

Start monitoring the first nanoKONTROL2 input port:

```sh
python3 nanoKontroller
```

Number each button press while learning a mapping:

```sh
python3 nanoKontroller --capture
```

Use a specific MIDI input port:

```sh
python3 nanoKontroller --port 'nanoKONTROL2:nanoKONTROL2 _ CTRL 20:0'
```

Example output:

```text
Listening on nanoKONTROL2:nanoKONTROL2 _ CTRL 20:0
PARAM1_SLIDER    type=control_change control=0   value=73  channel=0
PLAY             type=control_change control=41  value=127 pressed channel=0
PLAY             type=control_change control=41  value=0   released channel=0
UNKNOWN_NOTE_32  type=note_on        note=32  velocity=127 pressed channel=0
UNKNOWN_NOTE_32  type=note_off       note=32  velocity=0   released channel=0
001 UNKNOWN_NOTE_57  type=note_on        note=57  velocity=127 pressed channel=0
```

If MIDI ports cannot be listed, make sure the ALSA sequencer module is loaded on the host:

```sh
sudo modprobe snd-seq
ls /dev/snd/seq
```

ROS 2 Devcontainer
==================

Why Containerize ROS 2?
-----------------------

ROS 2 is much friendlier than old ROS 1, but native installs can still be painful: each ROS distro targets specific Ubuntu/Python/library versions, and mixing host Python virtualenvs with ROS Python packages can get messy. For this project, the devcontainer pins the important moving pieces:

* ROS 2 Jazzy from `ros:jazzy-ros-base`
* Python MIDI dependencies in `/opt/nanoKontroller-venv`
* ALSA/MIDI tools and headers
* Zsh shell setup for ROS, the venv, and this workspace
* a fresh `colcon build --symlink-install` inside the container

Host Setup
----------

Before opening the devcontainer, make sure the host exposes the ALSA sequencer:

```sh
sudo modprobe snd-seq
ls /dev/snd/seq
```

Then open the repo in VS Code and choose `Dev Containers: Reopen in Container`.

What Post-Create Does
---------------------

`.devcontainer/post-create.sh` removes stale ROS build artifacts and rebuilds inside the container:

```sh
rm -rf ros2_ws/build ros2_ws/install ros2_ws/log
python -m colcon build --symlink-install
```

This matters because generated colcon setup files contain absolute paths. If `ros2_ws/install` was created on the host or in a previous container, sourcing it can point ROS at the wrong directory.

Run The Publisher
-----------------

In a new devcontainer Zsh terminal, the environment is already sourced. Run:

```sh
ros2 run nano_kontrol_ros nano_kontrol_publisher
```

Expected startup:

```text
Listening on MIDI port: nanoKONTROL2:nanoKONTROL2 _ CTRL 20:0
Publishing events on topic: /nano_kontrol/events
```

Move a knob or press a button and you should see JSON events logged.

In another terminal, echo the ROS topic:

```sh
ros2 topic echo /nano_kontrol/events
```

If you need to source manually, use the shell-specific setup file:

```sh
source ros2_ws/install/setup.zsh
```

Use `setup.bash` only in Bash. Avoid `setup.sh` during normal interactive work in this repo.

Explicit MIDI Port
------------------

List ports with the plain monitor:

```sh
python3 nanoKontroller --list-ports
```

Then pass a port to the ROS node:

```sh
ros2 run nano_kontrol_ros nano_kontrol_publisher --ros-args -p port:='nanoKONTROL2:nanoKONTROL2 _ CTRL 20:0'
```

Troubleshooting
===============

`_local_setup_util.py` or wrong absolute path
---------------------------------------------

Rebuild inside the devcontainer:

```sh
cd /workspaces/nanoKontroller/ros2_ws
rm -rf build install log
python -m colcon build --symlink-install
source install/setup.zsh
```

This fixes stale generated colcon files.

No MIDI ports
-------------

On the host:

```sh
sudo modprobe snd-seq
ls /dev/snd/seq
```

Then rebuild/reopen the devcontainer if `/dev/snd` was missing when it started.

Ugly or duplicated prompt
-------------------------

The devcontainer Zsh setup disables virtualenv prompt mutation and sets one explicit prompt. If you manually source shell files, prefer:

```sh
source ros2_ws/install/setup.zsh
```

not `setup.bash` from Zsh.
