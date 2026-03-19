from car_control_api import Car
import time
import math

ip = "10.42.0.1"
port = "1233"

waypoints = [[0.0, 0.0],
             [0.4, 0.048],
             [0.8, 0.173],
             [1.4, 0.397],
             [2.0, 0.5],]

client = Car()

def main():
    if not client.connect(ip, port):
        print("Failed to connect to the robot.")
        exit(1)

    client.setZeroOdom()
    client.setLEDValue(0)
    client.setDeviceControl(0.0, 0.0)

    print("Starting mission. Press Ctrl+C to stop.")

    try:
        for waypoint in waypoints:
            client.goToXY(waypoint[0], waypoint[1])
            time.sleep(3)

        print("Final Pose: ", client.getOdomPose())

    except KeyboardInterrupt:
        print("\nStopping mission.")

    finally:
        client.setDeviceControl(0.0, 0.0)
        client.setLEDValue(255)
        print("disconnected?", client.disconnect(), "\n")
        
if __name__=='__main__':
    main()
