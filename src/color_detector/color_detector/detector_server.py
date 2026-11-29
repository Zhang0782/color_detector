import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np
from my_robot_interfaces.srv import DetectBlock

class ColorDetectorServer(Node):
    def __init__(self):
        super().__init__('color_detector_server')
        # 创建服务端
        self.srv = self.create_service(DetectBlock, 'detect_block', self.detect_callback)
        # 订阅摄像头话题 (如果话题名不同请修改 '/camera/image_raw')
        self.subscription = self.create_subscription(Image, '/camera/image_raw', self.image_callback, 10)
        # 发布可视化调试图
        self.publisher_ = self.create_publisher(Image, '/detection/debug_image', 10)
        
        self.bridge = CvBridge()
        self.latest_image = None
        self.get_logger().info("颜色识别服务端已启动，等待请求...")

    def image_callback(self, msg):
        # 持续更新最新的一帧图像
        self.latest_image = msg

    def detect_callback(self, request, response):
        if self.latest_image is None:
            self.get_logger().warn("还没收到图像数据！")
            response.success = False
            return response

        # 1. 图像转换 BGR
        cv_image = self.bridge.imgmsg_to_cv2(self.latest_image, desired_encoding='bgr8')
        hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)

        # 2. 根据请求颜色设定 HSV 阈值 (可根据你的光照环境微调)
        color_name = request.color.lower()
        if color_name == 'red':
            # 红色在 HSV 中有两个区间
            mask1 = cv2.inRange(hsv, np.array([0, 100, 100]), np.array([10, 255, 255]))
            mask2 = cv2.inRange(hsv, np.array([160, 100, 100]), np.array([180, 255, 255]))
            mask = mask1 + mask2
        elif color_name == 'green':
            mask = cv2.inRange(hsv, np.array([35, 100, 100]), np.array([85, 255, 255]))
        elif color_name == 'blue':
            mask = cv2.inRange(hsv, np.array([100, 150, 0]), np.array([140, 255, 255]))
        else:
            self.get_logger().warn(f"未知的颜色: {request.color}")
            response.success = False
            return response

        # 3. 寻找轮廓
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            # 找最大的轮廓
            largest_contour = max(contours, key=cv2.contourArea)
            if cv2.contourArea(largest_contour) > 500: # 过滤噪点
                x, y, w, h = cv2.boundingRect(largest_contour)
                
                # 填充返回值
                response.success = True
                response.x = x + w // 2
                response.y = y + h // 2
                response.width = w
                response.height = h
                
                self.get_logger().info(f"识别成功: {color_name} (中心: {response.x}, {response.y})")

                # 4. 绘制边界框并发布到 Foxglove
                cv2.rectangle(cv_image, (x, y), (x + w, y + h), (0, 0, 255), 2)
                debug_msg = self.bridge.cv2_to_imgmsg(cv_image, encoding='bgr8')
                self.publisher_.publish(debug_msg)
                return response

        # 没找到目标
        response.success = False
        self.get_logger().info(f"未识别到 {color_name}")
        return response

def main(args=None):
    rclpy.init(args=args)
    node = ColorDetectorServer()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
