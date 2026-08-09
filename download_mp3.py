import requests

url = input("Speech URL: ").strip()

r = requests.get(url)
r.raise_for_status()

with open("output.mp3", "wb") as f:
    f.write(r.content)

print("DONE -> output.mp3")