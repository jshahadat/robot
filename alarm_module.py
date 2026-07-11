"""
alarm_module.py
------------------
Alarm set kora, delete kora, ar thik shomoy hole robot-ke bole deoa
je "ei alarm ta bajche" - eta speech_module.speak() call kore.

APScheduler use korchi background-e cron-style scheduling korar jonno,
jate FastAPI server chalu thakle alarm nijer theke bajbe, kono
extra loop lekha lagbe na.
"""

import uuid
from apscheduler.schedulers.background import BackgroundScheduler

from speech_module import speak

scheduler = BackgroundScheduler()
scheduler.start()

# alarm_id -> {"time": "HH:MM", "label": str}
active_alarms: dict[str, dict] = {}


def _trigger_alarm(alarm_id: str):
    alarm = active_alarms.get(alarm_id)
    if not alarm:
        return
    message = alarm.get("label") or "alarm baj che, uthun"
    speak(message)
    # TODO: hardware buzzer thakle GPIO pin high/low kore beep-o bajano jabe
    # example (Raspberry Pi te):
    #   import RPi.GPIO as GPIO
    #   GPIO.output(BUZZER_PIN, GPIO.HIGH)


def add_alarm(time_str: str, label: str = "") -> str:
    """time_str format: 'HH:MM' (24-hour), jemon '07:30'
    Return kore notun alarm-er id.
    """
    hour, minute = map(int, time_str.split(":"))
    alarm_id = str(uuid.uuid4())[:8]

    scheduler.add_job(
        _trigger_alarm,
        trigger="cron",
        hour=hour,
        minute=minute,
        args=[alarm_id],
        id=alarm_id,
    )
    active_alarms[alarm_id] = {"time": time_str, "label": label}
    return alarm_id


def remove_alarm(alarm_id: str) -> bool:
    if alarm_id not in active_alarms:
        return False
    scheduler.remove_job(alarm_id)
    del active_alarms[alarm_id]
    return True


def list_alarms() -> list[dict]:
    return [{"id": aid, **info} for aid, info in active_alarms.items()]
