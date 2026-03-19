from car_control_api import Car
import time

ip = "10.42.0.1"
port = "1233"

BLACK = 0
WHITE = 1
FOLLOW_SPEED = 0.12
LEFT_TURN_DEG = 30.0
RIGHT_TURN_DEG = -30.0

client = Car()

def main():    
    if not client.connect(ip, port):
        print("Failed to connect to the robot.")
        exit(1)

    client.setZeroOdom()
    client.setLEDValue(0)

    print("Starting line following. Press Ctrl+C to stop.")

    last_left = last_middle = last_right = 0
    left_data = middle_data = right_data = 0

    try:
        while True:
            line_data = client.getLine()

            if line_data is None or len(line_data) != 3:
                print("Failed to get line data.")
                client.setDeviceControl(0.0, 0.0)
                continue

            # правый, левый, средний, мб разный для каждого
            right_data, left_data, middle_data = line_data 

            speed = 0.0
            steering = 0.0

            if left_data == WHITE and middle_data == WHITE and right_data == WHITE:
                left_data = last_left
                middle_data = last_middle
                right_data = last_right

            elif left_data == WHITE and middle_data == BLACK and right_data == WHITE:
                speed = FOLLOW_SPEED
                steering = 0.0 
            
            elif left_data == BLACK and middle_data == WHITE and right_data == WHITE:
                speed = FOLLOW_SPEED
                steering = LEFT_TURN_DEG

            elif left_data == BLACK and middle_data == BLACK and right_data == WHITE:
                speed = FOLLOW_SPEED
                steering = LEFT_TURN_DEG

            elif left_data == WHITE and middle_data == WHITE and right_data == BLACK:
                speed = FOLLOW_SPEED
                steering = RIGHT_TURN_DEG

            elif left_data == WHITE and middle_data == BLACK and right_data == BLACK:
                speed = FOLLOW_SPEED
                steering = RIGHT_TURN_DEG

            elif left_data == BLACK and middle_data == BLACK and right_data == BLACK:
                speed = 0.0
                steering = 0.0

            client.setDeviceControl(speed, steering)

            last_left = left_data
            last_middle = middle_data
            last_right = right_data

    except KeyboardInterrupt:
        print("\nStopping line follow.")

    finally:
        client.setDeviceControl(0.0, 0.0)
        client.setLEDValue(255)
        print("disconnected?", client.disconnect(), "\n")


if __name__ == '__main__':
    main()