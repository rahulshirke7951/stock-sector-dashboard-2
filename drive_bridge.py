"""Google Apps Script bridge for private Google Drive workbook storage."""
import base64
import json
import os
from pathlib import Path

import requests


def _settings():
    endpoint = os.getenv("APPS_SCRIPT_URL", "").strip()
    token = os.getenv("APPS_SCRIPT_TOKEN", "").strip()
    if not endpoint or not token:
        raise RuntimeError(
            "Drive connection is not configured. Set APPS_SCRIPT_URL and APPS_SCRIPT_TOKEN."
        )
    return endpoint, token


def upload_workbook(file_path):
    """Upload one workbook; Apps Script replaces any existing file with the same name."""
    endpoint, token = _settings()
    path = Path(file_path)
    payload = {
        "action": "upload",
        "token": token,
        "filename": path.name,
        "data": base64.b64encode(path.read_bytes()).decode("ascii"),
    }
    response = requests.post(endpoint, json=payload, timeout=180)
    response.raise_for_status()
    result = response.json()
    if not result.get("ok"):
        raise RuntimeError(result.get("error", "Google Drive upload failed"))
    print(f"☁️ Drive updated: {path.name}")


def sync_workbooks(folder):
    """Download the latest .xlsx files from Drive into the dashboard data folder."""
    endpoint, token = _settings()
    params = {"action": "list", "token": token}
    response = requests.get(endpoint, params=params, timeout=60)
    response.raise_for_status()
    result = response.json()
    if not result.get("ok"):
        raise RuntimeError(result.get("error", "Could not list Google Drive files"))

    files = result.get("files", [])
    if not files:
        raise RuntimeError("The Google Drive folder contains no Excel workbooks.")

    destination = Path(folder)
    destination.mkdir(parents=True, exist_ok=True)
    downloaded = 0
    for filename in files:
        if not filename.endswith(".xlsx") or Path(filename).name != filename:
            continue
        download_response = requests.get(
            endpoint,
            params={"action": "download", "token": token, "filename": filename},
            timeout=120,
        )
        download_response.raise_for_status()
        item = download_response.json()
        if not item.get("ok"):
            raise RuntimeError(item.get("error", f"Could not download {filename}"))
        content = base64.b64decode(item["data"], validate=True)
        (destination / filename).write_bytes(content)
        downloaded += 1

    if downloaded == 0:
        raise RuntimeError("No .xlsx workbooks were found in the Google Drive folder.")
    return downloaded
