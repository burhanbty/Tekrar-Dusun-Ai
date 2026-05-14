def run_product_agent(product):
    technical_specs = product.get("technical_specs", {})

    output = {
        "title": product.get("title"),
        "brand": product.get("brand"),
        "model": product.get("model"),
        "category": product.get("category"),
        "price_try": product.get("price_try"),
        "market_average_price_try": product.get("market_average_price_try"),
        "technical_spec_count": len(technical_specs),
        "technical_specs": technical_specs
    }

    trace = {
        "agent": "Product Understanding Agent",
        "status": "Tamamlandı",
        "summary": "Ürünün temel kimliği, kategorisi, fiyatı ve teknik özellikleri çıkarıldı.",
        "details": [
            f"Ürün: {output['title']}",
            f"Kategori: {output['category']}",
            f"Marka / Model: {output['brand']} / {output['model']}",
            f"Teknik özellik sayısı: {output['technical_spec_count']}"
        ]
    }

    return {
        "output": output,
        "trace": trace
    }