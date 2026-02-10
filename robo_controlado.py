import pygame
import RPi.GPIO as GPIO
import time
import sys
'''
VERSÃO COM CONTROLE DE VELOCIDADE E SENTIDO
USANDO GATILHOS E BOTOES L1/R1 DO CONTROLE XBOX
L2/R2 = velocidade
L1/R1 = ré
XBOX = sair

SEM CONTROLE DE RAMPA
'''
# =====================
# CLASSES
# ====================
class Motor:
    FORWARD = 1
    BACKWARD = -1

    def __init__(self, pin_pwm, pin_forward, pin_backward, pwm_freq=1000):
        self.pin_pwm = pin_pwm
        self.pin_forward = pin_forward
        self.pin_backward = pin_backward

        GPIO.setup(self.pin_pwm, GPIO.OUT)
        GPIO.setup(self.pin_forward, GPIO.OUT)
        GPIO.setup(self.pin_backward, GPIO.OUT)

        self.pwm = GPIO.PWM(self.pin_pwm, pwm_freq)
        self.pwm.start(0)

        self.stop()

    def set(self, velocity, direction):
        """
        velocity: 0.0 a 1.0
        direction: Motor.FORWARD ou Motor.BACKWARD
        """
        velocity = max(0.0, min(1.0, velocity))

        if direction == Motor.FORWARD:
            GPIO.output(self.pin_forward, GPIO.HIGH)
            GPIO.output(self.pin_backward, GPIO.LOW)
        elif direction == Motor.BACKWARD:
            GPIO.output(self.pin_forward, GPIO.LOW)
            GPIO.output(self.pin_backward, GPIO.HIGH)
        else:
            self.stop()
            return

        self.pwm.ChangeDutyCycle(velocity * 100)

    def stop(self):
        GPIO.output(self.pin_forward, GPIO.LOW)
        GPIO.output(self.pin_backward, GPIO.LOW)
        self.pwm.ChangeDutyCycle(0)

# =====================
# FUNÇÕES AUXILIARES
# =====================
def read_trigger(js, axis_index):
    raw = js.get_axis(axis_index)

    # Normalização robusta
    value = raw / 32767.0
    value = max(0.0, min(1.0, value))

    return value

# =====================
# PINOS
# =====================

LEFT_PWM = 18
LEFT_IN1 = 23
LEFT_IN2 = 24

RIGHT_PWM = 13
RIGHT_IN1 = 27
RIGHT_IN2 = 22

# Controle Xbox
AXIS_L2 = 2
AXIS_R2 = 5

BUTTON_L1 = 4
BUTTON_R1 = 5
BUTTON_XBOX = 10

DEADZONE = 0.05
LOOP_DT = 0.02  # 50 Hz

# =====================
# MAIN
# =====================

def main():
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)

    left_motor = Motor(LEFT_PWM, LEFT_IN1, LEFT_IN2)
    right_motor = Motor(RIGHT_PWM, RIGHT_IN1, RIGHT_IN2)

    pygame.init()
    pygame.joystick.init()

    if pygame.joystick.get_count() == 0:
        print("Nenhum controle encontrado")
        sys.exit(1)

    js = pygame.joystick.Joystick(0)
    js.init()

    print("Controle conectado:", js.get_name())
    print("L2/R2 = velocidade | L1/R1 = ré | XBOX = sair\n")

    running = True

    while running:
        pygame.event.pump()

        # Velocidade
        left_vel = read_trigger(js, AXIS_L2)
        right_vel = read_trigger(js, AXIS_R2)

        if left_vel < DEADZONE:
            left_vel = 0.0
        if right_vel < DEADZONE:
            right_vel = 0.0

        # Sentido
        left_dir = Motor.BACKWARD if js.get_button(BUTTON_L1) else Motor.FORWARD
        right_dir = Motor.BACKWARD if js.get_button(BUTTON_R1) else Motor.FORWARD

        # Aplica nos motores
        left_motor.set(left_vel, left_dir)
        right_motor.set(right_vel, right_dir)

        # Saída
        if js.get_button(BUTTON_XBOX):
            print("Encerrando...")
            running = False

        time.sleep(LOOP_DT)

    left_motor.stop()
    right_motor.stop()
    GPIO.cleanup()
    pygame.quit()

# =====================
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        GPIO.cleanup()
        pygame.quit()
