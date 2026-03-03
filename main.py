import os
import json
import hashlib
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

LICENSE_FILE = "licenses.json"
SECRET_KEY = os.getenv("SERVER_SECRET")


class LicenseRequest(BaseModel):
    license_key: str
    hwid: str


def load_licenses():
    if not os.path.exists(LICENSE_FILE):
        return {}
    with open(LICENSE_FILE, "r") as f:
        return json.load(f)


def save_licenses(data):
    with open(LICENSE_FILE, "w") as f:
        json.dump(data, f, indent=4)


@app.post("/verify")
def verify_license(data: LicenseRequest):
    licenses = load_licenses()

    key_hash = hashlib.sha256(
        (data.license_key + SECRET_KEY).encode()
    ).hexdigest()

    if key_hash not in licenses:
        return {"status": "invalid"}

    stored_hwid = licenses[key_hash]

    # 初回アクティベート
    if stored_hwid == "":
        licenses[key_hash] = data.hwid
        save_licenses(licenses)
        return {"status": "activated"}

    # 既に登録済み
    if stored_hwid == data.hwid:
        return {"status": "valid"}

    return {"status": "hwid_mismatch"}