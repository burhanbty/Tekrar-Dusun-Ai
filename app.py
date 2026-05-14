import json
from pathlib import Path

import streamlit as st
from agents.orchestrator import run_agent_workflow


DATA_PATH = Path(__file__).parent / "data" / "demo_products.json"


def load_products():
    with open(DATA_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)
    return data["products"]


def get_product_by_title(products, title):
    for product in products:
        if product["title"] == title:
            return product
    return None


st.set_page_config(
    page_title="Tekrar Düşün AI",
    page_icon="🛒",
    layout="wide"
)

st.title("Tekrar Düşün AI")
st.caption("Satın almadan önce son kez düşün.")

st.divider()

try:
    products = load_products()
except FileNotFoundError:
    st.error("data/demo_products.json dosyası bulunamadı.")
    st.stop()
except json.JSONDecodeError:
    st.error("demo_products.json dosyasında JSON format hatası var.")
    st.stop()

product_titles = [product["title"] for product in products]

selected_title = st.selectbox(
    "Analiz etmek istediğin ürünü seç:",
    product_titles
)

selected_product = get_product_by_title(products, selected_title)

if selected_product is None:
    st.error("Seçilen ürün bulunamadı.")
    st.stop()

col_input_1, col_input_2 = st.columns(2)

with col_input_1:
    user_need = st.text_input(
        "Bu ürünü ne için kullanacaksın?",
        placeholder="Örnek: oyun, ders notu, toplantı, günlük kullanım..."
    )

with col_input_2:
    user_priority = st.selectbox(
        "Senin için en önemli kriter ne?",
        [
            "low_risk",
            "price",
            "quality",
            "durability"
        ],
        format_func=lambda x: {
            "low_risk": "Düşük risk",
            "price": "Fiyat",
            "quality": "Kalite",
            "durability": "Dayanıklılık"
        }[x]
    )

analyze_clicked = st.button("Analiz Et", key="analyze_button")

if analyze_clicked:
    workflow_result = run_agent_workflow(
        selected_product,
        user_need=user_need,
        user_priority=user_priority
    )
    result = workflow_result["analysis_result"]
    agent_trace = workflow_result.get("agent_trace", [])

    st.divider()

    st.subheader("Analiz Sonucu")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Pişmanlık Skoru", f"{result['score']}/100")

    with col2:
        st.metric("Risk Seviyesi", result["level"])

    with col3:
        st.metric("Karar", result["decision"])

    st.divider()

    st.subheader("Risk Dağılımı")

    breakdown = result.get("breakdown", {})

    col_risk_1, col_risk_2, col_risk_3, col_risk_4 = st.columns(4)

    with col_risk_1:
        st.write(f"**Gizli Risk:** {breakdown.get('hidden_risk_score', 0)}")
        st.write(f"**Yorum Riski:** {breakdown.get('review_risk_score', 0)}")

    with col_risk_2:
        st.write(f"**Satıcı / Garanti:** {breakdown.get('seller_warranty_score', 0)}")
        st.write(f"**İade Politikası:** {breakdown.get('return_policy_score', 0)}")

    with col_risk_3:
        st.write(f"**Fiyat Riski:** {breakdown.get('price_risk_score', 0)}")
        st.write(f"**Teknik Risk:** {breakdown.get('category_specific_score', 0)}")

    with col_risk_4:
        st.write(f"**Kullanım Uyumsuzluğu:** {breakdown.get('fit_mismatch_score', 0)}")
        st.write(f"**Öncelik Ayarı:** {breakdown.get('priority_adjustment', 0)}")

    st.divider()

    st.subheader("Tespit Edilen Risk Sebepleri")

    risk_factors = result.get("risk_factors", [])

    if risk_factors:
        for factor in risk_factors:
            st.warning(factor)
    else:
        st.success("Bu ürün için önemli bir risk sebebi bulunamadı.")

    st.divider()

    st.subheader("Ajan İzleme Paneli")

    for step in agent_trace:
        with st.expander(f"{step['agent']} — {step['status']}"):
            st.write(step["summary"])

            details = step.get("details", [])
            if details:
                for detail in details:
                    st.write(f"- {detail}")

    st.divider()

    st.subheader("Ürün Bilgileri")

    info_col_1, info_col_2 = st.columns(2)

    with info_col_1:
        st.write(f"**Marka:** {selected_product.get('brand')}")
        st.write(f"**Model:** {selected_product.get('model')}")
        st.write(f"**Kategori:** {selected_product.get('category')}")
        st.write(f"**Fiyat:** {selected_product.get('price_try')} TL")
        st.write(f"**Piyasa Ortalama Fiyatı:** {selected_product.get('market_average_price_try')} TL")

    with info_col_2:
        seller = selected_product.get("seller", {})
        st.write(f"**Satıcı:** {seller.get('name')}")
        st.write(f"**Satıcı Puanı:** {seller.get('rating')}")
        st.write(f"**Garanti Tipi:** {seller.get('warranty_type')}")
        st.write(f"**İade Politikası:** {seller.get('return_policy')}")

    st.subheader("Ürün Açıklaması")
    st.write(selected_product.get("description"))

    st.subheader("Teknik Özellikler")
    technical_specs = selected_product.get("technical_specs", {})

    if technical_specs:
        st.json(technical_specs)
    else:
        st.info("Teknik özellik bilgisi bulunamadı.")

    st.subheader("Bilinen Gizli Riskler")
    hidden_risks = selected_product.get("known_hidden_risks", [])

    if hidden_risks:
        for risk in hidden_risks:
            st.warning(risk)
    else:
        st.success("Bu ürün için bilinen gizli risk bulunamadı.")

    st.subheader("Yorumlar")
    reviews = selected_product.get("reviews", [])

    if reviews:
        for review in reviews:
            st.write(f"- {review}")
    else:
        st.info("Bu ürün için yorum bulunamadı.")

    st.subheader("Demo Beklenen Sonuç")
    expected = selected_product.get("demo_expected_output", {})

    if expected:
        st.json(expected)
    else:
        st.info("Bu ürün için beklenen demo sonucu girilmemiş.")

else:
    st.info("Ürünü seç, kullanım amacını yaz ve Analiz Et butonuna bas.")

    st.subheader("Seçili Ürün Önizlemesi")

    st.write(f"**Ürün:** {selected_product.get('title')}")
    st.write(f"**Marka:** {selected_product.get('brand')}")
    st.write(f"**Model:** {selected_product.get('model')}")
    st.write(f"**Fiyat:** {selected_product.get('price_try')} TL")

    st.write("**Kısa açıklama:**")
    st.write(selected_product.get("description"))
