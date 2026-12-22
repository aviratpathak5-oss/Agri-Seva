import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_USE_LEGACY_KERAS'] = '1'
os.environ['OMP_NUM_THREADS'] = '2'
os.environ['TF_NUM_INTRAOP_THREADS'] = '2'
os.environ['TF_NUM_INTEROP_THREADS'] = '1'

from flask import Flask, render_template, request, jsonify, Response, session, send_file
try:
    import cv2
    CV2_AVAILABLE = True
except Exception:
    cv2 = None+
    CV2_AVAILABLE = False
import numpy as np
from PIL import Image
import io
import base64
from datetime import datetime
import secrets
import requests
import urllib.request
import urllib.parse
import json
import threading
import time
import gc

from utils.disease_info import disease_database
from utils.disease_info_hi import localize_disease_info
from utils.soil_advisor import (
    fetch_hardware_soil_data,
    fetch_smart_garden_data,
    update_smart_garden_controls,
    analyze_soil_profile,
    recommend_crops,
    recommend_fertilizers,
    CROP_PROFILES,
    SOIL_TYPES,
)
from utils.gov_schemes import get_all_schemes
from utils.marketplace import list_marketplace, add_listing, increment_interest, delete_listing
from utils.chatbot_engine import generate_chat_response

# Optional Keras / TFLite model loaders (prioritize Keras model in models/)
keras_model = None
tflite_interpreter = None
tflite_input_details = None
tflite_output_details = None


def _load_keras_model(model_path):
    """Load a Teachable Machine Keras .h5 model across tf_keras, tf.keras, or keras 3."""
    try:
        import tf_keras
        return tf_keras.models.load_model(model_path, compile=False)
    except Exception as e_tfk:
        last_err = e_tfk

    for mod_name in ("tensorflow.keras", "keras"):
        try:
            if mod_name == "tensorflow.keras":
                import tensorflow as tf
                keras_mod = tf.keras
            else:
                import keras as keras_mod

            try:
                return keras_mod.models.load_model(model_path, compile=False)
            except Exception as e_load:
                # Teachable Machine .h5 exports include `groups=1` on DepthwiseConv2D,
                # which Keras 3 rejects unless stripped via a compatibility wrapper.
                if "groups" in str(e_load):
                    class CompatDepthwiseConv2D(keras_mod.layers.DepthwiseConv2D):
                        def __init__(self, **kwargs):
                            kwargs.pop("groups", None)
                            super().__init__(**kwargs)

                    return keras_mod.models.load_model(
                        model_path,
                        compile=False,
                        custom_objects={"DepthwiseConv2D": CompatDepthwiseConv2D},
                    )
                last_err = e_load
        except Exception as e_mod:
            last_err = e_mod

    raise last_err


keras_model_path = next(
    (p for p in ("models/keras_model.h5", "models/keras_Model.h5") if os.path.exists(p)),
    None,
)

if keras_model_path is not None:
    try:
        keras_model = _load_keras_model(keras_model_path)
        print(f"[Model] Loaded Keras model from {keras_model_path}")
    except Exception as e:
        print(f"[Model Notice] Keras model load failed ({e}); checking TFLite/OpenCV fallback.")

if keras_model is None and os.path.exists("models/model_unquant.tflite"):
    try:
        try:
            from tflite_runtime.interpreter import Interpreter as TFLiteInterpreter
        except Exception:
            import tensorflow as tf
            TFLiteInterpreter = tf.lite.Interpreter
        tflite_interpreter = TFLiteInterpreter(model_path="models/model_unquant.tflite")
        tflite_interpreter.allocate_tensors()
        tflite_input_details = tflite_interpreter.get_input_details()
        tflite_output_details = tflite_interpreter.get_output_details()
        print("[Model] Loaded TFLite model from models/model_unquant.tflite")
    except Exception as e:
        print(f"[Model Notice] TFLite runtime unavailable ({e}); using OpenCV heuristic fallback.")

# Optional: gTTS for server-side Hindi/English audio fallback
try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except Exception:
    GTTS_AVAILABLE = False

# Optional: Raspberry Pi Camera support
try:
    from picamera2 import Picamera2
    PICAMERA_AVAILABLE = True
except Exception:
    PICAMERA_AVAILABLE = False

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 8 * 1024 * 1024
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

camera = None
picam = None
camera_lock = threading.Lock()

