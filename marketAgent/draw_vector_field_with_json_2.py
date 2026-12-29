import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import make_interp_spline
import random
import json

# import mplcursors


def draw_vector_field_a(paragraphs, cumulative_scores):
    """Vẽ biểu đồ xu hướng tích lũy (Market Sentiment Trend)"""
    X_smooth = np.linspace(paragraphs.min(), paragraphs.max(), 300)
    spl = make_interp_spline(paragraphs, cumulative_scores, k=3)
    Y_smooth = spl(X_smooth)

    plt.figure(figsize=(10, 5))
    plt.plot(
        X_smooth, Y_smooth, color="red", linewidth=2, label="Market Sentiment Trend"
    )

    # Đánh dấu các điểm gốc
    plt.scatter(paragraphs, cumulative_scores, color="red", s=30, alpha=0.5)

    plt.title("Coffee Market Trajectory Analysis (Cumulative)")
    plt.xlabel("Report Progression (Paragraphs)")
    plt.ylabel("Cumulative Momentum")
    plt.grid(True, alpha=0.2)
    plt.legend()
    plt.show()


def draw_vector_field_a_2(scores):
    """Vẽ biểu đồ với hiệu ứng Highlight khi di chuột vào từng đường kịch bản"""
    n = len(scores)
    x_axis = np.arange(1, n + 1)
    original_cum_y = np.cumsum(scores)

    fig, ax = plt.subplots(figsize=(12, 7))

    # 1. Vẽ các đường mô phỏng
    num_samples = 200
    colors = plt.cm.jet(np.linspace(0, 1, num_samples))

    sim_lines = []  # Danh sách lưu các đối tượng line để bắt sự kiện
    for i in range(num_samples):
        perm = random.sample(list(scores), len(scores))
        cum_y = np.cumsum(perm)

        x_sim_smooth = np.linspace(x_axis.min(), x_axis.max(), 300)
        spl = make_interp_spline(x_axis, cum_y, k=3)
        y_sim_smooth = spl(x_sim_smooth)
        # Lưu đối tượng line vào list
        (line,) = ax.plot(
            x_sim_smooth, y_sim_smooth, color=colors[i], alpha=0.1, zorder=1
        )
        sim_lines.append(line)

    # 2. Vẽ "Main Narrative Curve" (Đường thực tế)
    x_smooth = np.linspace(x_axis.min(), x_axis.max(), 300)
    spl = make_interp_spline(x_axis, original_cum_y, k=3)
    y_smooth = spl(x_smooth)

    main_color = "#2ecc71" if original_cum_y[-1] >= 0 else "#e74c3c"
    (main_line,) = ax.plot(
        x_smooth,
        y_smooth,
        color=main_color,
        linewidth=4,
        label="Báo cáo Gốc (Main Path)",
        zorder=5,
    )
    ax.scatter(
        x_axis, original_cum_y, color=main_color, s=60, edgecolors="white", zorder=6
    )

    # --- LOGIC INTERACTIVE (HIGHLIGHT) ---
    # cursor = mplcursors.cursor(sim_lines, hover=True)

    # @cursor.connect("add")
    # def on_add(sel):
    #     # Khi chuột trỏ vào một đường:
    #     # 1. Làm nổi bật đường đó
    #     sel.artist.set_alpha(1.0)
    #     sel.artist.set_linewidth(2.5)
    #     # 2. Hiển thị tooltip tùy chỉnh (nếu muốn)
    #     sel.annotation.set_text(f"Simulation Path")
    #     sel.annotation.get_bbox_patch().set(fc="white", alpha=0.8)

    # @cursor.connect("remove")
    # def on_remove(sel):
    #     # Khi chuột rời đi: Trả lại trạng thái mờ như cũ
    #     sel.artist.set_alpha(0.1)
    #     sel.artist.set_linewidth(1)

    # --- CÁC THIẾT LẬP KHÁC ---
    ax.axhline(0, color="black", linewidth=1, linestyle="--", alpha=0.4)
    ax.set_title("Phân tích Quỹ đạo Động lượng", fontsize=14, fontweight="bold")
    ax.set_xlabel("Paragraph Index")
    ax.set_ylabel("Momentum Accumulation")
    ax.grid(True, which="both", linestyle=":", alpha=0.5)
    ax.legend(loc="upper left")

    plt.show()


