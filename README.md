# Face Recognition System

This project implements a real-time face recognition system with a FastAPI-based control interface. The system is designed to recognize faces from student images and can be controlled through HTTP endpoints.

## Project Structure

- `face_rec_dynamic.py`: Main face recognition script that processes video streams and recognizes faces
- `fr_connector.py`: FastAPI server that provides control endpoints for starting and stopping face recognition
- `utils.py`: Utility functions for face detection processing

## Features

- Real-time face recognition using `face_recognition` library
- MQTT integration for publishing recognition results
- Class-based student image organization
- RESTful API for coxntrolling the face recognition process
- Automated process management

## Prerequisites

- Python 3.10.12
- OpenCV
- face_recognition
- FastAPI
- Flask
- paho-mqtt
- psutil
- uvicorn

## Configuration

The system expects student images to be organized in the following directory structure:
```
/var/www/html/panda/pages/student/student_images/Class{class_number}
```

MQTT Configuration:
- Broker: localhost
- Port: 1883
- Username: eegrab
- Topic: fr

## API Endpoints

### Start Face Recognition
```http
POST /start
{
    "class_number": "string"
}
```

### Stop Face Recognition
```http
POST /stop
```

## Face Recognition Process

The system:
1. Loads student images from the specified class directory
2. Extracts face encodings from the images
3. Processes video stream in real-time
4. Detects and recognizes faces
5. Publishes results via MQTT

## Utility Functions

The `utils.py` module provides helper functions:
- `is_inside()`: Checks if a detected face is within specified boundaries