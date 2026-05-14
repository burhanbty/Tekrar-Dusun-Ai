def run_decision_agent(scoring_result, agent_outputs):
    score = scoring_result.get("score", 0)
    decision = scoring_result.get("decision", "BILINMIYOR")
    risk_factors = scoring_result.get("risk_factors", [])

    if decision == "ALINABILIR":
        summary = "Ürün genel olarak alınabilir görünüyor."
    elif decision == "TEKRAR_DUSUN":
        summary = "Ürün alınmadan önce bazı detaylar tekrar kontrol edilmeli."
    elif decision == "ALTERNATIF_BAK":
        summary = "Bu ürün yerine daha düşük riskli alternatiflere bakmak mantıklı."
    elif decision == "ALMA":
        summary = "Bu ürün mevcut bilgilerle yüksek pişmanlık riski taşıyor."
    else:
        summary = "Net karar üretilemedi."

    trace = {
        "agent": "Final Decision Agent",
        "status": "Tamamlandı",
        "summary": summary,
        "details": [
            f"Pişmanlık skoru: {score}/100",
            f"Final karar: {decision}",
            f"Tespit edilen risk sebebi sayısı: {len(risk_factors)}"
        ]
    }

    return {
        "output": {
            "final_summary": summary,
            "decision": decision,
            "score": score
        },
        "trace": trace
    }