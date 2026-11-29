import rclpy
from rclpy.node import Node
from my_robot_interfaces.srv import DetectBlock

class ColorDetectorClient(Node):
    def __init__(self):
        super().__init__('color_detector_client')
        self.client = self.create_client(DetectBlock, 'detect_block')
        # 等待服务端启动
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('等待服务端启动...')
        
        self.req = DetectBlock.Request()

    def send_request(self, color):
        self.req.color = color
        self.future = self.client.call_async(self.req)
        rclpy.spin_until_future_complete(self, self.future)
        return self.future.result()

def main(args=None):
    rclpy.init(args=args)
    client = ColorDetectorClient()
    
    print("\n=== 颜色方块识别系统 ===")
    print("请输入要识别的颜色 (red, green, blue)，输入 'q' 退出：")

    while True:
        user_input = input("\n请输入颜色: ").strip().lower()
        if user_input == 'q':
            break
        if user_input not in ['red', 'green', 'blue']:
            print("输入无效，请输入 red, green 或 blue。")
            continue

        print(f"正在识别 {user_input}...")
        response = client.send_request(user_input)
        
        if response.success:
            print(f"✅ 找到目标！中心坐标: (x={response.x}, y={response.y}), 宽高: {response.width}x{response.height}")
        else:
            print(f"❌ 画面中未找到 {user_input} 方块。")

    client.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
