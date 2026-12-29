# Creates the Ocean project files AND a usage-manual PDF.
# Safe own-device version: server sirf 127.0.0.1 par, consent banner ke saath.
# Python 3.9+, Termux/Linux/Windows
# Run: pip install reportlab && python setup_files.py

import os

FILES = {'app.py': '# Ocean — apne phone/computer par seekhne ke liye location demo\n# Python 3.9+, Flask. Run: python app.py\n# Safety: server sirf 127.0.0.1 (isi device) par chalta hai.\n# Kisi aur ko track karna mana hai.\n\nfrom flask import Flask, render_template, request, jsonify\nfrom datetime import datetime, timezone\nimport threading\n\napp = Flask(__name__)\n\n_lock = threading.Lock()\n_state = {"latest": None, "history": []}\nMAX_HISTORY = 500\n\n\n@app.route("/")\ndef index():\n    return render_template("index.html")\n\n\n@app.route("/api/location", methods=["POST"])\ndef push_location():\n    data = request.get_json(silent=True)\n    if not data:\n        return jsonify({"error": "no json"}), 400\n    try:\n        lat = float(data["lat"])\n        lng = float(data["lng"])\n    except (KeyError, TypeError, ValueError):\n        return jsonify({"error": "lat/lng required"}), 400\n    if not (-90 <= lat <= 90 and -180 <= lng <= 180):\n        return jsonify({"error": "coords out of range"}), 400\n\n    entry = {\n        "lat": lat,\n        "lng": lng,\n        "acc": float(data.get("acc", 0)),\n        "ts": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),\n    }\n    with _lock:\n        _state["latest"] = entry\n        _state["history"].append(entry)\n        if len(_state["history"]) > MAX_HISTORY:\n            _state["history"] = _state["history"][-MAX_HISTORY:]\n    return jsonify({"ok": True, "entry": entry})\n\n\n@app.route("/api/locations", methods=["GET"])\ndef get_locations():\n    with _lock:\n        return jsonify({\n            "latest": _state["latest"],\n            "history": _state["history"][-100:],\n        })\n\n\n@app.route("/api/reset", methods=["POST"])\ndef reset():\n    with _lock:\n        _state["latest"] = None\n        _state["history"] = []\n    return jsonify({"ok": True})\n\n\nif __name__ == "__main__":\n    # Sirf isi device par. Bahar se koi access nahi.\n    app.run(host="127.0.0.1", port=5000, debug=False)\n', 'templates/index.html': '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>Ocean — Apni Location Demo</title>\n<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />\n<style>\n  * { margin: 0; padding: 0; box-sizing: border-box; }\n  body { font-family: system-ui, sans-serif; background: #0a0e14; color: #e6edf3; }\n  #map { height: 62vh; width: 100%; }\n  .bar { padding: 12px 16px; display: flex; gap: 10px; align-items: center;\n         background: #0d1117; border-bottom: 1px solid #21262d; flex-wrap: wrap; }\n  button { padding: 8px 16px; border: none; border-radius: 6px;\n           cursor: pointer; font-weight: 600; }\n  #startBtn { background: #238636; color: #fff; }\n  #stopBtn  { background: #da3633; color: #fff; display: none; }\n  #resetBtn { background: #30363d; color: #e6edf3; }\n  .status { margin-left: auto; font-size: 13px; color: #8b949e; }\n  .dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; }\n  .dot.on { background: #3fb950; box-shadow: 0 0 8px #3fb950; }\n  .dot.off { background: #484f58; }\n  .consent { padding: 12px 16px; background: #161b22; color: #f0c674;\n             font-size: 14px; line-height: 1.5; border-bottom: 1px solid #21262d; }\n</style>\n</head>\n<body>\n<div class="consent">\n  <b>Consent zaroori hai:</b> Tumhari location tabhi share hogi jab tum khud\n  "Track Me" dabakar browser mein permission doge. "Stop" dabate hi tracking\n  band ho jayegi, aur "Reset" dabane se saara data delete ho jayega.\n  Ye sirf apne phone/computer par seekhne ke liye hai — kisi aur ko track\n  karna mana hai.\n</div>\n<div class="bar">\n  <button id="startBtn">Track Me</button>\n  <button id="stopBtn">Stop</button>\n  <button id="resetBtn">Reset</button>\n  <div class="status"><span class="dot off" id="dot"></span>\n    <span id="statusText">idle</span></div>\n</div>\n<div id="map"></div>\n<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>\n<script>\nconst map = L.map(\'map\').setView([20.5937, 78.9629], 5);\nL.tileLayer(\'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png\',\n  { attribution: \'&copy; OpenStreetMap contributors\', maxZoom: 19 }).addTo(map);\nlet marker = null, trail = null, watchId = null;\nconst startBtn = document.getElementById(\'startBtn\');\nconst stopBtn  = document.getElementById(\'stopBtn\');\nconst resetBtn = document.getElementById(\'resetBtn\');\nconst dot      = document.getElementById(\'dot\');\nconst statusTxt = document.getElementById(\'statusText\');\nfunction setStatus(on, t) { dot.className = \'dot \' + (on ? \'on\' : \'off\'); statusTxt.textContent = t; }\nfunction render(d) {\n  if (!d.latest) return;\n  if (!marker) {\n    marker = L.circleMarker([d.latest.lat, d.latest.lng],\n      { radius: 8, color: \'#3fb950\', fillColor: \'#3fb950\', fillOpacity: 0.9, weight: 2 }).addTo(map);\n  } else { marker.setLatLng([d.latest.lat, d.latest.lng]); }\n  if (d.history && d.history.length > 1) {\n    const c = d.history.map(p => [p.lat, p.lng]);\n    if (!trail) { trail = L.polyline(c, { color: \'#58a6ff\', weight: 3, opacity: 0.7 }).addTo(map); }\n    else { trail.setLatLngs(c); }\n  }\n  map.setView([d.latest.lat, d.latest.lng], Math.max(map.getZoom(), 15));\n}\nasync function poll() {\n  try { const r = await fetch(\'/api/locations\'); render(await r.json()); }\n  catch (e) { console.warn(e); }\n}\nfunction onPosition(pos) {\n  const c = pos.coords;\n  fetch(\'/api/location\', { method: \'POST\',\n    headers: { \'Content-Type\': \'application/json\' },\n    body: JSON.stringify({ lat: c.latitude, lng: c.longitude, acc: c.accuracy })\n  }).then(() => poll());\n}\nfunction onError(err) { setStatus(false, \'error: \' + err.message); }\nstartBtn.onclick = () => {\n  if (!navigator.geolocation) { setStatus(false, \'geolocation unsupported\'); return; }\n  setStatus(true, \'watching...\');\n  watchId = navigator.geolocation.watchPosition(onPosition, onError,\n    { enableHighAccuracy: true, maximumAge: 3000, timeout: 15000 });\n  startBtn.style.display = \'none\'; stopBtn.style.display = \'inline-block\';\n};\nstopBtn.onclick = () => {\n  if (watchId !== null) { navigator.geolocation.clearWatch(watchId); watchId = null; }\n  setStatus(false, \'stopped\');\n  startBtn.style.display = \'inline-block\'; stopBtn.style.display = \'none\';\n};\nresetBtn.onclick = async () => {\n  await fetch(\'/api/reset\', { method: \'POST\' });\n  if (marker) { map.removeLayer(marker); marker = null; }\n  if (trail)  { map.removeLayer(trail);  trail = null; }\n  setStatus(false, \'idle - data delete ho gaya\');\n};\nsetInterval(poll, 2000);\npoll();\n</script>\n</body>\n</html>\n', 'README.md': '# Ocean — Apni Location Demo (seekhne ke liye)\n\nBrowser-based GPS demo. Flask backend, Leaflet map, OpenStreetMap tiles.\nNo API key, no hardware.\n\n## Safety pehle\n\n- Ye sirf **apne phone/computer par seekhne** ke liye hai.\n- **Kisi aur ko track karna mana hai.** Link kisi ko mat bhejo.\n- Server sirf `127.0.0.1` par chalta hai, matlab sirf isi device par khulega.\n- Location tabhi share hogi jab tum khud "Track Me" dabakar permission doge.\n  "Stop" dabate hi band, "Reset" se data delete.\n\n## Kya karta hai\n\n- Browser GPS leta hai `navigator.geolocation.watchPosition()` se\n- Coordinates Flask backend ko POST hote hain\n- Leaflet map par live marker + trail dikhta hai\n- Last 500 points memory mein rehte hain, server band karte hi delete\n\n## Chalane ke steps (Termux)\n\n```bash\npkg update && pkg upgrade -y\npkg install python -y\ncd ~/ocean\npip install flask\npython app.py\n```\n\nPhir Chrome mein **http://127.0.0.1:5000** kholo. "Track Me" dabao,\nlocation permission do. Marker dikhega, chalne par neeli trail banegi.\n\n## Geolocation rule\n\nBrowser location sirf **localhost** ya **HTTPS** par deta hai.\nIsiliye `127.0.0.1` use karo. Ye demo jaan-bujh kar sirf isi device\npar chalta hai, bahar se access band hai.\n\n## Project structure\n\n```\nocean/\n├── app.py\n├── requirements.txt\n├── README.md\n├── setup_files.py\n└── templates/\n    └── index.html\n```\n\n## API\n\n| Endpoint | Method | Kaam |\n|---|---|---|\n| `/api/location` | POST | `{"lat":28.6,"lng":77.2,"acc":10}` bhejo |\n| `/api/locations` | GET | latest + history lo |\n| `/api/reset` | POST | saara data delete |\n\n## Limitations\n\nIn-memory storage, single device, koi login nahi (isiliye sirf\nlocalhost), map tiles ke liye internet chahiye.\n', 'requirements.txt': 'flask\n', '.gitignore': '__pycache__/\n*.pyc\n.env\nvenv/\n'}

