import json
import urllib.request
from typing import Dict, List, Any, Optional

FIREBASE_BASE = "https://project-2625a-default-rtdb.firebaseio.com"

SOIL_TYPES = {
    0: {"en": "Alluvial / Loamy", "hi": "जलोढ़ / दोमट मिट्टी"},
    1: {"en": "Black Cotton (Clay Loam)", "hi": "काली कपास मिट्टी"},
    2: {"en": "Red / Sandy Loam", "hi": "लाल / बलुई दोमट मिट्टी"},
    3: {"en": "Clayey", "hi": "चिकनी मिट्टी"},
}

CROP_PROFILES = [
    {
        "id": "cotton",
        "name_en": "Cotton",
        "name_hi": "कपास",
        "season_en": "Kharif (Apr–Nov)",
        "season_hi": "खरीफ (अप्रैल–नवंबर)",
        "water_en": "Moderate",
        "water_hi": "मध्यम",
        "ph": (6.0, 8.0),
        "n": (120, 240),
        "p": (40, 90),
        "k": (120, 240),
        "rdf_kg_ha": (120, 60, 60),
        "moisture": (45, 75),
        "temp": (21, 37),
        "soil_types": [0, 1, 2],
        "desc_en": "Thrives in warm climates and black/loamy soils with good drainage.",
        "desc_hi": "गर्म जलवायु और अच्छी जल निकासी वाली काली या दोमट मिट्टी में बेहतरीन उगता है।",
    },
    {
        "id": "jowar",
        "name_en": "Jowar (Sorghum)",
        "name_hi": "ज्वार",
        "season_en": "Kharif / Rabi",
        "season_hi": "खरीफ / रबी",
        "water_en": "Low–Moderate",
        "water_hi": "कम–मध्यम",
        "ph": (5.8, 8.0),
        "n": (70, 180),
        "p": (30, 70),
        "k": (70, 170),
        "rdf_kg_ha": (80, 40, 40),
        "moisture": (35, 70),
        "temp": (20, 38),
        "soil_types": [0, 1, 2],
        "desc_en": "Hardy dryland cereal; standard RDF is 80:40:40 kg/Ha (N:P:K).",
        "desc_hi": "कम पानी में उगने वाली मजबूत फसल; मानक उर्वरक खुराक 80:40:40 किग्रा/हेक्टेयर (N:P:K) है।",
    },
    {
        "id": "tomato",
        "name_en": "Tomato",
        "name_hi": "टमाटर",
        "season_en": "All Seasons / Rabi-Kharif",
        "season_hi": "सभी मौसम / रबी-खरीफ",
        "water_en": "Moderate–High",
        "water_hi": "मध्यम–अधिक",
        "ph": (5.8, 7.2),
        "n": (100, 200),
        "p": (50, 100),
        "k": (120, 220),
        "rdf_kg_ha": (120, 60, 60),
        "moisture": (55, 80),
        "temp": (18, 32),
        "soil_types": [0, 2],
        "desc_en": "Prefers fertile, well-drained loamy soil rich in organic matter.",
        "desc_hi": "जैविक खाद से भरपूर उपजाऊ दोमट मिट्टी में अच्छी पैदावार देता है।",
    },
    {
        "id": "wheat",
        "name_en": "Wheat",
        "name_hi": "गेहूँ",
        "season_en": "Rabi (Nov–Apr)",
        "season_hi": "रबी (नवंबर–अप्रैल)",
        "water_en": "Moderate",
        "water_hi": "मध्यम",
        "ph": (6.0, 7.8),
        "n": (100, 200),
        "p": (45, 85),
        "k": (100, 180),
        "rdf_kg_ha": (120, 60, 40),
        "moisture": (45, 70),
        "temp": (12, 26),
        "soil_types": [0, 1, 3],
        "desc_en": "Ideal for cool winters and loamy/clay-loam soils with balanced NPK.",
        "desc_hi": "ठंडे मौसम और संतुलित NPK वाली दोमट या चिकनी दोमट मिट्टी के लिए उत्तम।",
    },
    {
        "id": "rice",
        "name_en": "Rice (Paddy)",
        "name_hi": "धान (चावल)",
        "season_en": "Kharif (Jun–Nov)",
        "season_hi": "खरीफ (जून–नवंबर)",
        "water_en": "High",
        "water_hi": "अधिक",
        "ph": (5.5, 7.0),
        "n": (110, 220),
        "p": (40, 80),
        "k": (100, 190),
        "rdf_kg_ha": (120, 60, 60),
        "moisture": (65, 95),
        "temp": (20, 36),
        "soil_types": [0, 1, 3],
        "desc_en": "Best in moisture-retentive clay or alluvial soils during monsoon.",
        "desc_hi": "नमी बनाए रखने वाली चिकनी या जलोढ़ मिट्टी और मानसून में सर्वाधिक उपयुक्त।",
    },
    {
        "id": "maize",
        "name_en": "Maize (Corn)",
        "name_hi": "मक्का",
        "season_en": "Kharif / Rabi",
        "season_hi": "खरीफ / रबी",
        "water_en": "Moderate",
        "water_hi": "मध्यम",
        "ph": (5.8, 7.5),
        "n": (120, 220),
        "p": (50, 90),
        "k": (100, 180),
        "rdf_kg_ha": (120, 60, 40),
        "moisture": (50, 75),
        "temp": (18, 34),
        "soil_types": [0, 2],
        "desc_en": "Adaptable cereal crop needing good nitrogen and well-aerated soil.",
        "desc_hi": "अच्छी नाइट्रोजन और हवादार दोमट मिट्टी में तेजी से बढ़ने वाली फसल।",
    },
    {
        "id": "soybean",
        "name_en": "Soybean",
        "name_hi": "सोयाबीन",
        "season_en": "Kharif (Jun–Oct)",
        "season_hi": "खरीफ (जून–अक्टूबर)",
        "water_en": "Moderate",
        "water_hi": "मध्यम",
        "ph": (6.0, 7.2),
        "n": (40, 140),
        "p": (50, 95),
        "k": (100, 180),
        "rdf_kg_ha": (30, 60, 40),
        "moisture": (50, 75),
        "temp": (20, 32),
        "soil_types": [0, 1],
        "desc_en": "Fixes atmospheric nitrogen; thrives in black cotton and loamy soils.",
        "desc_hi": "मिट्टी में नाइट्रोजन बढ़ाता है; काली और दोमट मिट्टी में शानदार उगता है।",
    },
    {
        "id": "chickpea",
        "name_en": "Chickpea (Chana)",
        "name_hi": "चना",
        "season_en": "Rabi (Oct–Mar)",
        "season_hi": "रबी (अक्टूबर–मार्च)",
        "water_en": "Low–Moderate",
        "water_hi": "कम–मध्यम",
        "ph": (6.0, 8.0),
        "n": (30, 120),
        "p": (40, 80),
        "k": (80, 160),
        "rdf_kg_ha": (20, 40, 20),
        "moisture": (30, 60),
        "temp": (15, 28),
        "soil_types": [0, 1, 2],
        "desc_en": "Drought-tolerant pulse crop suited for low-moisture winter fields.",
        "desc_hi": "कम नमी में भी अच्छी पैदावार देने वाली दलहनी रबी फसल।",
    },
    {
        "id": "mustard",
        "name_en": "Mustard (Sarson)",
        "name_hi": "सरसों",
        "season_en": "Rabi (Oct–Feb)",
        "season_hi": "रबी (अक्टूबर–फरवरी)",
        "water_en": "Low–Moderate",
        "water_hi": "कम–मध्यम",
        "ph": (6.0, 7.8),
        "n": (80, 160),
        "p": (35, 70),
        "k": (80, 150),
        "rdf_kg_ha": (80, 40, 40),
        "moisture": (35, 65),
        "temp": (12, 27),
        "soil_types": [0, 2],
        "desc_en": "High-value oilseed thriving in sandy-loam to loamy winter soils.",
        "desc_hi": "बलुई दोमट और सामान्य दोमट मिट्टी में कम पानी में उगने वाली तिलहन फसल।",
    },
    {
        "id": "groundnut",
        "name_en": "Groundnut (Peanut)",
        "name_hi": "मूंगफली",
        "season_en": "Kharif / Summer",
        "season_hi": "खरीफ / ग्रीष्म",
        "water_en": "Low–Moderate",
        "water_hi": "कम–मध्यम",
        "ph": (5.8, 7.2),
        "n": (40, 130),
        "p": (45, 85),
        "k": (90, 170),
        "rdf_kg_ha": (25, 50, 30),
        "moisture": (40, 68),
        "temp": (22, 35),
        "soil_types": [0, 2],
        "desc_en": "Needs loose sandy-loam soil so pods can penetrate easily.",
        "desc_hi": "भुरभुरी बलुई दोमट मिट्टी में फलियाँ आसानी से बनती हैं।",
    },
    {
        "id": "sugarcane",
        "name_en": "Sugarcane",
        "name_hi": "गन्ना",
        "season_en": "Annual (12 Months)",
        "season_hi": "वार्षिक (12 माह)",
        "water_en": "High",
        "water_hi": "अधिक",
        "ph": (6.0, 7.8),
        "n": (150, 280),
        "p": (60, 110),
        "k": (140, 250),
        "rdf_kg_ha": (250, 115, 115),
        "moisture": (60, 85),
        "temp": (20, 38),
        "soil_types": [0, 1, 3],
        "desc_en": "Heavy nutrient feeder requiring rich soil and steady irrigation.",
        "desc_hi": "उपजाऊ गहरी मिट्टी और नियमित सिंचाई में अधिक उपज देने वाली फसल।",
    },
    {
        "id": "onion",
        "name_en": "Onion",
        "name_hi": "प्याज",
        "season_en": "Rabi / Kharif",
        "season_hi": "रबी / खरीफ",
        "water_en": "Moderate",
        "water_hi": "मध्यम",
        "ph": (6.0, 7.5),
        "n": (90, 170),
        "p": (45, 85),
        "k": (110, 200),
        "rdf_kg_ha": (100, 50, 50),
        "moisture": (50, 72),
        "temp": (15, 32),
        "soil_types": [0, 2],
        "desc_en": "Prefers friable loamy soil rich in potassium and sulfur.",
        "desc_hi": "पोटाश और सल्फर से भरपूर भुरभुरी दोमट मिट्टी में उत्तम।",
    },
    {
        "id": "potato",
        "name_en": "Potato",
        "name_hi": "आलू",
        "season_en": "Rabi (Oct–Feb)",
        "season_hi": "रबी (अक्टूबर–फरवरी)",
        "water_en": "Moderate",
        "water_hi": "मध्यम",
        "ph": (5.2, 6.8),
        "n": (110, 200),
        "p": (55, 100),
        "k": (140, 240),
        "rdf_kg_ha": (150, 80, 100),
        "moisture": (55, 80),
        "temp": (14, 25),
        "soil_types": [0, 2],
        "desc_en": "Grows best in slightly acidic, loose sandy-loam soil.",
        "desc_hi": "हल्की अम्लीय और भुरभुरी बलुई दोमट मिट्टी में बेहतरीन पैदावार।",
    },
    {
        "id": "bajra",
        "name_en": "Pearl Millet (Bajra)",
        "name_hi": "बाजरा",
        "season_en": "Kharif (Jun–Oct)",
        "season_hi": "खरीफ (जून–अक्टूबर)",
        "water_en": "Low",
        "water_hi": "कम",
        "ph": (5.8, 8.2),
        "n": (60, 140),
        "p": (30, 65),
        "k": (70, 150),
        "rdf_kg_ha": (80, 40, 40),
        "moisture": (25, 60),
        "temp": (24, 40),
        "soil_types": [0, 2],
        "desc_en": "Resilient millet ideal for warm, low-moisture sandy soils.",
        "desc_hi": "गर्म मौसम और कम पानी वाली बलुई मिट्टी के लिए सर्वोत्तम मोटा अनाज।",
    },
    {
        "id": "chili",
        "name_en": "Chili (Mirchi)",
        "name_hi": "मिर्च",
        "season_en": "Kharif / Summer",
        "season_hi": "खरीफ / ग्रीष्म",
        "water_en": "Moderate",
        "water_hi": "मध्यम",
        "ph": (5.8, 7.2),
        "n": (100, 180),
        "p": (45, 85),
        "k": (110, 200),
        "rdf_kg_ha": (120, 60, 60),
        "moisture": (50, 75),
        "temp": (20, 35),
        "soil_types": [0, 1, 2],
        "desc_en": "Warm-season spice crop suited to fertile, well-drained soils.",
        "desc_hi": "गर्म जलवायु और अच्छी जल निकासी वाली उपजाऊ मिट्टी में लाभदायक।",
    },
]