def process_coffee_data(json_input):
    """
    Hàm chính: Nhận JSON, trích xuất dữ liệu và gọi 2 hàm vẽ biểu đồ.
    """
    # Nếu input là string, chuyển thành dict
    if isinstance(json_input, str):
        data = json.loads(json_input)
    else:
        data = json_input

    report = data.get("analysis_report", [])

    # 1. Trích xuất Paragraph Index
    paragraphs = np.array([item["index"] for item in report])

    # 3. Trích xuất Y Momentum
    y_momentum = [item["momentum"] for item in report]
    # y_momentum = [0.25, 0.35, 0.2, 0.8, 0.75, 0.4, 0.65, 0.85, 0.9, -0.75, 0.7, 0.88, 0.35, -0.45, -0.6, 0.55, 0.65, 0.5, -0.3, -0.4, 0.6, 0.7, -0.3, -0.4, 0.3, -0.5, -0.2, 0.8, 0.75, 0.85, 0.5, -0.3, 0.6, 0.4, 0.8, 0.85, -0.4]

    print("====================================")
    print(y_momentum)
    print("====================================")
    print(f"--- Đã trích xuất {len(y_momentum)} đoạn văn ---")
    print("====================================")

    # Gọi hàm vẽ 1
    # draw_vector_field_a(paragraphs, cumulative_scores)

    # Gọi hàm vẽ 2
    draw_vector_field_a_2(y_momentum)


