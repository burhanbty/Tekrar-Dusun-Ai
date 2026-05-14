def generate_agent_trace(product, analysis_result, user_need="", user_priority="low_risk"):
    """
    Ürün ve skor sonucuna göre ajanların ne yaptığını açıklayan trace listesi üretir.
    Bu gerçek bir multi-agent altyapısının MVP gösterimidir.
    """

    trace = []

    product_title = product.get("title", "Bilinmeyen ürün")
    category = product.get("category", "unknown")
    hidden_risks = product.get("known_hidden_risks", [])
    reviews = product.get("reviews", [])
    technical_specs = product.get("technical_specs", {})
    seller = product.get("seller", {})

    score = analysis_result.get("score", 0)
    decision = analysis_result.get("decision", "BILINMIYOR")
    risk_factors = analysis_result.get("risk_factors", [])
    breakdown = analysis_result.get("breakdown", {})

    # 1. Product Agent
    trace.append({
        "agent": "Product Understanding Agent",
        "status": "Tamamlandı",
        "summary": f"Ürün temel bilgileri analiz edildi: {product_title}.",
        "details": [
            f"Kategori: {category}",
            f"Marka: {product.get('brand')}",
            f"Model: {product.get('model')}",
            f"Teknik özellik sayısı: {len(technical_specs)}"
        ]
    })

    # 2. Hidden Risk Agent
    if hidden_risks:
        hidden_summary = f"{len(hidden_risks)} adet gizli veya dikkat edilmesi gereken risk bulundu."
        hidden_details = hidden_risks
    else:
        hidden_summary = "Belirgin gizli risk bulunamadı."
        hidden_details = ["Ürün açıklamasında belirgin bir saklı risk tespit edilmedi."]

    trace.append({
        "agent": "Hidden Risk Agent",
        "status": "Tamamlandı",
        "summary": hidden_summary,
        "details": hidden_details
    })

    # 3. Review Risk Agent
    review_score = breakdown.get("review_risk_score", 0)

    if review_score >= 15:
        review_summary = "Yorumlarda güçlü risk sinyalleri bulundu."
    elif review_score >= 7:
        review_summary = "Yorumlarda orta düzeyde risk sinyali bulundu."
    else:
        review_summary = "Yorumlarda ciddi kronik şikayet sinyali düşük görünüyor."

    trace.append({
        "agent": "Review Risk Agent",
        "status": "Tamamlandı",
        "summary": review_summary,
        "details": [
            f"Toplam yorum sayısı: {len(reviews)}",
            f"Yorum riski skoru: {review_score}/20"
        ]
    })

    # 4. Seller Trust Agent
    seller_score = breakdown.get("seller_warranty_score", 0)

    seller_details = [
        f"Satıcı: {seller.get('name')}",
        f"Satıcı puanı: {seller.get('rating')}",
        f"Garanti tipi: {seller.get('warranty_type')}",
        f"İade politikası: {seller.get('return_policy')}"
    ]

    if seller_score >= 10:
        seller_summary = "Satıcı veya garanti tarafında dikkat edilmesi gereken riskler var."
    elif seller_score > 0:
        seller_summary = "Satıcı/garanti tarafında düşük-orta seviyede risk var."
    else:
        seller_summary = "Satıcı ve garanti bilgileri düşük riskli görünüyor."

    trace.append({
        "agent": "Seller Trust Agent",
        "status": "Tamamlandı",
        "summary": seller_summary,
        "details": seller_details
    })

    # 5. Fit Check Agent
    fit_score = breakdown.get("fit_mismatch_score", 0)
    category_score = breakdown.get("category_specific_score", 0)

    if fit_score > 0:
        fit_summary = "Ürün ile kullanıcının kullanım amacı arasında uyumsuzluk bulundu."
    elif category_score >= 15:
        fit_summary = "Kategoriye özel teknik riskler kullanıcının deneyimini etkileyebilir."
    else:
        fit_summary = "Kullanım amacıyla doğrudan büyük bir uyumsuzluk bulunmadı."

    trace.append({
        "agent": "Fit Check Agent",
        "status": "Tamamlandı",
        "summary": fit_summary,
        "details": [
            f"Kullanıcının amacı: {user_need if user_need else 'Belirtilmedi'}",
            f"Kullanıcı önceliği: {user_priority}",
            f"Kullanım uyumsuzluğu skoru: {fit_score}",
            f"Kategoriye özel teknik risk skoru: {category_score}"
        ]
    })

    # 6. Decision Agent
    if decision == "ALINABILIR":
        decision_summary = "Ürün genel olarak alınabilir görünüyor."
    elif decision == "TEKRAR_DUSUN":
        decision_summary = "Ürün alınmadan önce bazı detaylar tekrar kontrol edilmeli."
    elif decision == "ALTERNATIF_BAK":
        decision_summary = "Bu ürün yerine daha düşük riskli alternatiflere bakmak mantıklı."
    elif decision == "ALMA":
        decision_summary = "Bu ürün mevcut bilgilerle yüksek pişmanlık riski taşıyor."
    else:
        decision_summary = "Karar üretilemedi."

    trace.append({
        "agent": "Final Decision Agent",
        "status": "Tamamlandı",
        "summary": decision_summary,
        "details": [
            f"Pişmanlık skoru: {score}/100",
            f"Final karar: {decision}",
            f"Tespit edilen risk sebebi sayısı: {len(risk_factors)}"
        ]
    })

    return trace