def _fetch_json(url: str, timeout: int = 5) -> Optional[Any]:
    try:
        req = urllib.request.urlopen(url, timeout=timeout)
        if req.status == 200:
            return json.loads(req.read().decode("utf-8"))
    except Exception as e:
        print(f"[Firebase Fetch] {url}: {e}")
    return None


def _patch_json(url: str, payload: Dict[str, Any], timeout: int = 5) -> Optional[Any]:
    try:
        body = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=body,
            method="PATCH",
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status in (200, 204):
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw else payload
    except Exception as e:
        print(f"[Firebase Patch] {url}: {e}")
    return None


def fetch_smart_garden_data() -> Dict[str, Any]:
    """Fetch full ESP32 Smart Garden state from /smart_agri_container in Firebase RTDB."""
    data = _fetch_json(f"{FIREBASE_BASE}/smart_agri_container.json")
    if not isinstance(data, dict):
        data = {}

    sensors = data.get("sensors") if isinstance(data.get("sensors"), dict) else {}
    actuators = data.get("actuators") if isinstance(data.get("actuators"), dict) else {}
    controls = data.get("controls") if isinstance(data.get("controls"), dict) else {}
    device = data.get("device") if isinstance(data.get("device"), dict) else {}
    alerts = data.get("alerts") if isinstance(data.get("alerts"), dict) else {}

    return {
        "connected": bool(sensors or actuators or device),
        "device": {
            "status": device.get("status", "offline" if not sensors else "online"),
            "ip": device.get("ip", ""),
        },
        "sensors": {
            "temperature": sensors.get("temperature"),
            "humidity": sensors.get("humidity"),
            "gas_value": int(sensors.get("gas_value", 0) or 0),
            "gas_status": sensors.get("gas_status", "SAFE"),
            "soil1_raw": int(sensors.get("soil1_raw", 0) or 0),
            "soil2_raw": int(sensors.get("soil2_raw", 0) or 0),
            "soil1_percent": int(sensors.get("soil1_percent", 0) or 0),
            "soil2_percent": int(sensors.get("soil2_percent", 0) or 0),
            "soil1_status": sensors.get("soil1_status", "UNKNOWN"),
            "soil2_status": sensors.get("soil2_status", "UNKNOWN"),
            "tds_raw": int(sensors.get("tds_raw", 0) or 0),
            "tds_ppm": float(sensors.get("tds_ppm", 0) or 0),
            "N": int(sensors.get("N", -1) if sensors.get("N") is not None else -1),
            "P": int(sensors.get("P", -1) if sensors.get("P") is not None else -1),
            "K": int(sensors.get("K", -1) if sensors.get("K") is not None else -1),
        },
        "actuators": {
            "pump": int(actuators.get("pump", 0) or 0),
            "fan": int(actuators.get("fan", 0) or 0),
            "fan_reason": actuators.get("fan_reason", "OFF"),
            "led1": int(actuators.get("led1", controls.get("led1", 0)) or 0),
            "led2": int(actuators.get("led2", controls.get("led2", 0)) or 0),
        },
        "controls": {
            "led1": int(controls.get("led1", actuators.get("led1", 0)) or 0),
            "led2": int(controls.get("led2", actuators.get("led2", 0)) or 0),
        },
        "alerts": alerts,
    }


