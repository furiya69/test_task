import serial
import rclpy
from rclpy.node import Node
from std_msgs.msg import String


def parse_gpgga(line):
    if not line.startswith("$GPGGA,"):
        return None

    parts = line.split(",")
    if len(parts) < 8:
        return None

    if parts[6] in ("", "0"):
        return None

    if not parts[2] or not parts[3] or not parts[4] or not parts[5] or not parts[7]:
        return None

    try:
        lat = int(parts[2][:2]) + float(parts[2][2:]) / 60
        lon = int(parts[4][:3]) + float(parts[4][3:]) / 60
        sats = int(parts[7])
    except ValueError:
        return None

    return f"GPS: {lat:.4f}° {parts[3]}, {lon:.4f}° {parts[5]} | Супутники: {sats}"


class GpsNode(Node):
    def __init__(self):
        super().__init__("gps_node")

        self.declare_parameter("port", "/dev/ttyUSB0")
        port = self.get_parameter("port").value

        self.publisher_ = self.create_publisher(String, "/gps_position", 10)
        self.ser = None

        try:
            self.ser = serial.Serial(port, 9600, timeout=0.1)
            self.get_logger().info(f"Підключено до {port}")
        except serial.SerialException as e:
            self.get_logger().error(f"Не вдалося відкрити {port}: {e}")

        self.timer = self.create_timer(0.1, self.read_gps)

    def read_gps(self):
        if self.ser is None:
            return

        try:
            if self.ser.in_waiting > 0:
                line = self.ser.readline().decode("ascii", errors="ignore").strip()
                result = parse_gpgga(line)
                if result:
                    msg = String()
                    msg.data = result
                    self.publisher_.publish(msg)
                    self.get_logger().info(result)
        except serial.SerialException as e:
            self.get_logger().error(f"Помилка читання UART: {e}")
            self.ser.close()
            self.ser = None


def main(args=None):
    rclpy.init(args=args)
    node = GpsNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if node.ser is not None and node.ser.is_open:
            node.ser.close()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
