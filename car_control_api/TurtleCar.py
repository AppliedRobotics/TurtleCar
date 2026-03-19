import asyncio
import websockets
import json
from websockets.protocol import State
from threading import Thread, Event
import base64
import cv2
import numpy as np

class Car:
    #region main methods
    def __init__(self):
        self.__websocket_control = websockets.WebSocketClientProtocol()
        self.__loop = asyncio.get_event_loop()

        self.__websocket_image = websockets.WebSocketClientProtocol()
        self.__websocket_utils = websockets.WebSocketClientProtocol()
        
        self.__thread_utils = None
        self.__thread_image = None
        self.__stop_event_threads = Event()
        self.OnMessageUtils = []
        self.OnMessageImage = []

    def connect(self, ip: str = "trackingcam.local", port: str = "1233"):
        if not isinstance(ip, str) or not isinstance(port, str):
            raise Exception("[ERROR] Invalid ip and port, must be string")
        result = self.__loop.run_until_complete(self._connect(ip, port))

        # self.startThread(self.__thread_utils, self._message_handler_utils, f"ws://{ip}:{port}/ws/api/util")
        # self.startThread(self.__thread_image, self._message_handler_image, f"ws://{ip}:{port}/ws/api/image")

        return result
    
    async def _connect(self, ip: str = "trackingcam.local", port: str = "1233"):
        try:
            self.__websocket_control = await websockets.connect(f"ws://{ip}:{port}/ws/api/control")
            self.__websocket_utils = await websockets.connect(f"ws://{ip}:{port}/ws/api/util")
            self.__websocket_image = await websockets.connect(f"ws://{ip}:{1235}/ws/api/image")
            return True
        except Exception as e:
            print("[ERROR] Failed connecting to car", e)
            return False

    def disconnect(self):
        result = self.__loop.run_until_complete(self._disconnect())
        return result
    
    async def _disconnect(self):
        if self.__websocket_control and self.__websocket_control.state == State.OPEN:
            await self.__websocket_control.close()
        
        self.__stop_event_threads.set()
        if self.__thread_utils:
            self.__thread_utils.join()
        if self.__thread_image:
            self.__thread_image.join()

        if self.__websocket_control.state == State.CLOSED:
            return True
        else:
            return False

    def send_msg(self, message):
        self.__loop.run_until_complete(self._send_msg(message))

    async def _send_msg(self, message):
        if self.__websocket_control.state is State.OPEN:
            await self.__websocket_control.send(message)
    
    def recv_msg_control(self):
        if self.__websocket_control.state is not State.OPEN:
            return json.dumps({"error": "no connection"})
        msg = self.__loop.run_until_complete(self._recv_msg_control())
        return msg
    
    async def _recv_msg_control(self):
        if self.__websocket_control.state is State.OPEN:
            # await asyncio.sleep(0)
            try:
                if self.__websocket_control:
                    message = await self.__websocket_control.recv()
                    return message
                
            except websockets.exceptions.ConnectionClosed:
                await self._disconnect()
                return "WebSocket connection closed"

    def recv_msg_image(self):
        if self.__websocket_image.state is not State.OPEN:
            return json.dumps({"error": "no connection"})
        msg = self.__loop.run_until_complete(self._recv_msg_image())
        return msg
    
    async def _recv_msg_image(self):
        if self.__websocket_image.state is State.OPEN:
            try:
                if self.__websocket_image:
                    msg = await self.__websocket_image.recv()
                    return msg
                
            except websockets.exceptions.ConnectionClosed:
                await self._disconnect()
                return "WebSocket connection closed"

    def recv_msg_utils(self):
        if self.__websocket_utils.state is not State.OPEN:
            return json.dumps({"error": "no connection"})
        msg = self.__loop.run_until_complete(self._recv_msg_utils())
        return msg
    
    async def _recv_msg_utils(self):
        if self.__websocket_utils.state is State.OPEN:
            try:
                if self.__websocket_utils:
                    message = await self.__websocket_utils.recv()
                    return message
                
            except websockets.exceptions.ConnectionClosed:
                await self._disconnect()
                return "WebSocket connection closed"
            

    def AddOnMessageUtils(self, handler):
        self.OnMessageUtils.append(handler)

    def AddOnMessageImage(self, handler):
        self.OnMessageImage.append(handler)
    # waiting for remove OnMessageUtils interfaces

    #region Threads
    def start_websocket_client_in_thread(self, uri, _message_handler_endless):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(_message_handler_endless(uri))
        except asyncio.CancelledError:
            print("WebSocket client was cancelled.")
        finally:
            loop.close()

    def startThread(self, thread, _message_handler_endless, uri):
        self.__stop_event_threads = Event()
        thread = Thread(target=self.start_websocket_client_in_thread, args=(uri, _message_handler_endless,))
        thread.daemon = True
        thread.start()
    
    async def _message_handler_utils(self, uri):
        async with websockets.connect(uri) as websocket:
            while not self.__stop_event_threads.is_set():
                try:
                    message = await websocket.recv()
                    if message:
                        message_data = json.loads(message)
                        for item in self.OnMessageUtils:
                            item(message_data)
                except json.JSONDecodeError:
                    pass
                except:
                    await self._disconnect()
    
    async def _message_handler_image(self, uri):
        # try:
        async with websockets.connect(uri) as websocket:
            while not self.__stop_event_threads.is_set():
                # try:
                message = await websocket.recv()
                if message:
                    message_data = json.loads(message)
                    for item in self.OnMessageImage:

                        image_data = base64.b64decode(message_data['image'])
                        np_array = np.frombuffer(image_data, np.uint8)
                        img = cv2.imdecode(np_array, cv2.IMREAD_COLOR)

                        item(img)
                    # except json.JSONDecodeError:
                    #     pass
                    # except:
                    #     await self._disconnect()
        # except:
            # raise Exception("Cant connect to image WS")

    #endregion

    #endregion

    def __parse_get(self, json_string: str):
        try:
            json_data = json.loads(json_string)
            data = json_data["response"]
            return data
        except (json.JSONDecodeError, KeyError):
            try:
                error_data = json.loads(json_string)
                error = error_data["error"]
                return f"error: {error}"
            except:
                return "unknown error"
            
    def __send_wait_method_temp(self, method: str, params = None):
        if params == None:
            data = {"method":method}
        else:
            data = {"method":method, "params" : params}
        
        json_string = json.dumps(data)
        self.send_msg(json_string)
        msg = self.recv_msg_control()

        res = self.__parse_get(msg)
        return res

    def setZeroOdom(self):
        return self.__send_wait_method_temp("setZeroOdom")
    
    def getLidar(self):
        return self.__send_wait_method_temp("getLidar")

    def getOdomPose(self):
        msg = self.__send_wait_method_temp("getOdomPose")
        if not isinstance(msg, (list, tuple)) or len(msg) != 3:
            pose = None
        else:
            pose = msg
        return pose
            
    def getVelocity(self):
        msg = self.__send_wait_method_temp("getVelocity")
        if not isinstance(msg, (list, tuple)) or len(msg) != 2:
            velocity = None
        else:
            velocity = msg
        return velocity
    
    def getWheelSpeed(self):
        msg = self.__send_wait_method_temp("getWheelSpeed")
        if not isinstance(msg, (int, float)):
            wheelSpeed = None
        else:
            wheelSpeed = msg
        return wheelSpeed
    
    def getSteeringPose(self):
        msg = self.__send_wait_method_temp("getSteeringPose")
        if not isinstance(msg, (int, float)):
            steer_angle = None
        else:
            steer_angle = msg
        return steer_angle
    
    def getUltrasonic(self):
        msg = self.__send_wait_method_temp("getUltrasonic")
        if not isinstance(msg, (list, tuple)):
            us = None
        else:
            us = msg
        return us
    
    def getColor(self):
        msg = self.__send_wait_method_temp("getColor")
        if not isinstance(msg, (list, tuple)):
            color = None
        else:
            color = msg
        return color
    
    def getTouch(self):
        msg = self.__send_wait_method_temp("getTouch")
        if not isinstance(msg, (list, tuple)):
            touch = None
        else:
            touch = msg
        return touch
    
    def getLine(self):
        msg = self.__send_wait_method_temp("getLine")
        if not isinstance(msg, (list, tuple)):
            line = None
        else:
            line = msg
        return line
    
    def getUltrasonicSens(self, id: int = None):
        id = int(id)
        msg = self.__send_wait_method_temp("getUltrasonicSens", id)
        if not isinstance(msg, (int)):
            us_sens = None
        else:
            us_sens = msg
        return us_sens
    
    def getTouchSens(self, id: int = None):
        id = int(id)
        msg = self.__send_wait_method_temp("getTouchSens", id)
        if not isinstance(msg, (int)):
            touch_sens = None
        else:
            touch_sens = msg
        return touch_sens
    
    def getLineSens(self, id: int = None):
        id = int(id)
        msg = self.__send_wait_method_temp("getLineSens", id)
        if isinstance(msg, (int)):
            line_sens = msg
        return line_sens
    
    def getArucos(self):
        return self.__send_wait_method_temp("getArucos")
    
    def getCameraPoseAruco(self):
        return self.__send_wait_method_temp("getCameraPoseAruco")
    
    def getBlobs(self):
        return self.__send_wait_method_temp("getBlobs")
    
    def getImage(self):
        message = self.recv_msg_image()
        message_data = json.loads(message)
        image_data = base64.b64decode(message_data["image"])
        np_array = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(np_array, cv2.IMREAD_COLOR)
        return img
    
    def getUtilsData(self):
        message = self.recv_msg_utils()
        message_data = json.loads(message)
        return message_data["response"]


    def setVx(self, vx: float = None):
        try:
            vx = float(vx)
        except:
            raise Exception("[WARN] vx must be float")
        return self.__send_wait_method_temp("setVx", vx)
    
    def setSteeringPose(self, steer_angle: float = None):
        try:
            steer_angle = float(steer_angle)
        except:
            raise Exception("[WARN] steer_angle must be float")
        return self.__send_wait_method_temp("setSteeringPose", steer_angle)
    
    def setVelocity(self, lin_vel: float = None, ang_vel: float = None):
        try:
            lin_vel = float(lin_vel)
            ang_vel = float(ang_vel)
        except:
            raise Exception("[WARN] lin_vel,ang_vel must be float")
        return self.__send_wait_method_temp("setVelocity", [lin_vel, ang_vel])
    
    def setDeviceControl(self, vx: float = None, steer_angle: float = None):
        try:
            vx = float(vx)
            steer_angle = float(steer_angle)
        except:
            raise Exception("[WARN] vx,steer_angle must be float")
        return self.__send_wait_method_temp("setDeviceControl", [vx, steer_angle])

    def goToXY(self, x: float = None, y: float = None):
        try:
            x = float(x)
            y = float(y)
        except:
            raise Exception("[WARN] x,y must be float")
        return self.__send_wait_method_temp("goToXY", [x, y])
    
    def goToXYrobot(self, x: float = None, y: float = None):
        try:
            x = float(x)
            y = float(y)
        except:
            raise Exception("[WARN] x,y must be float")
        return self.__send_wait_method_temp("goToXYrobot", [x, y])
    
    def setLEDValue(self, val: int = None):
        try:
            val = int(val)
        except:
            raise Exception("[WARN] val must be int")
        return self.__send_wait_method_temp("setLEDValue", val)
    