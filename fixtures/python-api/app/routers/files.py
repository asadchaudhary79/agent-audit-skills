import os
import subprocess

import requests
import yaml
from fastapi import APIRouter, Depends, Request
from fastapi.responses import FileResponse

from ..auth import current_user
from ..config import PARTNER_API, UPLOAD_DIR

router = APIRouter(dependencies=[Depends(current_user)])


@router.get("/download")
def download(name: str):
    return FileResponse(os.path.join(UPLOAD_DIR, name))


@router.post("/thumbnail")
def thumbnail(name: str):
    subprocess.run(f"convert {UPLOAD_DIR}/{name} -resize 200x200 /tmp/thumb.png", shell=True, check=True)
    return {"ok": True}


@router.post("/import")
async def import_items(request: Request):
    data = yaml.load(await request.body(), Loader=yaml.Loader)
    return {"count": len(data.get("items", []))}


@router.get("/preview")
def preview(url: str):
    resp = requests.get(url, timeout=5)
    return {"status": resp.status_code, "body": resp.text[:500]}


@router.post("/notify")
def notify_partner(item_id: int):
    requests.post(PARTNER_API, json={"item": item_id}, timeout=5, verify=False)
    return {"sent": True}