env_stats = {
    'temperature': '27.6°C',
    'humidity': '30%',
    'soil_moisture': '49%',
    'soil_status': 'Optimal',
    'last_update': 'N/A',
}

FIREBASE_URL = "https://project-2625a-default-rtdb.firebaseio.com/smart_agri_container.json"


def update_firebase_stats():
    global env_stats
    while True:
        try:
            response = requests.get(FIREBASE_URL, timeout=8)
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, dict):
                    sensors = data.get('sensors') or {}
                    device = data.get('device') or {}
                    s1 = sensors.get('soil1_status', 'N/A')
                    s2 = sensors.get('soil2_status', 'N/A')
                    env_stats['temperature'] = f"{sensors.get('temperature', '--')}°C"
                    env_stats['humidity'] = f"{sensors.get('humidity', '--')}%"
                    env_stats['soil_moisture'] = f"S1:{s1} / S2:{s2}"
                    env_stats['soil_status'] = s1 if s1 == s2 else f"{s1}/{s2}"
                    env_stats['last_update'] = device.get('status', 'online')
        except Exception as e:
            print(f"[Firebase Warning] {e}")
        gc.collect()
        time.sleep(15)


firebase_thread = threading.Thread(target=update_firebase_stats, daemon=True)
firebase_thread.start()

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('models', exist_ok=True)
os.makedirs('utils', exist_ok=True)
os.makedirs('data', exist_ok=True)

# Load labels from models/labels.txt
if os.path.exists("models/labels.txt"):
    with open("models/labels.txt", "r", encoding="utf-8") as f:
        class_names = [line.strip() for line in f.readlines() if line.strip()]
else:
    class_names = [
        '0 Cotton Healthy', '1 Cotton Reddening', '2 Cotton Variegation',
        '3 Tomato Healthy', '4 Tomato Septoria Spot', '5 Tomato Verticulium Wilt',
    ]

CLASSES = [name.split(' ', 1)[-1] if ' ' in name else name for name in class_names]


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


def cleanup_old_uploads(max_files=50):
    try:
        folder = app.config['UPLOAD_FOLDER']
        files = [os.path.join(folder, f) for f in os.listdir(folder)
                 if os.path.isfile(os.path.join(folder, f))]
        if len(files) <= max_files:
            return
        files.sort(key=os.path.getmtime)
        for f in files[:len(files) - max_files]:
            try:
                os.remove(f)
            except Exception:
                pass
    except Exception as e:
        print(f"[Cleanup] {e}")


def preprocess_teachable_image(image):
    if isinstance(image, np.ndarray):
        pil_img = Image.fromarray(image).convert('RGB')
    else:
        pil_img = image.convert('RGB')
    pil_img = pil_img.resize((224, 224))
    arr = np.asarray(pil_img, dtype=np.float32)
    arr = (arr / 127.5) - 1.0
    arr = np.expand_dims(arr, axis=0)
    return arr


def _set_class_score(scores: np.ndarray, class_label: str, value: float):
    target = class_label.lower()
    for i, name in enumerate(CLASSES):
        if name.lower() == target and i < len(scores):
            scores[i] = value
            return


def _heuristic_leaf_prediction(image_array: np.ndarray):
    """Deterministic HSV color/lesion heuristic across active leaf classes when Keras/TFLite isn't installed."""
    img_uint8 = np.clip(((image_array[0] + 1.0) * 127.5), 0, 255).astype(np.uint8)
    hsv = np.array(Image.fromarray(img_uint8, mode='RGB').convert('HSV'))
    # Pillow HSV: H in 0..255 (180 deg mapped to 255 -> green ~ 50..120, yellow ~ 25..50, red < 25 or > 225)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

    green_ratio = float(np.mean((h >= 50) & (h <= 120) & (s >= 35)))
    yellow_ratio = float(np.mean((h >= 25) & (h < 50) & (s >= 45)))
    red_brown_ratio = float(np.mean(((h < 25) | (h > 225)) & (s >= 45)))
    spot_ratio = float(np.mean((v < 70) & (s > 30)))

    scores = np.ones(len(CLASSES), dtype=np.float32) * 0.04
    if green_ratio > 0.35 and yellow_ratio < 0.12 and red_brown_ratio < 0.10:
        _set_class_score(scores, 'Cotton Healthy', 0.68)
        _set_class_score(scores, 'Tomato Healthy', 0.22)
    elif red_brown_ratio > 0.16:
        _set_class_score(scores, 'Cotton Reddening', 0.56)
        _set_class_score(scores, 'Cotton Bacterial Blight', 0.20)
    elif yellow_ratio > 0.15 and spot_ratio > 0.08:
        _set_class_score(scores, 'Tomato Septoria Spot', 0.52)
        _set_class_score(scores, 'Tomato Verticulium Wilt', 0.22)
    elif yellow_ratio > 0.14:
        _set_class_score(scores, 'Cotton Variegation', 0.48)
        _set_class_score(scores, 'Cotton Hopper Jassids', 0.22)
    else:
        _set_class_score(scores, 'Tomato Verticulium Wilt', 0.38)
        _set_class_score(scores, 'Cotton Variegation', 0.24)

    predictions = scores / np.sum(scores)
    index = int(np.argmax(predictions))
    confidence = float(predictions[index])
    return index, confidence, predictions


