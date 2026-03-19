from car_control_api import Car, PID
import time

ip = "10.42.0.1"
port = "1233"

DESIRED_DISTANCE_CM = 15.0
FRONT_THRESHOLD_CM = 20.0
LINEAR_SPEED = 0.18
MAX_STEERING_DEG = 30.0
LOOP_HZ = 15
MAX_WALL_DETECT_CM = 50.0

# PID gains
K_p = 1.5
K_i = 0.01
K_d = 0.2

client = Car()

def main():
    if not client.connect(ip, port):
        print("Failed to connect to the robot.")
        exit(1)

    client.setLEDValue(0)

    pid = PID(K_p, K_i, K_d)

    # Determine wall side at the beginning
    ultrasonic = client.getUltrasonic()
    if ultrasonic is None or len(ultrasonic) != 3:
        print("Failed to get initial ultrasonic data.")
        client.disconnect()
        exit(1)

    left_dist, right_dist, front_dist = ultrasonic

    k_side = 0  # 1 for right, -1 for left

    if left_dist < right_dist and left_dist < MAX_WALL_DETECT_CM:
        k_side = -1.0
        print("Detected wall on the left side.")
    elif right_dist < left_dist and right_dist < MAX_WALL_DETECT_CM:
        k_side = 1.0
        print("Detected wall on the right side.")
    else:
        print("No clear wall detected; stopping program.")
        return

    print("Starting wall following. Press Ctrl+C to stop.")

    try:
        while True:
            ultrasonic = client.getUltrasonic()

            if ultrasonic is None or len(ultrasonic) != 3:
                print("Failed to get ultrasonic data.")
                client.setDeviceControl(0.0, 0.0)
                time.sleep(1.0 / (LOOP_HZ * 2.0))
                continue
            
            left_dist, right_dist, front_dist = ultrasonic

            wall_dist = left_dist if k_side == -1.0 else right_dist
            
            speed = 0.0
            steering = 0.0
            
            if front_dist > FRONT_THRESHOLD_CM:
                # Compute error for wall following
                error = DESIRED_DISTANCE_CM - wall_dist
                
                # Update control
                pid.update_control(error)
                steering = k_side * pid.get_control()
                
                steering = max(min(steering, MAX_STEERING_DEG), 
                            -MAX_STEERING_DEG)
                speed = LINEAR_SPEED
            else:
                break
            
            client.setDeviceControl(speed, steering)
            
            time.sleep(1.0 / LOOP_HZ)

    except KeyboardInterrupt:
        print("\nStopping wall follow.")

    finally:
        client.setDeviceControl(0.0, 0.0)
        client.setLEDValue(255)
        print("disconnected?", client.disconnect(), "\n")


if __name__ == '__main__':
    main()