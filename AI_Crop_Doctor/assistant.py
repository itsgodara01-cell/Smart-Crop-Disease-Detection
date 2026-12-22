"""
Agricultural AI Assistant Engine for AI Crop Doctor.
Provides rule-grounded, authoritative plant pathology & agronomy responses.
"""

import re
from database import get_diseases_list, get_crops_list, get_market_data, get_schemes_data

def process_assistant_query(user_message):
    """
    Analyzes the user's agricultural question and returns an intelligent, structured response.
    """
    msg = user_message.lower().strip()
    if not msg:
        return "Hello! I am Dr. Crop, your Agricultural AI Assistant. How can I help you today? You can ask about crop diseases, symptoms, organic remedies, fertilizer schedules, or prevention tips."

    # 1. Greetings & general identity
    if re.search(r'\b(hello|hi|hey|greetings|who are you|what can you do)\b', msg):
        return (
            "Hello! I am **Dr. Crop**, your AI Agricultural Assistant 🌾.\n\n"
            "Here is how I can assist you today:\n"
            "- **Disease Diagnosis Guidance:** Ask about symptoms of Early Blight, Common Rust, Black Rot, etc.\n"
            "- **Treatment & Spray Recommendations:** Chemical fungicides, dosages, and application timing.\n"
            "- **Organic & Local Remedies:** Neem oil spray, Bordeaux mixture, baking soda spray, and bio-control methods.\n"
            "- **Fertilizer & Nutrition:** NPK balancing, micronutrient deficiencies, compost application.\n"
            "- **Prevention Practices:** Crop rotation, drip irrigation, pruning, and resistant varieties.\n\n"
            "Try asking: *'How do I treat Tomato Early Blight?'* or *'What causes Apple Scab?'*"
        )

    # 2. Check for Market / Price Queries
    if re.search(r'\b(market|price|rate|mandi|bhav|cost|apmc)\b', msg):
        prices = get_market_data()
        crops_matched = []
        for p in prices:
            if p["crop_name"].lower() in msg:
                crops_matched.append(p)
        if crops_matched:
            lines = [f"**Current Mandi Price Trends for {crops_matched[0]['crop_name']}** (Source: APMC Records):"]
            for c in crops_matched:
                lines.append(f"- **{c['mandi_name']} ({c['state']})**: Modal Price: **₹{c['modal_price']:.0f}/quintal** (Range: ₹{c['min_price']:.0f} - ₹{c['max_price']:.0f}) | Trend: {c['price_trend']} | Demand: {c['demand_level']}")
            lines.append("\n*Note: Market prices fluctuate daily based on arrivals and quality grading.*")
            return "\n".join(lines)
        else:
            return (
                "You can explore comprehensive Mandi price trends in our **Market Analysis** section. "
                "Major commodities currently tracked include Tomato (₹1,950–₹2,250/qtl), Potato (₹1,450–₹1,520/qtl), Corn/Maize (₹2,180–₹2,240/qtl), and Apple (₹7,800–₹8,200/qtl)."
            )

    # 3. Check for Government Schemes Queries
    if re.search(r'\b(scheme|subsidy|pm kisan|yojana|insurance|fasal bima|grant|government)\b', msg):
        schemes = get_schemes_data()
        return (
            "**Key Government Support Schemes for Farmers:**\n\n"
            "1. **PM-KISAN (Pradhan Mantri Kisan Samman Nidhi):** Direct income support of ₹6,000/year in 3 installments.\n"
            "2. **PM Fasal Bima Yojana (PMFBY):** Comprehensive crop insurance covering natural yield losses at 1.5% - 2% farmer premium.\n"
            "3. **Soil Health Card Scheme:** Free comprehensive soil test and tailored nutrient recommendation every 3 years.\n"
            "4. **SMAM Machinery Subsidy:** 40%–50% subsidy on tractors, sprayers, and farm mechanization equipment.\n\n"
            "Visit the **Government Schemes** tab in the sidebar to review detailed eligibility criteria and official application links."
        )

    # 4. Disease / Crop Specific Guidance
    diseases = get_diseases_list()
    crops = get_crops_list()

    matched_disease = None
    for d in diseases:
        d_name = d["disease_name"].lower()
        clean = d["clean_name"].lower()
        if d_name in msg or clean in msg:
            matched_disease = d
            break

    # If no exact disease match, try matching crop + symptom/blight/rust/scab/spot
    if not matched_disease:
        for c in crops:
            c_name = c["name"].lower()
            if c_name in msg:
                for d in diseases:
                    if d["crop_name"].lower() == c_name:
                        # Check keyword match
                        if any(k in msg for k in ["blight", "rust", "scab", "rot", "spot", "mold", "healthy"]):
                            for k in ["blight", "rust", "scab", "rot", "spot", "mold", "healthy"]:
                                if k in msg and k in d["disease_name"].lower():
                                    matched_disease = d
                                    break
                    if matched_disease:
                        break
            if matched_disease:
                break

    if matched_disease:
        d = matched_disease
        resp = [
            f"### 🌿 Disease Advisory: {d['clean_name']}",
            f"**Pathogen:** {d['pathogen']} | **Severity Level:** {d['severity']}\n",
            f"**🔍 Symptoms:**\n{d['symptoms']}\n",
            f"**⚠️ Favorable Conditions & Causes:**\n{d['causes']}\n",
            f"**💊 Recommended Treatment:**\n{d['treatment']}\n",
            f"**🛡️ Prevention & Cultural Practices:**\n{d['prevention']}\n",
            f"**🍃 Local & Organic Remedies:**\n{d['local_remedies']}\n",
            f"**🌱 Nutrient & Fertilizer Advice:**\n{d['fertilizer']}"
        ]
        return "\n\n".join(resp)

    # 5. General topics: Watering, Fertilizer, Organic remedies
    if "water" in msg or "irrigation" in msg:
        return (
            "**Smart Irrigation Best Practices:**\n\n"
            "1. **Switch to Drip Irrigation:** Delivers moisture directly to roots, reducing foliar fungal infections by up to 80% compared to overhead sprinklers.\n"
            "2. **Water Timing:** Irrigate early morning (6 AM – 9 AM). This allows leaf splashes to dry quickly under the morning sun.\n"
            "3. **Avoid Waterlogging:** Most root rot pathogens (Pythium, Phytophthora) thrive in saturated, un-aerated soil. Ensure raised ridges for root crops like potato.\n"
            "4. **Mulching:** Apply a 2-3 inch layer of organic mulch (straw or dried leaves) to conserve moisture and maintain root temperature."
        )

    if "organic" in msg or "remedy" in msg or "homemade" in msg or "neem" in msg:
        return (
            "**Key Organic & Low-Cost Agricultural Remedies:**\n\n"
            "1. **Neem Oil Spray (0.5%–1%):** Mix 5ml pure cold-pressed neem oil + 2ml liquid soap per liter of water. Effective against sucking pests, aphids, and early fungal spores.\n"
            "2. **Bordeaux Mixture (1%):** 100g Copper Sulfate + 100g Quicklime dissolved in 10 liters of water. Excellent preventative organic barrier against blights and downy mildew.\n"
            "3. **Baking Soda Antifungal Spray:** 1 tablespoon sodium bicarbonate + 1 tsp vegetable oil + 1 drop dish soap in 4 liters of water. Adjusts leaf pH to inhibit spore germination.\n"
            "4. **Trichoderma viride Bio-Control:** Mix 2.5 kg Trichoderma with 100 kg compost/FYM for soil application to prevent soil-borne Fusarium and damping-off."
        )

    if "fertilizer" in msg or "npk" in msg or "manure" in msg:
        return (
            "**Balanced Fertilizer Management (4R Stewardship):**\n\n"
            "- **Right Source:** Use balanced NPK tailored to crop growth stage (High N for vegetative growth, High P for rooting & flowering, High K for disease resistance and fruit quality).\n"
            "- **Right Rate:** Base applications on soil testing rather than guess-work. Over-fertilizing with nitrogen causes soft succulent leaves highly prone to blights.\n"
            "- **Right Time:** Apply split doses (basal, vegetative, and flowering/fruiting).\n"
            "- **Right Place:** Band placement or fertigation directly in the root zone rather than broadcast spreading."
        )

    # Default fallback
    return (
        f"I received your inquiry regarding *'{user_message}'*. "
        "To get precise guidance, you can ask about specific crops (**Tomato, Potato, Corn, Apple, Grape**) "
        "or specific diseases like **Early Blight, Late Blight, Common Rust, or Apple Scab**. "
        "You can also upload a leaf photo to our **Crop Disease Detection** tool for instant AI diagnosis!"
    )
