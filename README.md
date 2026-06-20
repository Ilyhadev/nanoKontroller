nanoKontroller
==============

A small terminal monitor for a Korg nanoKONTROL2 on Linux.

It listens to the nanoKONTROL2 MIDI input port and prints every MIDI message it
receives. Known nanoKONTROL2 controls are shown with friendly names.

Requirements
============

* Python 3
* mido
* python-rtmidi
* ALSA sequencer support

Usage
=====

List available MIDI input ports:

```
python3 nanoKontroller --list-ports
```

Start monitoring the first nanoKONTROL2 input port:

```
python3 nanoKontroller
```

Number each button press while learning a mapping:

```
python3 nanoKontroller --capture
```

Use a specific MIDI input port:

```
python3 nanoKontroller --port 'nanoKONTROL2:nanoKONTROL2 _ CTRL 20:0'
```

Example output:

```
Listening on nanoKONTROL2:nanoKONTROL2 _ CTRL 20:0
PARAM1_SLIDER    type=control_change control=0   value=73  channel=0
PLAY             type=control_change control=41  value=127 pressed channel=0
PLAY             type=control_change control=41  value=0   released channel=0
UNKNOWN_NOTE_32  type=note_on        note=32  velocity=127 pressed channel=0
UNKNOWN_NOTE_32  type=note_off       note=32  velocity=0   released channel=0
001 UNKNOWN_NOTE_57  type=note_on        note=57  velocity=127 pressed channel=0
```

If MIDI ports cannot be listed, make sure the ALSA sequencer module is loaded:

```
sudo modprobe snd-seq
```
