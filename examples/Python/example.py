from car_control_api import Car  
import datetime
import cv2

ip = "10.42.0.1"
port = "1233"

last_time = None
def OnMes0(mes):
    global last_time
    current_time = datetime.datetime.now()
    if last_time is not None:
        delta_time = (current_time - last_time).total_seconds()
    else:
        delta_time = None
   
    last_time = current_time
   
    if delta_time is not None:
        log_message = f"Timestamp: {current_time}, Message: {mes}, \
            Delta Time: {delta_time:.2f} seconds\n"
    else:
        log_message = f"Timestamp: {current_time}, Message: {mes}, \
            Delta Time: N/A\n"
   
def OnMesImage(img):
    print(f"img = {img}\n")
    cv2.imwrite('img', img)
    
client = Car()

client.AddOnMessageUtils(OnMes0)
client.AddOnMessageImage(OnMesImage)

print("connected?", client.connect(ip, port), "\n")
print("setZeroOdom?", client.setZeroOdom(), "\n")
print("getOdomPose?", client.getOdomPose(), "\n")
print("getVelocity?", client.getVelocity(), "\n")
print("getColor?", client.getColor(), "\n")
print("getUltrasonic?", client.getUltrasonic(), "\n")
print("getTouch?", client.getTouch(), "\n")
print("getLine?", client.getLine(), "\n")
print("getWheelSpeed?", client.getWheelSpeed(), "\n")
print("getSteeringPose?", client.getSteeringPose(), "\n")
print("getUltrasonicSens?", client.getUltrasonicSens(1), "\n")
print("getTouchSens?", client.getTouchSens(2), "\n")
print("getLineSens?", client.getLineSens(3), "\n")
print("setVx?", client.setVx(0), "\n")
print("setSteeringPose?", client.setSteeringPose(0), "\n")
print("setVelocity?", client.setVelocity(0, 0), "\n")
print("setDeviceControl?", client.setDeviceControl(0, 0), "\n")
print("setLEDValue?", client.setLEDValue(0), "\n")
print("goToXY?", client.goToXY(0, 0), "\n")
print("goToXYrobot?", client.goToXYrobot(0, 0), "\n")
print("getArucos?", client.getArucos(), "\n")
print("getCameraPoseAruco?", client.getCameraPoseAruco(), "\n")
print("getBlobs?", client.getBlobs(), "\n")

print(f"getImage = {client.getImage()}")
imgg = client.getImage()
cv2.imshow("imgg", imgg)
cv2.waitKey(0)
print()

utils = client.getUtilsData()
print(utils, "\n")

print("disconnected?", client.disconnect(), "\n")
