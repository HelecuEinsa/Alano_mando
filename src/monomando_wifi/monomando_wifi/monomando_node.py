import rclpy  # Importa la librería principal de ROS 2 para Python
import spidev
from rclpy.node import Node  # Importa la clase base para nodos ROS 2
from std_msgs.msg import String  # Importa el tipo de mensaje String de ROS 2
import socket  # Importa la librería de sockets para comunicación TCP/IP
import threading  # Importa threading para ejecutar procesos en paralelo
import time  # Importa time para manejo de tiempos y temporizadores
from datetime import datetime
import RPi.GPIO as GPIO

# Configuración SPI para MPC3008
spi = spidev.SpiDev()
spi.open(0,0)
spi.max_speed_hz =1350000

# Configurar el botón del mando en GPIO
SWITCH_PIN = 17
GPIO.setmode(GPIO.BCM)
GPIO.setup(SWITCH_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

class MonomandoWifiNode(Node):
    def __init__(self):
        super().__init__('monomando_ros2_node')  # Inicializa el nodo con el nombre dado
        # Publicador para los comandos recibidos por TCP
        self.publisher_command = self.create_publisher(String, 'monomando_command_pre', 10)
        #self.msactuales = datetime.now().microsecond + datetime.now().second *1000000
        self.get_logger().info('Monomando WiFi node started!')  # Mensaje de inicio en el log        

        # Inicia el hilo del servidor TCP para no bloquear el hilo principal de ROS 2
        self.server_thread = threading.Thread(target=self.tcp_server, daemon=True)
        self.server_thread.start()

        # Temporizador para publicar el estado de la conexión cada 0.001 segundos
        self.create_timer(0.2, self.publish_command_pre)

    def leer_adc(canal):
        adc = spi.xref2([1, (8+canal) << 4, 0])
        return ((adc[1] & 3) << 8) + adc[2]

    def mapear_valor(valor, in_min, in_max, out_min, out_max):
        return int((valor - in_min) * (out_max - out_min) / (in_max - in_min) + out_min)

    def publish_command_pre(self):
        eje_x = self.leer_adc(0)
        eje_y = self.leer_adc(1)
        boton = GPIO.input(SWITCH_PIN)
        boton_nice = 0 if boton == 1 else 1
        eje_x_mapeado = self.mapear_valor(eje_x, 0, 1023, -100, 100)
        eje_y_mapeado = self.mapear_valor(eje_y, 0, 1023, -100, 100)
        mensaje = f'{{"eje_x": {eje_x_mapeado}, "eje_y": {eje_y_mapeado}, "boton": {boton_nice}}}'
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