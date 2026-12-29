# Ocean — Apni Location Demo (seekhne ke liye)

Browser-based GPS demo. Flask backend, Leaflet map, OpenStreetMap tiles.
No API key, no hardware.

## Safety pehle

- Ye sirf **apne phone/computer par seekhne** ke liye hai.
- **Kisi aur ko track karna mana hai.** Link kisi ko mat bhejo.
- Server sirf `127.0.0.1` par chalta hai, matlab sirf isi device par khulega.
- Location tabhi share hogi jab tum khud "Track Me" dabakar permission doge.
  "Stop" dabate hi band, "Reset" se data delete.

## Kya karta hai

- Browser GPS leta hai `navigator.geolocation.watchPosition()` se
- Coordinates Flask backend ko POST hote hain
- Leaflet map par live marker + trail dikhta hai
- Last 500 points memory mein rehte hain, server band karte hi delete

## Chalane ke steps (Termux)

```bash
pkg update && pkg upgrade -y
pkg install python git -y
git clone https://github.com/sagar778188-star/ocean.git
cd ocean
pip install -r requirements.txt
python app.py
```

Phir Chrome mein **http://127.0.0.1:5000** kholo. "Track Me" dabao,
location permission do. Marker dikhega, chalne par neeli trail banegi.

## Geolocation rule

Browser location sirf **localhost** ya **HTTPS** par deta hai.
Isiliye `127.0.0.1` use karo. Ye demo jaan-bujh kar sirf isi device
par chalta hai, bahar se access band hai.

## Project structure

```
ocean/
├── app.py
├── requirements.txt
├── README.md
├── setup_files.py
└── templates/
    └── index.html
```

## API

| Endpoint | Method | Kaam |
|---|---|---|
| `/api/location` | POST | `{"lat":28.6,"lng":77.2,"acc":10}` bhejo |
| `/api/locations` | GET | latest + history lo |
| `/api/reset` | POST | saara data delete |

## Limitations

In-memory storage, single device, koi login nahi (isiliye sirf
localhost), map tiles ke liye internet chahiye.
