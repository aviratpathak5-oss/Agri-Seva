<div align="center">

# 🌱 Agri-Seva
**Smart farming assistant for soil monitoring and crop disease detection**

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?logo=flask&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-FF6F00?logo=tensorflow&logoColor=white)
![Arduino](https://img.shields.io/badge/Arduino-00878F?logo=arduino&logoColor=white)
![Firebase](https://img.shields.io/badge/Firebase-DD2C00?logo=firebase&logoColor=white)

</div>

## 📖 About
Agri-Seva combines sensor hardware with a web application to help farmers understand their soil and identify crop diseases.

## ✨ Features
- 🌡️ Temperature and humidity monitoring
- 💧 Soil moisture and water quality (TDS) readings
- 🌾 Soil advice based on sensor data
- 🍃 Crop disease detection from images
- 🇮🇳 Disease information in Hindi
- 🏛️ Government schemes information
- 🛒 Marketplace

## 🔌 Hardware Used

| Component | Purpose |
|---|---|
| DHT11 sensor | Temperature and humidity |
| 2 × soil moisture sensors | Soil water content |
| TDS sensor | Dissolved solids in water |
| MQ gas sensor | Gas and air quality changes |
| 2 × water pumps | Irrigation |
| Exhaust fan | Ventilation |
| Webcam | Crop images for disease detection |
| LCD display | Live readings |

## ⚙️ How It Works
1. Sensors collect soil, water and air readings.
2. The readings are shown on the LCD and used by the web app.
3. The app gives soil advice based on the data.
4. Crop images are analysed to detect diseases.

## 📁 Project Structure
```
├── app.py              # Flask application
├── requirements.txt    # Python dependencies
├── data/               # Project data
├── models/             # Trained models
├── utils/              # Helper modules
├── templates/          # HTML pages
├── static/             # CSS, JavaScript, images
└── soil_test_dec17a/   # Hardware code
```

## 🚀 Run Locally
```bash
git clone https://github.com/aviratpathak5-oss/Agri-Seva.git
cd Agri-Seva
pip install -r requirements.txt
python app.py
```
Then open the address shown in the terminal. For live readings, upload the code in `soil_test_dec17a/` to your board and connect the sensors.

## 👤 Author
**Avirat Pathak**: [GitHub](https://github.com/aviratpathak5-oss)