# --- CÁCH SỬ DỤNG ---
process_coffee_data(
    r"""
{
    "semantic_layers_found": [
        "Supply & Farmer Psychology",
        "Midstream & Local Trade",
        "Export & FOB Dynamics",
        "Agronomy & Weather",
        "Global Macro & Geopolitics",
        "Exchange & Paper Market"
    ],
    "analysis_report": [
        {
            "index": 1,
            "text": "Upstream flows picked up sharply this morning, as farmers moved to sell both new crop and old crop downstream.",
            "parent_layer": "Supply & Farmer Psychology",
            "logical_connection": "Farmer liquidity push increases short-term spot supply downstream.",
            "impact_sign": "-",
            "momentum": -0.35
        },
        {
            "index": 2,
            "text": "Middlemen report that remaining old crop volume from farmers is now seeking an exit.",
            "parent_layer": "Midstream & Local Trade",
            "logical_connection": "Old crop liquidation removes inventory holding support.",
            "impact_sign": "-",
            "momentum": -0.25
        },
        {
            "index": 3,
            "text": "Farmers are also lining up the final fertiliser round for crop 26/27, which raises near-term need for cash.",
            "parent_layer": "Supply & Farmer Psychology",
            "logical_connection": "Working capital requirements force active farmer selling.",
            "impact_sign": "-",
            "momentum": -0.30
        },
        {
            "index": 4,
            "text": "Harvesting continued in Son La, Gia Lai, Kon Tum, Dak Lak and Dak Nong while Lam Dong took a pause subregionally on scattered rainfall.",
            "parent_layer": "Agronomy & Weather",
            "logical_connection": "Mixed harvest progression with minor weather delays in localized areas.",
            "impact_sign": "neutral",
            "momentum": 0.05
        },
        {
            "index": 5,
            "text": "Prompt farm gate rose slightly.",
            "parent_layer": "Midstream & Local Trade",
            "logical_connection": "Slight nominal price gain driven by flat price movement.",
            "impact_sign": "+",
            "momentum": 0.15
        },
        {
            "index": 6,
            "text": "New crop cherry prices held steady across all regions.",
            "parent_layer": "Midstream & Local Trade",
            "logical_connection": "Stable raw material baseline costs.",
            "impact_sign": "neutral",
            "momentum": 0.0
        },
        {
            "index": 7,
            "text": "FOB Gr2 prompt eased back and new crop softened at the top, compressing the prompt to new crop inversion to +170 to +230.",
            "parent_layer": "Export & FOB Dynamics",
            "logical_connection": "Easing spot export premiums reflect improving physical availability.",
            "impact_sign": "-",
            "momentum": -0.35
        },
        {
            "index": 8,
            "text": "Indonesia EK-1 eased, and Vietnam prompt’s premium over Indonesia narrowed to +80 to +130.",
            "parent_layer": "Export & FOB Dynamics",
            "logical_connection": "Narrowing regional origin spread reduces local unhedged competitiveness.",
            "impact_sign": "-",
            "momentum": -0.20
        },
        {
            "index": 9,
            "text": "The Central Highlands’ weather pattern has split north to south.",
            "parent_layer": "Agronomy & Weather",
            "logical_connection": "Divergent weather conditions affect drying speed across regions.",
            "impact_sign": "neutral",
            "momentum": 0.0
        },
        {
            "index": 10,
            "text": "Gia Lai’s outlook has turned markedly drier, with dry days on 15th to 17th and 19th to 21st October, and picking is under way there and in Kon Tum.",
            "parent_layer": "Agronomy & Weather",
            "logical_connection": "Favorable harvesting and drying weather accelerates crop availability.",
            "impact_sign": "-",
            "momentum": -0.25
        },
        {
            "index": 11,
            "text": "Dak Lak expects a dry run from 17th to 22nd October, Dak Nong expects scattered rain, and Lam Dong faces frequent rain today.",
            "parent_layer": "Agronomy & Weather",
            "logical_connection": "Rain in southern zones causes temporary drying pauses and quality concerns.",
            "impact_sign": "+",
            "momentum": 0.20
        },
        {
            "index": 12,
            "text": "Global heat stress re-intensified in Brazil: Baiano surged to a series high of 245.4 and Mato Grosso climbed to 198.1.",
            "parent_layer": "Agronomy & Weather",
            "logical_connection": "Severe climate threat to Brazilian Conilon/Arabica flowering creates strong global supply stress.",
            "impact_sign": "+",
            "momentum": 0.85
        },
        {
            "index": 13,
            "text": "Arabica certified stocks fell a further, while Robusta stocks rose, a second consecutive daily build of more than 1,000 tons.",
            "parent_layer": "Exchange & Paper Market",
            "logical_connection": "Robusta exchange inventory builds ease paper tightness.",
            "impact_sign": "-",
            "momentum": -0.30
        },
        {
            "index": 14,
            "text": "Producers’ positioning remains negatively correlated with flat price (-51.7%) and managed-fund positioning positively correlated (+58.6%).",
            "parent_layer": "Exchange & Paper Market",
            "logical_connection": "Structural market positioning remains aligned with standard hedging dynamics.",
            "impact_sign": "neutral",
            "momentum": 0.0
        },
        {
            "index": 15,
            "text": "Historical lead-lag between positioning and flat price is now priced out, so positioning no longer offers an early signal.",
            "parent_layer": "Exchange & Paper Market",
            "logical_connection": "Lack of speculative drive leaves direction dependent on physical fundamentals.",
            "impact_sign": "neutral",
            "momentum": -0.10
        },
        {
            "index": 16,
            "text": "US September CPI came in hotter than expected, rising the probability of an October Fed hike to 49.3%.",
            "parent_layer": "Global Macro & Geopolitics",
            "logical_connection": "Hawkish interest rate expectations strengthen USD and weigh on commodities.",
            "impact_sign": "-",
            "momentum": -0.30
        },
        {
            "index": 17,
            "text": "USD Index climbs to an 18-month high, and US 10-year treasury reaches 4.94%.",
            "parent_layer": "Global Macro & Geopolitics",
            "logical_connection": "Strong US Dollar imposes macro headwind on commodity pricing.",
            "impact_sign": "-",
            "momentum": -0.35
        },
        {
            "index": 18,
            "text": "Brent and WTI eased after a three-week high as US weighs easing sanctions on shadow fleet vessels, despite ongoing Red Sea/Hormuz tensions.",
            "parent_layer": "Global Macro & Geopolitics",
            "logical_connection": "Easing energy benchmarks reduce immediate freight/bunker surcharge spikes.",
            "impact_sign": "-",
            "momentum": -0.15
        },
        {
            "index": 19,
            "text": "Farmer coffee flow picked up to between 1,500 and 1,800 tons this morning driven by immediate cash needs for fertiliser.",
            "parent_layer": "Supply & Farmer Psychology",
            "logical_connection": "Quantifiable surge in physical volume arriving at farm-gate.",
            "impact_sign": "-",
            "momentum": -0.40
        },
        {
            "index": 20,
            "text": "Prompt farm gate rose slightly to 92,600 to 93,500 VND/kg (+300 VND/kg), absorbing less than half of London's futures gain.",
            "parent_layer": "Midstream & Local Trade",
            "logical_connection": "Incomplete pass-through of terminal market gains indicates local buyer resistance.",
            "impact_sign": "-",
            "momentum": -0.20
        },
        {
            "index": 21,
            "text": "Middlemen continue to resist bidding 90,000 VND/kg for new crop FAQ.",
            "parent_layer": "Midstream & Local Trade",
            "logical_connection": "Local trade capping bids limits near-term upside expectation.",
            "impact_sign": "-",
            "momentum": -0.25
        },
        {
            "index": 22,
            "text": "Conversion reference ratios remain unchanged at 4.09:1 to 4.23:1.",
            "parent_layer": "Agronomy & Weather",
            "logical_connection": "Normal physiological cherry-to-green-bean yield ratios.",
            "impact_sign": "neutral",
            "momentum": 0.0
        },
        {
            "index": 23,
            "text": "FOB Gr2 prompt eased to +220 to +250, down -40 d/d, while new crop is quoted at +20 to +50.",
            "parent_layer": "Export & FOB Dynamics",
            "logical_connection": "Softening differential structure signals easing physical tightness.",
            "impact_sign": "-",
            "momentum": -0.35
        },
        {
            "index": 24,
            "text": "Vietnam new crop remains broadly aligned with Brazil, while premium over Indonesia narrowed to +80 to +130.",
            "parent_layer": "Export & FOB Dynamics",
            "logical_connection": "Re-alignment of origin differentials reduces arbitrage premium.",
            "impact_sign": "-",
            "momentum": -0.20
        },
        {
            "index": 25,
            "text": "Lam Dong faces cool, saturated conditions slowing drying and keeping coffee berry disease and leaf rust risk elevated.",
            "parent_layer": "Agronomy & Weather",
            "logical_connection": "Agronomic disease risk and delayed processing support local quality differentials.",
            "impact_sign": "+",
            "momentum": 0.25
        },
        {
            "index": 26,
            "text": "Gia Lai has turned markedly drier, giving it the most favourable drying outlook in the Highlands.",
            "parent_layer": "Agronomy & Weather",
            "logical_connection": "Accelerated processing in major region brings supply forward.",
            "impact_sign": "-",
            "momentum": -0.25
        },
        {
            "index": 27,
            "text": "Brazil Baiano heat index surged to 245.4 (Red), the highest reading in the series.",
            "parent_layer": "Agronomy & Weather",
            "logical_connection": "Extreme, record-breaking heat during flowering phase directly threatens Conilon production.",
            "impact_sign": "+",
            "momentum": 0.90
        },
        {
            "index": 28,
            "text": "Mato Grosso climbed to 198.1 (Red) for five consecutive readings.",
            "parent_layer": "Agronomy & Weather",
            "logical_connection": "Sustained drought condition in major Brazilian production zone.",
            "impact_sign": "+",
            "momentum": 0.70
        },
        {
            "index": 29,
            "text": "Extreme heat in Bahia poses direct risk to Brazil’s 27/28 Conilon crop.",
            "parent_layer": "Agronomy & Weather",
            "logical_connection": "Structural medium-term Robusta global deficit threat.",
            "impact_sign": "+",
            "momentum": 0.75
        },
        {
            "index": 30,
            "text": "Peru cold front signals deepened in Pasco and Puno.",
            "parent_layer": "Agronomy & Weather",
            "logical_connection": "Localized frost risk adds minor bullish support to Arabica.",
            "impact_sign": "+",
            "momentum": 0.30
        },
        {
            "index": 31,
            "text": "Crude oil holding above 100 USD/barrel feeds into fertilizer and trucking costs for crop 27/28.",
            "parent_layer": "Local Logistics & Energy",
            "logical_connection": "Elevated input costs maintain long-term production cost floor.",
            "impact_sign": "+",
            "momentum": 0.35
        },
        {
            "index": 32,
            "text": "ICE Robusta certified stocks rose +1,200 tons to 54,290 tons, driven by Brazil Conilon deliveries.",
            "parent_layer": "Exchange & Paper Market",
            "logical_connection": "Conilon deliveries onto ICE rebuild exchange buffer, putting pressure on prompt Robusta spreads.",
            "impact_sign": "-",
            "momentum": -0.35
        },
        {
            "index": 33,
            "text": "Neither managed funds nor producers carry stretched positioning, leaving direction tied to physical supply acceleration.",
            "parent_layer": "Exchange & Paper Market",
            "logical_connection": "Market structure indicates fundamental physical supply will dictate price trajectory.",
            "impact_sign": "neutral",
            "momentum": -0.15
        }
    ],
    "overall_market_bias": "Bullish Shift due to Severe Brazil Heat Stress (Superceding Near-term Harvest Supply Acceleration)"
}
    """
)
