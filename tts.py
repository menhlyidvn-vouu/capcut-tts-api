import json
import time
from pathlib import Path

import requests

from capcut_tts_api.client import CapCutClient


OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)


def download(url, filename):
    r = requests.get(url, timeout=60)
    r.raise_for_status()

    with open(filename, "wb") as f:
        f.write(r.content)


def main():

    client = CapCutClient()

    voices = client.list_voices(lang="vi-VN")

    print("=" * 50)
    print("CapCut TTS")
    print("=" * 50)

    for i, v in enumerate(voices, 1):
        print(f"{i:02d}. {v.display_name} (ID: {v.voice_type})")

    while True:
        try:
            idx = int(input("\nChọn giọng: "))
            voice = voices[idx - 1]
            break
        except:
            print("Chọn không hợp lệ.")

    # Đọc nội dung tự động từ file text.txt nếu tồn tại, nếu không sẽ dùng input thủ công
    text_file = Path("text.txt")
    if text_file.exists():
        text = text_file.read_text(encoding="utf-8").strip()
        print(f"\nĐã tự động đọc nội dung từ tệp {text_file.name} ({len(text)} ký tự)")
    else:
        text = input("\nNhập nội dung:\n> ").strip()

    if not text:
        print("Lỗi: Nội dung văn bản đang trống!")
        return

    filename = input("\nTên file (không cần .mp3): ").strip()

    if not filename:
        filename = "output"

    print("\nĐang tạo task...")

    res = client.create_tts_task(
        texts=text,
        voice=voice.voice_type
    )

    task = res["data"]["tasks"][0]

    task_id = task["id"]
    token = task["token"]

    print("✓ Task tạo thành công")

    while True:
        q = client.query_tts_task(task_id, token)

        print("\n===== API RESPONSE =====")
        print(json.dumps(q, indent=2, ensure_ascii=False))

        t = q["data"]["tasks"][0]

        status = t["status"]

        print("Status:", status)

        if status == "queueing":
            print("Đang xử lý...")
            time.sleep(1)
            continue

        elif status == "running":
            print("Đang xử lý...")
            time.sleep(1)
            continue

        elif status == "failed":
            print("Task thất bại.")
            break

        elif status == "succeed":
            payload = json.loads(t["payload"])

            url = payload["audio_subtitles"][0]["speech_url"]

            print("Đang tải MP3...")

            save_path = OUTPUT_DIR / f"{filename}.mp3"

            download(url, save_path)

            print("\n✓ Hoàn thành")

            print(save_path.resolve())

            break

        else:
            print("Trạng thái chưa biết:", status)
            time.sleep(1)


if __name__ == "__main__":
    main()