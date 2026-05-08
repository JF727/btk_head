import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge

from ultralytics import YOLO


class ObjectDetectorNode(Node):
    def __init__(self):
        super().__init__('object_detector_node')

        self.bridge = CvBridge()
        self.model = YOLO('yolov8n.pt')

        self.subscription = self.create_subscription(
            Image,
            '/camera/image_raw',  # change if your camera topic is different
            self.image_callback,
            10
        )

        self.get_logger().info('YOLO Object Detector Node Ready...')

    def image_callback(self, msg):
        cv_image = self.bridge.imgmsg_to_cv2(
            msg,
            desired_encoding='bgr8'
        )

        results = self.model(cv_image, verbose=False)

        for result in results:
            for box in result.boxes:
                class_id = int(box.cls[0])
                confidence = float(box.conf[0])
                label = self.model.names[class_id]

                x1, y1, x2, y2 = box.xyxy[0].tolist()

                self.get_logger().info(
                    f'Detected: {label}, confidence: {confidence:.2f}, '
                    f'box: ({int(x1)}, {int(y1)}, {int(x2)}, {int(y2)})'
                )


def main(args=None):
    rclpy.init(args=args)

    node = ObjectDetectorNode()
    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()