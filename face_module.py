"""
face_module.py
----------------
Chena-Achena manush chinar jonno module. Ekhane amra:
  - Notun manusher chehara (face encoding) save kori, tar naam o relation soho
  - Camera theke paoa chobi theke chena manush khuje ber kori
  - Na chinle "unknown" return kori, jeta main.py "chini na" bole
"""

import pickle
import io
import os
from dataclasses import dataclass, asdict
from typing import Optional

import face_recognition
import numpy as np
from PIL import Image

DB_PATH = os.path.join(os.path.dirname(__file__), "known_faces.pkl")

# Face match koto strict hobe - kom mane strict, beshi mane lenient
MATCH_TOLERANCE = 0.5


@dataclass
class KnownPerson:
    name: str          # asol naam, jemon "Rahim"
    relation: str       # robot ki bole dakbe, jemon "amar ma"
    encoding: np.ndarray  # face-er 128-dimensional signature


class FaceDatabase:
    """Shob chena manusher encoding memory-te rakhe, ar pickle file-e save kore."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.people: list[KnownPerson] = []
        self._load()

    def _load(self):
        if os.path.exists(self.db_path):
            with open(self.db_path, "rb") as f:
                self.people = pickle.load(f)
        else:
            self.people = []

    def _save(self):
        with open(self.db_path, "wb") as f:
            pickle.dump(self.people, f)

    def register(self, image_bytes: bytes, name: str, relation: str) -> bool:
        """Notun ekjon manusher chobi theke encoding ber kore database-e jog kore.
        Return kore True jodi mukh khuje paoa jay, na hole False.
        """
        image = self._bytes_to_rgb_array(image_bytes)
        encodings = face_recognition.face_encodings(image)

        if not encodings:
            return False  # chobi te kono mukh pawa jay ni

        # Ekta chobi te ekjon-i thakbe dhore nichi, prothom mukh-ta nei
        new_person = KnownPerson(name=name, relation=relation, encoding=encodings[0])
        self.people.append(new_person)
        self._save()
        return True

    def recognize(self, image_bytes: bytes) -> list[dict]:
        """Ekta chobi te je je mukh ache, protyekta chine ber korar chesta kore.
        Return kore list of {name, relation, confident} - na chinle relation="chini_na"
        """
        image = self._bytes_to_rgb_array(image_bytes)
        face_locations = face_recognition.face_locations(image)
        face_encodings = face_recognition.face_encodings(image, face_locations)

        results = []
        known_encodings = [p.encoding for p in self.people]

        for encoding in face_encodings:
            if known_encodings:
                distances = face_recognition.face_distance(known_encodings, encoding)
                best_idx = int(np.argmin(distances))
                best_distance = distances[best_idx]
            else:
                best_distance = 999  # kono chena manush nei database e

            if known_encodings and best_distance <= MATCH_TOLERANCE:
                person = self.people[best_idx]
                results.append({
                    "recognized": True,
                    "name": person.name,
                    "relation": person.relation,
                    "confidence": round(1 - best_distance, 2),
                })
            else:
                results.append({
                    "recognized": False,
                    "name": None,
                    "relation": "chini_na",
                    "confidence": 0.0,
                })

        return results

    def list_people(self) -> list[dict]:
        return [{"name": p.name, "relation": p.relation} for p in self.people]

    @staticmethod
    def _bytes_to_rgb_array(image_bytes: bytes) -> np.ndarray:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        return np.array(img)


# Ekbar-i load kora shared instance, main.py theke eta import korbo
face_db = FaceDatabase()
