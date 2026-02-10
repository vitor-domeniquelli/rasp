import pygame
import RPi.GPIO as GPIO
import time
import sys
'''
Controle de dois motores DC usando um controle Xbox via Raspberry Pi.
Utiliza PWM para controle de velocidade, com rampa de aceleração e frenagem segura.
Comandos:
- Gatilho esquerdo (L2): Velocidade do motor esquerdo
- Gatilho direito (R2): Velocidade do motor direito
- Botão L1: Inverter sentido do motor esquerdo
- Botão R1: Inverter sentido do motor direito
- Botão Xbox: Encerrar o programa
'''
# ======================================================
# CONFIGURAÇÃO DE PINOS (AJUSTE AO SEU HARDWARE)
# ======================================================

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
BUTTON_B = 1

DEADZONE = 0.05
LOOP_DT = 0.02   # 50 Hz

# ======================================================
# CLASSE MOTOR (RAMPA + FREIO + INVERSÃO SEGURA)
# ======================================================

class Motor:
    FORWARD = 1
    BACKWARD = -1

    def __init__(self, pin_pwm, pin_in1, pin_in2, ramp_step=0.02):
        self.pin_pwm = pin_pwm
        self.pin_in1 = pin_in1
        self.pin_in2 = pin_in2

        self.ramp_step = ramp_step
        self.current_velocity = 0.0
        self.current_direction = Motor.FORWARD

        GPIO.setup(self.pin_pwm, GPIO.OUT)
        GPIO.setup(self.pin_in1, GPIO.OUT)
        GPIO.setup(self.pin_in2, GPIO.OUT)

        self.pwm = GPIO.PWM(self.pin_pwm, 1000)
        self.pwm.start(0)

        self.stop(coast=True)

    def update(self, target_velocity, target_direction):
        target_velocity = max(0.0, min(1.0, target_velocity))

        # Caso de inversão de sentido → freia antes
        if target_direction != self.current_direction:
            if self.current_velocity > 0.0:
                self._brake()
                self.current_velocity = max(
                    self.current_velocity - self.ramp_step * 2,
                    0.0
                )
                return
            else:
                self.current_direction = target_direction

        # Rampa normal de velocidade
        if self.current_velocity < target_velocity:
            self.current_velocity = min(
                self.current_velocity + self.ramp_step,
                target_velocity
            )
        elif self.current_velocity > target_velocity:
            self.current_velocity = max(
                self.current_velocity - self.ramp_step,
                target_velocity
            )

        self._apply_drive()

    def _apply_drive(self):
        if self.current_direction == Motor.FORWARD:
            GPIO.output(self.pin_in1, GPIO.HIGH)
            GPIO.output(self.pin_in2, GPIO.LOW)
        else:
            GPIO.output(self.pin_in1, GPIO.LOW)
            GPIO.output(self.pin_in2, GPIO.HIGH)

        self.pwm.ChangeDutyCycle(self.current_velocity * 100)

    def _brake(self):
        GPIO.output(self.pin_in1, GPIO.HIGH)
        GPIO.output(self.pin_in2, GPIO.HIGH)
        self.pwm.ChangeDutyCycle(0)

    def stop(self, coast=False):
        self.current_velocity = 0.0
        if coast:
            GPIO.output(self.pin_in1, GPIO.LOW)
            GPIO.output(self.pin_in2, GPIO.LOW)
        else:
            self._brake()
        self.pwm.ChangeDutyCycle(0)

# ======================================================
# FUNÇÕES AUXILIARES
# ======================================================

def read_trigger(js, axis_index):
    raw = js.get_axis(axis_index)

    # Normalização robusta
    value = raw / 32767.0
    value = max(0.0, min(1.0, value))

    return value

# ======================================================
# MAIN
# ======================================================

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
        
        if js.get_button(BUTTON_B):
            left_motor.brake()
            right_motor.brake()
            time.sleep(LOOP_DT)
            continue

        # Leitura dos gatilhos
        left_vel = read_trigger(js, AXIS_L2)
        right_vel = read_trigger(js, AXIS_R2)

        if left_vel < DEADZONE:
            left_vel = 0.0
        if right_vel < DEADZONE:
            right_vel = 0.0

        # Sentido
        left_dir = Motor.BACKWARD if js.get_button(BUTTON_L1) else Motor.FORWARD
        right_dir = Motor.BACKWARD if js.get_button(BUTTON_R1) else Motor.FORWARD

        # Atualiza motores
        left_motor.update(left_vel, left_dir)
        right_motor.update(right_vel, right_dir)

        # Encerrar
        if js.get_button(BUTTON_XBOX):
            print("Encerrando...")
            running = False

        time.sleep(LOOP_DT)

    left_motor.stop()
    right_motor.stop()
    GPIO.cleanup()
    pygame.quit()

# ======================================================
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        GPIO.cleanup()
        pygame.quit()
