from car_control_api import Car, PID
import time
import math

ip = "10.42.0.1"
port = "1233"

TARGET_ARUCO_ID = 1
TARGET_ARUCO_X = 0.0  # target aruco center
FOLLOW_DISTANCE = 0.25  # m
MAX_SPEED = 0.2  # m/s
MIN_SPEED = -0.1  # m/s
MAX_STEERING_DEG = 30.0
FRONT_OBSTACLE_MAX = 15 # cm
LOOP_HZ = 15
FRONT_US_ID = 3

STEER_KP = 50.0
STEER_KI = 0.5
STEER_KD = 10.0

SPEED_KP = 0.5
SPEED_KI = 0.01
SPEED_KD = 0.1

client = Car()

def readArucos():
    arucos = client.getArucos()
    if arucos is None:
        print("Failed to get Aruco data.")
        client.setDeviceControl(0.0, 0.0)
        return [0, 0]
    
    target_pose = None
    for marker in arucos:
        if marker.get('id') == TARGET_ARUCO_ID:
            target_pose = marker.get('pose')
            break
    
    if target_pose is None:
        client.setDeviceControl(0.0, 0.0)
        print("Target Aruco marker not detected.")
        return [0, 0]
    
    position = target_pose.get('position')
    if position is None:
        print("Invalid pose data.")
        return [0, 0]
    
    x = position.get('x', 0.0)  # x axis goes right from camera
    y = position.get('y', 0.0)  # y axis goes down from camera
    z = position.get('z', 0.0)  # z axis looks straight outward from cam
    
    return [x, z]

def main():
    if not client.connect(ip, port):
        print("Failed to connect to the robot.")
        exit(1)

    client.setZeroOdom()
    client.setLEDValue(0)

    steer_pid = PID(STEER_KP, STEER_KI, STEER_KD)
    speed_pid = PID(SPEED_KP, SPEED_KI, SPEED_KD)

    print("Starting Aruco marker following. Press Ctrl+C to stop.")

    try:
        while True:            
            speed = 0.0
            steering = 0.0

            ultrasonic_front = client.getUltrasonicSens(FRONT_US_ID)
            if ultrasonic_front is not None:
                front_dist_cm = ultrasonic_front
            else:
                front_dist_cm = 0
            
            if front_dist_cm > FRONT_OBSTACLE_MAX:
                x, z = readArucos()

                if x == 0 and z == 0: 
                    time.sleep(1.0 / (LOOP_HZ * 2.0))
                    continue

                # lateral_error > 0 -> aruco to the right -> steering_angle < 0
                lateral_error = -(x - TARGET_ARUCO_X)
                steer_pid.update_control(lateral_error)
                steering = steer_pid.get_control()
                
                steering = max(min(steering, MAX_STEERING_DEG), 
                            -MAX_STEERING_DEG)
                
                # longitudinal error > 0 -> z > desired -> ++speed
                long_error = z - FOLLOW_DISTANCE
                # print("Dist to target: ", long_error)
                speed_pid.update_control(long_error)
                speed = speed_pid.get_control()
                
                speed = max(min(speed, MAX_SPEED), MIN_SPEED)
            
            client.setDeviceControl(speed, steering)
            
            time.sleep(1.0 / LOOP_HZ)

    except KeyboardInterrupt:
        print("Stopping Aruco following.")

    finally:
        client.setDeviceControl(0.0, 0.0)
        client.setLEDValue(255)
        print("disconnected?", client.disconnect(), "\n")


if __name__ == '__main__':
    main()