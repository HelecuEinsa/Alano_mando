import rclpy  # Importa la librería principal de ROS 2 para Python
from rclpy.node import Node  # Importa la clase base para nodos ROS 2
from std_msgs.msg import String  # Importa el tipo de mensaje String de ROS 2
from sensor_msgs.msg import Joy

class MonomandoWifiNode(Node):
    def __init__(self):
        super().__init__('monomando_ros2_node')  # Inicializa el nodo con el nombre dado
        # Publicador para los comandos recibidos por TCP
        self.subscription = self.create_subscription(
            Joy,
            'joy',
            self.joy_callback,
            10
        )
        self.publisher_command = self.create_publisher(String, 'monomando_command_pre', 10)
        #self.msactuales = datetime.now().microsecond + datetime.now().second *1000000
        self.get_logger().info('monomando_ros2_node initialized!')  # Mensaje de inicio en el log       
        self.eje_x = 0
        self.eje_y = 0
        self.boton = 0

        # Temporizador para publicar el estado de la conexión cada 0.001 segundos
        self.create_timer(0.2, self.publish_command_pre)

    def joy_callback(self,msg):
        #self.get_logger().info(f'x axis: {msg.axes[3]}, y axis: {msg.axes[4]}, dead man button: {msg.buttons[5]}')
        self.eje_x = msg.axes[3]
        self.eje_y = msg.axes[4]
        self.boton = msg.buttons[5]
        return

    def leer_adc(canal):
        adc = spi.xref2([1, (8+canal) << 4, 0])
        return ((adc[1] & 3) << 8) + adc[2]

    def mapear_valor(valor, in_min, in_max, out_min, out_max):
        return int((valor - in_min) * (out_max - out_min) / (in_max - in_min) + out_min)

    def publish_command_pre(self):
        eje_x_mapeado = self.eje_x*100
        eje_y_mapeado = self.eje_y*100
        mensaje = String()
        mensaje.data = f'eje_x: {str(eje_x_mapeado)}, eje_y: {str(eje_y_mapeado)}, boton: {str(self.boton)}'
        self.get_logger().info(f'{mensaje}')
        self.publisher_command.publish(mensaje)

def main(args=None):
    rclpy.init(args=args)  # Inicializa ROS 2
    node = MonomandoWifiNode()  # Crea el nodo
    try:
        rclpy.spin(node)  # Mantiene el nodo corriendo
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()  # Destruye el nodo al finalizar
        rclpy.shutdown()  # Apaga ROS 2

if __name__ == '__main__':
    main()