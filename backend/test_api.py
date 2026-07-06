"""
test_api.py  -  Dementia Detector API Test Suite
-------------------------------------------------
Run AFTER starting Flask:   python app.py
Then in a second terminal:  python test_api.py

Covers all three endpoints:
  POST /predict  (MRI)
  POST /speech   (audio)
  POST /gait     (video)

Uses only the Python standard library - no pip installs needed.
"""

import json
import struct
import sys
import urllib.error
import urllib.request
import zlib

BASE_URL = "http://localhost:5000"
PASS = "PASS"
FAIL = "FAIL"
results = []


# ── File factories ────────────────────────────────────────────
def make_png():
    """Minimal valid 4x4 PNG."""
    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(c[4:]) & 0xFFFFFFFF)
    raw = b"".join(b"\x00\xff\xff\xff\xff" for _ in range(4))
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 4, 4, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )

def make_jpg():
    """Minimal JPEG (SOI + APP0 + EOI)."""
    return b"\xff\xd8\xff\xe0" + b"\x00" * 16 + b"\xff\xd9"

def make_wav():
    """Minimal valid WAV file (44-byte header, 0 samples)."""
    return (
        b"RIFF" + struct.pack("<I", 36) +
        b"WAVE" +
        b"fmt " + struct.pack("<IHHIIHH", 16, 1, 1, 8000, 8000, 1, 8) +
        b"data" + struct.pack("<I", 0)
    )

def make_mp4():
    """Minimal ftyp box — enough to pass extension check."""
    box = b"ftypisom" + b"\x00" * 8
    return struct.pack(">I", len(box) + 4) + box


# ── HTTP helpers ──────────────────────────────────────────────
def http_get(path):
    try:
        with urllib.request.urlopen(f"{BASE_URL}{path}", timeout=5) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode())
    except Exception as e:
        return 0, {"error": True, "message": str(e)}


def http_post(path, file_bytes=None, filename=None, content_type="application/octet-stream"):
    boundary = "TestBoundaryXYZ123"
    if file_bytes is not None:
        body = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
            f"Content-Type: {content_type}\r\n\r\n"
        ).encode() + file_bytes + f"\r\n--{boundary}--\r\n".encode()
    else:
        body = f"--{boundary}--\r\n".encode()

    req = urllib.request.Request(
        f"{BASE_URL}{path}",
        data=body,
        method="POST",
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode())
    except Exception as e:
        return 0, {"error": True, "message": str(e)}


# ── Reporter ──────────────────────────────────────────────────
def record(name, status, code, body, note=""):
    tag = "[OK]" if status == PASS else "[!!]"
    results.append((status, name))
    print(f"  {tag} [{status}] {name}")
    print(f"         HTTP {code}  =>  {json.dumps(body)}")
    if note:
        print(f"         {note}")
    print()


def check_prediction(code, body, valid_labels):
    """Return True when the response is a well-formed 200 prediction."""
    return (
        code == 200
        and body.get("prediction") in valid_labels
        and isinstance(body.get("confidence"), float)
        and isinstance(body.get("probabilities"), dict)
    )


# ── Test helpers ──────────────────────────────────────────────
def t_no_file(path):
    code, body = http_post(path)
    ok = code == 400 and body.get("error") is True
    record(f"POST {path}  - no file  (expect 400)", PASS if ok else FAIL, code, body,
           "Error handling works." if ok else "Expected 400.")

def t_wrong_ext(path):
    code, body = http_post(path, b"fake", "file.xyz", "application/octet-stream")
    ok = code == 415 and body.get("error") is True
    record(f"POST {path}  - wrong extension  (expect 415)", PASS if ok else FAIL, code, body,
           "Extension validation works." if ok else "Expected 415.")


