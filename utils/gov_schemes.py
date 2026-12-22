from typing import List, Dict, Any

GOVERNMENT_SCHEMES: List[Dict[str, Any]] = [
    {
        "id": "pm-kisan",
        "category": "income",
        "name_en": "PM-KISAN (Pradhan Mantri Kisan Samman Nidhi)",
        "name_hi": "पीएम-किसान सम्मान निधि योजना",
        "badge_en": "₹6,000 / Year Direct Cash",
        "badge_hi": "₹6,000 प्रति वर्ष सीधी सहायता",
        "easy_en": "Think of PM-KISAN as a yearly ₹6,000 support gift from the government directly into your bank account. It comes in three installments of ₹2,000 every four months to help you buy seeds, fertilizers, or small farm needs without borrowing money.",
        "easy_hi": "आसान भाषा में, पीएम-किसान योजना में सरकार हर किसान के बैंक खाते में हर साल कुल ₹6,000 भेजती है। यह पैसा साल में 3 बार ₹2,000 की किस्तों में आता है, ताकि आप बिना कर्ज लिए खाद, बीज और खेती के छोटे खर्च चला सकें।",
        "eligibility_en": "All landholding farmer families in India with cultivable land records (except income tax payers & high-income pensioners).",
        "eligibility_hi": "भारत के वे सभी किसान परिवार जिनके नाम पर खेती की जमीन (खतौनी) है (आयकर दाता और बड़े सरकारी पेंशनधारी छोड़कर)।",
        "documents_en": ["Aadhaar Card", "Land Ownership Papers (Khatauni)", "Bank Passbook linked with Aadhaar", "Mobile Number for e-KYC"],
        "documents_hi": ["आधार कार्ड", "जमीन के कागज (खतौनी)", "आधार से जुड़ा बैंक खाता", "e-KYC के लिए मोबाइल नंबर"],
        "how_to_apply_en": "Visit pmkisan.gov.in -> Click 'New Farmer Registration' -> Enter Aadhaar & land details, or apply easily at your nearest CSC (Jan Seva Kendra).",
        "how_to_apply_hi": "pmkisan.gov.in पर जाएँ -> 'New Farmer Registration' चुनें, या नजदीकी CSC (जन सेवा केंद्र) पर आधार और खतौनी लेकर पंजीकरण कराएँ।",
        "helpline": "155261 / 011-24300606",
        "url": "https://pmkisan.gov.in/",
        "keywords": ["pm kisan", "pm-kisan", "6000", "2000", "samman nidhi", "income", "किसान सम्मान", "6000 रुपये", "किस्त"],
    },
    {
        "id": "pmfby",
        "category": "insurance",
        "name_en": "PMFBY (Pradhan Mantri Fasal Bima Yojana)",
        "name_hi": "प्रधानमंत्री फसल बीमा योजना (PMFBY)",
        "badge_en": "Crop Loss Insurance",
        "badge_hi": "फसल नुकसान का बीमा",
        "easy_en": "PMFBY protects your crop like a safety umbrella. If unseasonal rain, hailstorm, drought, or pests destroy your crop, you pay only a tiny fee (2% for Kharif, 1.5% for Rabi) and the insurance pays for your loss directly into your bank.",
        "easy_hi": "यह आपकी फसल के लिए सुरक्षा कवच है। अगर बेमौसम बारिश, ओले, सूखा या कीड़ों से फसल खराब हो जाती है, तो आपको बहुत कम प्रीमियम (खरीफ 2%, रबी 1.5%) देना होता है और बाकी नुकसान की भरपाई बीमा कंपनी सीधे आपके खाते में करती है।",
        "eligibility_en": "All farmers (both loanee and non-loanee, including tenant/sharecropper farmers) growing notified crops.",
        "eligibility_hi": "अधिसूचित फसल उगाने वाले सभी किसान (ऋणी, गैर-ऋणी और बटाईदार किसान भी पात्र हैं)।",
        "documents_en": ["Aadhaar Card", "Land Record / Sowing Certificate", "Bank Account Passbook", "Sowing Declaration Form"],
        "documents_hi": ["आधार कार्ड", "जमीन के कागज / बुवाई प्रमाण पत्र", "बैंक पासबुक", "बुवाई घोषणा पत्र"],
        "how_to_apply_en": "Apply via pmfby.gov.in, your bank (if taking KCC loan), or nearest CSC center before the seasonal cutoff date.",
        "how_to_apply_hi": "pmfby.gov.in वेबसाइट, अपने बैंक (KCC के साथ), या नजदीकी CSC केंद्र से मौसम की अंतिम तारीख से पहले आवेदन करें।",
        "helpline": "14447",
        "url": "https://pmfby.gov.in/",
        "keywords": ["pmfby", "fasal bima", "insurance", "crop loss", "hailstorm", "फसल बीमा", "नुकसान", "बीमा"],
    },
    {
        "id": "shc",
        "category": "soil",
        "name_en": "Soil Health Card Scheme (SHC)",
        "name_hi": "मृदा स्वास्थ्य कार्ड योजना (Soil Health Card)",
        "badge_en": "Free Soil Testing",
        "badge_hi": "मुफ्त मिट्टी जांच",
        "easy_en": "Just like a doctor does a blood test before giving medicine, Soil Health Card tests your farm soil for free every 2 years and tells you exactly which fertilizer and how much quantity your soil needs—saving you money on extra Urea or DAP!",
        "easy_hi": "जैसे डॉक्टर दवा देने से पहले खून की जांच करते हैं, वैसे ही सरकार हर 2 साल में आपके खेत की मिट्टी की मुफ्त जांच करती है। कार्ड में साफ लिखा होता है कि मिट्टी में किस खाद की कमी है और कितनी खाद डालनी है, जिससे फालतू खर्चा बचता है।",
        "eligibility_en": "Every farmer across India can get their soil tested free of cost at government soil testing labs.",
        "eligibility_hi": "देश का हर किसान अपनी खेती की मिट्टी की मुफ्त जांच सरकारी लैब या कृषि विज्ञान केंद्र में करा सकता है।",
        "documents_en": ["Aadhaar Card", "Land Khasra/Khatauni number", "Soil sample from your field"],
        "documents_hi": ["आधार कार्ड", "खेत का खसरा/खतौनी नंबर", "खेत से मिट्टी का नमूना"],
        "how_to_apply_en": "Contact your local Krishi Vigyan Kendra (KVK) or Agriculture Officer, or check soilhealth.dac.gov.in.",
        "how_to_apply_hi": "अपने नजदीकी कृषि विज्ञान केंद्र (KVK) या कृषि अधिकारी से संपर्क करें, या soilhealth.dac.gov.in पर देखें।",
        "helpline": "1800-180-1551",
        "url": "https://soilhealth.dac.gov.in/",
        "keywords": ["soil health card", "soil test", "shc", "npk", "मृदा स्वास्थ्य", "मिट्टी जांच", "सॉइल हेल्थ"],
    },
    {
        "id": "kcc",
        "category": "credit",
        "name_en": "Kisan Credit Card (KCC)",
        "name_hi": "किसान क्रेडिट कार्ड (KCC)",
        "badge_en": "4% Low-Interest Loan",
        "badge_hi": "सिर्फ 4% ब्याज पर कृषि ऋण",
        "easy_en": "KCC gives you fast crop loans from a bank so you don't have to borrow from moneylenders at high interest. If you repay on time within a year, the effective interest rate is just 4% per year (up to ₹3 lakh).",
        "easy_hi": "KCC से किसानों को साहूकारों के महंगे ब्याज से बचाकर बैंक से सस्ता कर्ज मिलता है। ₹3 लाख तक का फसल ऋण समय पर (1 साल में) चुकाने पर ब्याज दर केवल 4% सालाना पड़ती है।",
        "eligibility_en": "Farmers, tenant farmers, animal husbandry, and fishery farmers aged 18–75 years.",
        "eligibility_hi": "18 से 75 वर्ष के सभी किसान, बटाईदार, पशुपालक और मछली पालक किसान।",
        "documents_en": ["Aadhaar & PAN Card", "Passport Photo", "Land Record (Khatauni)", "Application Form at Bank"],
        "documents_hi": ["आधार और पैन कार्ड", "पासपोर्ट फोटो", "जमीन के कागज (खतौनी)", "बैंक आवेदन फॉर्म"],
        "how_to_apply_en": "Visit your nearest Cooperative, Gramin, or Nationalized Bank branch or apply online via PM-KISAN/JanSamarth portal.",
        "how_to_apply_hi": "अपनी नजदीकी सरकारी, ग्रामीण या सहकारी बैंक शाखा में जाएँ या JanSamarth / PM-KISAN पोर्टल से आवेदन करें।",
        "helpline": "1800-180-1551",
        "url": "https://www.jansamarth.in/",
        "keywords": ["kcc", "kisan credit card", "loan", "4%", "credit", "कर्ज", "क्रेडिट कार्ड", "ब्याज"],
    },
    {
        "id": "pm-kusum",
        "category": "energy",
        "name_en": "PM-KUSUM (Solar Pump Subsidy)",
        "name_hi": "पीएम-कुसुम योजना (सोलर पंप सब्सिडी)",
        "badge_en": "Up to 60% Solar Subsidy",
        "badge_hi": "सोलर पंप पर 60% तक सब्सिडी",
        "easy_en": "Stop spending thousands on diesel or waiting for night electricity! Under PM-KUSUM, the government pays up to 60% of the cost (plus 30% bank loan) to install a solar water pump on your farm, and you can even sell extra solar power.",
        "easy_hi": "डीजल और रात की बिजली की परेशानी से छुटकारा! पीएम-कुसुम योजना में खेत पर सोलर पंप लगवाने के लिए सरकार 60% तक सब्सिडी और 30% बैंक लोन दिलाती है। आपको केवल 10% खर्च करना होता है।",
        "eligibility_en": "Individual farmers, farmer groups (FPOs), and cooperatives with cultivable agricultural land.",
        "eligibility_hi": "व्यक्तिगत किसान, किसान समूह (FPO) और सहकारी समितियाँ जिनके पास खेती की जमीन है।",
        "documents_en": ["Aadhaar Card", "Land Ownership Record", "Bank Passbook", "Water Source Proof"],
        "documents_hi": ["आधार कार्ड", "जमीन के कागज", "बैंक खाता", "खेत में पानी के स्रोत का विवरण"],
        "how_to_apply_en": "Apply on your State Agriculture / Renewable Energy portal or check pmkusum.mnre.gov.in.",
        "how_to_apply_hi": "अपने राज्य के कृषि या अक्षय ऊर्जा (Solar) पोर्टल पर या pmkusum.mnre.gov.in पर ऑनलाइन आवेदन करें।",
        "helpline": "1800-180-3333",
        "url": "https://pmkusum.mnre.gov.in/",
        "keywords": ["kusum", "solar", "pump", "electricity", "diesel", "कुसुम", "सोलर पंप", "सौर ऊर्जा"],
    },
    {
        "id": "pmksy",
        "category": "irrigation",
        "name_en": "PMKSY (Per Drop More Crop)",
        "name_hi": "प्रधानमंत्री कृषि सिंचाई योजना (ड्रिप/स्प्रिंकलर)",
        "badge_en": "55–80% Irrigation Subsidy",
        "badge_hi": "ड्रिप सिंचाई पर 55–80% सब्सिडी",
        "easy_en": "Save water and grow more! This scheme gives 55% to 80% subsidy to install Drip Irrigation or Sprinkler systems in your field—delivering water & liquid fertilizer straight to the plant roots.",
        "easy_hi": "कम पानी में ज्यादा फसल! इस योजना में खेत में ड्रिप (टपक) या स्प्रिंकलर (फव्वारा) सिंचाई लगवाने पर 55% से 80% तक सब्सिडी मिलती है, जिससे पानी की बचत और उपज में बढ़ोतरी होती है।",
        "eligibility_en": "All farmers (higher subsidy for small & marginal farmers, SC/ST farmers depending on state).",
        "eligibility_hi": "सभी किसान (छोटे व सीमांत किसानों को राज्यों के अनुसार अतिरिक्त सब्सिडी मिलती है)।",
        "documents_en": ["Aadhaar Card", "Land Records", "Bank Passbook", "Quotation from approved drip vendor"],
        "documents_hi": ["आधार कार्ड", "खतौनी / जमीन का कागज", "बैंक पासबुक", "पंजीकृत डीलर का कोटेशन"],
        "how_to_apply_en": "Apply via your State Horticulture / Agriculture DBT portal or visit pmksy.gov.in.",
        "how_to_apply_hi": "अपने राज्य के कृषि/उद्यानिकी DBT पोर्टल या pmksy.gov.in के माध्यम से आवेदन करें।",
        "helpline": "1800-180-1551",
        "url": "https://pmksy.gov.in/",
        "keywords": ["pmksy", "drip", "sprinkler", "irrigation", "water", "सिंचाई", "ड्रिप", "फव्वारा"],
    },
    {
        "id": "enam",
        "category": "market",
        "name_en": "e-NAM (National Agriculture Market)",
        "name_hi": "ई-नाम (राष्ट्रीय कृषि बाजार)",
        "badge_en": "Better Crop Prices Online",
        "badge_hi": "ऑनलाइन मंडी से बेहतर दाम",
        "easy_en": "Instead of selling your harvest to just one local trader, e-NAM connects your local Mandi online to buyers across India so traders bid competitively and you get a fair price directly in your bank.",
        "easy_hi": "अपनी फसल केवल एक स्थानीय व्यापारी को बेचने की बजाय, ई-नाम आपकी मंडी को देश भर के खरीदारों से जोड़ता है। बोली लगने से आपको फसल का सही और ज्यादा दाम सीधे बैंक खाते में मिलता है।",
        "eligibility_en": "Any farmer wanting to sell produce at an e-NAM integrated APMC Mandi.",
        "eligibility_hi": "कोई भी किसान जो ई-नाम से जुड़ी मंडी में अपनी उपज बेचना चाहता है।",
        "documents_en": ["Aadhaar Card", "Bank Passbook", "Mobile Number"],
        "documents_hi": ["आधार कार्ड", "बैंक पासबुक", "मोबाइल नंबर"],
        "how_to_apply_en": "Register free on enam.gov.in or at your nearest APMC Mandi gate with Aadhaar & bank details.",
        "how_to_apply_hi": "enam.gov.in पर मुफ्त पंजीकरण करें या अपनी नजदीकी मंडी के ई-नाम काउंटर पर आधार व बैंक पासबुक दिखाकर रजिस्ट्रेशन कराएँ।",
        "helpline": "1800-270-0224",
        "url": "https://www.enam.gov.in/",
        "keywords": ["enam", "e-nam", "mandi", "sell", "price", "market", "ई-नाम", "मंडी", "फसल बेचना"],
    },
    {
        "id": "pkvy",
        "category": "soil",
        "name_en": "PKVY (Paramparagat Krishi Vikas Yojana)",
        "name_hi": "परम्परागत कृषि विकास योजना (जैविक खेती)",
        "badge_en": "Organic Farming Support",
        "badge_hi": "जैविक खेती के लिए सहायता",
        "easy_en": "If you want to switch from expensive chemical farming to natural/organic farming, PKVY supports farmer clusters with training, organic certification, and financial aid for organic inputs & packaging.",
        "easy_hi": "अगर आप महंगी रासायनिक खाद छोड़कर जैविक (ऑर्गेनिक) खेती करना चाहते हैं, तो सरकार किसान समूहों को जैविक खाद, प्रशिक्षण, सर्टिफिकेशन और पैकेजिंग के लिए आर्थिक सहायता देती है।",
        "eligibility_en": "Groups/clusters of farmers willing to practice organic farming (typically 20+ farmers / cluster).",
        "eligibility_hi": "जैविक खेती करने के इच्छुक किसानों का समूह (क्लस्टर)।",
        "documents_en": ["Aadhaar Card", "Land Records", "Cluster Membership Form", "Bank Account"],
        "documents_hi": ["आधार कार्ड", "जमीन के कागज", "किसान समूह फॉर्म", "बैंक खाता"],
        "how_to_apply_en": "Apply through your District Agriculture Office or pgsindia-ncof.gov.in.",
        "how_to_apply_hi": "जिला कृषि कार्यालय या pgsindia-ncof.gov.in पोर्टल के माध्यम से समूह बनाकर आवेदन करें।",
        "helpline": "1800-180-1551",
        "url": "https://dmsouthwest.delhi.gov.in/scheme/paramparagat-krishi-vikas-yojana/",
        "keywords": ["pkvy", "organic", "jaivik", "जैविक खेती", "परम्परागत"],
    },
    {
        "id": "smam",
        "category": "machinery",
        "name_en": "SMAM (Farm Machinery & Drone Subsidy)",
        "name_hi": "कृषि मशीनीकरण एवं ड्रोन सब्सिडी (SMAM)",
        "badge_en": "40–80% Equipment Subsidy",
        "badge_hi": "कृषि यंत्रों पर 40–80% सब्सिडी",
        "easy_en": "Need a tractor, rotavator, seed drill, chaff cutter, or agricultural spray drone? SMAM pays 40% to 80% subsidy so small farmers can buy or rent modern machines easily.",
        "easy_hi": "ट्रैक्टर, रोटावेटर, थ्रेशर, सीड ड्रिल या स्प्रे ड्रोन खरीदना चाहते हैं? SMAM योजना में किसानों को कृषि यंत्रों की कीमत पर 40% से 80% तक की छूट (सब्सिडी) मिलती है।",
        "eligibility_en": "Individual farmers, FPOs, and Custom Hiring Centers (higher subsidy for SC/ST, women, and small farmers).",
        "eligibility_hi": "व्यक्तिगत किसान, महिला किसान, FPO और कस्टम हायरिंग सेंटर।",
        "documents_en": ["Aadhaar Card", "Land Record", "Tractor RC (for tractor-mounted implements)", "Bank Passbook"],
        "documents_hi": ["आधार कार्ड", "खतौनी", "ट्रैक्टर आरसी (यदि लागू हो)", "बैंक पासबुक"],
        "how_to_apply_en": "Apply online at agrimachinery.nic.in or your State Farm Mechanization DBT portal.",
        "how_to_apply_hi": "agrimachinery.nic.in या अपने राज्य के कृषि यंत्र अनुदान (DBT) पोर्टल पर आवेदन करें।",
        "helpline": "1800-180-1551",
        "url": "https://agrimachinery.nic.in/",
        "keywords": ["smam", "tractor", "machinery", "drone", "equipment", "मशीन", "ट्रैक्टर", "ड्रोन", "यंत्र"],
    },
]


