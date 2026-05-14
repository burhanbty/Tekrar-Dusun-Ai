from utils.scoring import calculate_regret_score

from agents.product_agent import run_product_agent
from agents.hidden_risk_agent import run_hidden_risk_agent
from agents.review_agent import run_review_agent
from agents.fit_agent import run_fit_agent
from agents.decision_agent import run_decision_agent


def run_agent_workflow(product, user_need="", user_priority="low_risk"):
    agent_outputs = {}
    agent_trace = []

    product_result = run_product_agent(product)
    agent_outputs["product_agent"] = product_result["output"]
    agent_trace.append(product_result["trace"])

    hidden_risk_result = run_hidden_risk_agent(product)
    agent_outputs["hidden_risk_agent"] = hidden_risk_result["output"]
    agent_trace.append(hidden_risk_result["trace"])

    review_result = run_review_agent(product)
    agent_outputs["review_agent"] = review_result["output"]
    agent_trace.append(review_result["trace"])

    fit_result = run_fit_agent(
        product,
        user_need=user_need,
        user_priority=user_priority
    )
    agent_outputs["fit_agent"] = fit_result["output"]
    agent_trace.append(fit_result["trace"])

    scoring_result = calculate_regret_score(
        product,
        user_need=user_need,
        user_priority=user_priority
    )
    agent_outputs["scoring"] = scoring_result
    agent_trace.append(build_scoring_trace(scoring_result))

    decision_result = run_decision_agent(scoring_result, agent_outputs)
    agent_outputs["decision_agent"] = decision_result["output"]
    agent_trace.append(decision_result["trace"])

    return {
        "analysis_result": scoring_result,
        "agent_outputs": agent_outputs,
        "agent_trace": agent_trace
    }


def build_scoring_trace(scoring_result):
    breakdown = scoring_result.get("breakdown", {})
    risk_factors = scoring_result.get("risk_factors", [])

    non_zero_breakdown = [
        f"{key}: {value}"
        for key, value in breakdown.items()
        if value
    ]

    details = [
        f"Pişmanlık skoru: {scoring_result.get('score', 0)}/100",
        f"Risk seviyesi: {scoring_result.get('level', 'BILINMIYOR')}",
        f"Karar etiketi: {scoring_result.get('decision', 'BILINMIYOR')}",
        f"Risk sebebi sayısı: {len(risk_factors)}"
    ]

    if non_zero_breakdown:
        details.extend(non_zero_breakdown)
    else:
        details.append("Risk kırılımında pozitif risk puanı oluşmadı.")

    return {
        "agent": "Scoring Engine",
        "status": "Tamamlandı",
        "summary": "Ajan çıktıları ve ürün verisi pişmanlık skoruna dönüştürüldü.",
        "details": details
    }
