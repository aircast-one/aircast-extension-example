import io
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request
import zipfile

FOLDER = pathlib.Path(__file__).resolve().parent
LEFT_OUT = {"__pycache__", "node_modules", "dist"}
BUSY = {"installing", "starting"}


def pack(folder):
    files = [
        path
        for path in sorted(folder.rglob("*"))
        if path.is_file() and not any(part in LEFT_OUT or part.startswith(".") for part in path.relative_to(folder).parts)
    ]
    packed = io.BytesIO()
    with zipfile.ZipFile(packed, "w", zipfile.ZIP_DEFLATED) as archive:
        [archive.write(path, path.relative_to(folder)) for path in files]
    return packed.getvalue()


def reason(error):
    try:
        answer = json.load(error)
        return "\n".join(answer.get("problems") or [answer["error"]])
    except (ValueError, KeyError):
        return f"The drone answered {error.code}. Its software may be too old for this."


def call(drone, method, path, body=None):
    request = urllib.request.Request(f"http://{drone}/api/v1/extensions{path}", body, method=method)
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        sys.exit(reason(error))
    except OSError as error:
        sys.exit(f"{drone} does not answer: {error}")


def look(drone, id):
    listed = call(drone, "GET", "")
    failed = (listed.get("upload") or {}).get("error")
    if failed:
        sys.exit(f"It was not installed: {failed}")
    return next((extension for extension in listed["extensions"] if extension["id"] == id), {"state": "installing"})


def settle(drone, id, pause):
    time.sleep(pause)
    found = look(drone, id)
    return settle(drone, id, pause) if found["state"] in BUSY else found


def deploy(drone, folder=FOLDER, pause=2):
    upload = call(drone, "POST", "/uploads", pack(folder))
    print(f"Installing {upload['name']} {upload['version']}. It can:")
    print("\n".join(f"  - {text}" for text in upload.get("permissions", [])))
    call(drone, "POST", f"/uploads/{upload['id']}/install")
    settle(drone, upload["extension"], pause)
    found = settle(drone, upload["extension"], pause)
    if found["state"] != "running":
        sys.exit(f"It is installed but {found['state']}. {found.get('error', '')}".strip())
    print(f"{upload['name']} is running: http://{drone}/extensions/{upload['extension']}/settings")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python3 deploy.py aircast.local")
    deploy(sys.argv[1])
