"""
main.py
---------
Robot-er "brain" - FastAPI application. Shob module (face, speech, alarm)
ekhane esé plug-in hoy. Camera theke chobi ashbe, ei file result process
kore speech_module diye bolbe, r future-e motor_module-ke command dibe.

Run korar niyom:
    uvicorn main:app --reload --host 0.0.0.0 --port 8000

Docs: http://localhost:8000/docs
"""

from fastapi import FastAPI, UploadFile, File, Form
from pydantic import BaseModel

from face_module import face_db
from speech_module import speak, build_greeting
from alarm_module import add_alarm, remove_alarm, list_alarms

app = FastAPI(
    title="Robot Brain",
    description="Robot-er central control API - face recognition, speech, alarm",
)


# ---------------------------------------------------------------------------
# Face recognition endpoints
# ---------------------------------------------------------------------------

@app.post("/faces/register")
async def register_face(
    name: str = Form(..., description="Asol naam, jemon Rahima"),
    relation: str = Form(..., description="Robot ja bolbe, jemon 'amar ma'"),
    file: UploadFile = File(...),
):
    """Notun ekjon manusher chobi + naam + relation database-e jog kora."""
    image_bytes = await file.read()
    success = face_db.register(image_bytes, name, relation)
    if not success:
        return {"success": False, "error": "chobi te kono mukh pawa jay ni"}
    return {"success": True, "name": name, "relation": relation}


@app.get("/faces")
async def get_faces():
    """Ekhon porjonto chena shobar list dekhabe."""
    return {"people": face_db.list_people()}


@app.post("/recognize")
async def recognize(file: UploadFile = File(...)):
    """
    Camera theke ekta frame/chobi pathale, prottekta mukh chena kina check
    kore, r matching relation onujayi kotha bole (speaker-e bajay).
    """
    image_bytes = await file.read()
    results = face_db.recognize(image_bytes)

    spoken = []
    for result in results:
        text = build_greeting(result)
        speak(text)
        spoken.append(text)

    return {"faces_found": len(results), "results": results, "spoken_text": spoken}


# ---------------------------------------------------------------------------
# Speech endpoint
# ---------------------------------------------------------------------------

class SpeakRequest(BaseModel):
    text: str


@app.post("/speak")
async def speak_endpoint(payload: SpeakRequest):
    """Direct kono text bolanor jonno (Bangla unicode text-o cholbe)."""
    speak(payload.text)
    return {"status": "spoken", "text": payload.text}


# ---------------------------------------------------------------------------
# Alarm endpoints
# ---------------------------------------------------------------------------

class AlarmRequest(BaseModel):
    time: str  # "HH:MM", 24-hour format
    label: str = ""


@app.post("/alarms")
async def create_alarm(payload: AlarmRequest):
    """Protidin nirdishto shomoy-e alarm bajbe."""
    alarm_id = add_alarm(payload.time, payload.label)
    return {"status": "alarm set", "id": alarm_id, "time": payload.time}


@app.get("/alarms")
async def get_alarms():
    return {"alarms": list_alarms()}


@app.delete("/alarms/{alarm_id}")
async def delete_alarm(alarm_id: str):
    success = remove_alarm(alarm_id)
    if not success:
        return {"success": False, "error": "eirokom alarm id pawa jay ni"}
    return {"success": True}


# ---------------------------------------------------------------------------

@app.get("/health")
async def health():
    return {"status": "robot brain is alive"}