def predict_with_teachable_model(image_array):
    if keras_model is not None:
        predictions = np.asarray(keras_model.predict(image_array, verbose=0)[0], dtype=np.float32)
        index = int(np.argmax(predictions))
        confidence = float(predictions[index])
        return index, confidence, predictions

    if tflite_interpreter is not None:
        input_dtype = tflite_input_details[0]['dtype']
        inp = image_array.astype(input_dtype)
        tflite_interpreter.set_tensor(tflite_input_details[0]['index'], inp)
        tflite_interpreter.invoke()
        predictions = tflite_interpreter.get_tensor(tflite_output_details[0]['index'])[0]
        predictions = predictions.astype(np.float32)
        if np.sum(predictions) > 0:
            predictions = predictions / np.sum(predictions)
        index = int(np.argmax(predictions))
        confidence = float(predictions[index])
        return index, confidence, predictions

    return _heuristic_leaf_prediction(image_array)


def _record_history(disease_name: str, confidence: float, filename: str):
    if 'history' not in session:
        session['history'] = []
    session['history'].append({
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'disease': disease_name,
        'confidence': f"{confidence * 100:.1f}%",
        'image': filename,
    })
    if len(session['history']) > 12:
        session['history'] = session['history'][-12:]
    session.modified = True


def _build_disease_response(class_idx: int, confidence: float, all_probabilities, filename: str, lang: str = 'en'):
    disease_name = CLASSES[class_idx] if class_idx < len(CLASSES) else 'Unknown'
    info_en = disease_database.get(disease_name.lower(), disease_database['default'])
    localized = localize_disease_info(disease_name, info_en, lang)
    probabilities_dict = {name: float(all_probabilities[i]) for i, name in enumerate(CLASSES) if i < len(all_probabilities)}

    is_healthy = 'healthy' in disease_name.lower()
    _record_history(disease_name, confidence, filename)

    return {
        'success': True,
        'class_idx': int(class_idx),
        'disease_name': disease_name,
        'display_name': localized['display_name'],
        'confidence': float(confidence),
        'probabilities': probabilities_dict,
        'image_url': f'/static/uploads/{filename}',
        'health_status': 'healthy' if is_healthy else 'unhealthy',
        'description': localized['description'],
        'supplements': localized['supplements'],
        'precautions': localized['precautions'],
        'treatment_steps': localized['treatment_steps'],
        'organic_remedies': localized['organic_remedies'],
        'chemical_control': localized['chemical_control'],
        'prevention_tips': localized['prevention_tips'],
        'lang': lang,
    }


# ---------------------------------------------------------------------------
# Camera helpers (Raspberry Pi 5 / USB Webcam)
# ---------------------------------------------------------------------------
def get_picamera():
    global picam
    if picam is not None:
        return picam
    if not PICAMERA_AVAILABLE:
        return None
    try:
        picam = Picamera2()
        config = picam.create_preview_configuration(
            main={"size": (CAMERA_WIDTH, CAMERA_HEIGHT), "format": "RGB888"}
        )
        picam.configure(config)
        picam.start()
        time.sleep(1.5)
        return picam
    except Exception as e:
        print(f"[Camera] Picamera2 init failed: {e}")
        picam = None
        return None