# ── Individual tests ──────────────────────────────────────────
def test_health():
    code, body = http_get("/")
    ok = code == 200 and body.get("status") == "ok"
    record("GET /  (health check)", PASS if ok else FAIL, code, body,
           "Flask is running." if ok else "Server not responding - is Flask running?")


# /predict (MRI)
def test_mri_no_file():    t_no_file("/predict")
def test_mri_wrong_ext():  t_wrong_ext("/predict")

def test_mri_png():
    code, body = http_post("/predict", make_png(), "scan.png", "image/png")
    ok = check_prediction(code, body, {"AD", "HD"})
    record("POST /predict  - valid PNG  (expect AD|HD)", PASS if ok else FAIL, code, body)

def test_mri_jpg():
    code, body = http_post("/predict", make_jpg(), "scan.jpg", "image/jpeg")
    ok = check_prediction(code, body, {"AD", "HD"})
    record("POST /predict  - valid JPG  (expect AD|HD)", PASS if ok else FAIL, code, body)


# /speech
def test_speech_no_file():   t_no_file("/speech")
def test_speech_wrong_ext(): t_wrong_ext("/speech")

def test_speech_wav():
    code, body = http_post("/speech", make_wav(), "sample.wav", "audio/wav")
    ok = check_prediction(code, body, {"Dementia", "Normal"})
    record("POST /speech  - valid WAV  (expect Dementia|Normal)", PASS if ok else FAIL, code, body)

def test_speech_mp3():
    # MP3 header (ID3 tag prefix is enough to pass extension check)
    mp3 = b"ID3" + b"\x00" * 7
    code, body = http_post("/speech", mp3, "sample.mp3", "audio/mpeg")
    ok = check_prediction(code, body, {"Dementia", "Normal"})
    record("POST /speech  - valid MP3  (expect Dementia|Normal)", PASS if ok else FAIL, code, body)


# /gait
def test_gait_no_file():   t_no_file("/gait")
def test_gait_wrong_ext(): t_wrong_ext("/gait")

def test_gait_mp4():
    code, body = http_post("/gait", make_mp4(), "walk.mp4", "video/mp4")
    ok = check_prediction(code, body, {"Abnormal", "Normal"})
    record("POST /gait  - valid MP4  (expect Abnormal|Normal)", PASS if ok else FAIL, code, body)

def test_gait_avi():
    # Minimal RIFF/AVI header
    avi = b"RIFF" + struct.pack("<I", 0) + b"AVI "
    code, body = http_post("/gait", avi, "walk.avi", "video/x-msvideo")
    ok = check_prediction(code, body, {"Abnormal", "Normal"})
    record("POST /gait  - valid AVI  (expect Abnormal|Normal)", PASS if ok else FAIL, code, body)


# ── Entry point ───────────────────────────────────────────────
def main():
    print()
    print("=" * 60)
    print("  Dementia Detector  -  Full API Test Suite")
    print(f"  Target : {BASE_URL}")
    print("=" * 60)

    sections = [
        ("Health Check",   [test_health]),
        ("MRI  /predict",  [test_mri_no_file, test_mri_wrong_ext, test_mri_png, test_mri_jpg]),
        ("Speech /speech", [test_speech_no_file, test_speech_wrong_ext, test_speech_wav, test_speech_mp3]),
        ("Gait  /gait",    [test_gait_no_file, test_gait_wrong_ext, test_gait_mp4, test_gait_avi]),
    ]

    for section_name, tests in sections:
        print(f"\n  --- {section_name} ---\n")
        for t in tests:
            t()

    passed = sum(1 for s, _ in results if s == PASS)
    failed = sum(1 for s, _ in results if s == FAIL)
    total  = len(results)

    print("=" * 60)
    print(f"  Results : {passed}/{total} passed", end="")
    if failed:
        print(f"  |  {failed} FAILED")
        for s, name in results:
            if s == FAIL:
                print(f"    !!  {name}")
    else:
        print("  -  All tests passed!")
    print("=" * 60)
    print()

    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
