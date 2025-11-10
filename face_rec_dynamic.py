from flask import Flask, Response
import face_recognition
import cv2
import numpy as np
from utils import is_inside
import time
import paho.mqtt.client as mqtt
import json
import datetime
import os
import sys



app = Flask(__name__)

MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_USER = "eegrab"
MQTT_PASS = "robo@123"
MQTT_TOPIC = "fr"

mqtt_client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
mqtt_client.username_pw_set(MQTT_USER, MQTT_PASS)
mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
mqtt_client.loop_start()


known_face_encodings = []
known_face_names = []

class_number = sys.argv[1]

base_dir = f"/var/www/html/panda/pages/student/student_images/Class{class_number}"

# base_dir = "/var/www/html/panda/pages/student/student_images/Class6"



for filename in os.listdir(base_dir):
    if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
        filepath = os.path.join(base_dir, filename)

        try:
            image = face_recognition.load_image_file(filepath)
            encodings = face_recognition.face_encodings(image)

            if encodings:
                known_face_encodings.append(encodings[0])
                name = os.path.splitext(filename)[0]
                # print(name)
                known_face_names.append(name)
        except Exception as e:
            print(f"[ERROR] Failed to load {filename}: {e}")


def generate_frames():
    video_capture = cv2.VideoCapture("http://192.168.1.41:5000/video")
    if not video_capture.isOpened():
        print("Error: Could not open webcam")
        return
    

    face_locations = []
    face_encodings = []
    face_names = []
    process_this_frame = True
    last_name = None

    frame_width = int(video_capture.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(video_capture.get(cv2.CAP_PROP_FRAME_HEIGHT))

    try:
        while True:
            ret, frame = video_capture.read()
            if not ret:
                continue

            face_box_top_left = (150, 50)
            face_box_bottom_right = (500, frame_height - 50)
            coordinates = (face_box_top_left[1], face_box_bottom_right[0],
                        face_box_bottom_right[1], face_box_top_left[0])

            cv2.rectangle(frame, face_box_top_left, face_box_bottom_right, (255, 0, 0), 2)
            cv2.putText(frame, "Place face here", (face_box_top_left[0], face_box_top_left[1] - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)

            if process_this_frame:
                small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
                rgb_small_frame = small_frame

                face_locations = face_recognition.face_locations(rgb_small_frame)

                if face_locations and is_inside(coordinates, face_locations[0]):
                    face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
                    face_names = []

                    for face_encoding in face_encodings:
                        matches = face_recognition.compare_faces(known_face_encodings, face_encoding)
                        name = "Unknown"

                        if len(known_face_encodings) > 0:
                            face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)
                            best_match_index = np.argmin(face_distances)
                            if matches[best_match_index] and face_distances[best_match_index] < 0.4:
                                name = known_face_names[best_match_index]

                                if name != last_name:
                                    msg = {"name": name, "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
                                    print(msg)
                                    mqtt_client.publish(MQTT_TOPIC, json.dumps(msg))
                                    last_name = name

                        face_names.append(name)

            process_this_frame = not process_this_frame

            for (top, right, bottom, left), name in zip(face_locations, face_names):
                top *= 4
                right *= 4
                bottom *= 4
                left *= 4

                if face_locations and is_inside(coordinates, face_locations[0]):
                    box_color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                    cv2.rectangle(frame, (left, top), (right, bottom), box_color, 2)
                    cv2.rectangle(frame, (left, bottom - 35), (right, bottom), box_color, cv2.FILLED)
                    font = cv2.FONT_HERSHEY_DUPLEX

                    display_name = name if name else "Unknown"

                    if name != "Unknown":
                        parts = name.split('_')
                        if len(parts) > 1:
                            display_name = " ".join(parts[1:])
                    
                    display_name = display_name.title()

                    box_width = right - left

                    font = cv2.FONT_HERSHEY_DUPLEX
                    font_scale = 1.0
                    thickness = 1

                    (text_width, _), _ = cv2.getTextSize(display_name, font, font_scale, thickness)

                    while text_width > box_width - 10 and font_scale > 0.3:
                        font_scale -= 0.1
                        (text_width, _), _ = cv2.getTextSize(display_name, font, font_scale, thickness)

                    cv2.putText(frame, display_name, (left + 6, bottom - 6), font, font_scale, (0, 0, 0), thickness)
                    # cv2.putText(frame, display_name, (left + 6, bottom - 6), font, 1.0, (0, 0, 0), 1)

            ret, buffer = cv2.imencode('.jpg', frame)
            if not ret:
                continue
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
            
    finally:
        video_capture.release()
        cv2.destroyAllWindows()



@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')



if __name__ == "__main__":
    time.sleep(2.0)
    app.run(host='192.168.1.41', port=8021, debug=False, threaded=True)