import os
import json
import urllib.request
from typing import Dict, Any, List
from utils.gov_schemes import GOVERNMENT_SCHEMES, find_matching_scheme, explain_scheme_simply
from utils.soil_advisor import analyze_soil_profile, recommend_crops, recommend_fertilizers
from utils.marketplace import list_marketplace


def _try_gemini_reply(prompt: str) -> str:
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        return ""
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
        payload = json.dumps({
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.4, "maxOutputTokens": 450},
        }).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as e:
        print(f"[Gemini Optional Fallback] {e}")
        return ""


def _detect_lang(message: str, ui_lang: str) -> str:
    # If message has Devanagari characters, reply in Hindi
    if any("\u0900" <= ch <= "\u097f" for ch in (message or "")):
        return "hi"
    return "hi" if ui_lang == "hi" else "en"


def generate_chat_response(message: str, context: Dict[str, Any], ui_lang: str = "en") -> Dict[str, Any]:
    """
    Context-aware bilingual (EN/HI) agricultural AI assistant.
    Knows about Government Schemes (in easy language), live hardware soil report,
    crop & fertilizer recommendations, weather, leaf diseases, and farmer-vendor market.
    """
    msg = (message or "").strip()
    msg_l = msg.lower()
    lang = _detect_lang(msg, ui_lang)

    soil = context.get("soil") or {}
    weather = context.get("weather") or {}
    disease = context.get("disease") or {}

    # Optional Gemini enhancement when API key is configured
    gemini_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if gemini_key and msg:
        schemes_brief = "; ".join([f"{s['name_en']}: {s['easy_en']}" for s in GOVERNMENT_SCHEMES])
        sys_prompt = (
            f"You are PlantGuard Krishi AI, a friendly agricultural assistant for farmers. "
            f"Reply in {'simple conversational Hindi (Devanagari)' if lang == 'hi' else 'simple, easy-to-understand English'}. "
            f"Keep answers concise (3-6 sentences or bullet points) so they sound natural when spoken aloud via Text-to-Speech. "
            f"Live Soil Context: {json.dumps(soil)}. Weather Context: {json.dumps(weather)}. "
            f"Last Disease Scan: {json.dumps(disease)}. Government Schemes: {schemes_brief}.\n"
            f"Farmer asks: {msg}"
        )
        llm_ans = _try_gemini_reply(sys_prompt)
        if llm_ans:
            return {
                "reply": llm_ans,
                "lang": lang,
                "intent": "gemini_ai",
                "suggestions": _default_suggestions(lang),
            }

    # 1. Government Scheme Queries (specific or general)
    matched_schemes = find_matching_scheme(msg_l)
    scheme_words = [
        "scheme", "yojana", "yojna", "government", "govt", "sarkari", "subsidy",
        "loan", "insurance", "bima", "kisan", "pension", "yojna",
        "योजना", "सरकारी", "सब्सिडी", "बीमा", "कर्ज", "सहायता", "मुआवजा"
    ]
    if matched_schemes:
        top = matched_schemes[0]
        reply = explain_scheme_simply(top, lang)
        suggestions = (
            ["अन्य सरकारी योजनाएँ बताओ", "मेरी मिट्टी के लिए फसल बताओ", "खाद की सलाह दो"]
            if lang == "hi"
            else ["Show all govt schemes", "Which crop suits my soil?", "Fertilizer advice"]
        )
        return {"reply": reply, "lang": lang, "intent": "gov_scheme", "suggestions": suggestions}

    if any(w in msg_l for w in scheme_words):
        if lang == "hi":
            lines = [f"• {s['name_hi']} — {s['badge_hi']}: {s['easy_hi'][:110]}..." for s in GOVERNMENT_SCHEMES[:6]]
            reply = (
                "🏛️ किसानों के लिए मुख्य सरकारी योजनाएँ (आसान भाषा में):\n\n"
                + "\n".join(lines)
                + "\n\nआप किसी भी योजना का नाम बोलें या पूछें (जैसे 'पीएम किसान' या 'फसल बीमा'), मैं उसे पूरा आसान शब्दों में समझा दूंगा!"
            )
        else:
            lines = [f"• {s['name_en']} ({s['badge_en']}): {s['easy_en'][:110]}..." for s in GOVERNMENT_SCHEMES[:6]]
            reply = (
                "🏛️ Top Government Schemes for Farmers (in easy language):\n\n"
                + "\n".join(lines)
                + "\n\nAsk me about any scheme by name (e.g., 'Explain PM-KISAN' or 'Tell me about Crop Insurance') for full simple details!"
            )
        return {"reply": reply, "lang": lang, "intent": "gov_schemes_list", "suggestions": _default_suggestions(lang)}

    # 2. Soil Analysis Query
    soil_words = ["soil", "npk", "ph", "moisture", "nitrogen", "phosphorus", "potassium", "hardware", "sensor", "mitti", "मिट्टी", "जांच", "नमी", "सेंसर"]
    crop_words = ["crop", "grow", "plant", "sow", "fasal", "kheti", "फसल", "उगा", "बोना", "खेती"]
    fert_words = ["fertilizer", "urea", "dap", "mop", "manure", "khad", "खाद", "उर्वरक", "यूरिया", "डी.ए.पी", "पोटाश"]
    weather_words = ["weather", "rain", "temperature", "forecast", "mausam", "barish", "मौसम", "बारिश", "तापमान", "हवा"]
    disease_words = ["disease", "leaf", "blight", "spot", "virus", "curl", "treatment", "spray", "bimari", "rog", "पत्ती", "रोग", "बीमारी", "दवा", "इलाज"]
    market_words = ["vendor", "buyer", "sell", "market", "mandi", "price", "bechna", "व्यापारी", "खरीदार", "बाजार", "बेचना", "दाम"]

    # Check Fertilizer first if explicitly asked
    if any(w in msg_l for w in fert_words):
        fert = recommend_fertilizers(soil or {"nitrogen_ppm": 120, "phosphorus_ppm": 45, "potassium_ppm": 130, "ph": 6.5})
        upd = fert["updated_dose_kg_ha"]
        if lang == "hi":
            reply = (
                f"🧪 आपकी मिट्टी के आधार पर खाद की सलाह ({fert['crop_name_hi']} के लिए):\n"
                f"• अद्यतन NPK खुराक: N={upd['nitrogen']}, P={upd['phosphorus']}, K={upd['potassium']} किग्रा/हेक्टेयर\n"
                f"• रासायनिक खाद: {' '.join(fert['chemical_plan_hi'])}\n"
                f"• जैविक विकल्प: {fert['organic_plan_hi'][0]}"
            )
        else:
            reply = (
                f"🧪 Fertilizer Plan for your soil ({fert['crop_name_en']}):\n"
                f"• Updated NPK Dose: N={upd['nitrogen']}, P={upd['phosphorus']}, K={upd['potassium']} kg/Ha\n"
                f"• Chemical: {' '.join(fert['chemical_plan_en'])}\n"
                f"• Organic: {fert['organic_plan_en'][0]}"
            )
        return {"reply": reply, "lang": lang, "intent": "fertilizer", "suggestions": _default_suggestions(lang)}

    # Check Crop Recommendation
    if any(w in msg_l for w in crop_words) and not any(w in msg_l for w in disease_words):
        recs = recommend_crops(soil or {"nitrogen_ppm": 150, "phosphorus_ppm": 60, "potassium_ppm": 150, "ph": 6.5, "moisture_percent": 60, "temperature_C": 27}, top_n=4)
        if lang == "hi":
            items = [f"{i+1}. {c['name_hi']} ({c['match_percent']}% उपयुक्त) — {c['reasons_hi'][0]}" for i, c in enumerate(recs)]
            reply = "🌾 आपकी वर्तमान मिट्टी व मौसम के अनुसार सबसे अच्छी फसलें:\n" + "\n".join(items)
        else:
            items = [f"{i+1}. {c['name_en']} ({c['match_percent']}% match) — {c['reasons_en'][0]}" for i, c in enumerate(recs)]
            reply = "🌾 Top crops your soil supports right now:\n" + "\n".join(items)
        return {"reply": reply, "lang": lang, "intent": "crop_recommendation", "suggestions": _default_suggestions(lang)}

    # Check Soil Analysis
    if any(w in msg_l for w in soil_words):
        report = analyze_soil_profile(soil or {"nitrogen_ppm": 0, "phosphorus_ppm": 0, "potassium_ppm": 0, "ph": 6.5, "moisture_percent": 0})
        m = report["metrics"]
        if lang == "hi":
            reply = (
                f"🌱 हार्डवेयर मिट्टी रिपोर्ट (स्कोर: {report['score']}/100 — {report['grade_hi']}):\n"
                f"• N: {m['nitrogen_ppm']} ppm, P: {m['phosphorus_ppm']} ppm, K: {m['potassium_ppm']} ppm\n"
                f"• pH: {m['ph']}, नमी: {m['moisture_percent']}%, EC: {m['soil_ec_dS_per_m']} dS/m\n"
                f"• मुख्य सलाह: {report['insights_hi'][0]}"
            )
        else:
            reply = (
                f"🌱 Hardware Soil Report (Score: {report['score']}/100 — {report['grade_en']}):\n"
                f"• NPK: N={m['nitrogen_ppm']} ppm, P={m['phosphorus_ppm']} ppm, K={m['potassium_ppm']} ppm\n"
                f"• pH: {m['ph']}, Moisture: {m['moisture_percent']}%, EC: {m['soil_ec_dS_per_m']} dS/m\n"
                f"• Key Advice: {report['insights_en'][0]}"
            )
        return {"reply": reply, "lang": lang, "intent": "soil_analysis", "suggestions": _default_suggestions(lang)}

    # Check Weather
    if any(w in msg_l for w in weather_words):
        if weather and weather.get("temperature") is not None:
            loc = weather.get("location", "Your Area")
            temp = weather.get("temperature")
            hum = weather.get("humidity", "--")
            wind = weather.get("wind_speed", "--")
            cond = weather.get("condition_hi" if lang == "hi" else "condition_en", "")
            adv = weather.get("advisory_hi" if lang == "hi" else "advisory_en", "")
            if lang == "hi":
                reply = f"🌤️ {loc} का ताज़ा मौसम: {temp}°C ({cond}), नमी {hum}%, हवा {wind} km/h। खेती सलाह: {adv}"
            else:
                reply = f"🌤️ Live Weather in {loc}: {temp}°C ({cond}), Humidity {hum}%, Wind {wind} km/h. Farm Advisory: {adv}"
        else:
            reply = (
                "🌤️ कृपया ऊपर मौसम बार में अपना स्थान अनुमति दें या शहर चुनें ताकि मैं सटीक मौसम बता सकूँ।"
                if lang == "hi"
                else "🌤️ Please allow location access or pick a city in the top weather bar so I can read live weather for your farm."
            )
        return {"reply": reply, "lang": lang, "intent": "weather", "suggestions": _default_suggestions(lang)}

    # Check Disease
    if any(w in msg_l for w in disease_words):
        if disease and disease.get("disease_name"):
            d_name = disease.get("display_name") or disease.get("disease_name")
            steps = disease.get("treatment_steps", [])[:2]
            org = disease.get("organic_remedies", [])[:2]
            if lang == "hi":
                reply = f"🔬 आखिरी पत्ती जांच: {d_name}। मुख्य उपचार: {'; '.join(steps)}। जैविक उपाय: {'; '.join(org)}।"
            else:
                reply = f"🔬 Last Leaf Scan: {d_name}. Key Steps: {'; '.join(steps)}. Organic Remedies: {'; '.join(org)}."
        else:
            reply = (
                "📸 पौधे की बीमारी पहचानने के लिए 'रोग पहचान' टैब में कैमरे से पत्ती की फोटो लें या अपलोड करें। मैं तुरंत रोग और जैविक/रासायनिक इलाज बताऊँगा!"
                if lang == "hi"
                else "📸 To detect a crop disease, open the Disease Detection tab and capture a leaf photo using your camera or upload an image. I'll guide you on treatment right away!"
            )
        return {"reply": reply, "lang": lang, "intent": "disease", "suggestions": _default_suggestions(lang)}

    # Check Marketplace / Vendor-Farmer
    if any(w in msg_l for w in market_words):
        mkt = list_marketplace()
        s = mkt["summary"]
        if lang == "hi":
            reply = (
                f"🤝 किसान-व्यापारी बाज़ार में अभी {s['farmers']} किसानों की फसलें और {s['vendors']} व्यापारियों की मांगें उपलब्ध हैं। "
                f"आप 'किसान-व्यापारी बाज़ार' टैब में जाकर अपनी फसल की लिस्ट डाल सकते हैं और सीधे खरीदारों से जुड़ सकते हैं।"
            )
        else:
            reply = (
                f"🤝 Currently there are {s['farmers']} farmer crop listings and {s['vendors']} active vendor requirements in Krishi Bazaar. "
                f"Open the Farmer–Vendor Connect tab to list your harvest or match directly with buyers!"
            )
        return {"reply": reply, "lang": lang, "intent": "marketplace", "suggestions": _default_suggestions(lang)}

    # Greeting / General Help
    if lang == "hi":
        reply = (
            "नमस्ते किसान भाई! मैं आपका PlantGuard कृषि सहायक हूँ। आप मुझसे बोलकर (Speech-to-Speech) या लिखकर पूछ सकते हैं:\n"
            "• मिट्टी जांच रिपोर्ट और खाद की मात्रा\n"
            "• आपकी मिट्टी के लिए सही फसल की सलाह\n"
            "• कैमरे से पत्ती के रोग की जांच व इलाज\n"
            "• सरकारी योजनाएँ (पीएम-किसान, फसल बीमा, KCC, सोलर पंप) आसान भाषा में!"
        )
    else:
        reply = (
            "Hello! I am your PlantGuard Krishi AI Assistant. You can talk to me using Speech-to-Speech or type anytime about:\n"
            "• Hardware Soil Report & Fertilizer Dosage\n"
            "• Best Crops your soil supports\n"
            "• Camera Leaf Disease Diagnosis & Treatment\n"
            "• Government Schemes (PM-KISAN, PMFBY, KCC, Solar Pump) explained in easy language!"
        )
    return {"reply": reply, "lang": lang, "intent": "general", "suggestions": _default_suggestions(lang)}


def _default_suggestions(lang: str) -> List[str]:
    if lang == "hi":
        return [
            "पीएम-किसान योजना आसान भाषा में समझाओ",
            "मेरी मिट्टी में कौन सी फसल अच्छी होगी?",
            "कितनी खाद डालनी चाहिए?",
            "आज का मौसम कैसा है?",
        ]
    return [
        "Explain PM-KISAN in simple words",
        "Which crops does my soil support?",
        "Recommend fertilizer for my soil",
        "Explain Crop Insurance (PMFBY)",
    ]
