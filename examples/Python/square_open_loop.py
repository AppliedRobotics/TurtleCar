from car_control_api import Car
import time
import math

ip = "10.42.0.1"
port = "1233"

WHEELBASE = 0.15     # meters
SPEED = 0.25         # m/s
TURN_STEERING = 30   # degrees

client = Car()

def drive_square():
    # Radius R = L / tan(angle)
    radius = WHEELBASE / math.tan(math.radians(TURN_STEERING)) # turn radius
    # 90 deg turn ~ 1/4 circle distance = (2 * pi * R) / 4
    arc_length = 2 * math.pi * radius * (90 / 360)
    
    turn_avg_speed = SPEED * 0.75 # cause the car loses some speed in the turn
    turn_duration = arc_length / turn_avg_speed
    
    straight_duration = 2.0 # sec

    print("Starting Square Pattern...")

    for i in range(4):
        # DRIVE STRAIGHT
        print(f"Side {i+1}: Going Straight")
        client.setDeviceControl(SPEED, 0.0)
        time.sleep(straight_duration)

        # TURN 90 DEGREES
        print(f"Side {i+1}: Turning")
        client.setDeviceControl(SPEED, TURN_STEERING)
        time.sleep(turn_duration)

    # Stop at the end
    client.setDeviceControl(0.0, 0.0)
    print("Mission completed!")

def main():
    if not client.connect(ip, port):
        print("Failed to connect to the robot.")
        exit(1)

    client.setLEDValue(0)

    print("Starting mission. Press Ctrl+C to stop.")

    try:
        drive_square()

    except KeyboardInterrupt:
        print("\nStopping mission.")

    finally:
        client.setDeviceControl(0.0, 0.0)
        client.setLEDValue(255)
        print("disconnected?", client.disconnect(), "\n")
        
if __name__=='__main__':
    main()