def update_smart_garden_controls(updates: Dict[str, int]) -> Optional[Dict[str, Any]]:
    """Update /smart_agri_container/controls (led1 / led2) in Firebase RTDB for ESP32 stream."""
    clean: Dict[str, int] = {}
    for key in ("led1", "led2"):
        if key in updates:
            clean[key] = 1 if int(updates[key]) else 0
    if not clean:
        return None
    res = _patch_json(f"{FIREBASE_BASE}/smart_agri_container/controls.json", clean)
    if res is None:
        return None
    return fetch_smart_garden_data()["controls"]


def fetch_hardware_soil_data() -> Dict[str, Any]:
    """Fetch live ESP32 Smart Garden data from /smart_agri_container (with soil_monitor fallback)."""
    sg = fetch_smart_garden_data()
    if sg["connected"]:
        s = sg["sensors"]
        raw_n, raw_p, raw_k = s["N"], s["P"], s["K"]
        n_val = float(raw_n) if raw_n >= 0 else 0.0
        p_val = float(raw_p) if raw_p >= 0 else 0.0
        k_val = float(raw_k) if raw_k >= 0 else 0.0

        s1_pct = float(s["soil1_percent"])
        s2_pct = float(s["soil2_percent"])
        effective_moisture = round((s1_pct + s2_pct) / 2.0, 1)

        temp_val = s["temperature"]
        temp_c = round(float(temp_val), 1) if temp_val is not None else 27.0
        hum_val = s["humidity"]
        hum_pct = round(float(hum_val), 1) if hum_val is not None else 50.0
        tds_ppm = round(float(s["tds_ppm"]), 1)
        ec_val = round(tds_ppm / 640.0, 3) if tds_ppm > 0 else 0.0

        is_probe_idle = (n_val <= 0 and p_val <= 0 and k_val <= 0 and effective_moisture <= 0)

        live_packet = {
            "device_name": "ESP32_Smart_Garden",
            "device_status": sg["device"]["status"],
            "device_ip": sg["device"]["ip"],
            "soil_type_id": 1,
            "soil_type_en": SOIL_TYPES[1]["en"],
            "soil_type_hi": SOIL_TYPES[1]["hi"],
            "nitrogen_ppm": round(n_val, 2),
            "phosphorus_ppm": round(p_val, 2),
            "potassium_ppm": round(k_val, 2),
            "n_raw": raw_n,
            "p_raw": raw_p,
            "k_raw": raw_k,
            "ph": 6.5,
            "moisture_percent": effective_moisture,
            "soil1_raw": s["soil1_raw"],
            "soil2_raw": s["soil2_raw"],
            "soil1_percent": s["soil1_percent"],
            "soil2_percent": s["soil2_percent"],
            "soil1_status": s["soil1_status"],
            "soil2_status": s["soil2_status"],
            "gas_value": s["gas_value"],
            "gas_status": s["gas_status"],
            "soil_ec_dS_per_m": ec_val,
            "tds_raw": s["tds_raw"],
            "tds_ppm": tds_ppm,
            "temperature_C": temp_c,
            "ambient_temp_C": temp_c,
            "ambient_humidity": hum_pct,
            "available_water_mm": round(effective_moisture * 0.6, 1),
            "compaction_index": 0.0,
            "infiltration_mm_per_hr": 3.5,
            "soil_vwc": round(effective_moisture / 100.0, 3),
            "field_capacity_vwc": 0.3,
            "turbidity_index": 0.0,
            "actuators": sg["actuators"],
            "controls": sg["controls"],
            "alerts": sg["alerts"],
            "is_probe_idle": is_probe_idle,
        }

        last_valid_packet = None
        if is_probe_idle:
            sample = _fetch_json(f"{FIREBASE_BASE}/soil_monitor/history/8992.json")
            if isinstance(sample, dict) and float(sample.get("nitrogen_ppm", 0) or 0) > 0:
                last_valid_packet = {
                    **live_packet,
                    "nitrogen_ppm": round(float(sample.get("nitrogen_ppm", 193.3)), 2),
                    "phosphorus_ppm": round(float(sample.get("phosphorus_ppm", 72.2)), 2),
                    "potassium_ppm": round(float(sample.get("potassium_ppm", 165.3)), 2),
                    "ph": round(float(sample.get("ph", 6.53)), 2),
                    "moisture_percent": round(float(sample.get("moisture_percent", 72)), 1),
                    "soil_ec_dS_per_m": round(float(sample.get("soil_ec_dS_per_m", 1.0)), 3),
                    "tds_ppm": round(float(sample.get("tds_ppm", 461.5)), 1),
                    "temperature_C": round(float(sample.get("temperature_C", 25.0)), 1),
                    "is_probe_idle": False,
                    "history_key": "8992",
                }

        return {
            "live": live_packet,
            "last_valid": last_valid_packet,
            "smart_garden": sg,
            "source": "firebase_smart_agri_container",
        }

    # Legacy fallback (/soil_monitor + /Soil_DHT)
    live = _fetch_json(f"{FIREBASE_BASE}/soil_monitor/live.json") or {}
    device = _fetch_json(f"{FIREBASE_BASE}/soil_monitor/device.json") or {}
    dht = _fetch_json(f"{FIREBASE_BASE}/Soil_DHT.json") or {}
    calibration = _fetch_json(f"{FIREBASE_BASE}/soil_monitor/calibration.json") or {}

    # Check if live probe is currently out-of-soil (all NPK & moisture 0)
    is_probe_idle = (
        float(live.get("nitrogen_ppm", 0) or 0) == 0
        and float(live.get("phosphorus_ppm", 0) or 0) == 0
        and float(live.get("potassium_ppm", 0) or 0) == 0
        and float(live.get("moisture_percent", 0) or 0) == 0
    )

    last_valid_reading = None
    if is_probe_idle:
        # Try fetching a recent history entry that has non-zero NPK
        history = _fetch_json(
            f'{FIREBASE_BASE}/soil_monitor/history.json?orderBy="$key"&limitToLast=30'
        )
        if isinstance(history, dict):
            for k in sorted(history.keys(), reverse=True):
                item = history[k]
                if isinstance(item, dict) and (
                    float(item.get("nitrogen_ppm", 0) or 0) > 0
                    or float(item.get("moisture_percent", 0) or 0) > 0
                ):
                    last_valid_reading = item
                    last_valid_reading["history_key"] = k
                    break

    # Fall back to known calibrated reading if Firebase history tail has only dry probe points
    if is_probe_idle and last_valid_reading is None:
        sample = _fetch_json(f"{FIREBASE_BASE}/soil_monitor/history/8992.json")
        if isinstance(sample, dict) and float(sample.get("nitrogen_ppm", 0) or 0) > 0:
            last_valid_reading = sample
            last_valid_reading["history_key"] = "8992"

    soil_type_id = int(calibration.get("soilType", device.get("soilType", 1)) or 1)
    if soil_type_id not in SOIL_TYPES:
        soil_type_id = 1

    # Build normalized live packet
    moisture_live = float(live.get("moisture_percent", 0) or 0)
    dht_moisture = float(dht.get("soil_percent", 0) or 0)
    effective_moisture = moisture_live if moisture_live > 0 else dht_moisture

    live_packet = {
        "device_name": device.get("name", "ESP32_Soil_Estimator"),
        "device_status": device.get("status", dht.get("status", "online")),
        "soil_type_id": soil_type_id,
        "soil_type_en": SOIL_TYPES[soil_type_id]["en"],
        "soil_type_hi": SOIL_TYPES[soil_type_id]["hi"],
        "nitrogen_ppm": round(float(live.get("nitrogen_ppm", 0) or 0), 2),
        "phosphorus_ppm": round(float(live.get("phosphorus_ppm", 0) or 0), 2),
        "potassium_ppm": round(float(live.get("potassium_ppm", 0) or 0), 2),
        "ph": round(float(live.get("ph", 6.5) or 6.5), 2),
        "moisture_percent": round(effective_moisture, 1),
        "probe_moisture_percent": round(moisture_live, 1),
        "dht_soil_percent": round(dht_moisture, 1),
        "soil_ec_dS_per_m": round(float(live.get("soil_ec_dS_per_m", 0) or 0), 3),
        "tds_ppm": round(float(live.get("tds_ppm", 0) or 0), 1),
        "temperature_C": round(float(live.get("temperature_C", dht.get("temperature", 27.5)) or 27.5), 1),
        "ambient_temp_C": round(float(dht.get("temperature", 27.5) or 27.5), 1),
        "ambient_humidity": round(float(dht.get("humidity", 50) or 50), 1),
        "available_water_mm": round(float(live.get("available_water_mm", 0) or 0), 1),
        "compaction_index": round(float(live.get("compaction_index", 0) or 0), 1),
        "infiltration_mm_per_hr": round(float(live.get("infiltration_mm_per_hr", 0) or 0), 2),
        "soil_vwc": round(float(live.get("soil_vwc", 0) or 0), 3),
        "field_capacity_vwc": round(float(live.get("field_capacity_vwc", 0.3) or 0.3), 2),
        "turbidity_index": round(float(live.get("turbidity_index", 0) or 0), 1),
        "timestamp": live.get("timestamp", dht.get("last_update", 0)),
        "is_probe_idle": is_probe_idle,
    }

    last_valid_packet = None
    if last_valid_reading:
        last_valid_packet = {
            **live_packet,
            "nitrogen_ppm": round(float(last_valid_reading.get("nitrogen_ppm", 193.3)), 2),
            "phosphorus_ppm": round(float(last_valid_reading.get("phosphorus_ppm", 72.2)), 2),
            "potassium_ppm": round(float(last_valid_reading.get("potassium_ppm", 165.3)), 2),
            "ph": round(float(last_valid_reading.get("ph", 6.53)), 2),
            "moisture_percent": round(float(last_valid_reading.get("moisture_percent", 72)), 1),
            "soil_ec_dS_per_m": round(float(last_valid_reading.get("soil_ec_dS_per_m", 1.0)), 3),
            "tds_ppm": round(float(last_valid_reading.get("tds_ppm", 461.5)), 1),
            "temperature_C": round(float(last_valid_reading.get("temperature_C", 25.0)), 1),
            "available_water_mm": round(float(last_valid_reading.get("available_water_mm", 54)), 1),
            "compaction_index": round(float(last_valid_reading.get("compaction_index", 0)), 1),
            "infiltration_mm_per_hr": round(float(last_valid_reading.get("infiltration_mm_per_hr", 3.82)), 2),
            "soil_vwc": round(float(last_valid_reading.get("soil_vwc", 0.72)), 3),
            "is_probe_idle": False,
            "history_key": last_valid_reading.get("history_key", ""),
        }

    return {
        "live": live_packet,
        "last_valid": last_valid_packet,
        "smart_garden": sg,
        "source": "firebase_rtdb",
    }


