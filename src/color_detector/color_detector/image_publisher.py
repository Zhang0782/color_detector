import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import os

class ImagePublisher(Node):
    def __init__(self):
        super().__init__('image_publisher')
        self.publisher_ = self.create_publisher(Image, '/camera/image_raw', 10)
        self.timer = self.create_timer(0.1, self.timer_callback)
        self.bridge = CvBridge()
        
        image_path = os.path.expanduser('~/ros2_ws/src/color_detector/test_image.jpg')
        self.cv_image = cv2.imread(image_path)
        
        if self.cv_image is None:
            self.get_logger().error(f"❌ 无法读取图片！请检查图片是否放在了: {image_path}")
        else:
            self.get_logger().info(f"✅ 成功加载图片，开始循环发布...")

    def timer_callback(self):
        if self.cv_image is not None:
            msg = self.bridge.cv2_to_imgmsg(self.cv_image, encoding='bgr8')
            self.publisher_.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = ImagePublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