def get_usb_camera():
    global camera
    if not CV2_AVAILABLE:
        return None
    if camera is not None and camera.isOpened():
        return camera
    try:
        camera = cv2.VideoCapture(0)
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
        camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        if not camera.isOpened():
            camera = None
            return None
        return camera
    except Exception:
        camera = None
        return None


def read_camera_frame():
    p = get_picamera()
    if p is not None:
        try:
            frame = p.capture_array()
            if CV2_AVAILABLE:
                frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            return True, frame
        except Exception:
            pass
    c = get_usb_camera()
    if c is not None:
        with camera_lock:
            ok, frame = c.read()
        if ok:
            return True, frame
    return False, None


def release_cameras():
    global camera, picam
    try:
        if camera is not None:
            camera.release()
            camera = None
    except Exception:
        pass
    try:
        if picam is not None:
            picam.stop()
            picam.close()
            picam = None
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Page Routes
# ---------------------------------------------------------------------------
@app.route('/')
def index():
    lang = session.get('lang', 'en')
    return render_template('index.html', active='home', lang=lang, crops=CROP_PROFILES, soil_types=SOIL_TYPES)


@app.route('/about')
def about():
    return render_template('about.html', active='about', lang=session.get('lang', 'en'))


@app.route('/treatment')
def treatment():
    return render_template('treatment.html', active='treatment', lang=session.get('lang', 'en'))


@app.route('/contact')
def contact():
    return render_template('contact.html', active='contact', lang=session.get('lang', 'en'))


@app.route('/api/set_language', methods=['POST'])
def set_language():
    data = request.get_json(silent=True) or {}
    lang = data.get('lang', 'en')
    if lang not in ('en', 'hi'):
        lang = 'en'
    session['lang'] = lang
    return jsonify({'success': True, 'lang': lang})


# ---------------------------------------------------------------------------
# Leaf Disease Camera & Upload Routes
# ---------------------------------------------------------------------------
@app.route('/webcam_feed')
def webcam_feed():
    def generate():
        while True:
            ok, frame = read_camera_frame()
            if not ok or frame is None or not CV2_AVAILABLE:
                time.sleep(0.25)
                continue
            cv2.putText(frame, "PlantGuard AI", (10, 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            ret, jpg = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 70])
            if not ret:
                continue
            yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + jpg.tobytes() + b'\r\n')
            time.sleep(0.05)
    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/capture_webcam')
