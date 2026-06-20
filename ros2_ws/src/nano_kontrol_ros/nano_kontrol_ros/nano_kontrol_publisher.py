import json
import sys
from enum import Enum

import mido
import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class NanoControl(Enum):
    TRACK_PREV = 58
    TRACK_NEXT = 59
    CYCLE = 46
    MARKER_SET = 60
    MARKER_PREV = 61
    MARKER_NEXT = 62
    PREV = 43
    NEXT = 44
    STOP = 42
    PLAY = 41
    RECORD = 45
    PARAM1_SOLO = 32
    PARAM2_SOLO = 33
    PARAM3_SOLO = 34
    PARAM4_SOLO = 35
    PARAM5_SOLO = 36
    PARAM6_SOLO = 37
    PARAM7_SOLO = 38
    PARAM8_SOLO = 39
    PARAM1_MUTE = 48
    PARAM2_MUTE = 49
    PARAM3_MUTE = 50
    PARAM4_MUTE = 51
    PARAM5_MUTE = 52
    PARAM6_MUTE = 53
    PARAM7_MUTE = 54
    PARAM8_MUTE = 55
    PARAM1_RECORD = 64
    PARAM2_RECORD = 65
    PARAM3_RECORD = 66
    PARAM4_RECORD = 67
    PARAM5_RECORD = 68
    PARAM6_RECORD = 69
    PARAM7_RECORD = 70
    PARAM8_RECORD = 71
    PARAM1_SLIDER = 0
    PARAM2_SLIDER = 1
    PARAM3_SLIDER = 2
    PARAM4_SLIDER = 3
    PARAM5_SLIDER = 4
    PARAM6_SLIDER = 5
    PARAM7_SLIDER = 6
    PARAM8_SLIDER = 7
    PARAM1_KNOB = 16
    PARAM2_KNOB = 17
    PARAM3_KNOB = 18
    PARAM4_KNOB = 19
    PARAM5_KNOB = 20
    PARAM6_KNOB = 21
    PARAM7_KNOB = 22
    PARAM8_KNOB = 23


CONTROL_NAMES = {control.value: control.name for control in NanoControl}
NOTE_NAMES = {}
BUTTON_CONTROLS = {
    NanoControl.TRACK_PREV.value,
    NanoControl.TRACK_NEXT.value,
    NanoControl.CYCLE.value,
    NanoControl.MARKER_SET.value,
    NanoControl.MARKER_PREV.value,
    NanoControl.MARKER_NEXT.value,
    NanoControl.PREV.value,
    NanoControl.NEXT.value,
    NanoControl.STOP.value,
    NanoControl.PLAY.value,
    NanoControl.RECORD.value,
    NanoControl.PARAM1_SOLO.value,
    NanoControl.PARAM2_SOLO.value,
    NanoControl.PARAM3_SOLO.value,
    NanoControl.PARAM4_SOLO.value,
    NanoControl.PARAM5_SOLO.value,
    NanoControl.PARAM6_SOLO.value,
    NanoControl.PARAM7_SOLO.value,
    NanoControl.PARAM8_SOLO.value,
    NanoControl.PARAM1_MUTE.value,
    NanoControl.PARAM2_MUTE.value,
    NanoControl.PARAM3_MUTE.value,
    NanoControl.PARAM4_MUTE.value,
    NanoControl.PARAM5_MUTE.value,
    NanoControl.PARAM6_MUTE.value,
    NanoControl.PARAM7_MUTE.value,
    NanoControl.PARAM8_MUTE.value,
    NanoControl.PARAM1_RECORD.value,
    NanoControl.PARAM2_RECORD.value,
    NanoControl.PARAM3_RECORD.value,
    NanoControl.PARAM4_RECORD.value,
    NanoControl.PARAM5_RECORD.value,
    NanoControl.PARAM6_RECORD.value,
    NanoControl.PARAM7_RECORD.value,
    NanoControl.PARAM8_RECORD.value,
}


def midi_input_names():
    try:
        return mido.get_input_names()
    except Exception as err:
        raise RuntimeError(
            f'failed to list MIDI input ports: {err}. '
            'Make sure ALSA sequencer is available, for example with `sudo modprobe snd-seq` on the host.'
        ) from err


def find_port(port_name):
    input_names = midi_input_names()

    if port_name:
        if port_name in input_names:
            return port_name
        raise RuntimeError(f'unknown MIDI input port {port_name!r}. Available ports: {input_names}')

    for name in input_names:
        if 'nanoKONTROL2' in name:
            return name

    raise RuntimeError(f'no nanoKONTROL2 MIDI input port found. Available ports: {input_names}')


def message_to_event(msg):
    event = {
        'type': msg.type,
        'channel': getattr(msg, 'channel', None),
        'name': None,
        'control': None,
        'note': None,
        'value': None,
        'velocity': None,
        'pressed': None,
    }

    if msg.type == 'control_change':
        event['control'] = msg.control
        event['value'] = msg.value
        event['name'] = CONTROL_NAMES.get(msg.control, f'UNKNOWN_{msg.control}')
        event['pressed'] = msg.value > 0 if msg.control in BUTTON_CONTROLS else None
        return event

    if msg.type in ('note_on', 'note_off'):
        event['note'] = msg.note
        event['velocity'] = msg.velocity
        event['name'] = NOTE_NAMES.get(msg.note, f'UNKNOWN_NOTE_{msg.note}')
        event['pressed'] = msg.type == 'note_on' and msg.velocity > 0
        return event

    event['name'] = f'UNKNOWN_{msg.type}'
    return event


class NanoKontrolPublisher(Node):
    def __init__(self):
        super().__init__('nano_kontrol_publisher')

        self.declare_parameter('port', '')
        self.declare_parameter('topic', '/nano_kontrol/events')

        port = self.get_parameter('port').value
        topic = self.get_parameter('topic').value

        self.publisher = self.create_publisher(String, topic, 10)
        self.port_name = find_port(port)
        self.inport = mido.open_input(self.port_name)

        self.get_logger().info(f'Listening on MIDI port: {self.port_name}')
        self.get_logger().info(f'Publishing events on topic: {topic}')

    def spin_midi(self):
        for midi_message in self.inport:
            if not rclpy.ok():
                break

            event = message_to_event(midi_message)
            message = String()
            message.data = json.dumps(event, sort_keys=True)
            self.publisher.publish(message)
            self.get_logger().info(message.data)


def main(args=None):
    rclpy.init(args=args)
    node = None

    try:
        node = NanoKontrolPublisher()
        node.spin_midi()
    except KeyboardInterrupt:
        pass
    except Exception as err:
        print(f'nano_kontrol_publisher failed: {err}', file=sys.stderr)
        raise
    finally:
        if node is not None:
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
