import RPi.GPIO as GPIO
import time

# ======================
# CONFIGURAÇÕES
# ======================

GPIO.setmode(GPIO.BCM)

ENCODER_PIN = 17   # AJUSTE

# ======================
# SETUP
# ======================

GPIO.setup(ENCODER_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

pulsos = 0
estado_anterior = GPIO.input(ENCODER_PIN)

print("Teste de encoder - bancada")
print("Gire o eixo. Ctrl+C para sair.\n")

# ======================
# LOOP
# ======================

try: 
    while True:
        estado_atual = GPIO.input(ENCODER_PIN)
        print(f"Estado atual: {estado_atual}, Estado anterior: {estado_anterior}")
        # Detecta borda de subida
        if estado_atual == GPIO.HIGH and estado_anterior == GPIO.LOW:
            pulsos += 1
            print(f"Pulsos: {pulsos}")

        estado_anterior = estado_atual

        time.sleep(0.1)  

except KeyboardInterrupt:
    print("\nTeste encerrado")
    GPIO.cleanup()
