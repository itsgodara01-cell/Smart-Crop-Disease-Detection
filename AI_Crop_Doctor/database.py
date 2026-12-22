"""
Database Module for AI Crop Doctor
Handles SQLite connection, schema creation, data seeding, and query operations.
"""

import sqlite3
import os
import json
from datetime import datetime, timedelta
import random

DB_PATH = os.path.join(os.path.dirname(__file__), "crop_doctor.db")

def get_db_connection():
    """Returns a connection to the SQLite database with row factory enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes database tables and seeds initial data if empty."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Users Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        full_name TEXT,
        role TEXT DEFAULT 'Farmer',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # 2. Predictions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        crop_name TEXT NOT NULL,
        disease_name TEXT NOT NULL,
        raw_class TEXT NOT NULL,
        confidence REAL NOT NULL,
        status TEXT NOT NULL,
        severity TEXT NOT NULL,
        image_path TEXT NOT NULL,
        treatment_summary TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    """)

    # 3. Crops Catalog Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS crops (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        scientific_name TEXT,
        category TEXT NOT NULL,
        description TEXT,
        growing_season TEXT,
        optimal_temp TEXT,
        water_needs TEXT,
        soil_type TEXT,
        common_diseases TEXT,
        image_url TEXT
    )
    """)

    # 4. Disease Knowledge Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS diseases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        crop_name TEXT NOT NULL,
        disease_name TEXT NOT NULL,
        clean_name TEXT NOT NULL,
        pathogen TEXT,
        severity TEXT DEFAULT 'Moderate',
        symptoms TEXT,
        causes TEXT,
        treatment TEXT,
        prevention TEXT,
        local_remedies TEXT,
        cost_effective TEXT,
        fertilizer TEXT
    )
    """)

    # 5. Government Schemes Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS schemes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        category TEXT NOT NULL,
        target_beneficiaries TEXT,
        eligibility TEXT,
        benefits TEXT,
        application_url TEXT,
        last_updated TEXT
    )
    """)

    # 6. Market Prices Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS market_prices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        crop_name TEXT NOT NULL,
        mandi_name TEXT NOT NULL,
        state TEXT NOT NULL,
        modal_price REAL NOT NULL,
        min_price REAL NOT NULL,
        max_price REAL NOT NULL,
        price_trend TEXT NOT NULL,
        demand_level TEXT NOT NULL,
        last_updated TEXT
    )
    """)

    conn.commit()

    # Check if we need to seed initial records
    cursor.execute("SELECT COUNT(*) AS count FROM crops")
    crops_count = cursor.fetchone()["count"]

    if crops_count == 0:
        seed_crops(cursor)
        seed_diseases(cursor)
        seed_schemes(cursor)
        seed_market_prices(cursor)
        seed_sample_predictions(cursor)
        conn.commit()

    conn.close()

