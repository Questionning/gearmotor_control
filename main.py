"""
Pin mapping information
C1 - GP20
C2 - GP21
IN1 - GP19
IN2 - GP18

M1 - Motor A
M2 - Motor A 

VCC (encoder) - 3.3V pico 
GND (encoder) - GND breadboard line
VSYS (pico) - 5V breadboard line
GND (pico) - GND breadboard line
GND (driver) - GND breadboard line
VSYS (driver) - 5V breadboard line
"""



import machine
import time


# --- Encoder (quadrature) ---
encoder_c1 = machine.Pin(20, machine.Pin.IN, machine.Pin.PULL_UP)
encoder_c2 = machine.Pin(21, machine.Pin.IN, machine.Pin.PULL_UP)

position = 0  # in encoder ticks, +/- depending on direction

# --- Position control tuning ---
KP = 0.8          # proportional gain -- how aggressively speed responds to error
MIN_SPEED = 23    # minimum speed to actually overcome friction and move
MAX_SPEED = 70    # cap so we don't slam the motor at full power
TOLERANCE = 2.0   # degrees -- how close counts as "arrived"
TICKS_PER_REV = 4137.3  # measured experimentally

# Speed is controlled by PWM-ing whichever IN pin is "active";
# the other IN pin is held low. Swapping which one is PWM'd reverses direction.

PWM_FREQ = 1000  # Hz -- fine for L298N; raise later if motor whines

in1 = machine.PWM(machine.Pin(19))
in2 = machine.PWM(machine.Pin(18))
in1.freq(PWM_FREQ)
in2.freq(PWM_FREQ)

def encoder_isr(pin):
    global position
    # Compare C1 and C2 to determine direction
    if encoder_c1.value() == encoder_c2.value():
        position += 1
    else:
        position -= 1

# Trigger on every edge of C1 (rising and falling) for higher resolution
encoder_c1.irq(trigger=machine.Pin.IRQ_RISING | machine.Pin.IRQ_FALLING, handler=encoder_isr)




def set_motor(speed):
    """
    speed: -100 to 100
      positive -> one direction
      negative -> other direction
      0        -> coast (both low)
    """
    speed = -speed  # flip so positive speed increases encoder position
    speed = max(-100, min(100, speed))
    duty = int(abs(speed) / 100 * 65535)

    if speed > 0:
        in1.duty_u16(duty)
        in2.duty_u16(0)
    elif speed < 0:
        in1.duty_u16(0)
        in2.duty_u16(duty)
    else:
        in1.duty_u16(0)
        in2.duty_u16(0)

def stop_motor():
    in1.duty_u16(0)
    in2.duty_u16(0)

def ticks_to_degrees(ticks):
    return (ticks / TICKS_PER_REV) * 360

def get_angle():
    return ticks_to_degrees(position)

def go_to_angle(target_degrees, timeout_s=10):
    start_time = time.ticks_ms()

    while True:
        current = get_angle()
        error = target_degrees - current

        if abs(error) <= TOLERANCE:
            stop_motor()
            print("Reached target. Final angle:", current)
            return True

        if time.ticks_diff(time.ticks_ms(), start_time) > timeout_s * 1000:
            stop_motor()
            print("Timeout. Final angle:", current)
            return False

        # Proportional speed: scales with error, direction from sign of error
        speed = KP * error
        # Clamp to max
        speed = max(-MAX_SPEED, min(MAX_SPEED, speed))
        # Enforce minimum speed so it doesn't stall out near the target
        if 0 < abs(speed) < MIN_SPEED:
            speed = MIN_SPEED if speed > 0 else -MIN_SPEED

        set_motor(speed)
        time.sleep(0.02)  # small delay so we don't hammer the loop too fast



# --- quick test ---
if __name__ == "__main__":
    # initial = get_angle()
    # print(f'initial angle: {initial}')
    # set_motor(90)
    # time.sleep(8)
    # forward = get_angle()
    # print(f'angle after 8s at 90: {forward}')
    # set_motor(-90)
    # time.sleep(8)
    # backward = get_angle()
    # print(f'angle after 8s at -90: {backward}')
    # print(f'Total forward slip: {backward - initial}')

    set_motor(99)
    print("Starting motor")
    time.sleep(20)
    print("finished running")
    stop_motor()