def run_hidden_risk_agent(product):
    known_hidden_risks = product.get("known_hidden_risks", [])
    seller = product.get("seller", {})
    specs = product.get("technical_specs", {})

    signals = []

    for risk in known_hidden_risks:
        signals.append(risk)

    warranty_type = str(seller.get("warranty_type", "")).lower()
    return_policy = str(seller.get("return_policy", "")).lower()

    if "satıcı garantili" in warranty_type or "ithalatçı" in warranty_type:
        signals.append(f"Garanti tipi ekstra dikkat gerektiriyor: {seller.get('warranty_type')}")

    if "ambalaj" in return_policy or "hijyen" in return_policy:
        signals.append(f"İade politikası sınırlayıcı olabilir: {seller.get('return_policy')}")

    category = product.get("category")
    category_flags = []

    if category == "laptop":
        gpu = str(specs.get("gpu", ""))
        gpu_tgp = str(specs.get("gpu_tgp_watt", ""))
        if "4060" in gpu and "45" in gpu_tgp:
            category_flags.append("RTX 4060 ifadesi güçlü görünse de 45W TGP performansı sınırlayabilir.")

    if category == "tablet_accessory":
        if "yok" in str(specs.get("pressure_sensitivity", "")).lower():
            category_flags.append("Basınç hassasiyeti yok; not alma/çizim beklentisi etkilenebilir.")
        if "belirtilmemiş" in str(specs.get("palm_rejection", "")).lower():
            category_flags.append("Palm rejection desteği belirsiz.")

    if category == "phone_accessory":
        if "muadil" in str(specs.get("original_product", "")).lower():
            category_flags.append("Muadil ürün olduğu için orijinal aksesuar performansı beklenmemeli.")
        if "belirtilmemiş" in str(specs.get("pps_support", "")).lower():
            category_flags.append("PPS desteği belirtilmemiş.")

    if category == "earbuds":
        if "yok" in str(specs.get("anc", "")).lower():
            category_flags.append("Gürültü azaltma ifadesi aktif ANC anlamına gelmeyebilir.")
        if "hijyen" in str(specs.get("return_restriction", "")).lower():
            category_flags.append("Hijyen kısıtı iade sürecini zorlaştırabilir.")

    signals.extend(category_flags)

    unique_signals = list(dict.fromkeys(signals))

    if unique_signals:
        summary = f"{len(unique_signals)} gizli risk veya dikkat noktası bulundu."
        details = unique_signals
    else:
        summary = "Belirgin gizli risk sinyali bulunamadı."
        details = ["Ürün açıklaması, garanti, iade ve teknik bilgilerde belirgin risk sinyali yakalanmadı."]

    trace = {
        "agent": "Hidden Risk Agent",
        "status": "Tamamlandı",
        "summary": summary,
        "details": details
    }

    return {
        "output": {
            "hidden_risks": unique_signals,
            "known_hidden_risk_count": len(known_hidden_risks),
            "category_flags": category_flags
        },
        "trace": trace
    }
