import smbus

class IMU:
    def __init__(self, endereco=0x68, bus_number=1):
        self.bus = smbus.SMBus(bus_number)
        self.endereco = endereco
        
        # Acordar o MPU-6050 (ele inicia em modo sleep)
        # Escreve 0 no registrador de gerenciamento de energia (0x6B)
        self.bus.write_byte_data(self.endereco, 0x6B, 0)

    def read_data(self, registrador):
        """Lê 16 bits (high e low byte) e converte para inteiro com sinal"""
        high = self.bus.read_byte_data(self.endereco, registrador)
        low = self.bus.read_byte_data(self.endereco, registrador + 1)
        valor = (high << 8) + low
        
        if valor >= 0x8000:
            return -((65535 - valor) + 1)
        else:
            return valor

    def read_gyroscope(self):
        """
        Lê a velocidade angular no eixo Z.
        Retorna em graus por segundo (°/s).
        """
        # Registrador do Giroscópio Z é 0x47
        raw_z = self.read_data(0x47)
        
        # Escala padrão do MPU6050 é +/- 250 graus/s -> divisor é 131.0
        return raw_z / 131.0