def capture_webcam():
    lang = request.args.get('lang') or session.get('lang', 'en')
    ok, frame = read_camera_frame()
    if not ok or frame is None:
        return jsonify({'error': 'Hardware camera not detected. Please use Browser Camera mode.'}), 500
    try:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"cam_{timestamp}.jpg"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        if CV2_AVAILABLE:
            cv2.imwrite(filepath, frame, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        else:
            Image.fromarray(frame).save(filepath, quality=85)
            rgb_frame = frame
        processed_img = preprocess_teachable_image(rgb_frame)
        class_idx, confidence, all_probabilities = predict_with_teachable_model(processed_img)

        result = _build_disease_response(class_idx, confidence, all_probabilities, filename, lang)
        cleanup_old_uploads()
        gc.collect()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/analyze', methods=['POST'])
def analyze():
    lang = request.form.get('lang') or request.args.get('lang') or session.get('lang', 'en')
    if 'image' not in request.files:
        return jsonify({'error': 'No image uploaded'}), 400
    file = request.files['image']
    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({'error': 'Please upload a valid image (PNG, JPG, JPEG)'}), 400
    try:
        img = Image.open(io.BytesIO(file.read())).convert('RGB')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"leaf_{timestamp}.jpg"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        img.save(filepath, quality=85, optimize=True)

        processed_img = preprocess_teachable_image(np.array(img))
        class_idx, confidence, all_probabilities = predict_with_teachable_model(processed_img)

        result = _build_disease_response(class_idx, confidence, all_probabilities, filename, lang)
        cleanup_old_uploads()
        gc.collect()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/analyze_base64', methods=['POST'])
def analyze_base64():
    data = request.get_json(silent=True) or {}
    lang = data.get('lang') or session.get('lang', 'en')
    if 'image' not in data:
        return jsonify({'error': 'No image data provided'}), 400
    try:
        raw = data['image'].split(',')[1] if ',' in data['image'] else data['image']
        img = Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGB')

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"cam_{timestamp}.jpg"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        img.save(filepath, quality=85, optimize=True)

        processed_img = preprocess_teachable_image(np.array(img))
        class_idx, confidence, all_probabilities = predict_with_teachable_model(processed_img)

        result = _build_disease_response(class_idx, confidence, all_probabilities, filename, lang)
        cleanup_old_uploads()
        gc.collect()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/get_history')
def get_history():
    return jsonify({'history': session.get('history', [])})


@app.route('/clear_history')
def clear_history():
    session['history'] = []
    return jsonify({'success': True})


# ---------------------------------------------------------------------------
# Hardware Sensor & Soil Analysis + Crop & Fertilizer APIs
# ---------------------------------------------------------------------------
def fetch_firebase_sensors():
    try:
        req = urllib.request.urlopen(FIREBASE_URL, timeout=4)
        if req.status == 200:
            data = json.loads(req.read().decode('utf-8'))
            if isinstance(data, dict):
                return data
    except Exception:
        pass
    return None


@app.route('/sensor_stats')
def sensor_stats():
    uploads_dir = app.config['UPLOAD_FOLDER']
    total_scans = len([f for f in os.listdir(uploads_dir) if os.path.isfile(os.path.join(uploads_dir, f))]) if os.path.exists(uploads_dir) else 0
    history = session.get('history', [])
    latest_disease = history[-1]['disease'] if history else 'No Scan Yet'
    sg = fetch_smart_garden_data()
    s = sg['sensors']
    s1_status = s.get('soil1_status', 'UNKNOWN')
    s2_status = s.get('soil2_status', 'UNKNOWN')
    temp_val = s.get('temperature')
    hum_val = s.get('humidity')

    return jsonify({
        'temperature': f"{temp_val}°C" if temp_val is not None else "--°C",
        'humidity': f"{hum_val}%" if hum_val is not None else "--%",
        'soil_moisture': f"S1: {s1_status} | S2: {s2_status}",
        'soil_status': s1_status if s1_status == s2_status else f"{s1_status}/{s2_status}",
        'soil_value': f"{round((s.get('soil1_percent', 0) + s.get('soil2_percent', 0)) / 2)}%",
        'device_status': sg['device'].get('status', 'offline'),
        'device_ip': sg['device'].get('ip', ''),
        'smart_garden': sg,
        'total_analysis': total_scans,
        'history_count': len(history),
        'latest_disease': latest_disease,
    })


@app.route('/api/smart_garden')
def api_smart_garden():
    sg = fetch_smart_garden_data()
    return jsonify({'success': True, **sg})


@app.route('/api/smart_garden/controls', methods=['POST'])
def api_smart_garden_controls():
    payload = request.get_json(silent=True) or {}
    updates = {}
    for key in ('led1', 'led2'):
        if key in payload:
            updates[key] = 1 if int(payload[key]) else 0
    if not updates:
        return jsonify({'success': False, 'error': 'Provide led1 and/or led2 (0 or 1)'}), 400
    controls = update_smart_garden_controls(updates)
    if controls is None:
        return jsonify({'success': False, 'error': 'Failed to update Firebase controls'}), 502
    return jsonify({'success': True, 'controls': controls})


@app.route('/api/soil_hardware')
def api_soil_hardware():
    hw = fetch_hardware_soil_data()
    return jsonify({'success': True, **hw})


@app.route('/api/soil_analysis', methods=['POST'])
def api_soil_analysis():
    payload = request.get_json(silent=True) or {}
    mode = payload.get('mode', 'live')
    target_crop = payload.get('target_crop', 'cotton')

    if mode == 'custom' and isinstance(payload.get('soil'), dict):
        soil_input = payload['soil']
        source_label = 'manual_override'
    else:
        hw = fetch_hardware_soil_data()
        if mode == 'last_valid' and hw.get('last_valid'):
            soil_input = hw['last_valid']
            source_label = 'hardware_last_valid'
        else:
            soil_input = hw['live']
            source_label = 'hardware_live'

    report = analyze_soil_profile(soil_input)
    crops = recommend_crops(soil_input, top_n=6)
    fertilizer = recommend_fertilizers(soil_input, crop_id=target_crop)

    return jsonify({
        'success': True,
        'source': source_label,
        'is_probe_idle': bool(soil_input.get('is_probe_idle', False)),
        'raw': soil_input,
        'report': report,
        'recommended_crops': crops,
        'fertilizer_plan': fertilizer,
    })


# ---------------------------------------------------------------------------
# Live Weather API (Open-Meteo, no API key required)
# ---------------------------------------------------------------------------
WMO_WEATHER_MAP = {
    0: ("Clear Sky", "साफ आसमान", "fa-sun"),
    1: ("Mainly Clear", "मुख्यतः साफ", "fa-sun"),
    2: ("Partly Cloudy", "हल्के बादल", "fa-cloud-sun"),
    3: ("Overcast", "घने बादल", "fa-cloud"),
    45: ("Foggy", "कोहरा", "fa-smog"),
    48: ("Dense Fog", "घना कोहरा", "fa-smog"),
    51: ("Light Drizzle", "हल्की फुहार", "fa-cloud-rain"),
    53: ("Moderate Drizzle", "मध्यम फुहार", "fa-cloud-rain"),
    61: ("Light Rain", "हल्की बारिश", "fa-cloud-showers-heavy"),
    63: ("Moderate Rain", "मध्यम बारिश", "fa-cloud-showers-heavy"),
    65: ("Heavy Rain", "तेज बारिश", "fa-cloud-showers-water"),
    80: ("Rain Showers", "बौछारें", "fa-cloud-rain"),
    95: ("Thunderstorm", "आंधी-तूफान", "fa-cloud-bolt"),
}


@app.route('/api/weather')
def api_weather():
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    city = (request.args.get('city') or '').strip()
    location_name = request.args.get('location') or ''

    try:
        if city:
            geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(city)}&count=1&language=en&format=json"
            geo_res = requests.get(geo_url, timeout=6).json()
            if geo_res.get('results'):
                r = geo_res['results'][0]
                lat = r['latitude']
                lon = r['longitude']
                location_name = f"{r['name']}, {r.get('admin1', r.get('country', ''))}".strip(', ')

        if lat is None or lon is None:
            try:
                ip_res = requests.get("http://ip-api.com/json/", timeout=4).json()
                if ip_res.get('status') == 'success':
                    lat = ip_res.get('lat', 28.6139)
                    lon = ip_res.get('lon', 77.2090)
                    location_name = f"{ip_res.get('city', 'New Delhi')}, {ip_res.get('regionName', 'India')}"
            except Exception:
                pass

        if lat is None or lon is None:
            lat, lon = 28.6139, 77.2090
            location_name = "New Delhi, India"

        if not location_name:
            try:
                rev_url = f"https://api.bigdatacloud.net/data/reverse-geocode-client?latitude={lat}&longitude={lon}&localityLanguage=en"
                rev = requests.get(rev_url, timeout=4).json()
                city_part = rev.get('city') or rev.get('locality') or rev.get('principalSubdivision') or 'Your Location'
                state_part = rev.get('principalSubdivision') or rev.get('countryName') or ''
                location_name = f"{city_part}, {state_part}".strip(', ') if state_part != city_part else city_part
            except Exception:
                location_name = f"{lat:.2f}°, {lon:.2f}°"

        meteo_url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
            "&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m"
            "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max"
            "&timezone=auto&forecast_days=4"
        )
        w = requests.get(meteo_url, timeout=8).json()
        cur = w.get('current', {})
        daily = w.get('daily', {})

        code = int(cur.get('weather_code', 1))
        cond_en, cond_hi, icon = WMO_WEATHER_MAP.get(code, ("Partly Cloudy", "हल्के बादल", "fa-cloud-sun"))
        wind = float(cur.get('wind_speed_10m', 0))
        rain = float(cur.get('precipitation', 0))
        rain_prob = daily.get('precipitation_probability_max', [0])[0] or 0

        if rain > 0.5 or rain_prob >= 60:
            adv_en = "Rain expected — avoid pesticide spraying & fertilizer top-dressing today."
            adv_hi = "बारिश की संभावना — आज कीटनाशक छिड़काव और खाद डालने से बचें।"
        elif wind > 18:
            adv_en = "High wind speed — avoid foliar spraying to prevent chemical drift."
            adv_hi = "तेज हवा चल रही है — दवा छिड़काव न करें वरना दवा उड़ जाएगी।"
        else:
            adv_en = "Good weather for spraying, irrigation & field inspection."
            adv_hi = "छिड़काव, सिंचाई और खेत निरीक्षण के लिए मौसम अनुकूल है।"

        forecast = []
        dates = daily.get('time', [])
        for i in range(min(3, len(dates))):
            d_code = int(daily.get('weather_code', [1]*4)[i])
            d_en, d_hi, d_icon = WMO_WEATHER_MAP.get(d_code, ("Clear", "साफ", "fa-sun"))
            forecast.append({
                'date': dates[i],
                'max': daily.get('temperature_2m_max', [0]*4)[i],
                'min': daily.get('temperature_2m_min', [0]*4)[i],
                'rain_prob': daily.get('precipitation_probability_max', [0]*4)[i] or 0,
                'condition_en': d_en,
                'condition_hi': d_hi,
                'icon': d_icon,
            })

        return jsonify({
            'success': True,
            'location': location_name,
            'lat': lat,
            'lon': lon,
            'temperature': round(float(cur.get('temperature_2m', 28)), 1),
            'feels_like': round(float(cur.get('apparent_temperature', 28)), 1),
            'humidity': int(cur.get('relative_humidity_2m', 50)),
            'wind_speed': round(wind, 1),
            'precipitation': round(rain, 1),
            'rain_prob': rain_prob,
            'condition_en': cond_en,
            'condition_hi': cond_hi,
            'icon': icon,
            'advisory_en': adv_en,
            'advisory_hi': adv_hi,
            'forecast': forecast,
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ---------------------------------------------------------------------------
# Farmer–Vendor Marketplace API
# ---------------------------------------------------------------------------
@app.route('/api/marketplace', methods=['GET', 'POST'])
def api_marketplace():
    if request.method == 'GET':
        role = request.args.get('role', 'all')
        q = request.args.get('q', '')
        return jsonify({'success': True, **list_marketplace(role=role, query=q)})

    payload = request.get_json(silent=True) or {}
    try:
        item = add_listing(payload)
        return jsonify({'success': True, 'listing': item}), 201
    except ValueError as ve:
        return jsonify({'success': False, 'error': str(ve)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/marketplace/<int:listing_id>/interest', methods=['POST'])
def api_marketplace_interest(listing_id):
    count = increment_interest(listing_id)
    return jsonify({'success': True, 'interest_count': count})


@app.route('/api/marketplace/<int:listing_id>', methods=['DELETE'])
def api_marketplace_delete(listing_id):
    ok = delete_listing(listing_id)
    return jsonify({'success': ok})


# ---------------------------------------------------------------------------
# Government Schemes API
# ---------------------------------------------------------------------------
@app.route('/api/schemes')
def api_schemes():
    cat = request.args.get('category', 'all')
    q = request.args.get('q', '')
    return jsonify({'success': True, 'schemes': get_all_schemes(category=cat, query=q)})


# ---------------------------------------------------------------------------
# AI Chatbot & TTS API
# ---------------------------------------------------------------------------
@app.route('/api/chat', methods=['POST'])
def api_chat():
    payload = request.get_json(silent=True) or {}
    message = payload.get('message', '')
    lang = payload.get('lang') or session.get('lang', 'en')
    context = payload.get('context') or {}

    if not context.get('soil'):
        hw = fetch_hardware_soil_data()
        context['soil'] = hw.get('last_valid') if hw['live'].get('is_probe_idle') and hw.get('last_valid') else hw['live']

    resp = generate_chat_response(message, context, ui_lang=lang)
    return jsonify({'success': True, **resp})


@app.route('/api/tts', methods=['POST'])
def api_tts():
    payload = request.get_json(silent=True) or {}
    text = (payload.get('text') or '').strip()
    lang = payload.get('lang', 'en')
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    if not GTTS_AVAILABLE:
        return jsonify({'fallback': 'browser'}), 200
    try:
        clean_text = text.replace('•', ', ').replace('📌', '').replace('🌾', '').replace('🧪', '').replace('🌱', '').replace('🌤️', '').replace('🔬', '').replace('🤝', '').replace('🏛️', '').replace('✅', '').replace('📄', '').replace('📝', '').replace('📞', '')
        tts = gTTS(text=clean_text[:600], lang='hi' if lang == 'hi' else 'en', slow=False)
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)
        return send_file(buf, mimetype='audio/mpeg')
    except Exception as e:
        print(f"[TTS Fallback] {e}")
        return jsonify({'fallback': 'browser'}), 200


if __name__ == '__main__':
    try:
        app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)
    finally:
        release_cameras()
