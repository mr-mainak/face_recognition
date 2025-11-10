from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import subprocess
import os
import uvicorn
import psutil


app = FastAPI()

face_rec_process = None


class StartRequest(BaseModel):
    class_number: str


@app.post("/start")
def start_face_rec(request: StartRequest):
    global face_rec_process

    if face_rec_process is not None:
        return {"status": "already running", "pid": face_rec_process.pid}

    try:
        process = subprocess.Popen(
            ["/home/robo/new_fr/dist/face_rec_dynamic", request.class_number],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            preexec_fn=os.setsid
        )
        face_rec_process = process
        return {"status": "started", "pid": process.pid}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



@app.post("/stop")
def stop_face_rec():
    global face_rec_process

    if face_rec_process is None:
        raise HTTPException(status_code=400, detail="Process not running")

    try:
        pid = face_rec_process.pid
        parent = psutil.Process(pid)
        for child in parent.children(recursive=True):
            child.kill()
        parent.kill()

        face_rec_process = None
        return {"status": "stopped", "pid": pid}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



if __name__ == "__main__":
    uvicorn.run(app, host="192.168.1.41", port=8001)