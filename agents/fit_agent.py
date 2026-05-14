def run_fit_agent(product, user_need="", user_priority="low_risk"):
    user_need_lower = user_need.lower().strip()

    good_for = [item.lower() for item in product.get("good_for", [])]
    not_good_for = [item.lower() for item in product.get("not_good_for", [])]

    matched_good = []
    matched_bad = []

    if user_need_lower:
        need_words = user_need_lower.split()

        for item in good_for:
            if any(word in item for word in need_words):
                matched_good.append(item)

        for item in not_good_for:
            if any(word in item for word in need_words):
                matched_bad.append(item)

    if matched_bad:
        fit_status = "UYUMSUZLUK_VAR"
        summary = "Kullanım amacı ile ürünün zayıf olduğu alanlar çakışıyor."
    elif matched_good:
        fit_status = "UYGUN"
        summary = "Ürün kullanıcının amacına uygun görünüyor."
    else:
        fit_status = "BELIRSIZ"
        summary = "Kullanım amacıyla ürün arasında net bir eşleşme bulunamadı."

    trace = {
        "agent": "Fit Check Agent",
        "status": "Tamamlandı",
        "summary": summary,
        "details": [
            f"Kullanım amacı: {user_need if user_need else 'Belirtilmedi'}",
            f"Kullanıcı önceliği: {user_priority}",
            f"Uygun alan eşleşmeleri: {', '.join(matched_good) if matched_good else 'Yok'}",
            f"Riskli alan eşleşmeleri: {', '.join(matched_bad) if matched_bad else 'Yok'}"
        ]
    }

    return {
        "output": {
            "fit_status": fit_status,
            "matched_good": matched_good,
            "matched_bad": matched_bad
        },
        "trace": trace
    }