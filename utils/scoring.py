def calculate_regret_score(product, user_need="", user_priority="low_risk"):
    score = 0
    breakdown = {
        "hidden_risk_score": 0,
        "review_risk_score": 0,
        "seller_warranty_score": 0,
        "return_policy_score": 0,
        "price_risk_score": 0,
        "category_specific_score": 0,
        "fit_mismatch_score": 0,
        "priority_adjustment": 0
    }

    risk_factors = []

    user_need_lower = user_need.lower().strip()

    # 1. Hidden risks
    hidden_risks = product.get("known_hidden_risks", [])
    hidden_score = min(len(hidden_risks) * 5, 20)
    score += hidden_score
    breakdown["hidden_risk_score"] = hidden_score

    if hidden_risks:
        risk_factors.append(
            f"Üründe {len(hidden_risks)} adet bilinen gizli risk bulunuyor."
        )

    # 2. Review risk
    reviews = product.get("reviews", [])
    negative_keywords = [
        "kötü", "zayıf", "sorun", "ısın", "uyumlu değil",
        "iade", "pişman", "düşük", "belirsiz", "çalışmadı",
        "kopuyor", "yetersiz", "gecikme", "performans düşüyor",
        "beklediğim", "fark ettim", "önermem", "düşük çıktı",
        "fan sesi", "kalite hissi zayıf"
    ]

    negative_count = 0

    for review in reviews:
        lower_review = review.lower()
        if any(keyword in lower_review for keyword in negative_keywords):
            negative_count += 1

    if reviews:
        negative_ratio = negative_count / len(reviews)
        review_score = min(int(negative_ratio * 20), 20)
    else:
        review_score = 0

    score += review_score
    breakdown["review_risk_score"] = review_score

    if negative_count > 0:
        risk_factors.append(
            f"Yorumların {negative_count}/{len(reviews)} tanesinde riskli veya olumsuz ifade bulundu."
        )

    # 3. Seller and warranty risk
    seller = product.get("seller", {})
    seller_score = 0

    seller_rating = seller.get("rating", 5)
    warranty_type = seller.get("warranty_type", "").lower()

    if seller_rating < 4.0:
        seller_score += 10
        risk_factors.append("Satıcı puanı 4.0 altında olduğu için güven riski var.")
    elif seller_rating < 4.3:
        seller_score += 6
        risk_factors.append("Satıcı puanı orta seviyede, bu yüzden dikkat gerektiriyor.")

    if "satıcı garantili" in warranty_type:
        seller_score += 5
        risk_factors.append("Ürün satıcı garantili; resmi garantiye göre daha riskli olabilir.")
    elif "ithalatçı" in warranty_type:
        seller_score += 4
        risk_factors.append("Ürün ithalatçı garantili; servis ve garanti süreci daha belirsiz olabilir.")

    seller_score = min(seller_score, 15)
    score += seller_score
    breakdown["seller_warranty_score"] = seller_score

    # 4. Return policy risk
    return_policy = seller.get("return_policy", "").lower()
    return_score = 0

    if "ambalaj" in return_policy or "hijyen" in return_policy:
        return_score += 5
        risk_factors.append("İade politikası ambalaj/hijyen şartına bağlı olduğu için iade riski var.")

    score += return_score
    breakdown["return_policy_score"] = return_score

    # 5. Price risk
    price = product.get("price_try", 0)
    avg_price = product.get("market_average_price_try", 0)
    price_score = 0

    if price and avg_price:
        price_difference_ratio = (avg_price - price) / avg_price

        if price_difference_ratio > 0.25:
            price_score += 8
            risk_factors.append("Ürün piyasa ortalamasından çok ucuz; bunun nedeni gizli bir eksiklik olabilir.")
        elif price_difference_ratio > 0.10:
            price_score += 3
            risk_factors.append("Ürün piyasa ortalamasından ucuz; fiyat avantajının sebebi kontrol edilmeli.")

    score += price_score
    breakdown["price_risk_score"] = price_score

    # 6. Category-specific hidden technical risks
    category_score = calculate_category_specific_risk(product, user_need_lower, risk_factors)
    score += category_score
    breakdown["category_specific_score"] = category_score

    # 7. User need mismatch
    fit_score = calculate_fit_mismatch(product, user_need_lower, risk_factors)
    score += fit_score
    breakdown["fit_mismatch_score"] = fit_score

    # 8. Priority adjustment
    priority_score = 0

    if user_priority == "low_risk":
        priority_score += 4
    elif user_priority == "quality":
        priority_score += 3
    elif user_priority == "durability":
        priority_score += 3
    elif user_priority == "price":
        priority_score -= 4

    score += priority_score
    breakdown["priority_adjustment"] = priority_score

    score = max(0, min(score, 100))

    return {
        "score": score,
        "level": get_risk_level(score),
        "decision": get_decision(score),
        "breakdown": breakdown,
        "risk_factors": risk_factors
    }


