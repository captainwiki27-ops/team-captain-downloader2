TEAM CAPTAIN DOWNLOADER — WEBSITE EDITION

This is a local Flask website with the selected photo as its background.
It runs in Termux and opens in your phone browser.

Termux setup:
    pkg update
    pkg install python
    python -m pip install -r requirements.txt

Optional for merging video/audio streams and MP3:
    pkg upgrade
    pkg install ffmpeg

Allow access to Android Downloads:
    termux-setup-storage

Run:
    cd team_captain_website
    python app.py

Open in your browser:
    http://127.0.0.1:5000

This is a local website on your phone, not a publicly hosted internet domain.
To publish it online, deploy the Flask app to a Python hosting service and
configure persistent storage for downloaded files.

Use only for videos you own or have permission to save. Does not bypass DRM,
private content, login walls, or other access restrictions.