PPM_TO_KG_HA = 2.24
HA_TO_ACRE = 2.471

AGRI_COLLEGE_TIERS = {
    "n": [
        (140.0, 0.50, 1, "< 140 kg/Ha", "Increase by 50%", "50% बढ़ाएँ"),
        (280.0, 0.25, 2, "141–280 kg/Ha", "Increase by 25%", "25% बढ़ाएँ"),
        (420.0, 0.00, 3, "281–420 kg/Ha", "No Change", "कोई बदलाव नहीं"),
        (460.0, -0.10, 4, "421–460 kg/Ha", "Decrease by 10%", "10% कम करें"),
        (700.0, -0.25, 5, "461–700 kg/Ha", "Decrease by 25%", "25% कम करें"),
        (float("inf"), -0.50, 6, "> 700 kg/Ha", "Decrease by 50%", "50% कम करें"),
    ],
    "p": [
        (15.0, 0.50, 1, "< 15 kg/Ha", "Increase by 50%", "50% बढ़ाएँ"),
        (30.0, 0.25, 2, "16–30 kg/Ha", "Increase by 25%", "25% बढ़ाएँ"),
        (50.0, 0.00, 3, "31–50 kg/Ha", "No Change", "कोई बदलाव नहीं"),
        (65.0, -0.10, 4, "51–65 kg/Ha", "Decrease by 10%", "10% कम करें"),
        (80.0, -0.25, 5, "66–80 kg/Ha", "Decrease by 25%", "25% कम करें"),
        (float("inf"), -0.50, 6, "> 80 kg/Ha", "Decrease by 50%", "50% कम करें"),
    ],
    "k": [
        (120.0, 0.50, 1, "< 120 kg/Ha", "Increase by 50%", "50% बढ़ाएँ"),
        (180.0, 0.25, 2, "121–180 kg/Ha", "Increase by 25%", "25% बढ़ाएँ"),
        (240.0, 0.00, 3, "181–240 kg/Ha", "No Change", "कोई बदलाव नहीं"),
        (300.0, -0.10, 4, "241–300 kg/Ha", "Decrease by 10%", "10% कम करें"),
        (360.0, -0.25, 5, "301–360 kg/Ha", "Decrease by 25%", "25% कम करें"),
        (float("inf"), -0.50, 6, "> 360 kg/Ha", "Decrease by 50%", "50% कम करें"),
    ],
}


