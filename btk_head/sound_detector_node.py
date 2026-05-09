import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, Bool
from btk_head.respeaker_get_doa import ReSpeaker, find

class SoundDetectorNode(Node):
    def __init__(self):
        super().__init__('sound_detector_node')

        self.mic = find()

        if not self.mic:
            self.get_logger().error('No ReSpeaker device found.')
            return

        self.direction_publisher = self.create_publisher(
            Float32,
            '/sound_direction',
            10
        )

        self.voice_active_publisher = self.create_publisher(
            Bool,
            '/sound_active',
            10
        )

        self.timer = self.create_timer(0.1, self.sound_loop)

        self.get_logger().info('Sound Detector Node Ready...')

    def sound_loop(self):
        try:
            result = self.mic.read('DOA_VALUE')

            # From repo script:
            # result[3] = speech detected
            # result[1] = DOA angle
            speech_detected = bool(result[3])
            doa_angle = float(result[1])

            direction_msg = Float32()
            direction_msg.data = doa_angle

            active_msg = Bool()
            active_msg.data = speech_detected

            self.direction_publisher.publish(direction_msg)
            self.voice_active_publisher.publish(active_msg)

            if speech_detected:
                self.get_logger().info(
                    f'Speech detected. Direction: {doa_angle:.1f} degrees'
                )

        except Exception as error:
            self.get_logger().warning(f'ReSpeaker read failed: {error}')

    def destroy_node(self):
        if self.mic:
            self.mic.close()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)

    node = SoundDetectorNode()
    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()