def build_pdf(path):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
        Preformatted, PageBreak, Table, TableStyle)
    ss = getSampleStyleSheet()
    title = ParagraphStyle("t", parent=ss["Title"], fontSize=22)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=15, spaceBefore=14)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=12, spaceBefore=10)
    body = ParagraphStyle("b", parent=ss["BodyText"], fontSize=10.5, leading=15)
    code = ParagraphStyle("c", parent=ss["Code"], fontSize=9.5, leading=13,
                          backColor=colors.HexColor("#f6f8fa"), borderPadding=6)
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=18*mm,
        rightMargin=18*mm, topMargin=18*mm, bottomMargin=18*mm)
    s = []
    s.append(Paragraph("Ocean - User Manual", title))
    s.append(Paragraph("Apne phone/computer par seekhne ke liye location demo. "
        "Companion files: app.py, templates/index.html, requirements.txt, README.md.", body))
    s.append(Spacer(1, 10))
    s.append(Paragraph("1. Ocean kya hai?", h1))
    s.append(Paragraph("Ek browser-based GPS demo. Tumhara apna phone ya laptop "
        "apni location ek chhote Flask server ko bhejta hai, aur Leaflet map par "
        "live marker aur trail dikhta hai. Koi API key nahi, koi hardware nahi.", body))
    s.append(Paragraph("2. Project structure", h1))
    s.append(Preformatted("ocean/\n|-- app.py\n|-- requirements.txt\n|-- README.md\n"
        "|-- setup_files.py\n`-- templates/\n    `-- index.html\n", code))
    s.append(Paragraph("3. Termux par chalao (Android)", h1))
    s.append(Preformatted("pkg update && pkg upgrade -y\npkg install python -y\n"
        "cd ~/ocean\npip install flask\npython app.py\n", code))
    s.append(Paragraph("Chrome mein <b>http://127.0.0.1:5000</b> kholo. "
        "<b>Track Me</b> dabao, location permission do. Marker dikhega, "
        "chalne par neeli trail banegi. <b>Stop</b> dabate hi band, "
        "<b>Reset</b> se data delete.", body))
    s.append(Paragraph("4. Geolocation localhost rule", h2))
    s.append(Paragraph("Browser location sirf <b>localhost</b> ya <b>HTTPS</b> par "
        "deta hai. Isiliye 127.0.0.1 use karo. Ye demo jaan-bujh kar sirf isi "
        "device par chalta hai, bahar se access band hai.", body))
    s.append(Paragraph("5. Server chalu rakho", h2))
    s.append(Preformatted("pkg install tmux -y\ntmux new -s ocean\npython app.py\n"
        "# detach: Ctrl+B phir D\n", code))
    s.append(PageBreak())
    s.append(Paragraph("6. Safety rules (sabse zaroori)", h1))
    s.append(Paragraph(
        "- Ye sirf <b>apne phone/computer par seekhne</b> ke liye hai.<br/>"
        "- <b>Kisi aur ko track karna mana hai.</b> Link kisi ko mat bhejo.<br/>"
        "- Location tabhi share hogi jab tum khud permission doge.<br/>"
        "- Server sirf 127.0.0.1 par chalta hai, bahar se koi nahi khol sakta.<br/>"
        "- Data sirf memory mein rehta hai, server band karte hi delete.<br/>"
        "- Apni location ka screenshot bhi kisi anjaan ko mat bhejo.", body))
    s.append(Paragraph("7. API reference", h1))
    data = [["Endpoint", "Method", "Body", "Response"],
        ["/api/location", "POST", '{"lat":28.6,"lng":77.2,"acc":10}', '{"ok":true,"entry":{...}}'],
        ["/api/locations", "GET", "-", '{"latest":{...},"history":[...]}'],
        ["/api/reset", "POST", "-", '{"ok":true}']]
    t = Table(data, colWidths=[38*mm, 18*mm, 55*mm, 55*mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#0d1117")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 8),
        ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#d0d7de")),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f6f8fa")]),
    ]))
    s.append(t)
    s.append(Paragraph("8. Limitations", h1))
    s.append(Paragraph("In-memory storage, single device, koi login nahi "
        "(isiliye sirf localhost), map tiles ke liye internet chahiye, "
        "OSM attribution pehle se set hai.", body))
    doc.build(s)
    print(f"[+] wrote {path}")


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    for rel, content in FILES.items():
        dest = os.path.join(here, rel)
        os.makedirs(os.path.dirname(dest) or here, exist_ok=True)
        with open(dest, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"[+] wrote {dest}")
    build_pdf(os.path.join(here, "Ocean_User_Manual.pdf"))