def extract_npk_units(soil: Dict[str, Any]) -> Dict[str, float]:
    """Normalize N, P, K into both ppm and kg/Ha (1 ppm = 2.24 kg/Ha in top 15cm)."""
    unit = (soil.get("nutrient_unit") or "ppm").lower()
    raw_n = float(soil.get("nitrogen_ppm", 0) or 0)
    raw_p = float(soil.get("phosphorus_ppm", 0) or 0)
    raw_k = float(soil.get("potassium_ppm", 0) or 0)

    if unit == "kg_ha":
        n_kg_ha, p_kg_ha, k_kg_ha = raw_n, raw_p, raw_k
        n_ppm = round(raw_n / PPM_TO_KG_HA, 2)
        p_ppm = round(raw_p / PPM_TO_KG_HA, 2)
        k_ppm = round(raw_k / PPM_TO_KG_HA, 2)
    else:
        n_ppm, p_ppm, k_ppm = raw_n, raw_p, raw_k
        n_kg_ha = round(raw_n * PPM_TO_KG_HA, 1)
        p_kg_ha = round(raw_p * PPM_TO_KG_HA, 1)
        k_kg_ha = round(raw_k * PPM_TO_KG_HA, 1)

    return {
        "n_ppm": n_ppm,
        "p_ppm": p_ppm,
        "k_ppm": k_ppm,
        "n_kg_ha": n_kg_ha,
        "p_kg_ha": p_kg_ha,
        "k_kg_ha": k_kg_ha,
    }


def get_agri_college_adjustment(val_kg_ha: float, nutrient: str) -> Dict[str, Any]:
    for upper, pct, sr_no, range_lbl, lbl_en, lbl_hi in AGRI_COLLEGE_TIERS[nutrient]:
        if val_kg_ha <= upper:
            return {
                "sr_no": sr_no,
                "factor": 1.0 + pct,
                "pct_change": int(round(pct * 100)),
                "range_label": range_lbl,
                "label_en": lbl_en,
                "label_hi": lbl_hi,
            }
    return {
        "sr_no": 6,
        "factor": 0.50,
        "pct_change": -50,
        "range_label": "> max",
        "label_en": "Decrease by 50%",
        "label_hi": "50% कम करें",
    }