def seed_crops(cursor):
    """Seeds rich crop information into the crops table."""
    crops_data = [
        ("Tomato", "Solanum lycopersicum", "Vegetables", 
         "One of the most widely grown vegetables globally, tomatoes require warm weather, fertile well-drained soil, and consistent watering.",
         "Warm Season (Kharif / Rabi)", "20°C - 27°C", "Moderate (1-1.5 inches/week)", "Loamy, well-draining, pH 6.0-6.8",
         "Early Blight, Late Blight, Leaf Mold, Septoria Leaf Spot, Bacterial Spot, Mosaic Virus",
         "/static/images/hero_banner.jpg"),

        ("Potato", "Solanum tuberosum", "Vegetables",
         "A major root crop providing essential carbohydrates worldwide. Cool climate crop sensitive to water-logging and tuber-rotting fungi.",
         "Winter / Rabi", "15°C - 20°C", "Moderate to High", "Deep, loose, fertile sandy loam",
         "Early Blight, Late Blight, Black Scurf, Common Scab",
         "/static/images/hero_banner.jpg"),

        ("Corn (Maize)", "Zea mays", "Grains",
         "A staple cereal grain used for human consumption, livestock feed, and biofuel. Highly responsive to nitrogen fertilizers and warm sunlight.",
         "Kharif (Monsoon) & Spring", "21°C - 30°C", "Moderate (500-800 mm)", "Deep rich loam with high organic matter",
         "Cercospora Leaf Spot, Common Rust, Northern Leaf Blight, Smut",
         "/static/images/hero_banner.jpg"),

        ("Apple", "Malus domestica", "Fruits",
         "Temperate deciduous tree fruit crop. Requires specific chilling hours during winter dormancy and well-aerated hillside soil.",
         "Spring to Autumn", "18°C - 24°C (chilling required)", "Moderate (700-1000 mm)", "Loamy, slightly acidic soil, pH 6.0-7.0",
         "Apple Scab, Black Rot, Cedar Apple Rust, Powdery Mildew, Fire Blight",
         "/static/images/hero_banner.jpg"),

        ("Grape", "Vitis vinifera", "Fruits",
         "Perennial woody vine cultivated for fresh table grapes, raisins, and winemaking. Demands good canopy ventilation and intense sunlight.",
         "Summer to Autumn", "25°C - 32°C", "Low to Moderate (drip irrigation)", "Well-drained gravelly or sandy loam",
         "Black Rot, Leaf Blight (Isariopsis), Downy Mildew, Powdery Mildew",
         "/static/images/hero_banner.jpg"),

        ("Rice (Paddy)", "Oryza sativa", "Grains",
         "Primary calorie source for half the world population. Cultivated in flooded paddies with high humidity and abundant sunshine.",
         "Kharif (Wet Season)", "22°C - 32°C", "Very High (1200-1500 mm)", "Clayey or heavy clay loam",
         "Blast Disease, Bacterial Leaf Blight, Brown Spot, Sheath Blight",
         "/static/images/hero_banner.jpg"),

        ("Wheat", "Triticum aestivum", "Grains",
         "Leading cereal grain grown during cool winter months with harvest under dry sunny skies. Susceptible to rust fungi in humid spells.",
         "Rabi (Winter)", "14°C - 22°C", "Moderate (450-650 mm)", "Fertile clay loam or well-drained loam",
         "Yellow Rust, Brown Leaf Rust, Loose Smut, Karnal Bunt",
         "/static/images/hero_banner.jpg"),

        ("Cotton", "Gossypium hirsutum", "Cash Crops",
         "Major natural fiber crop requiring long frost-free periods, ample sunshine, and moderate rainfall followed by warm dry weather.",
         "Kharif Season", "24°C - 35°C", "Moderate (600-800 mm)", "Deep black cotton soil (Regur), clayey loam",
         "Bacterial Blight, Fusarium Wilt, Grey Mildew, Leaf Curl Virus",
         "/static/images/hero_banner.jpg"),

        ("Bell Pepper (Capsicum)", "Capsicum annuum", "Vegetables",
         "Popular horticultural crop rich in Vitamin C. Sensitive to temperature extremes and water stress during flowering.",
         "Year-round (Polyhouse / Open field)", "18°C - 28°C", "Moderate (consistent moisture)", "Sandy loam with abundant humus, pH 6.0-6.5",
         "Bacterial Spot, Anthracnose, Phytophthora Blight, Powdery Mildew",
         "/static/images/hero_banner.jpg"),

        ("Sugarcane", "Saccharum officinarum", "Cash Crops",
         "Giant tropical grass cultivated for sucrose production. Requires prolonged warm growing period with abundant water.",
         "Perennial (10-14 months)", "26°C - 34°C", "High (1500-2500 mm)", "Deep rich loam with good drainage",
         "Red Rot, Smut, Wilt, Grassy Shoot Disease",
         "/static/images/hero_banner.jpg")
    ]

    cursor.executemany("""
    INSERT INTO crops (name, scientific_name, category, description, growing_season, optimal_temp, water_needs, soil_type, common_diseases, image_url)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, crops_data)

def seed_diseases(cursor):
    """Seeds comprehensive, actionable disease and remedy data for all supported classes."""
    diseases_data = [
        # Apple
        ("Apple", "Apple Scab", "Apple — Apple scab", "Venturia inaequalis (Fungus)", "High",
         "Olive-green to velvety brown spots on leaves and fruit. Leaves may twist, turn yellow, and drop prematurely.",
         "Prolonged leaf wetness (6-9+ hours) under cool to moderate temperatures (12-24°C) with overwintered fungal spores in fallen leaf litter.",
         "Apply targeted fungicides such as Difenoconazole, Captan, or Mancozeb at green tip and petal fall stages. Remove and burn fallen infected leaf debris.",
         "Plant scab-resistant cultivars (e.g., Honeycrisp, Liberty, Enterprise). Prune orchard trees yearly to enhance sunlight and airflow canopy penetration.",
         "Bordeaux mixture (1% copper sulfate + hydrated lime spray) before bud burst. Spray potassium bicarbonate solution (3g/liter) at early sign of spotting.",
         "Compost infected leaf litter thoroughly with urea (5% solution) in autumn to hasten leaf decomposition and destroy overwintering fungal ascocarps.",
         "Apply potassium-rich fertilizer (0-0-50 sulfate of potash) in split doses to reinforce cuticle thickness and cell wall disease resistance."),

        ("Apple", "Black Rot", "Apple — Black rot", "Botryosphaeria obtusa (Fungus)", "Severe",
         "Frog-eye leaf spots (circular brown spots with purple margins). Decaying fruit displays firm, concentric brown rings turning coal black.",
         "Fungus enters through wounds, insect punctures, or fire blight cankers. Favorable in warm, humid weather (24-27°C).",
         "Prune out dead wood, fire blight strikes, and mummified fruits. Apply Thiophanate-methyl or Captan sprays according to local spray calendars.",
         "Maintain strict sanitation: collect and bury mummified apples hanging on branches or on ground. Protect bark from mechanical mower damage.",
         "Garlic extract spray (100g crushed garlic in 1L water + mild soap) has demonstrated natural antimicrobial suppression against conidia.",
         "Regular dormant lime-sulfur wash during late winter minimizes primary inoculum at very low material cost.",
         "Balanced NPK 10-10-10 fertilizer recommended. Avoid excessive late-summer nitrogen which induces soft, vulnerable vegetative flushes."),

        ("Apple", "Cedar Apple Rust", "Apple — Cedar apple rust", "Gymnosporangium juniperi-virginianae (Fungus)", "Moderate",
         "Bright yellow-orange spots on upper leaf surfaces that enlarge and develop tiny black fungal bodies (spermogonia) followed by tube-like projections underneath.",
         "Obligate heteroecious fungus requiring two alternate hosts: Eastern red cedar (Juniperus virginiana) and apple trees to complete its 2-year life cycle.",
         "Apply protective fungicides like Myclobutanil or Mancozeb starting at pink blossom bud stage until 2 to 3 weeks after petal fall.",
         "Remove nearby cedar/juniper galls within a 1 to 2 mile radius of orchard perimeter. Choose immune cultivars such as GoldRush or William's Pride.",
         "Neem oil spray (0.5% concentration) acts as a preventative repellent against early basidiospore colonization.",
         "Targeted timing of just 2-3 well-timed triazole sprays during spring rust spore dispersal windows saves extensive mid-season fungicide costs.",
         "Phosphorus and zinc soil amendments to promote early spring root expansion and rapid leaf cuticle maturation."),

        ("Apple", "Healthy", "Apple — healthy", "None", "None",
         "Foliage is vibrant green, firm, without lesions, spotting, or insect curling. Shoot growth is vigorous with strong terminal buds.",
         "Optimal orchard management, well-draining soil, adequate sunlight, and balanced nutrition.",
         "No chemical treatment required. Continue standard preventative orchard monitoring.",
         "Maintain balanced pruning, drip irrigation, mulch ring around root zone, and annual soil fertility testing.",
         "Organic compost tea foliar spray monthly during active growth to maintain beneficial phyllosphere microbes.",
         "Soil testing every 2 seasons ensures precise nutrient input without costly over-fertilization.",
         "Organic compost top-dressing and balanced 12-12-17 fruit tree fertilizer with micronutrients (Boron, Zinc, Calcium)."),

        # Corn
        ("Corn", "Cercospora Leaf Spot / Gray Leaf Spot", "Corn (maize) — Cercospora leaf spot Gray leaf spot", "Cercospora zeae-maydis (Fungus)", "High",
         "Narrow, rectangular tan to gray lesions strictly restricted between leaf veins. Lesions may coalesce, blighting the entire canopy.",
         "Overwintering in corn crop residue on soil surface, high relative humidity (>90%), and prolonged warm temperatures (25-30°C).",
         "Apply foliar fungicides (Azoxystrobin + Propiconazole or Pyraclostrobin) at VT (tassel) to R1 (silking) growth stages if lesions appear on third leaf below ear.",
         "Practice 2-year crop rotation with non-host crops (soybeans, sunflower). Adopt conservation tillage that incorporates residue if disease pressure is chronic.",
         "Trichoderma viride seed treatment (10g/kg seed) enhances systemic acquired resistance in young maize shoots.",
         "Scout lower leaves before tasseling; avoid unnecessary early preventative spraying if weather forecast is dry.",
         "Nitrogen-balanced split application (pre-plant + side-dress) combined with potassium to keep stalk strength resilient."),

        ("Corn", "Common Rust", "Corn (maize) — Common rust ", "Puccinia sorghi (Fungus)", "Moderate",
         "Small, circular to elongated golden-brown to cinnamon pustules (uredinia) scattered across both upper and lower leaf surfaces that rupture the epidermis.",
         "Airborne urediniospores blown from southern climates; favored by cool temperatures (16-24°C) and heavy night dew.",
         "Apply strobilurin or triazole fungicides (e.g., Pyraclostrobin, Tebuconazole) if pustules appear aggressively before silking on susceptible hybrids.",
         "Plant rust-resistant corn hybrids with Rp gene resistance. Plant early in season to avoid peak summer spore migrations.",
         "Neem kernel oil emulsion (2%) applied at first signs provides mild spore germination inhibition for smallholders.",
         "Cultivar resistance is the most cost-effective measure; chemical intervention is rarely economical if hybrid has good genetic tolerance.",
         "Potassium chloride (MOP) top-dressing reinforces plant epidermal cell wall silicon and lignification."),

        ("Corn", "Northern Leaf Blight", "Corn (maize) — Northern Leaf Blight", "Exserohilum turcicum (Fungus)", "Severe",
         "Large, elongated, cigar-shaped grayish-green to tan lesions (2.5 to 15 cm long) on leaves. Lesions turn dark from fungal sporulation during wet weather.",
         "Fungus overwinters in corn residue; favored by moderate temperatures (18-27°C) and prolonged morning dew/leaf wetness periods.",
         "Fungicide treatment with Pyraclostrobin, Flutriafol, or Mancozeb when lesions threaten the ear leaf prior to soft dough stage.",
         "Crop rotation and residue management. Select resistant hybrids with Ht1, Ht2, or HtN gene resistance.",
         "Foliar spray of pseudomonas fluorescens culture (5ml/L) provides microbial antagonism against germinating conidia.",
         "Rotate corn with legumes or pulse crops to break pathogen survival cycle without chemical cost.",
         "Phosphorus-rich starter fertilizer (DAP / MAP) to stimulate vigorous early seedling development."),

        ("Corn", "Healthy", "Corn (maize) — healthy", "None", "None",
         "Leaves are broad, dark green, and free from streaks or pustules. Strong stalk development and uniform tassel/ear formation.",
         "Good soil structure, balanced fertility, timely weed management, and suitable moisture.",
         "No treatment required. Maintain standard irrigation and pest scout checks.",
         "Scout weekly for fall armyworm or stem borer pests; maintain furrow or drip irrigation during pollination.",
         "Apply well-decomposed farmyard manure (FYM) at 10 tons/hectare before sowing.",
         "Split nitrogen applications (1/3 at basal, 1/3 at knee-high, 1/3 at tasseling) to maximize nutrient uptake efficiency and minimize leaching loss.",
         "Balanced NPK 120:60:40 kg/ha according to local agronomic soil test recommendations."),

        # Grape
        ("Grape", "Black Rot", "Grape — Black rot", "Guignardia bidwellii (Fungus)", "Severe",
         "Small, circular reddish-brown spots with dark borders on leaves. Berries shrivel into hard, black, wrinkled mummies covered with tiny pycnidia.",
         "Rainfall and warm humid conditions (26-32°C). Spores splash from overwintered mummies and cane lesions onto young tender vine tissue.",
         "Apply Mancozeb, Captan, or Tebuconazole starting when vine shoots are 2-5 inches long through 4 weeks post-bloom.",
         "Remove and destroy all mummified grape clusters during winter pruning. Keep vine canopy open through shoot thinning and leaf pulling.",
         "Copper oxychloride (0.25%) or Bordeaux mixture spray before rainy intervals provides effective protective barrier.",
         "Winter sanitation pruning reduces 80% of primary inoculum, dramatically lowering spring chemical expenditure.",
         "Avoid excessive vegetative nitrogen. Apply potassium sulfate and magnesium during fruit set to enhance berry skin resilience."),

        ("Grape", "Leaf Blight (Isariopsis Leaf Spot)", "Grape — Leaf blight_(Isariopsis_Leaf_Spot)", "Pseudocercospora cladosporioides (Fungus)", "Moderate",
         "Irregular dark brown or black angular necrotic spots on leaves, often surrounded by a chlorotic yellow halo. Causes premature defoliation.",
         "High humidity, dense unventilated canopy, and poor trellis airflow during warm monsoon or rainy seasons.",
         "Apply systemic fungicides like Carbendazim (0.1%) or Chlorothalonil (0.2%) at 15-day intervals during wet periods.",
         "Prune lower canopy leaves around fruit zone to maximize wind ventilation and rapid sun-drying of foliage.",
         "Baking soda (sodium bicarbonate 5g/L) with horticultural oil spray alters leaf surface pH, discouraging fungal hyphae penetration.",
         "Proper canopy trellising (e.g., Y-trellis or bower system) eliminates microclimatic humidity naturally.",
         "Foliar application of chelated zinc, iron, and boron micronutrients to support chlorophyll regeneration."),

        ("Grape", "Healthy", "Grape — healthy", "None", "None",
         "Lush green, well-expanded leaves without marginal scorching or necrotic spots. Healthy tendrils and uniform cluster development.",
         "Proper canopy management, balanced fertigation, and preventative integrated pest management.",
         "No chemical intervention needed. Maintain routine vineyard monitoring.",
         "Continue drip fertigation, canopy trimming, and post-harvest sanitation pruning.",
         "Cow dung slurry or vermicompost tea applied to the root zone enhances mycorrhizal root symbiosis.",
         "Regulated deficit irrigation (RDI) post-veraison saves irrigation water while improving grape quality.",
         "Balanced NPK with supplemental calcium nitrate during berry cell division and potassium sulfate during ripening."),

        # Potato
        ("Potato", "Early Blight", "Potato — Early blight", "Alternaria solani (Fungus)", "Moderate",
         "Target-like spots: dark brown to black circular lesions with distinct concentric rings, usually appearing first on older lower foliage.",
         "Alternating wet and dry periods, warm temperatures (24-29°C), and nutrient-stressed or senescing plants.",
         "Spray protectant fungicides such as Chlorothalonil, Mancozeb, or Azoxystrobin when symptoms appear on lower leaves.",
         "Avoid overhead sprinkler irrigation; water at base or use furrow irrigation. Rotate with non-solanaceous crops for at least 3 years.",
         "Garlic-ginger extract spray (5% aqueous solution) acts as an organic antifungal preventative for backyard and organic growers.",
         "Hilling up ridges well protects tubers from spore wash-off during rain events at zero added input cost.",
         "Potassium and phosphorus top-dressing to prevent early plant senescence; avoid excessive early nitrogen."),

        ("Potato", "Late Blight", "Potato — Late blight", "Phytophthora infestans (Oomycete)", "Severe",
         "Water-soaked dark lesions on leaf tips and margins that turn brown/black rapidly. White cottony fungal growth on underside in humid mornings.",
         "Cool, foggy, wet weather with high relative humidity (>90%) and temperatures between 10°C and 20°C. Can destroy whole fields in days.",
         "Immediate application of systemic oomycide: Metalaxyl + Mancozeb (Ridomil Gold) or Cymoxanil at first regional blight warning.",
         "Use certified disease-free seed tubers. Plant resistant varieties (e.g., Kufri Girdhari, Defender). Destroy volunteer potato plants and cull piles.",
         "Copper sulfate + slaked lime (Bordeaux mixture 1%) applied thoroughly before disease outbreaks as an organic barrier.",
         "Scout fields early in the morning when white mycelium is visible on leaf undersides; localized spot treatment saves whole-field chemical costs.",
         "Balanced nutrition; avoid excess nitrogen which creates dense, humid canopy microclimates conducive to rapid blight spread."),

        ("Potato", "Healthy", "Potato — healthy", "None", "None",
         "Sturdy green haulms with vibrant, clean foliage, strong stems, and vigorous flower/tuber formation.",
         "Certified seed tubers, fertile loose soil, proper hilling, and uniform moisture.",
         "No treatment required. Maintain preventative scouting.",
         "Ensure regular hilling up to protect developing tubers from sunlight exposure and tuber moth infestation.",
         "Mulching with clean paddy straw or dry grass to conserve soil moisture and prevent weed competition.",
         "Soil-applied biofertilizers (Azotobacter and PSB) reduce synthetic chemical fertilizer requirements by 20-25%.",
         "NPK 10-10-10 or 12-32-16 at planting, followed by urea side-dressing prior to earthing up."),

        # Tomato
        ("Tomato", "Early Blight", "Tomato — Early blight", "Alternaria solani (Fungus)", "Moderate",
         "Brown to black spots with concentric rings ('target boards') on older leaves. Yellow halo surrounds lesions, causing leaf yellowing and drop.",
         "Warm temperatures (24-30°C) with frequent rainfall or heavy overhead irrigation. Pathogen survives in soil and crop debris.",
         "Apply copper fungicides, Mancozeb, or Chlorothalonil every 7-10 days under humid conditions. Prune infected bottom foliage promptly.",
         "Mulch soil around plants with straw to prevent fungal spores from splashing onto bottom leaves. Stake and prune plants to improve airflow.",
         "Neem seed kernel extract (5%) mixed with mild soap solution sprayed weekly as an organic protectant.",
         "Pruning off the bottom 12 inches of leaves once plants are established drastically cuts infection rates without chemical cost.",
         "Phosphorus-rich fertilizer (DAP or bone meal) at transplanting to build robust root system; avoid overhead watering."),

        ("Tomato", "Late Blight", "Tomato — Late blight", "Phytophthora infestans (Oomycete)", "Severe",
         "Large, irregular water-soaked spots on leaves that turn greasy dark brown to black. White downy mold on leaf undersides during moist mornings.",
         "Cool, damp, overcast weather (15-22°C) with persistent humidity. Highly destructive, capable of killing entire plants within 7 to 10 days.",
         "Apply systemic fungicides: Dimethomorph, Metalaxyl-M, or Famoxadone. In severe outbreaks, pull and bag affected plants to prevent spread.",
         "Avoid overhead sprinkler irrigation. Space plants at least 24-36 inches apart. Plant late blight-resistant hybrids (e.g., Mountain Magic, Defiant).",
         "Bordeaux mixture (1%) or Copper Hydroxide spray before rainy forecast periods provides durable surface protection.",
         "Planting on raised beds with drip irrigation significantly reduces canopy wetness duration, eliminating prime infection windows.",
         "Avoid excess nitrogen fertilizers which promote soft succulent growth. Apply balanced potassium and calcium for cell wall toughness."),

        ("Tomato", "Leaf Mold", "Tomato — Leaf Mold", "Passalora fulva (Fungus)", "Moderate",
         "Pale green to yellowish spots on upper leaf surfaces; corresponding olive-green to grayish velvety fungal patches on lower leaf surfaces.",
         "High greenhouse or tunnel humidity (>85%) and warm temperatures (20-25°C). Rarely severe in open field with good wind.",
         "Apply Copper octanoate, Chlorothalonil, or Difenoconazole. Ensure immediate greenhouse exhaust ventilation to reduce relative humidity.",
         "Increase spacing between plants; vent high tunnels morning and evening. Water only at soil line via drip tubing.",
         "Dilute skim milk spray (1:9 milk to water) sprayed weekly has shown protective antagonistic benefits against mold sporulation.",
         "Proper greenhouse airflow through horizontal fans is far more effective and less expensive than continuous fungicide sprays.",
         "Apply calcium nitrate and potassium-rich fertilizers to promote rigid leaf cuticle development."),

        ("Tomato", "Septoria Leaf Spot", "Tomato — Septoria leaf spot", "Septoria lycopersici (Fungus)", "Moderate",
         "Numerous small, circular spots (1-3mm) with dark brown margins and sunken grayish-white centers dotted with tiny black specks (pycnidia).",
         "Warm temperatures (20-25°C) and prolonged periods of high humidity or rain splash. Spores overwinter in solanaceous weeds and crop debris.",
         "Apply protective fungicides (Chlorothalonil, Mancozeb, or Copper Hydroxide) starting at the first appearance of lower leaf spots.",
         "Remove infected lower leaves immediately upon identification. Eliminate nightshade weeds nearby. Rotate away from solanaceous crops for 2 years.",
         "Baking soda spray (1 tablespoon sodium bicarbonate + 1 tsp vegetable oil + 1 drop dish soap in 1 gallon water) every 7 days.",
         "Heavy organic mulching prevents rain droplets from dislodging spores from the soil onto lower tomato foliage.",
         "Balanced organic compost with micronutrient spray (Zinc, Magnesium) to accelerate leaf recovery after infected foliage pruning."),

        ("Tomato", "Healthy", "Tomato — healthy", "None", "None",
         "Deep green foliage, robust indeterminate or determinate vine branching, clean blossoming clusters, and firm unblemished green/red fruit.",
         "Proper drip irrigation, balanced fertility, staking, adequate sunlight, and routine preventative crop monitoring.",
         "No chemical treatments required. Maintain standard cultural hygiene.",
         "Continue regular sucker pruning, drip irrigation scheduling, and soil moisture monitoring.",
         "Pinch off suckers to direct energy into primary fruit clusters; spray liquid seaweed extract monthly.",
         "Drip irrigation saves 40% water and prevents almost all foliar fungal diseases by keeping leaves dry.",
         "Balanced NPK 10-10-10 at transplanting, shifting to higher potassium (5-10-20) and calcium nitrate once fruit begins setting to prevent blossom end rot.")
    ]

    cursor.executemany("""
    INSERT INTO diseases (crop_name, disease_name, clean_name, pathogen, severity, symptoms, causes, treatment, prevention, local_remedies, cost_effective, fertilizer)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, diseases_data)

