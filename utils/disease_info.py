disease_database = {
    # ------------------------------------------------------------------
    # 0 — Cotton Healthy
    # ------------------------------------------------------------------
    'cotton healthy': {
        'description': 'Your cotton leaf appears healthy with normal color, texture, and structure. No diseases detected!',
        'supplements': [
            'Balanced organic fertilizer (NPK 10-10-10) - Apply monthly',
            'Compost tea for micronutrients - Apply every 2 weeks',
            'Seaweed extract for growth stimulation - Apply bi-weekly',
            'Vermicompost for soil health - Mix into soil monthly',
            'Neem cake for pest prevention - Apply around soil'
        ],
        'precautions': [
            'Water early morning to prevent fungal growth',
            'Ensure proper air circulation around plants',
            'Maintain adequate spacing between plants',
            'Regular monitoring for early signs of issues',
            'Keep gardening tools clean and sterilized'
        ],
        'treatment_steps': [
            'Continue regular watering schedule',
            'Apply organic fertilizer monthly',
            'Mulch around plants to retain moisture',
            'Prune any yellow or dead leaves',
            'Monitor for pests weekly'
        ],
        'organic_remedies': [
            'Neem oil spray (preventive) - Mix 5ml per liter water',
            'Garlic-chili pepper spray for insects',
            'Baking soda solution for fungal prevention'
        ],
        'chemical_control': ['Not needed for healthy plants'],
        'prevention_tips': [
            'Rotate crops annually',
            'Use disease-resistant varieties',
            'Maintain soil pH between 6.0-7.0',
            'Add compost regularly',
            'Practice companion planting'
        ]
    },

    # ------------------------------------------------------------------
    # 1 — Cotton Bacterial Blight
    # ------------------------------------------------------------------
    'cotton bacterial blight': {
        'description': 'Bacterial blight of cotton (angular leaf spot) causes water-soaked angular lesions on leaves, black arm on stems, and boll rot. It spreads via seed, rain splash, and contaminated tools.',
        'supplements': [
            'Copper-based bactericide - Apply every 7-10 days',
            'Bacillus subtilis-based biocontrol',
            'Potassium fertilizer to strengthen cell walls',
            'Zinc and boron micronutrients',
            'Compost tea foliar spray'
        ],
        'precautions': [
            'Use certified disease-free seed',
            'Avoid working in wet fields',
            'Disinfect tools between rows',
            'Remove and destroy crop residue after harvest',
            'Do not save seed from infected fields'
        ],
        'treatment_steps': [
            'Remove severely infected plants',
            'Apply copper bactericide to remaining plants',
            'Reduce overhead irrigation',
            'Improve field drainage',
            'Monitor new growth for lesions'
        ],
        'organic_remedies': [
            'Copper soap spray',
            'Bacillus subtilis spray',
            'Compost tea foliar application',
            'Neem oil (secondary)'
        ],
        'chemical_control': [
            'Copper hydroxide',
            'Copper sulfate + lime (Bordeaux mixture)',
            'Streptomycin (where permitted)'
        ],
        'prevention_tips': [
            'Use resistant cotton varieties',
            'Acid-delint seed before planting',
            'Rotate with cereals for 2 years',
            'Avoid excessive nitrogen',
            'Deep plow crop residue'
        ]
    },

    # ------------------------------------------------------------------
    # 2 — Cotton Curl Virus
    # ------------------------------------------------------------------
    'cotton curl virus': {
        'description': 'Cotton leaf curl virus (CLCuV) is transmitted by whiteflies and causes upward leaf curling, vein thickening, and stunted growth. Severe infections cause significant yield loss.',
        'supplements': [
            'Potassium and micronutrient sprays',
            'Seaweed extract for stress tolerance',
            'Neem oil (whitefly control)',
            'Imidacloprid soil drench (vector control)',
            'Compost tea'
        ],
        'precautions': [
            'Control whitefly population aggressively',
            'Remove and destroy infected plants',
            'Use yellow sticky traps',
            'Avoid planting near infected fields',
            'Grow border crops to deter whiteflies'
        ],
        'treatment_steps': [
            'Rogue out severely infected plants',
            'Apply systemic insecticide for whitefly',
            'Spray neem oil weekly',
            'Install yellow sticky traps',
            'Monitor neighbouring fields'
        ],
        'organic_remedies': [
            'Neem oil spray (5ml/L)',
            'Yellow sticky traps',
            'Reflective silver mulch to repel whiteflies',
            'Garlic-chili spray'
        ],
        'chemical_control': [
            'Imidacloprid',
            'Thiamethoxam',
            'Diafenthiuron',
            'Spiromesifen'
        ],
        'prevention_tips': [
            'Plant CLCuV-resistant varieties',
            'Sow early to escape peak whitefly season',
            'Remove weed hosts (e.g., Abutilon)',
            'Avoid staggered planting',
            'Use certified virus-free seed'
        ]
    },

    # ------------------------------------------------------------------
    # 3 — Herbicide Growth Damage
    # ------------------------------------------------------------------
    'herbicide growth damage': {
        'description': 'Herbicide growth damage results from drift or residual herbicide in soil, causing leaf strapping, cupping, epinasty, and stunted growth. It is not a disease and cannot be "cured" chemically.',
        'supplements': [
            'Foliar micronutrient spray (Fe, Zn, Mn)',
            'Seaweed extract to reduce stress',
            'Humic acid soil drench',
            'Light nitrogen top-dress',
            'Compost tea'
        ],
        'precautions': [
            'Identify the herbicide class involved',
            'Avoid further herbicide applications',
            'Irrigate to leach residual chemicals if possible',
            'Do not replant sensitive crops in the same season'
        ],
        'treatment_steps': [
            'Stop all herbicide use in affected field',
            'Apply foliar micronutrients + seaweed',
            'Irrigate lightly to promote recovery',
            'Replant only tolerant crops next season',
            'Report drift to local authorities if applicable'
        ],
        'organic_remedies': [
            'Seaweed extract spray',
            'Humic/fulvic acid drench',
            'Compost tea foliar spray'
        ],
        'chemical_control': [
            'No chemical antidote for most herbicides',
            'Activated charcoal soil application (limited cases)'
        ],
        'prevention_tips': [
            'Calibrate sprayers before use',
            'Use drift-reducing nozzles',
            'Do not spray on windy days',
            'Maintain buffer zones',
            'Clean spray tanks thoroughly between products'
        ]
    },

    # ------------------------------------------------------------------
    # 4 — Cotton Hopper Jassids
    # ------------------------------------------------------------------
    'cotton hopper jassids': {
        'description': 'Leafhoppers (jassids) suck sap from cotton leaves, causing yellowing, cupping, and "hopper burn" where leaf margins turn red/brown and dry up. Heavy infestations reduce photosynthesis and yield.',
        'supplements': [
            'Neem oil spray - 5ml per liter',
            'Potassium silicate foliar spray',
            'Imidacloprid seed treatment',
            'Compost tea',
            'Seaweed extract'
        ],
        'precautions': [
            'Monitor fields weekly with yellow sticky traps',
            'Avoid excessive nitrogen (attracts jassids)',
            'Conserve natural predators (ladybugs, spiders)',
            'Remove weed hosts around field borders'
        ],
        'treatment_steps': [
            'Scout weekly, act at threshold (2 jassids/leaf)',
            'Spray neem oil or recommended insecticide',
            'Repeat after 10-15 days if needed',
            'Rotate insecticide classes to avoid resistance',
            'Preserve beneficial insects'
        ],
        'organic_remedies': [
            'Neem oil spray',
            'Yellow sticky traps',
            'Garlic-chili pepper spray',
            'Release of Chrysoperla predators'
        ],
        'chemical_control': [
            'Imidacloprid',
            'Thiamethoxam',
            'Flonicamid',
            'Diafenthiuron'
        ],
        'prevention_tips': [
            'Use resistant/tolerant cotton varieties',
            'Early sowing',
            'Balanced fertilization (avoid excess N)',
            'Border crop with maize/sorghum as barrier',
            'Encourage natural enemies'
        ]
    },

    # ------------------------------------------------------------------
    # 5 — Cotton Reddening
    # ------------------------------------------------------------------
    'cotton reddening': {
        'description': 'Cotton leaf reddening is a physiological disorder (not a pathogen) triggered by nitrogen deficiency, water stress, or low temperature. Leaves develop red/purple pigmentation starting from older leaves.',
        'supplements': [
            'Urea foliar spray (2%)',
            'Magnesium sulfate spray',
            'Iron chelate spray',
            'Balanced NPK with micronutrients',
            'Seaweed extract'
        ],
        'precautions': [
            'Test soil for nitrogen and micronutrients',
            'Ensure adequate irrigation during stress periods',
            'Avoid waterlogging',
            'Monitor during cold snaps'
        ],
        'treatment_steps': [
            'Apply nitrogen top-dress (urea)',
            'Foliar spray 2% urea + micronutrients',
            'Correct irrigation schedule',
            'Re-test soil after 2 weeks',
            'Follow up with balanced fertilizer'
        ],
        'organic_remedies': [
            'Compost tea foliar spray',
            'Seaweed extract spray',
            'Vermicompost soil application',
            'Panchagavya (traditional Indian preparation)'
        ],
        'chemical_control': [
            'Urea (2% foliar)',
            'Magnesium sulfate (1% foliar)',
            'Ferrous sulfate (0.5% foliar)'
        ],
        'prevention_tips': [
            'Soil test before planting',
            'Balanced fertilization through the season',
            'Maintain consistent soil moisture',
            'Add organic matter to improve nutrient retention'
        ]
    },

    # ------------------------------------------------------------------
    # 6 — Cotton Variegation
    # ------------------------------------------------------------------
    'cotton variegation': {
        'description': 'Cotton leaf variegation (mosaic) can be genetic or viral. Viral variegation is often transmitted by whiteflies or aphids and causes mottled light/dark green patterns on leaves, sometimes with reduced vigor.',
        'supplements': [
            'Micronutrient foliar spray',
            'Seaweed extract',
            'Neem oil (vector control)',
            'Compost tea',
            'Potassium fertilizer'
        ],
        'precautions': [
            'Control whitefly and aphid populations',
            'Remove severely infected plants',
            'Use yellow sticky traps',
            'Avoid planting near infected fields'
        ],
        'treatment_steps': [
            'Confirm if genetic or viral (send samples if needed)',
            'If viral: rogue out infected plants',
            'Control vector insects with neem oil / insecticide',
            'Apply micronutrient foliar spray for vigor',
            'Monitor neighbouring plants'
        ],
        'organic_remedies': [
            'Neem oil spray',
            'Yellow sticky traps',
            'Compost tea foliar spray',
            'Garlic-chili spray'
        ],
        'chemical_control': [
            'Imidacloprid (vector control)',
            'Thiamethoxam',
            'Mineral oil sprays'
        ],
        'prevention_tips': [
            'Use certified virus-free seed',
            'Plant resistant varieties where available',
            'Control weeds that host vectors',
            'Avoid staggered planting',
            'Encourage beneficial insects'
        ]
    },

    # ------------------------------------------------------------------
    # 7 — Tomato Healthy
    # ------------------------------------------------------------------
    'tomato healthy': {
        'description': 'Your tomato leaf appears healthy with normal color, texture, and structure. No diseases detected!',
        'supplements': [
            'Balanced organic fertilizer (NPK 10-10-10) - Apply monthly',
            'Compost tea for micronutrients - Apply every 2 weeks',
            'Seaweed extract for growth stimulation - Apply bi-weekly',
            'Vermicompost for soil health - Mix into soil monthly',
            'Calcium nitrate to prevent blossom-end rot'
        ],
        'precautions': [
            'Water early morning to prevent fungal growth',
            'Ensure proper air circulation around plants',
            'Maintain adequate spacing between plants',
            'Regular monitoring for early signs of issues',
            'Keep gardening tools clean and sterilized'
        ],
        'treatment_steps': [
            'Continue regular watering schedule',
            'Apply organic fertilizer monthly',
            'Mulch around plants to retain moisture',
            'Prune any yellow or dead leaves',
            'Stake or cage plants for support'
        ],
        'organic_remedies': [
            'Neem oil spray (preventive) - Mix 5ml per liter water',
            'Garlic-chili pepper spray for insects',
            'Baking soda solution for fungal prevention'
        ],
        'chemical_control': ['Not needed for healthy plants'],
        'prevention_tips': [
            'Rotate crops annually (avoid planting tomatoes where tomatoes/peppers grew last year)',
            'Use disease-resistant varieties (V, VF, VFN)',
            'Maintain soil pH between 6.0-6.8',
            'Add compost regularly',
            'Practice companion planting with basil and marigold'
        ]
    },

    # ------------------------------------------------------------------
    # 8 — Tomato Septoria Spot
    # ------------------------------------------------------------------
    'tomato septoria spot': {
        'description': 'Septoria leaf spot is a fungal disease causing small circular spots with dark borders and light grey centers on tomato leaves. It spreads via rain splash and thrives in warm, wet conditions. Lower leaves are affected first.',
        'supplements': [
            'Copper-based fungicide - Apply every 7-10 days',
            'Chlorothalonil spray - Follow label instructions',
            'Neem oil (cold-pressed) - Mix 5ml per liter water',
            'Potassium bicarbonate spray - 1 tbsp per gallon',
            'Compost tea foliar spray - Apply weekly'
        ],
        'precautions': [
            'Remove infected lower leaves immediately',
            'Avoid overhead watering',
            'Mulch to prevent soil splash onto leaves',
            'Rotate crops away from tomatoes for 2-3 years',
            'Sterilize pruning tools between plants'
        ],
        'treatment_steps': [
            'Remove and destroy infected leaves (do not compost)',
            'Apply fungicide every 7-10 days',
            'Improve air circulation by pruning',
            'Water at the base only, early in the day',
            'Continue treatment until new growth is clean'
        ],
        'organic_remedies': [
            'Neem oil spray',
            'Baking soda + liquid soap spray',
            'Compost tea foliar spray',
            'Garlic-chili pepper spray'
        ],
        'chemical_control': [
            'Chlorothalonil',
            'Mancozeb',
            'Copper hydroxide',
            'Azoxystrobin'
        ],
        'prevention_tips': [
            'Use resistant tomato varieties',
            'Rotate crops every 2-3 years',
            'Space plants for airflow',
            'Water early in the day at the base',
            'Remove plant debris after harvest'
        ]
    },

    # ------------------------------------------------------------------
    # 9 — Tomato Verticulium Wilt
    # ------------------------------------------------------------------
    'tomato verticulium wilt': {
        'description': 'Verticillium wilt is a soil-borne fungal disease that causes yellowing, wilting, and vascular discoloration in tomato plants. It persists in soil for years and is difficult to eradicate once established.',
        'supplements': [
            'Balanced fertilizer (avoid high nitrogen)',
            'Potassium-rich fertilizer to support vascular health',
            'Compost tea to boost beneficial soil microbes',
            'Mycorrhizal inoculants',
            'Seaweed extract'
        ],
        'precautions': [
            'Remove and destroy infected plants immediately',
            'Do not replant tomatoes in the same bed for 4+ years',
            'Solarize soil to reduce pathogen load',
            'Disinfect all tools',
            'Avoid moving soil between beds'
        ],
        'treatment_steps': [
            'Remove and destroy infected plants (no cure once wilted)',
            'Solarize the soil before next planting',
            'Plant resistant varieties (V, VF, VFN) next season',
            'Improve drainage and soil organic matter',
            'Rotate with non-solanaceous crops'
        ],
        'organic_remedies': [
            'Mycorrhizal inoculants',
            'Compost tea soil drench',
            'Bacillus subtilis soil application'
        ],
        'chemical_control': [
            'No effective chemical cure once infected',
            'Soil fumigation (pre-plant only, restricted use)'
        ],
        'prevention_tips': [
            'Use V-, VF-, or VFN-resistant varieties',
            'Long crop rotation (4+ years)',
            'Solarize soil in summer',
            'Maintain soil pH 6.5-7.0',
            'Avoid overhead irrigation'
        ]
    },

    # ------------------------------------------------------------------
    # Fallback
    # ------------------------------------------------------------------
    'default': {
        'description': 'Unable to determine specific condition. Please consult with a local agricultural expert.',
        'supplements': [
            'General purpose organic fertilizer',
            'Neem oil for general pest control',
            'Compost tea for soil health'
        ],
        'precautions': [
            'Monitor plant regularly',
            'Maintain proper watering schedule',
            'Ensure good drainage',
            'Remove any affected leaves'
        ],
        'treatment_steps': [
            'Observe plant for symptoms',
            'Consult local extension service',
            'Take multiple leaf samples'
        ],
        'organic_remedies': [
            'Neem oil spray',
            'Garlic-chili spray'
        ],
        'chemical_control': ['Consult expert before using chemicals'],
        'prevention_tips': [
            'Keep garden clean',
            'Water properly',
            'Use quality soil'
        ]
    }
}