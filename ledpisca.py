import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BOARD)
pinoLed=12 #pino 12 -  GPIO 18

for i in range(5):
    GPIO.setup(pinoLed, GPIO.OUT)
    GPIO.output(pinoLed, GPIO.HIGH) # acende o LED
    time.sleep(1)                   # espera 1 segundo
    GPIO.output(pinoLed, GPIO.LOW)  # apaga o LED
    time.sleep(1)                   # espera 1 segundo