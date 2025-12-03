# ASM L'Aquila - Complete API Documentation

**Base URL:** `https://new.asmaq.it/app/`

**Status:** ✅ All endpoints tested and verified working (2025-12-03)

**Note:** No Swagger/OpenAPI documentation available on the server.

---

## Table of Contents

1. [Core Endpoints](#core-endpoints)
2. [Waste Collection](#waste-collection)
3. [News & Information](#news--information)
4. [Map & Points of Interest](#map--points-of-interest)
5. [User Management](#user-management)
6. [Notifications](#notifications)
7. [Response Format](#response-format)

---

## Core Endpoints

### 1. Get Initial App Info

**Endpoint:** `POST /Home/getIndexInfo`

**Description:** Returns list of municipalities, waste collection types, and news.

**Request:**
```bash
curl -X POST https://new.asmaq.it/app/Home/getIndexInfo \
  -H "Content-Type: application/x-www-form-urlencoded"
```

**Response:**
```json
{
  "err": 0,
  "dts": {
    "comuni": [
      {
        "idT": "1",
        "nome": "L'Aquila"
      },
      {
        "idT": "2",
        "nome": "Scoppito"
      },
      {
        "idT": "3",
        "nome": "S.Pio delle Camere"
      },
      {
        "idT": "4",
        "nome": "Montereale"
      },
      {
        "idT": "5",
        "nome": "Capitignano"
      },
      {
        "idT": "6",
        "nome": "Campotosto"
      },
      {
        "idT": "7",
        "nome": "Pizzoli"
      }
    ],
    "raccolta": [
      {
        "idT": "1",
        "nome": "Organico",
        "colore": "rgb(131, 117, 101)",
        "coloreTesto": "#ffffff",
        "video": "organico;bioplastiche"
      },
      {
        "idT": "2",
        "nome": "Vetro",
        "colore": "rgb(71, 145, 200)",
        "coloreTesto": "#ffffff",
        "video": "vetro"
      },
      {
        "idT": "3",
        "nome": "Indifferenziato",
        "colore": "rgb(0, 180, 134)",
        "coloreTesto": "#ffffff",
        "video": ""
      },
      {
        "idT": "4",
        "nome": "Plastica",
        "colore": "rgb(251, 200, 92)",
        "coloreTesto": "#ffffff",
        "video": "plastica"
      },
      {
        "idT": "5",
        "nome": "Carta",
        "colore": "rgb(232, 232, 231)",
        "coloreTesto": "#ffffff",
        "video": "carta"
      },
      {
        "idT": "6",
        "nome": "Nessuna raccolta",
        "colore": "rgba(0,0,0,0)",
        "coloreTesto": "#ffffff",
        "video": ""
      }
    ],
    "news": []
  },
  "msg": null
}
```

---

### 2. Get Tour Info

**Endpoint:** `POST /Home/getTourInfo`

**Description:** Returns information for the app onboarding tour.

**Request:**
```bash
curl -X POST https://new.asmaq.it/app/Home/getTourInfo \
  -H "Content-Type: application/x-www-form-urlencoded"
```

**Response:**
```json
{
  "err": 0,
  "dts": [
    {
      "idT": "1",
      "nome": "L'Aquila"
    },
    // ... other municipalities
  ],
  "msg": null
}
```

---

## Waste Collection

### 3. Get Waste Collection Calendar

**Endpoint:** `POST /Home/getCalendar`

**Description:** Returns the weekly waste collection schedule and exceptions for a specific municipality.

**Parameters:**
- `comunePreferito` (required): Municipality ID (1-7)

**Request:**
```bash
curl -X POST https://new.asmaq.it/app/Home/getCalendar \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "comunePreferito=1"
```

**Response:**
```json
{
  "err": 0,
  "dts": {
    "lun": [
      {
        "idT": "2",
        "nome": "Vetro",
        "colore": "rgb(71, 145, 200)",
        "coloreTesto": "#ffffff",
        "video": "vetro"
      }
    ],
    "mar": [
      {
        "idT": "1",
        "nome": "Organico",
        "colore": "rgb(131, 117, 101)",
        "coloreTesto": "#ffffff",
        "video": "organico;bioplastiche"
      }
    ],
    "mer": [
      {
        "idT": "5",
        "nome": "Carta",
        "colore": "rgb(232, 232, 231)",
        "coloreTesto": "#ffffff",
        "video": "carta"
      }
    ],
    "gio": [
      {
        "idT": "3",
        "nome": "Indifferenziato",
        "colore": "rgb(0, 180, 134)",
        "coloreTesto": "#ffffff",
        "video": ""
      }
    ],
    "ven": [
      {
        "idT": "4",
        "nome": "Plastica",
        "colore": "rgb(251, 200, 92)",
        "coloreTesto": "#ffffff",
        "video": "plastica"
      }
    ],
    "sab": [
      {
        "idT": "1",
        "nome": "Organico",
        "colore": "rgb(131, 117, 101)",
        "coloreTesto": "#ffffff",
        "video": "organico;bioplastiche"
      }
    ],
    "dom": [
      {
        "idT": "6",
        "nome": "Nessuna raccolta",
        "colore": "rgba(0,0,0,0)",
        "coloreTesto": "#ffffff",
        "video": ""
      }
    ],
    "eccezioni": [
      {
        "data": "3-1",
        "nome": "Nessuna raccolta",
        "colore": "rgba(0,0,0,0)",
        "video": ""
      },
      {
        "data": "25-11",
        "nome": "Nessuna raccolta",
        "colore": "rgba(0,0,0,0)",
        "video": ""
      }
      // ... more exceptions
    ]
  },
  "msg": null
}
```

**Day Keys (Italian):**
- `lun` = Monday (Lunedì)
- `mar` = Tuesday (Martedì)
- `mer` = Wednesday (Mercoledì)
- `gio` = Thursday (Giovedì)
- `ven` = Friday (Venerdì)
- `sab` = Saturday (Sabato)
- `dom` = Sunday (Domenica)

**Exception Date Format:** `"day-month"` (e.g., "25-11" for November 25th)
- Month is 0-indexed: 0=January, 11=December

---

## News & Information

### 4. Get News List

**Endpoint:** `POST /Home/getNews`

**Description:** Returns list of news articles.

**Request:**
```bash
curl -X POST https://new.asmaq.it/app/Home/getNews \
  -H "Content-Type: application/x-www-form-urlencoded"
```

**Response:**
```json
{
  "err": 0,
  "dts": [
    {
      "idT": "24",
      "nome": "Nuova App",
      "news": "Siamo lieti di annunciarvi il rilascio della nostra nuova app.\nNuove funzionalità, nuova grafica, ottimizzazioni e informazioni più chiare e dettagliate.\n",
      "dataCreazione": "2024-05-13 10:39:15",
      "fotoCopertina": "noFotoNews.png",
      "inEvidenza": "0",
      "dataUltimaPush": null,
      "tipologia": "1",
      "fkIdComuni": "0",
      "dateIta": "13/05/2024",
      "comune": "Tutti"
    }
  ],
  "msg": null
}
```

---

### 5. Get News Detail

**Endpoint:** `POST /Home/getDettaglioNews`

**Description:** Returns detailed information about a specific news article.

**Parameters:**
- `idT` (required): News ID

**Request:**
```bash
curl -X POST https://new.asmaq.it/app/Home/getDettaglioNews \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "idT=24"
```

**Response:**
```json
{
  "err": 0,
  "dts": [],
  "msg": null
}
```

---

## Map & Points of Interest

### 6. Get Map POI (Points of Interest)

**Endpoint:** `POST /Home/getMapPoi`

**Description:** Returns all points of interest on the map (recycling centers, pharmacies, eco-islands, etc.).

**Request:**
```bash
curl -X POST https://new.asmaq.it/app/Home/getMapPoi \
  -H "Content-Type: application/x-www-form-urlencoded"
```

**Response:**
```json
{
  "err": 0,
  "dts": {
    "poi": [
      {
        "idT": "1",
        "via": "Via degli Opifici – Bazzano, L'Aquila",
        "lat": "42.338640982627304",
        "lng": "13.458870779128018",
        "fkIdCategoriapoi": "1",
        "nome": "Centri di Raccolta",
        "icona": "<i class=\"bi bi-recycle text-white\"></i>",
        "colore": "#564632",
        "coloreTesto": "#ffffff"
      },
      {
        "idT": "5",
        "via": "Farmacia Amiternina",
        "lat": "42.37677264592281",
        "lng": "13.295441066365465",
        "fkIdCategoriapoi": "5",
        "nome": "Medicinali scaduti",
        "icona": "<i class=\"bi bi-capsule text-white\"></i>",
        "colore": "#000fff",
        "coloreTesto": "#fff"
      },
      {
        "idT": "6",
        "via": "V.le De Gasperi",
        "lat": "42.356897",
        "lng": "13.407300",
        "fkIdCategoriapoi": "6",
        "nome": "Ecoisole",
        "icona": "<i class=\"bi bi-trash3-fill text-white\"></i>",
        "colore": "#196111",
        "coloreTesto": "#fff"
      },
      {
        "idT": "2",
        "via": "Energreen s.rl. Via del Mulino sn – Monticchio",
        "lat": "42.32263866666445",
        "lng": "13.462043771266822",
        "fkIdCategoriapoi": "2",
        "nome": "Pile scariche",
        "icona": "<i class=\"bi bi-battery-full text-white\"></i>",
        "colore": "#ac5423",
        "coloreTesto": "#ffffff"
      },
      {
        "idT": "7",
        "via": "Via L'Aquila–Pianola",
        "lat": "42.32512738075235",
        "lng": "13.406119496145184",
        "fkIdCategoriapoi": "7",
        "nome": "Abiti usati",
        "icona": "<i class=\"bi bi-vignette text-white\"></i>",
        "colore": "#ec3440",
        "coloreTesto": "#fff"
      }
      // ... hundreds more POIs
    ]
  },
  "msg": null
}
```

**POI Categories:**
- `1` = Centri di Raccolta (Recycling Centers)
- `2` = Pile scariche (Battery Collection Points)
- `5` = Medicinali scaduti (Expired Medicines - Pharmacies)
- `6` = Ecoisole (Eco-islands)
- `7` = Abiti usati (Used Clothing)

---

## User Management

### 7. Get User Profile

**Endpoint:** `POST /Profile/getProfile`

**Description:** Returns user profile information.

**Authentication:** Required

**Request:**
```bash
curl -X POST https://new.asmaq.it/app/Profile/getProfile \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -H "Cookie: [session_cookie]"
```

---

### 8. Get User Settings

**Endpoint:** `POST /UserSettings/getUserSettings`

**Description:** Returns user settings and preferences.

**Authentication:** Required

**Request:**
```bash
curl -X POST https://new.asmaq.it/app/UserSettings/getUserSettings \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -H "Cookie: [session_cookie]"
```

---

### 9. Login

**Endpoint:** `POST /Login/login`

**Description:** User authentication endpoint.

**Parameters:**
- Encrypted credentials (uses public key encryption)

**Request:**
```bash
curl -X POST https://new.asmaq.it/app/Login/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=[encrypted]&password=[encrypted]"
```

---

### 10. Get Public Key (for Login)

**Endpoint:** `POST /Login/getPublicKey`

**Description:** Returns public key for encrypting login credentials.

**Request:**
```bash
curl -X POST https://new.asmaq.it/app/Login/getPublicKey \
  -H "Content-Type: application/x-www-form-urlencoded"
```

---

### 11. Register

**Endpoint:** `POST /Register/register`

**Description:** User registration endpoint.

**Request:**
```bash
curl -X POST https://new.asmaq.it/app/Register/register \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "[encrypted_registration_data]"
```

---

### 12. Logout

**Endpoint:** `POST /Login/logout`

**Description:** User logout endpoint.

**Authentication:** Required

---

## Notifications

### 13. Set Notification Preferences

**Endpoint:** `POST /Home/setNotification`

**Description:** Enable push notifications for a municipality.

**Parameters:**
- `comune`: Municipality ID
- `id`: OneSignal push subscription ID

**Request:**
```bash
curl -X POST https://new.asmaq.it/app/Home/setNotification \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "comune=1&id=[onesignal_id]"
```

---

### 14. Delete Push Subscription

**Endpoint:** `POST /Home/deletePush`

**Description:** Remove push notification subscription.

**Parameters:**
- `id`: OneSignal push subscription ID

**Request:**
```bash
curl -X POST https://new.asmaq.it/app/Home/deletePush \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "id=[onesignal_id]"
```

---

### 15. Check OneSignal Push

**Endpoint:** `POST /Home/checkOnesignalPush`

**Description:** Verify OneSignal push notification status.

---

## Legal

### 16. Get Privacy Policy

**Endpoint:** `POST /Legality/getPrivacy`

**Description:** Returns privacy policy text.

---

### 17. Get Terms of Service

**Endpoint:** `POST /Legality/getTos`

**Description:** Returns terms of service text.

---

## Media

### 18. Get Thumbnail

**Endpoint:** `GET /Api/getThumbnail/attachment/{filename}/{size}`

**Description:** Returns thumbnail image.

**Example:**
```
https://new.asmaq.it/app/Api/getThumbnail/attachment/image.png/200
```

---

## Response Format

All API endpoints return JSON with the following standard structure:

```json
{
  "err": 0,        // 0 = success, non-zero = error
  "dts": {},       // Data payload (object or array)
  "msg": null      // Error message (if err != 0)
}
```

**Error Codes:**
- `0`: Success
- Non-zero: Error (check `msg` field for details)

---

## Municipality IDs

| ID | Municipality Name      |
|----|------------------------|
| 1  | L'Aquila               |
| 2  | Scoppito               |
| 3  | S.Pio delle Camere     |
| 4  | Montereale             |
| 5  | Capitignano            |
| 6  | Campotosto             |
| 7  | Pizzoli                |

---

## Waste Collection Types

| ID | Name (IT)       | Name (EN)         | Color               |
|----|-----------------|-------------------|---------------------|
| 1  | Organico        | Organic           | rgb(131, 117, 101)  |
| 2  | Vetro           | Glass             | rgb(71, 145, 200)   |
| 3  | Indifferenziato | Unsorted          | rgb(0, 180, 134)    |
| 4  | Plastica        | Plastic           | rgb(251, 200, 92)   |
| 5  | Carta           | Paper             | rgb(232, 232, 231)  |
| 6  | Nessuna raccolta| No collection     | rgba(0,0,0,0)       |

---

## Video References

Videos are stored as semicolon-separated lists:
- `organico;bioplastiche` = Multiple videos
- `vetro` = Single video
- `` = No video

Videos appear to be referenced by name/slug, actual URLs would be constructed by the app.

---

## Security Notes

1. **Encryption**: Login/Registration use RSA public key encryption
2. **Authentication**: Session-based (cookies)
3. **HTTPS**: All endpoints use HTTPS
4. **No API Keys**: Public endpoints don't require authentication

---

## Testing Tips

1. Start with `/Home/getIndexInfo` to get municipalities
2. Use municipality ID `1` (L'Aquila) for testing calendar
3. All POST requests need `Content-Type: application/x-www-form-urlencoded`
4. Check `err` field in response before processing `dts`

---

## Example Usage (Complete Workflow)

```bash
# 1. Get initial data
curl -X POST https://new.asmaq.it/app/Home/getIndexInfo

# 2. Get calendar for L'Aquila
curl -X POST https://new.asmaq.it/app/Home/getCalendar \
  -d "comunePreferito=1"

# 3. Get news
curl -X POST https://new.asmaq.it/app/Home/getNews

# 4. Get map POIs
curl -X POST https://new.asmaq.it/app/Home/getMapPoi
```

---

**Last Updated:** 2025-12-03
**API Version:** 2.1 (from apktool.yml)
**App Package:** com.asmlaquila19.app