def _classify_param(val: float, low: float, high: float) -> str:
    if val < low:
        return "low"
    if val > high:
        return "high"
    return "optimal"


def analyze_soil_profile(soil: Dict[str, Any]) -> Dict[str, Any]:
    """Compute detailed soil health report, score, and diagnostics in EN + HI."""
    npk = extract_npk_units(soil)
    n, p, k = npk["n_ppm"], npk["p_ppm"], npk["k_ppm"]
    n_ha, p_ha, k_ha = npk["n_kg_ha"], npk["p_kg_ha"], npk["k_kg_ha"]
    ph = float(soil.get("ph", 6.5) or 6.5)
    moisture = float(soil.get("moisture_percent", 0) or 0)
    ec = float(soil.get("soil_ec_dS_per_m", 0) or 0)
    tds = float(soil.get("tds_ppm", 0) or 0)
    temp = float(soil.get("temperature_C", 25) or 25)
    compaction = float(soil.get("compaction_index", 0) or 0)

    statuses = {
        "nitrogen": _classify_param(n_ha, 281, 460),
        "phosphorus": _classify_param(p_ha, 31, 65),
        "potassium": _classify_param(k_ha, 181, 300),
        "ph": _classify_param(ph, 5.8, 7.5),
        "moisture": _classify_param(moisture, 35, 78),
        "ec": "high" if ec > 2.0 else ("low" if ec < 0.2 else "optimal"),
    }

    # Score out of 100
    score = 100
    penalties = {"low": 14, "high": 10, "optimal": 0}
    for key in ["nitrogen", "phosphorus", "potassium", "ph", "moisture"]:
        score -= penalties[statuses[key]]
    if statuses["ec"] == "high":
        score -= 12
    if compaction > 70:
        score -= 8
    score = max(15, min(100, score))

    if score >= 80:
        grade_en, grade_hi = "Excellent Fertility", "उत्तम उपजाऊ मिट्टी"
        badge = "optimal"
    elif score >= 60:
        grade_en, grade_hi = "Moderate (Needs Minor Care)", "मध्यम (थोड़े सुधार की जरूरत)"
        badge = "moderate"
    else:
        grade_en, grade_hi = "Needs Attention", "सुधार आवश्यक"
        badge = "critical"

    insights_en = []
    insights_hi = []

    if statuses["ph"] == "low":
        insights_en.append(f"Soil is acidic (pH {ph}). Apply agricultural lime to bring pH near 6.5.")
        insights_hi.append(f"मिट्टी अम्लीय है (pH {ph})। pH को 6.5 के पास लाने के लिए कृषि चूना मिलाएँ।")
    elif statuses["ph"] == "high":
        insights_en.append(f"Soil is alkaline (pH {ph}). Apply gypsum and organic compost.")
        insights_hi.append(f"मिट्टी क्षारीय है (pH {ph})। जिप्सम और गोबर/कम्पोस्ट खाद का उपयोग करें।")
    else:
        insights_en.append(f"Soil pH ({ph}) is ideal for nutrient absorption.")
        insights_hi.append(f"मिट्टी का pH ({ph}) पोषक तत्वों के अवशोषण के लिए बिल्कुल सही है।")

    if statuses["nitrogen"] == "low":
        insights_en.append("Nitrogen is low — leaves may turn pale yellow. Plan Urea or Vermicompost.")
        insights_hi.append("नाइट्रोजन कम है — पत्तियाँ पीली पड़ सकती हैं। यूरिया या वर्मीकम्पोस्ट डालें।")
    if statuses["phosphorus"] == "low":
        insights_en.append("Phosphorus is low — root growth & flowering need DAP / Bone Meal support.")
        insights_hi.append("फास्फोरस कम है — जड़ और फूल विकास के लिए DAP या बोन मील दें।")
    if statuses["potassium"] == "low":
        insights_en.append("Potassium is low — crop immunity and grain/boll quality need MOP / Potash.")
        insights_hi.append("पोटाश कम है — फसल की रोग प्रतिरोधक क्षमता के लिए MOP पोटाश डालें।")
    if statuses["moisture"] == "low":
        insights_en.append("Soil moisture is low — irrigate before sowing or applying dry fertilizers.")
        insights_hi.append("मिट्टी में नमी कम है — बुवाई या खाद डालने से पहले हल्की सिंचाई करें।")
    elif statuses["moisture"] == "high":
        insights_en.append("High soil moisture detected — ensure drainage to prevent root rot.")
        insights_hi.append("मिट्टी में नमी अधिक है — जड़ सड़न से बचने के लिए जल निकासी ठीक रखें।")
    if statuses["ec"] == "high":
        insights_en.append(f"Elevated salinity (EC {ec} dS/m) — flush with clean water and avoid excess chemical salts.")
        insights_hi.append(f"मिट्टी में लवणता अधिक है (EC {ec} dS/m) — साफ पानी से सिंचाई करें और रासायनिक खाद कम रखें।")

    return {
        "score": score,
        "badge": badge,
        "grade_en": grade_en,
        "grade_hi": grade_hi,
        "statuses": statuses,
        "insights_en": insights_en,
        "insights_hi": insights_hi,
        "metrics": {
            "nitrogen_ppm": n,
            "phosphorus_ppm": p,
            "potassium_ppm": k,
            "nitrogen_kg_ha": n_ha,
            "phosphorus_kg_ha": p_ha,
            "potassium_kg_ha": k_ha,
            "ph": ph,
            "moisture_percent": moisture,
            "soil_ec_dS_per_m": ec,
            "tds_ppm": tds,
            "temperature_C": temp,
            "compaction_index": compaction,
            "available_water_mm": float(soil.get("available_water_mm", 0) or 0),
            "infiltration_mm_per_hr": float(soil.get("infiltration_mm_per_hr", 0) or 0),
            "soil_type_id": int(soil.get("soil_type_id", 1) or 1),
            "soil_type_en": soil.get("soil_type_en", SOIL_TYPES.get(int(soil.get("soil_type_id", 1) or 1), SOIL_TYPES[1])["en"]),
            "soil_type_hi": soil.get("soil_type_hi", SOIL_TYPES.get(int(soil.get("soil_type_id", 1) or 1), SOIL_TYPES[1])["hi"]),
        },
    }


