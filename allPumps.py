import time
from gpiozero import OutputDevice

# --- PIN DEFINITIONS FOR ALL 5 DRIVERS ---
# MC1
MC1_IN1 = OutputDevice(17) # Pin 11
MC1_IN2 = OutputDevice(27) # Pin 13

# MC2
MC2_IN1 = OutputDevice(5)  # Pin 29
MC2_IN2 = OutputDevice(6)  # Pin 31

# MC3
MC3_IN1 = OutputDevice(13) # Pin 33
MC3_IN2 = OutputDevice(14) # Pin 35

# MC4
MC4_IN1 = OutputDevice(23) # Pin 16
MC4_IN2 = OutputDevice(24) # Pin 18

# MC5
MC5_IN1 = OutputDevice(12) # Pin 32
MC5_IN2 = OutputDevice(16) # Pin 36

# --- CONTROL FUNCTIONS ---
def run_pump(mc_number, direction="forward", duration=3):
    """Runs a specific pump (1-5) forward or in reverse for a set duration."""
    # Select the correct pair of pins based on the motor controller number
    if mc_number == 1:
        pin_in1, pin_in2 = MC1_IN1, MC1_IN2
    elif mc_number == 2:
        pin_in1, pin_in2 = MC2_IN1, MC2_IN2
    elif mc_number == 3:
        pin_in1, pin_in2 = MC3_IN1, MC3_IN2
    elif mc_number == 4:
        pin_in1, pin_in2 = MC4_IN1, MC4_IN2
    elif mc_number == 5:
        pin_in1, pin_in2 = MC5_IN1, MC5_IN2
    else:
        print("Invalid MC number! Choose between 1 and 5.")
        return

    print(f"Running Pump MC{direction} ({direction})...")
    
    if direction == "forward":
        pin_in1.on()
        pin_in2.off()
    elif direction == "reverse":
        pin_in1.off()
        pin_in2.on()
        
    time.sleep(duration)
    
    # Stop the specific pump
    pin_in1.off()
    pin_in2.off()
    print(f"Pump MC{mc_number} stopped.")

def stop_all_pumps():
    """Safety function to shut down all motor drivers immediately."""
    print("Stopping all pumps.")
    for device in [MC1_IN1, MC1_IN2, MC2_IN1, MC2_IN2, MC3_IN1, MC3_IN2, MC4_IN1, MC4_IN2, MC5_IN1, MC5_IN2]:
        device.off()

if __name__ == "__main__":
    try:
        # Example 1: Run pump 1 forward for 2 seconds
        run_pump(1, direction="forward", duration=2)
        time.sleep(1)

        # Example 2: Run pump 5 in reverse for 2 seconds
        run_pump(5, direction="reverse", duration=2)
        
    except KeyboardInterrupt:
        stop_all_pumps()
import time
from gpiozero import OutputDevice

# --- PIN DEFINITIONS FOR ALL 5 DRIVERS ---
# MC1
MC1_IN1 = OutputDevice(17) # Pin 11
MC1_IN2 = OutputDevice(27) # Pin 13

# MC2
MC2_IN1 = OutputDevice(5)  # Pin 29
MC2_IN2 = OutputDevice(6)  # Pin 31

# MC3
MC3_IN1 = OutputDevice(13) # Pin 33
MC3_IN2 = OutputDevice(14) # Pin 35

# MC4
MC4_IN1 = OutputDevice(23) # Pin 16
MC4_IN2 = OutputDevice(24) # Pin 18

# MC5
MC5_IN1 = OutputDevice(12) # Pin 32
MC5_IN2 = OutputDevice(16) # Pin 36

# --- CONTROL FUNCTIONS ---
def run_pump(mc_number, direction="forward", duration=3):
    """Runs a specific pump (1-5) forward or in reverse for a set duration."""
    # Select the correct pair of pins based on the motor controller number
    if mc_number == 1:
        pin_in1, pin_in2 = MC1_IN1, MC1_IN2
    elif mc_number == 2:
        pin_in1, pin_in2 = MC2_IN1, MC2_IN2
    elif mc_number == 3:
        pin_in1, pin_in2 = MC3_IN1, MC3_IN2
    elif mc_number == 4:
        pin_in1, pin_in2 = MC4_IN1, MC4_IN2
    elif mc_number == 5:
        pin_in1, pin_in2 = MC5_IN1, MC5_IN2
    else:
        print("Invalid MC number! Choose between 1 and 5.")
        return

    print(f"Running Pump MC{direction} ({direction})...")
    
    if direction == "forward":
        pin_in1.on()
        pin_in2.off()
    elif direction == "reverse":
        pin_in1.off()
        pin_in2.on()
        
    time.sleep(duration)
    
    # Stop the specific pump
    pin_in1.off()
    pin_in2.off()
    print(f"Pump MC{mc_number} stopped.")

def stop_all_pumps():
    """Safety function to shut down all motor drivers immediately."""
    print("Stopping all pumps.")
    for device in [MC1_IN1, MC1_IN2, MC2_IN1, MC2_IN2, MC3_IN1, MC3_IN2, MC4_IN1, MC4_IN2, MC5_IN1, MC5_IN2]:
        device.off()

if __name__ == "__main__":
    try:
        # Example 1: Run pump 1 forward for 2 seconds
        run_pump(1, direction="forward", duration=2)
        time.sleep(1)

        # Example 2: Run pump 5 in reverse for 2 seconds
        run_pump(5, direction="reverse", duration=2)
        
    except KeyboardInterrupt:
        stop_all_pumps()
