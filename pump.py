import time
from gpiozero import OutputDevice

# Define control pins for Driver MC1 based on your handwritten sheet
IN1 = OutputDevice(17) # GPIO 17 (Pin 11)
IN2 = OutputDevice(27) # GPIO 27 (Pin 13)

def pump_forward(duration):
    print("Running pump forward...")
    IN1.on()
    IN2.off()
    time.sleep(duration)
    stop_pump()

def pump_reverse(duration):
    print("Running pump in reverse...")
    IN1.off()
    IN2.on()
    time.sleep(duration)
    stop_pump()

def stop_pump():
    print("Stopping pump.")
    IN1.off()
    IN2.off()

if __name__ == "__main__":
    try:
        # Run forward for 3 seconds, pause, then reverse for 3 seconds
        pump_forward(3)
        time.sleep(1)
        pump_reverse(3)
    except KeyboardInterrupt:
        stop_pump()
