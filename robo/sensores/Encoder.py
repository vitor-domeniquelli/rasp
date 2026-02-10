import RPi.GPIO as GPIO

class Encoder:
    def __init__(self, pin):
        self.pin = pin
        self.pulses = 0
        
        GPIO.setup(self.pin, GPIO.IN)
        
        # Detects pulse from the sensor
        GPIO.add_event_detect(self.pin, GPIO.RISING, callback=self._count, bouncetime=1)

    def _count(self, channel):
        """Esta função roda em uma thread separada gerada pelo SO"""
        self.pulses += 1

    @property
    def reset_reading(self):
        """Lê os pulsos acumulados e zera o contador para o próximo ciclo"""
        value = self.pulses
        self.pulses = 0
        return value