def _range_score(val: float, low: float, high: float, margin: float) -> float:
    if low <= val <= high:
        return 1.0
    dist = (low - val) if val < low else (val - high)
    return max(0.0, 1.0 - (dist / max(margin, 1e-6)))


def recommend_crops(soil: Dict[str, Any], top_n: int = 6) -> List[Dict[str, Any]]:
    """Score and rank crops supported by the given soil & weather parameters."""
    npk = extract_npk_units(soil)
    n = npk["n_ppm"]
    p = npk["p_ppm"]
    k = npk["k_ppm"]
    ph = float(soil.get("ph", 6.5) or 6.5)
    moisture = float(soil.get("moisture_percent", 55) or 0)
    temp = float(soil.get("temperature_C", 27) or 27)
    soil_type_id = int(soil.get("soil_type_id", 1) or 1)

    ranked = []
    for crop in CROP_PROFILES:
        ph_s = _range_score(ph, crop["ph"][0], crop["ph"][1], 1.8)
        n_s = _range_score(n, crop["n"][0], crop["n"][1], 110)
        p_s = _range_score(p, crop["p"][0], crop["p"][1], 45)
        k_s = _range_score(k, crop["k"][0], crop["k"][1], 110)
        m_s = _range_score(moisture, crop["moisture"][0], crop["moisture"][1], 35)
        t_s = _range_score(temp, crop["temp"][0], crop["temp"][1], 12)
        st_s = 1.0 if soil_type_id in crop["soil_types"] else 0.55

        total = (ph_s * 0.24 + n_s * 0.16 + p_s * 0.13 + k_s * 0.13 + m_s * 0.14 + t_s * 0.12 + st_s * 0.08)
        match_pct = round(total * 100)

        reasons_en = []
        reasons_hi = []
        if ph_s >= 0.85:
            reasons_en.append(f"pH {ph} fits ideal range ({crop['ph'][0]}–{crop['ph'][1]})")
            reasons_hi.append(f"pH {ph} आदर्श सीमा ({crop['ph'][0]}–{crop['ph'][1]}) में है")
        if n_s >= 0.8 and p_s >= 0.8 and k_s >= 0.8:
            reasons_en.append("Strong NPK nutrient match")
            reasons_hi.append("NPK पोषक तत्व फसल के अनुकूल हैं")
        elif n_s < 0.6:
            reasons_en.append("Needs extra Nitrogen boost")
            reasons_hi.append("अतिरिक्त नाइट्रोजन की आवश्यकता होगी")
        if m_s >= 0.8:
            reasons_en.append("Soil moisture supports healthy germination")
            reasons_hi.append("मिट्टी की नमी अंकुरण के लिए उपयुक्त है")
        elif moisture < crop["moisture"][0]:
            reasons_en.append("Requires supplemental irrigation")
            reasons_hi.append("अतिरिक्त सिंचाई की आवश्यकता होगी")
        if t_s >= 0.8:
            reasons_en.append(f"Temperature ({temp}°C) is favorable")
            reasons_hi.append(f"तापमान ({temp}°C) अनुकूल है")

        ranked.append({
            "id": crop["id"],
            "name_en": crop["name_en"],
            "name_hi": crop["name_hi"],
            "match_percent": match_pct,
            "season_en": crop["season_en"],
            "season_hi": crop["season_hi"],
            "water_en": crop["water_en"],
            "water_hi": crop["water_hi"],
            "desc_en": crop["desc_en"],
            "desc_hi": crop["desc_hi"],
            "reasons_en": reasons_en or [crop["desc_en"]],
            "reasons_hi": reasons_hi or [crop["desc_hi"]],
        })

    ranked.sort(key=lambda x: x["match_percent"], reverse=True)
    return ranked[:top_n]