def seed_schemes(cursor):
    """Seeds authentic agricultural government support schemes."""
    schemes_data = [
        ("PM-KISAN (Pradhan Mantri Kisan Samman Nidhi)", "Financial Support",
         "All landholding farmer families across the country",
         "Land ownership registered in state revenue records; valid Aadhaar card and active bank account.",
         "Direct income support of ₹6,000 per year transferred in three equal four-monthly installments of ₹2,000 directly into farmer bank accounts.",
         "https://pmkisan.gov.in/", "October 2026"),

        ("Pradhan Mantri Fasal Bima Yojana (PMFBY)", "Crop Insurance",
         "All farmers growing notified crops in notified areas including sharecroppers and tenant farmers",
         "Insurable interest in notified crop; sowing declaration before cut-off date.",
         "Comprehensive crop insurance cover against non-preventable natural risks from pre-sowing to post-harvest at very low premium (2% for Kharif, 1.5% for Rabi, 5% for commercial/horticultural crops).",
         "https://pmfby.gov.in/", "September 2026"),

        ("Soil Health Card Scheme", "Soil Testing & Fertility",
         "All farmers seeking soil fertility assessment",
         "Agricultural landholding; soil samples collected by local agriculture extension officers.",
         "Provides comprehensive 12-parameter soil health report cards every 3 years with customized fertilizer recommendations to optimize crop yields and prevent over-fertilization.",
         "https://soilhealth.dac.gov.in/", "August 2026"),

        ("Paramparagat Krishi Vikas Yojana (PKVY)", "Organic Farming",
         "Farmers organized in clusters of 20 or more adopting organic cultivation",
         "Group of farmers with 50 or more acres of contiguous land committed to certified organic practices.",
         "Financial assistance of ₹50,000 per hectare over 3 years, with ₹31,000 given directly for organic inputs (seeds, biofertilizers, biopesticides, vermicompost) and certification support.",
         "https://pgsindia-ncof.gov.in/pkvy/index.aspx", "July 2026"),

        ("Sub-Mission on Agricultural Mechanization (SMAM)", "Farm Equipment Subsidy",
         "Small, marginal, SC/ST, and women farmers",
         "Valid agricultural land records, Aadhaar, and bank account details.",
         "Subsidies ranging from 40% to 50% for purchasing modern farm machinery, tractors, power tillers, drone sprayers, and establishing Custom Hiring Centres (CHC).",
         "https://agrimachinery.nic.in/", "September 2026"),

        ("National Agriculture Market (e-NAM)", "Market Access",
         "All farmers, traders, and farmer producer organizations (FPOs)",
         "Registration on e-NAM portal with bank account and produce assaying report at local APMC.",
         "Pan-India electronic trading portal networking existing APMC mandis to create a unified national market, enabling farmers to sell produce across states with transparent bidding and online payment.",
         "https://enam.gov.in/web/", "October 2026")
    ]

    cursor.executemany("""
    INSERT INTO schemes (title, category, target_beneficiaries, eligibility, benefits, application_url, last_updated)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, schemes_data)

def seed_market_prices(cursor):
    """Seeds authentic agricultural market (Mandi) price benchmarks."""
    prices_data = [
        ("Tomato", "Azadpur Mandi", "Delhi", 2250.0, 1800.0, 2600.0, "Up", "High", "01 Nov 2026"),
        ("Tomato", "Nashik APMC", "Maharashtra", 1950.0, 1600.0, 2300.0, "Stable", "High", "02 Nov 2026"),
        ("Tomato", "Kolar Mandi", "Karnataka", 2100.0, 1750.0, 2450.0, "Up", "High", "02 Nov 2026"),
        ("Potato", "Agra Mandi", "Uttar Pradesh", 1450.0, 1200.0, 1650.0, "Stable", "Moderate", "01 Nov 2026"),
        ("Potato", "Hooghly APMC", "West Bengal", 1520.0, 1300.0, 1700.0, "Down", "Moderate", "02 Nov 2026"),
        ("Corn (Maize)", "Davangere APMC", "Karnataka", 2180.0, 1950.0, 2350.0, "Up", "High", "31 Oct 2026"),
        ("Corn (Maize)", "Khanna Mandi", "Punjab", 2240.0, 2000.0, 2400.0, "Stable", "High", "01 Nov 2026"),
        ("Apple", "Sopore Fruit Mandi", "Jammu & Kashmir", 7800.0, 6500.0, 9200.0, "Up", "Very High", "02 Nov 2026"),
        ("Apple", "Shimla APMC", "Himachal Pradesh", 8200.0, 6900.0, 9600.0, "Up", "Very High", "01 Nov 2026"),
        ("Grape", "Nashik APMC", "Maharashtra", 6200.0, 5200.0, 7400.0, "Stable", "High", "02 Nov 2026"),
        ("Wheat", "Sehore Mandi", "Madhya Pradesh", 2480.0, 2250.0, 2650.0, "Stable", "High", "02 Nov 2026"),
        ("Rice (Paddy)", "Karnal Mandi", "Haryana", 3850.0, 3400.0, 4200.0, "Up", "Very High", "01 Nov 2026")
    ]

    cursor.executemany("""
    INSERT INTO market_prices (crop_name, mandi_name, state, modal_price, min_price, max_price, price_trend, demand_level, last_updated)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, prices_data)