def get_all_schemes(category: str = "all", query: str = "") -> List[Dict[str, Any]]:
    items = GOVERNMENT_SCHEMES
    if category and category != "all":
        items = [s for s in items if s["category"] == category]
    if query:
        q = query.strip().lower()
        items = [
            s for s in items
            if q in s["name_en"].lower()
            or q in s["name_hi"].lower()
            or q in s["easy_en"].lower()
            or q in s["easy_hi"].lower()
            or any(q in kw for kw in s["keywords"])
        ]
    return items


def find_matching_scheme(text: str) -> List[Dict[str, Any]]:
    t = (text or "").lower()
    scored = []
    for s in GOVERNMENT_SCHEMES:
        score = 0
        if s["id"] in t:
            score += 5
        for kw in s["keywords"]:
            if kw in t:
                score += 3
        if score > 0:
            scored.append((score, s))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in scored]


def explain_scheme_simply(scheme: Dict[str, Any], lang: str = "en") -> str:
    if lang == "hi":
        docs = ", ".join(scheme["documents_hi"])
        return (
            f"📌 {scheme['name_hi']} ({scheme['badge_hi']})\n\n"
            f"आसान शब्दों में समझें:\n{scheme['easy_hi']}\n\n"
            f"✅ किसे मिल सकता है (पात्रता):\n{scheme['eligibility_hi']}\n\n"
            f"📄 जरूरी कागजात:\n{docs}\n\n"
            f"📝 आवेदन कैसे करें:\n{scheme['how_to_apply_hi']}\n"
            f"📞 हेल्पलाइन: {scheme['helpline']}"
        )
    docs = ", ".join(scheme["documents_en"])
    return (
        f"📌 {scheme['name_en']} ({scheme['badge_en']})\n\n"
        f"In Simple Words:\n{scheme['easy_en']}\n\n"
        f"✅ Who Can Apply:\n{scheme['eligibility_en']}\n\n"
        f"📄 Documents Needed:\n{docs}\n\n"
        f"📝 How to Apply:\n{scheme['how_to_apply_en']}\n"
        f"📞 Helpline: {scheme['helpline']}"
    )