def recommend_fertilizers(soil: Dict[str, Any], crop_id: str = "cotton") -> Dict[str, Any]:
    """
    Calculate updated NPK fertilizer dose using the Agriculture College 6-tier
    soil nutrient availability adjustment table (kg/Ha), and convert to Urea/DAP/MOP
    in both kg/Ha and kg/Acre.
    """
    crop = next((c for c in CROP_PROFILES if c["id"] == crop_id), CROP_PROFILES[0])

    npk = extract_npk_units(soil)
    n_ha, p_ha, k_ha = npk["n_kg_ha"], npk["p_kg_ha"], npk["k_kg_ha"]
    ph = float(soil.get("ph", 6.5) or 6.5)
    ec = float(soil.get("soil_ec_dS_per_m", 0.5) or 0.5)

    base_n, base_p, base_k = crop.get("rdf_kg_ha", (100, 50, 50))

    adj_n = get_agri_college_adjustment(n_ha, "n")
    adj_p = get_agri_college_adjustment(p_ha, "p")
    adj_k = get_agri_college_adjustment(k_ha, "k")

    # Updated Nutrient Dose (kg/Ha) = Base Crop RDF * Tier Factor
    upd_n_ha = round(base_n * adj_n["factor"], 1)
    upd_p_ha = round(base_p * adj_p["factor"], 1)
    upd_k_ha = round(base_k * adj_k["factor"], 1)

    # Convert updated nutrient requirement (kg/Ha) to commercial fertilizer products:
    # DAP = 18% N, 46% P2O5 | Urea = 46% N | MOP = 60% K2O
    dap_kg_ha = round(upd_p_ha / 0.46, 1) if upd_p_ha > 0 else 0.0
    n_from_dap_ha = dap_kg_ha * 0.18
    urea_kg_ha = round(max(0.0, upd_n_ha - n_from_dap_ha) / 0.46, 1) if upd_n_ha > 0 else 0.0
    mop_kg_ha = round(upd_k_ha / 0.60, 1) if upd_k_ha > 0 else 0.0

    # Per-Acre equivalents (1 Ha = 2.471 Acres)
    dap_kg_acre = round(dap_kg_ha / HA_TO_ACRE, 1)
    urea_kg_acre = round(urea_kg_ha / HA_TO_ACRE, 1)
    mop_kg_acre = round(mop_kg_ha / HA_TO_ACRE, 1)

    chemical_plan_en = [
        f"DAP (18-46-0): {dap_kg_ha} kg/Ha ({dap_kg_acre} kg/Acre) as basal dose at sowing (supplies {upd_p_ha} kg/Ha P + {round(n_from_dap_ha, 1)} kg/Ha N).",
        f"Urea (46% N): {urea_kg_ha} kg/Ha ({urea_kg_acre} kg/Acre) total — split into {round(urea_kg_acre / 2, 1)} kg/Acre at 25 days & {round(urea_kg_acre / 2, 1)} kg/Acre at 50 days.",
        f"MOP (60% K₂O): {mop_kg_ha} kg/Ha ({mop_kg_acre} kg/Acre) during basal / flowering stage (supplies {upd_k_ha} kg/Ha K).",
    ]
    chemical_plan_hi = [
        f"DAP (18-46-0): बुवाई के समय {dap_kg_ha} किग्रा/हेक्टेयर ({dap_kg_acre} किग्रा/एकड़) आधार खाद के रूप में दें।",
        f"यूरिया (46% N): कुल {urea_kg_ha} किग्रा/हेक्टेयर ({urea_kg_acre} किग्रा/एकड़) — आधी ({round(urea_kg_acre / 2, 1)} किग्रा/एकड़) 25 दिन पर और आधी 50 दिन पर दें।",
        f"MOP पोटाश (60% K₂O): {mop_kg_ha} किग्रा/हेक्टेयर ({mop_kg_acre} किग्रा/एकड़) बुवाई या फूल आते समय दें।",
    ]

    # pH & Salinity Amendments
    amendment_en = []
    amendment_hi = []
    if ph < 5.8:
        amendment_en.append("Agricultural Lime (CaCO3): 150–250 kg/acre mixed into soil 2 weeks before sowing to raise pH.")
        amendment_hi.append("कृषि चूना (Lime): अम्लीय pH सुधारने के लिए बुवाई से 2 सप्ताह पहले 150–250 किग्रा/एकड़ मिलाएँ।")
    elif ph > 7.8:
        amendment_en.append("Gypsum (Calcium Sulfate): 200 kg/acre + Green Manure to lower alkalinity.")
        amendment_hi.append("जिप्सम: क्षारीय मिट्टी सुधारने के लिए 200 किग्रा/एकड़ + हरी खाद का प्रयोग करें।")
    else:
        amendment_en.append("No pH amendment needed — soil pH is in optimal zone.")
        amendment_hi.append("pH सुधार की आवश्यकता नहीं — मिट्टी का pH संतुलित है।")

    if ec > 2.0:
        amendment_en.append("High Salinity Warning (EC > 2.0): Split doses into smaller applications and flush with clean irrigation.")
        amendment_hi.append("लवणता चेतावनी (EC > 2.0): खाद को छोटी किस्तों में दें और साफ पानी से सिंचाई करें।")

    organic_plan_en = [
        "Well-decomposed Vermicompost or FYM: 1.5–2 Tons/acre before field preparation.",
        "Neem Cake (Neem Khali): 100 kg/acre to prevent soil pests & slow-release Nitrogen.",
        "Bio-fertilizers: Azotobacter / PSB (Phosphate Solubilizing Bacteria) + Potash Mobilizer (2 kg/acre with compost).",
    ]
    organic_plan_hi = [
        "सड़ी हुई गोबर की खाद या वर्मीकम्पोस्ट: खेत की तैयारी में 1.5–2 टन/एकड़ मिलाएँ।",
        "नीम खली: मिट्टी के कीटों से बचाव व धीमे नाइट्रोजन के लिए 100 किग्रा/एकड़ डालें।",
        "जीवाणु खाद (Bio-fertilizer): एज़ोटोबैक्टर + PSB + पोटाश मोबिलाइज़र (2 किग्रा/एकड़ कम्पोस्ट के साथ)।",
    ]

    schedule_en = [
        f"Day 0 (Basal): Apply {dap_kg_acre} kg/Acre DAP + {round(mop_kg_acre * 0.5, 1)} kg/Acre MOP + Vermicompost into moist soil.",
        f"Day 25–30 (Vegetative): Apply {round(urea_kg_acre * 0.5, 1)} kg/Acre Urea after light irrigation.",
        f"Day 45–55 (Flowering): Apply remaining {round(urea_kg_acre * 0.5, 1)} kg/Acre Urea + {round(mop_kg_acre * 0.5, 1)} kg/Acre MOP.",
    ]
    schedule_hi = [
        f"दिन 0 (बुवाई के समय): {dap_kg_acre} किग्रा/एकड़ DAP + {round(mop_kg_acre * 0.5, 1)} किग्रा/एकड़ पोटाश + वर्मीकम्पोस्ट मिलाएँ।",
        f"दिन 25–30 (वानस्पतिक अवस्था): हल्की सिंचाई के बाद {round(urea_kg_acre * 0.5, 1)} किग्रा/एकड़ यूरिया डालें।",
        f"दिन 45–55 (फूल/फल अवस्था): शेष {round(urea_kg_acre * 0.5, 1)} किग्रा/एकड़ यूरिया + {round(mop_kg_acre * 0.5, 1)} किग्रा/एकड़ पोटाश दें।",
    ]

    return {
        "crop_id": crop["id"],
        "crop_name_en": crop["name_en"],
        "crop_name_hi": crop["name_hi"],
        "available_kg_ha": {
            "nitrogen": n_ha,
            "phosphorus": p_ha,
            "potassium": k_ha,
        },
        "base_rdf_kg_ha": {
            "nitrogen": base_n,
            "phosphorus": base_p,
            "potassium": base_k,
        },
        "adjustments": {
            "nitrogen": adj_n,
            "phosphorus": adj_p,
            "potassium": adj_k,
        },
        "updated_dose_kg_ha": {
            "nitrogen": upd_n_ha,
            "phosphorus": upd_p_ha,
            "potassium": upd_k_ha,
        },
        "dosages_kg_per_ha": {
            "urea": urea_kg_ha,
            "dap": dap_kg_ha,
            "mop": mop_kg_ha,
        },
        "dosages_kg_per_acre": {
            "urea": urea_kg_acre,
            "dap": dap_kg_acre,
            "mop": mop_kg_acre,
        },
        "chemical_plan_en": chemical_plan_en,
        "chemical_plan_hi": chemical_plan_hi,
        "organic_plan_en": organic_plan_en,
        "organic_plan_hi": organic_plan_hi,
        "amendment_en": amendment_en,
        "amendment_hi": amendment_hi,
        "schedule_en": schedule_en,
        "schedule_hi": schedule_hi,
    }