def calculate_category_specific_risk(product, user_need_lower, risk_factors):
    category = product.get("category", "")
    specs = product.get("technical_specs", {})
    score = 0

    # Laptop özel riskleri
    if category == "laptop":
        gpu = str(specs.get("gpu", "")).lower()
        gpu_tgp = str(specs.get("gpu_tgp_watt", "")).lower()

        if "rtx 4060" in gpu and "45w" in gpu_tgp:
            score += 18
            risk_factors.append(
                "RTX 4060 adı güçlü görünse de 45W TGP değeri performansı ciddi şekilde sınırlayabilir."
            )

        if any(word in user_need_lower for word in ["oyun", "gaming", "fps"]):
            if "45w" in gpu_tgp:
                score += 5
                risk_factors.append(
                    "Kullanıcı oyun amacı belirttiği için düşük GPU watt değeri daha kritik hale geliyor."
                )

    # Tablet kalemi özel riskleri
    if category == "tablet_accessory":
        compatible = str(specs.get("specific_compatibility", "")).lower()
        palm_rejection = str(specs.get("palm_rejection", "")).lower()
        pressure = str(specs.get("pressure_sensitivity", "")).lower()

        if "model listesi verilmemiş" in compatible or "kontrol edilmeli" in compatible:
            score += 8
            risk_factors.append("Cihaz uyumluluğu net değil; kullanıcı kendi modeliyle uyumu kontrol etmeli.")

        if "yok" in palm_rejection or "belirtilmemiş" in palm_rejection:
            score += 7
            risk_factors.append("Palm rejection desteği yok veya belirsiz; not alma deneyimi zayıf olabilir.")

        if "yok" in pressure:
            score += 5
            risk_factors.append("Basınç hassasiyeti yok; çizim veya detaylı yazım için uygun olmayabilir.")

    # Şarj adaptörü özel riskleri
    if category == "phone_accessory":
        original = str(specs.get("original_product", "")).lower()
        pps = str(specs.get("pps_support", "")).lower()
        cable = str(specs.get("cable_included", "")).lower()

        if "muadil" in original or "hayır" in original:
            score += 8
            risk_factors.append("Ürün muadil görünüyor; orijinal aksesuar performansı beklenmemeli.")

        if "belirtilmemiş" in pps:
            score += 7
            risk_factors.append("PPS desteği belirtilmemiş; bazı Samsung cihazlarda tam hızlı şarj çalışmayabilir.")

        if "hayır" in cable:
            score += 4
            risk_factors.append("Kablo dahil değil; toplam maliyet göründüğünden yüksek olabilir.")

    # Kulaklık özel riskleri
    if category == "earbuds":
        anc = str(specs.get("anc", "")).lower()
        return_restriction = str(specs.get("return_restriction", "")).lower()

        if "yok" in anc:
            score += 5
            risk_factors.append("Gürültü azaltma ifadesi ANC anlamına gelmiyor olabilir.")

        if "hijyen" in return_restriction:
            score += 5
            risk_factors.append("Kulaklık hijyen ürünü olduğu için iade süreci zor olabilir.")

        if any(word in user_need_lower for word in ["ders", "toplantı", "mikrofon"]):
            score += 7
            risk_factors.append("Kullanıcı ders/toplantı amacı belirttiği için mikrofon kalitesi kritik.")

    return min(score, 25)


def calculate_fit_mismatch(product, user_need_lower, risk_factors):
    if not user_need_lower:
        return 0

    not_good_for = [item.lower() for item in product.get("not_good_for", [])]
    score = 0

    for bad_case in not_good_for:
        for word in user_need_lower.split():
            if word in bad_case:
                score += 10
                risk_factors.append(
                    f"Kullanım amacı ile ürünün zayıf olduğu alan çakışıyor: '{bad_case}'."
                )
                return min(score, 15)

    return score


def get_risk_level(score):
    if score <= 30:
        return "DUSUK"
    elif score <= 55:
        return "ORTA"
    elif score <= 80:
        return "YUKSEK"
    else:
        return "COK_YUKSEK"


def get_decision(score):
    if score <= 30:
        return "ALINABILIR"
    elif score <= 55:
        return "TEKRAR_DUSUN"
    elif score <= 80:
        return "ALTERNATIF_BAK"
    else:
        return "ALMA"