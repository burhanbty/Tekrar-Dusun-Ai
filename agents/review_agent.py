def run_review_agent(product):
    reviews = product.get("reviews", [])

    complaint_keywords = {
        "batarya": ["batarya", "pil", "şarj"],
        "performans": ["performans", "fps", "düşük çıktı", "performans düşüyor"],
        "ısınma": ["ısın", "sıcak"],
        "uyumluluk": ["uyumlu değil", "uyumlu", "çalışmadı"],
        "mikrofon": ["mikrofon", "sesim", "boğuk"],
        "iade": ["iade", "ambalaj", "hijyen"],
        "bağlantı": ["kopuyor", "bağlantı", "bluetooth"],
        "kalite": ["kalite", "zayıf", "kötü"]
    }

    complaint_counts = {key: 0 for key in complaint_keywords}

    risky_reviews = []

    for review in reviews:
        review_lower = review.lower()

        matched = False

        for complaint_type, keywords in complaint_keywords.items():
            if any(keyword in review_lower for keyword in keywords):
                complaint_counts[complaint_type] += 1
                matched = True

        if matched:
            risky_reviews.append(review)

    chronic_complaints = [
        complaint for complaint, count in complaint_counts.items()
        if count >= 2
    ]

    trace_details = [
        f"Toplam yorum sayısı: {len(reviews)}",
        f"Riskli görünen yorum sayısı: {len(risky_reviews)}",
        f"Kronik şikayet başlıkları: {', '.join(chronic_complaints) if chronic_complaints else 'Belirgin kronik şikayet yok'}"
    ]

    trace = {
        "agent": "Review Risk Agent",
        "status": "Tamamlandı",
        "summary": "Yorumlar tekrar eden şikayetler ve risk sinyalleri açısından analiz edildi.",
        "details": trace_details
    }

    return {
        "output": {
            "risky_reviews": risky_reviews,
            "complaint_counts": complaint_counts,
            "chronic_complaints": chronic_complaints
        },
        "trace": trace
    }