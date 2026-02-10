import RPi.GPIO as GPIO;

class Motor:
    def __init__(self, pinForward, pinBackward, pin_pwm):
        self.pinForward = pinForward
        self.pinBackward = pinBackward
        self.pin_pwm = pin_pwm

        GPIO.setup(self.pinForward, GPIO.OUT)
        GPIO.setup(self.pinBackward, GPIO.OUT)
        GPIO.setup(self.pin_pwm, GPIO.OUT)

        self.pwm = GPIO.PWM(self.pin_pwm, 1000)
        self.pwm.start(0)

    def drive(self, speed):
        if speed > 0:
            GPIO.output(self.pinForward, GPIO.HIGH)
            GPIO.output(self.pinBackward, GPIO.LOW)
            self.pwm.ChangeDutyCycle(speed)
        elif speed < 0:
            GPIO.output(self.pinForward, GPIO.LOW)
            GPIO.output(self.pinBackward, GPIO.HIGH)
            self.pwm.ChangeDutyCycle(abs(speed))
        else:
            GPIO.output(self.pinForward, GPIO.LOW)
            GPIO.output(self.pinBackward, GPIO.LOW)
            self.pwm.ChangeDutyCycle(0)

    def brake(self):
        GPIO.output(self.pinForward, GPIO.HIGH)
        GPIO.output(self.pinBackward, GPIO.HIGH)
        self.pwm.ChangeDutyCycle(0)