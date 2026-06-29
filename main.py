import machine
import time


LED = machine.Pin(25, machine.Pin.OUT)  # Onboard LED for Pico


LED.high()  # Turn on the LED


# --- Pin Configuration ---
# Replace with the GPIO pins your HW-354 is connected to
IN1 = machine.Pin(16, machine.Pin.OUT)
IN2 = machine.Pin(18, machine.Pin.OUT)


def forward():
    IN1.high()
    IN2.low()

def backward():
    IN1.low()
    IN2.high()

def stop():
    IN1.low()
    IN2.low()

# --- Example Run ---

while True:
    try:
        LED.high()  # Turn on the LED to indicate the motor is running
        print("Moving forward...")
        forward()
        time.sleep(2)
        
        print("Stopping...")
        stop()
        time.sleep(2)
        
        print("Moving in other direction")
        backward()
        time.sleep(2)

    finally:
        # Ensure motor stops when code exits
        print("Stopping...")
        stop()
        LED.low()  # Turn off the LED
        time.sleep(2)