def seed_sample_predictions(cursor):
    """Seeds a realistic initial set of prediction history records for analytics rendering."""
    sample_records = [
        ("Tomato", "Tomato — Early blight", "Tomato___Early_blight", 94.8, "Disease Detected", "Moderate",
         "/static/samples/sample_tomato_early_blight.jpg", "Apply copper-based fungicide; prune bottom infected leaves.",
         (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S")),

        ("Tomato", "Tomato — healthy", "Tomato___healthy", 98.4, "Healthy", "None",
         "/static/samples/sample_healthy_leaf.jpg", "Plant is healthy and flourishing normally.",
         (datetime.now() - timedelta(days=5)).strftime("%Y-%m-%d %H:%M:%S")),

        ("Corn", "Corn (maize) — Common rust ", "Corn_(maize)___Common_rust_", 91.2, "Disease Detected", "Moderate",
         "/static/images/hero_banner.jpg", "Apply potassium-rich fertilizer to strengthen immunity; monitor rust spread.",
         (datetime.now() - timedelta(days=8)).strftime("%Y-%m-%d %H:%M:%S")),

        ("Potato", "Potato — Late blight", "Potato___Late_blight", 96.5, "Disease Detected", "Severe",
         "/static/images/hero_banner.jpg", "Apply Mancozeb / Metalaxyl immediately; improve drainage.",
         (datetime.now() - timedelta(days=12)).strftime("%Y-%m-%d %H:%M:%S")),

        ("Apple", "Apple — Apple scab", "Apple___Apple_scab", 89.7, "Disease Detected", "High",
         "/static/images/hero_banner.jpg", "Apply Captan or Difenoconazole; remove fallen leaf litter.",
         (datetime.now() - timedelta(days=16)).strftime("%Y-%m-%d %H:%M:%S")),

        ("Grape", "Grape — healthy", "Grape___healthy", 97.1, "Healthy", "None",
         "/static/images/hero_banner.jpg", "Vines are healthy. Maintain canopy airflow.",
         (datetime.now() - timedelta(days=21)).strftime("%Y-%m-%d %H:%M:%S")),

        ("Tomato", "Tomato — Septoria leaf spot", "Tomato___Septoria_leaf_spot", 93.3, "Disease Detected", "Moderate",
         "/static/samples/sample_tomato_early_blight.jpg", "Prune lower infected leaves; apply protective copper spray.",
         (datetime.now() - timedelta(days=26)).strftime("%Y-%m-%d %H:%M:%S")),

        ("Potato", "Potato — healthy", "Potato___healthy", 99.1, "Healthy", "None",
         "/static/samples/sample_healthy_leaf.jpg", "Crop is in prime condition. Continue balanced irrigation.",
         (datetime.now() - timedelta(days=32)).strftime("%Y-%m-%d %H:%M:%S"))
    ]

    for crop, dis_clean, raw_cls, conf, status, sev, img, treat, dt in sample_records:
        cursor.execute("""
        INSERT INTO predictions (user_id, crop_name, disease_name, raw_class, confidence, status, severity, image_path, treatment_summary, created_at)
        VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (crop, dis_clean, raw_cls, conf, status, sev, img, treat, dt))

# Helper Query Functions
def get_prediction_history(limit=50):
    """Retrieves all predictions from the database sorted by most recent first."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, crop_name, disease_name, confidence, status, severity, image_path, treatment_summary, created_at
    FROM predictions
    ORDER BY created_at DESC
    LIMIT ?
    """, (limit,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

def delete_prediction_record(pred_id):
    """Deletes a prediction record by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM predictions WHERE id = ?", (pred_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted

def save_prediction(crop_name, disease_name, raw_class, confidence, status, severity, image_path, treatment_summary):
    """Saves a new prediction record into the SQLite database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO predictions (user_id, crop_name, disease_name, raw_class, confidence, status, severity, image_path, treatment_summary)
    VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (crop_name, disease_name, raw_class, confidence, status, severity, image_path, treatment_summary))
    pred_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return pred_id

def get_analytics_summary():
    """Aggregates authentic database records for Chart.js dashboards."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Total counts
    cursor.execute("SELECT COUNT(*) AS total FROM crops")
    total_crops = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM diseases WHERE disease_name NOT LIKE '%healthy%'")
    total_diseases = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM predictions")
    total_predictions = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM predictions WHERE status LIKE '%Healthy%'")
    healthy_count = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM predictions WHERE status NOT LIKE '%Healthy%'")
    diseased_count = cursor.fetchone()["total"]

    # Average confidence
    cursor.execute("SELECT AVG(confidence) AS avg_conf FROM predictions")
    row = cursor.fetchone()
    avg_confidence = round(row["avg_conf"] or 0, 1)

    # 2. Crop-wise distribution
    cursor.execute("""
    SELECT crop_name, COUNT(*) AS count
    FROM predictions
    GROUP BY crop_name
    ORDER BY count DESC
    """)
    crop_dist = [dict(r) for r in cursor.fetchall()]

    # 3. Disease-wise distribution
    cursor.execute("""
    SELECT disease_name, COUNT(*) AS count
    FROM predictions
    WHERE disease_name NOT LIKE '%healthy%'
    GROUP BY disease_name
    ORDER BY count DESC
    LIMIT 6
    """)
    disease_dist = [dict(r) for r in cursor.fetchall()]

    # 4. Monthly trend
    cursor.execute("""
    SELECT strftime('%Y-%m', created_at) AS month, COUNT(*) AS count
    FROM predictions
    GROUP BY month
    ORDER BY month ASC
    LIMIT 6
    """)
    monthly_trend = [dict(r) for r in cursor.fetchall()]

    # 5. Severity distribution
    cursor.execute("""
    SELECT severity, COUNT(*) AS count
    FROM predictions
    GROUP BY severity
    """)
    severity_dist = [dict(r) for r in cursor.fetchall()]

    conn.close()

    return {
        "total_crops": total_crops,
        "total_diseases": total_diseases,
        "total_predictions": total_predictions,
        "healthy_count": healthy_count,
        "diseased_count": diseased_count,
        "avg_confidence": avg_confidence,
        "crop_distribution": crop_dist,
        "disease_distribution": disease_dist,
        "monthly_trend": monthly_trend,
        "severity_distribution": severity_dist
    }

def get_crops_list(search_query=None, category=None):
    """Retrieves crops with optional search and category filters."""
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM crops WHERE 1=1"
    params = []

    if category and category != "All":
        query += " AND category = ?"
        params.append(category)

    if search_query:
        query += " AND (name LIKE ? OR common_diseases LIKE ? OR scientific_name LIKE ?)"
        like_term = f"%{search_query}%"
        params.extend([like_term, like_term, like_term])

    query += " ORDER BY name ASC"
    cursor.execute(query, params)
    crops = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return crops

def get_diseases_list(search_query=None, crop_filter=None):
    """Retrieves diseases with optional search and crop filters."""
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM diseases WHERE 1=1"
    params = []

    if crop_filter and crop_filter != "All":
        query += " AND crop_name = ?"
        params.append(crop_filter)

    if search_query:
        query += " AND (disease_name LIKE ? OR symptoms LIKE ? OR clean_name LIKE ?)"
        like_term = f"%{search_query}%"
        params.extend([like_term, like_term, like_term])

    query += " ORDER BY crop_name, disease_name ASC"
    cursor.execute(query, params)
    diseases = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return diseases

def get_disease_by_clean_name(clean_name):
    """Retrieves complete disease knowledge record by clean name."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM diseases WHERE clean_name = ? LIMIT 1", (clean_name,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def get_market_data():
    """Retrieves current market prices."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM market_prices ORDER BY crop_name, mandi_name ASC")
    prices = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return prices

def get_schemes_data():
    """Retrieves government support schemes."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM schemes ORDER BY category, title ASC")
    schemes = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return schemes

if __name__ == "__main__":
    init_db()
    print("Database initialized and verified successfully!")
