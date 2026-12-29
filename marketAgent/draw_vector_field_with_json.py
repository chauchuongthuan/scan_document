from bdb import effective
import json
import random
import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import make_interp_spline


def get_spline_degree(num_points):
    """Xác định bậc k an toàn dựa trên số lượng điểm dữ liệu"""
    return min(3, max(1, num_points - 1))


def draw_vector_field_a(paragraphs, cumulative_scores):
    """Vẽ biểu đồ xu hướng tích lũy (Market Sentiment Trend)"""
    n = len(paragraphs)
    if n == 0:
        return

    plt.figure(figsize=(10, 5))

    if n > 1:
        k_degree = get_spline_degree(n)
        X_smooth = np.linspace(paragraphs.min(), paragraphs.max(), 300)
        spl = make_interp_spline(paragraphs, cumulative_scores, k=k_degree)
        Y_smooth = spl(X_smooth)
        plt.plot(
            X_smooth,
            Y_smooth,
            color="red",
            linewidth=2,
            label="Market Sentiment Trend",
        )
    else:
        plt.plot(
            paragraphs,
            cumulative_scores,
            color="red",
            linewidth=2,
            label="Market Sentiment Trend",
        )

    plt.scatter(paragraphs, cumulative_scores, color="red", s=30, alpha=0.5)
    plt.title("Coffee Market Trajectory Analysis (Cumulative)")
    plt.xlabel("Report Progression (Paragraphs)")
    plt.ylabel("Cumulative Momentum")
    plt.grid(True, alpha=0.2)
    plt.legend()
    plt.show()


def draw_vector_field_a_2(scores):
    """Vẽ biểu đồ với hiệu ứng mô phỏng các kịch bản"""
    n = len(scores)
    if n == 0:
        return

    x_axis = np.arange(1, n + 1)
    original_cum_y = np.cumsum(scores)

    fig, ax = plt.subplots(figsize=(12, 7))

    # Tính bậc k an toàn cho tập dữ liệu hiện tại
    k_degree = get_spline_degree(n)

    # 1. Vẽ các đường mô phỏng
    num_samples = 200
    colors = plt.cm.jet(np.linspace(0, 1, num_samples))

    for i in range(num_samples):
        perm = random.sample(list(scores), len(scores))
        cum_y = np.cumsum(perm)

        if n > 1:
            x_sim_smooth = np.linspace(x_axis.min(), x_axis.max(), 300)
            spl = make_interp_spline(x_axis, cum_y, k=k_degree)
            y_sim_smooth = spl(x_sim_smooth)
        else:
            x_sim_smooth, y_sim_smooth = x_axis, cum_y

        ax.plot(
            x_sim_smooth, y_sim_smooth, color=colors[i], alpha=0.1, zorder=1
        )

    # 2. Vẽ "Main Narrative Curve" (Đường thực tế)
    if n > 1:
        x_smooth = np.linspace(x_axis.min(), x_axis.max(), 300)
        # Sử dụng k_degree hoặc k=1 tùy nhu cầu
        spl = make_interp_spline(x_axis, original_cum_y, k=k_degree)
        y_smooth = spl(x_smooth)
    else:
        x_smooth, y_smooth = x_axis, original_cum_y

    main_color = "#2ecc71" if original_cum_y[-1] >= 0 else "#e74c3c"
    ax.plot(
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

    # Thiết lập giao diện
    ax.axhline(0, color="black", linewidth=1, linestyle="--", alpha=0.4)
    ax.set_title("Phân tích Quỹ đạo Động lượng", fontsize=14, fontweight="bold")
    ax.set_xlabel("Paragraph Index")
    ax.set_ylabel("Momentum Accumulation")
    ax.grid(True, which="both", linestyle=":", alpha=0.5)
    ax.legend(loc="upper left")

    plt.show()


def process_coffee_data(json_input):
    """Hàm xử lý JSON và gọi biểu đồ"""
    data = json.loads(json_input) if isinstance(json_input, str) else json_input
    report = data.get("analysis_report", [])

    if not report:
        print("Không có dữ liệu báo cáo.")
        return

    # Trích xuất dữ liệu động từ JSON
    paragraphs = np.array(
        [
            item.get("paragraph_index", item.get("sentence_index", idx + 1))
            for idx, item in enumerate(report)
        ]
    )
    # cumulative_scores = np.array(
    #     [item["vector_field"]["cumulative_y"] for item in report]
    # )

    # effective_momentum = [
    #     item["decay_metrics"]["effective_momentum"] for item in report
    # ]

    # effective_momentum =
    # effective_momentum =
    # effective_momentum =
    
    print(effective_momentum)
    print("====================================")
    print(f"--- Đã trích xuất {len(effective_momentum)} đoạn văn ---")
    print("====================================")
    
    draw_vector_field_a_2(effective_momentum)
# --- CÁCH SỬ DỤNG ---
process_coffee_data(
    r"""
{
  "analysis_report": [
    {
      "original_index": 1,
      "paragraph_index": 1,
      "consumption_phase": "Opening",
      "paragraph_type": "semantic",
      "paragraph_sign": "neutral",
      "default_text": "*MARKET SYNOPSIS*",
      "decay_metrics": {
        "intrinsic_momentum": 0.0,
        "decay_factor": 0.1937,
        "effective_momentum": 0.0
      },
      "vector_field": {
        "x": 1,
        "cumulative_y": 0.0,
        "direction_degree": 0.0
      }
    },
    {
      "original_index": 13,
      "paragraph_index": 2,
      "consumption_phase": "Opening",
      "paragraph_type": "semantic",
      "paragraph_sign": "neutral",
      "default_text": "*1. CROSS REGIONAL FARM-GATE PULSE*",
      "decay_metrics": {
        "intrinsic_momentum": 0.0,
        "decay_factor": 0.1987,
        "effective_momentum": 0.0
      },
      "vector_field": {
        "x": 2,
        "cumulative_y": 0.0,
        "direction_degree": 0.0
      }
    },
    {
      "original_index": 2,
      "paragraph_index": 3,
      "consumption_phase": "Opening",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "Farmer coffee flow doubled this morning to 3,800 to 4,000 tons a day, as the rain eased over the western coffee belt. Dak Nong was the most active, followed by Dak Lak and Lam Dong, which still had scattered rain. Gia Lai stayed weak because of rain. Old crop selling has ended. Farm gate for immediate shipment fell -600 to -700 VND/kg to 83,800 to 84,300 VND/kg, against London's F -17, a pass-through of about 150% at the midpoint. Farmers continue to reject 80,000 to 82,000 VND/kg and the lowest offer price. [ *AMD: flows, prices & sentiment; ICE* ]",
      "decay_metrics": {
        "intrinsic_momentum": -0.75,
        "decay_factor": 0.2446,
        "effective_momentum": -0.1835
      },
      "vector_field": {
        "x": 3,
        "cumulative_y": -0.1835,
        "direction_degree": -10.4
      }
    },
    {
      "original_index": 14,
      "paragraph_index": 4,
      "consumption_phase": "Opening",
      "paragraph_type": "semantic",
      "paragraph_sign": "-",
      "default_text": "*Upstream (Farm-Gate) [AMD; PFR]* : Farmer coffee flow doubled to 3,800 to 4,000 tons a day, the highest daily flow of the season. The rain eased over the western coffee belt leaving more activities broadly with *Dak Nong*continue to be the most active province, *Dak Lak and Lam Dong* pick up their pace of selling albeit with scattered rain still around and *Gia Lai* remained less active overall because of rain. Old crop selling has nearly ended. Local collectors remain more active than last week. Farmers are catching up on coffee picked or dried during the rain pause. The fall in farm gate is pushing some farmers to sell before prices drop further.",
      "decay_metrics": {
        "intrinsic_momentum": -0.7,
        "decay_factor": 0.251,
        "effective_momentum": -0.1581
      },
      "vector_field": {
        "x": 4,
        "cumulative_y": -0.3416,
        "direction_degree": -8.98
      }
    },
    {
      "original_index": 10,
      "paragraph_index": 5,
      "consumption_phase": "Opening",
      "paragraph_type": "semantic",
      "paragraph_sign": "+",
      "default_text": "Heavy rain continued along the eastern edge of the Central Highlands. In the 24 hours to 09:00, Canh Liên in eastern Gia Lai recorded 302 mm and Xuân Lãnh in eastern Dak Lak 173 mm. A flood wave is expected on Dak Lak's rivers today and tomorrow. NCHMF expects the rain to ease from the night of 12th November. The coffee belt itself has cooler days of 26°C to 29°C, with showers mainly in the afternoon and night. On today’s drought tracker, Mato Grosso held in Red at 190.1, and Paraná edged up to 170.2 (Elevated). Karnataka, India’s main coffee state, came onto Watch at 153.4. That adds a heat signal to the Coffee Board’s crop cut after a weak monsoon. In Peru, the cold eased: Pasco rose to 10.2 and moved from Elevated to Watch. Pasuruan in Indonesia and Caparaó in Brazil dropped off the list, and Bahia has been missing for three days. [ *MET: NCHMF; SAT; COMCO Assessment; NEWS* ]",
      "decay_metrics": {
        "intrinsic_momentum": 0.68,
        "decay_factor": 0.2575,
        "effective_momentum": 0.2014
      },
      "vector_field": {
        "x": 5,
        "cumulative_y": -0.1402,
        "direction_degree": 11.39
      }
    },
    {
      "original_index": 42,
      "paragraph_index": 6,
      "consumption_phase": "Opening",
      "paragraph_type": "semantic",
      "paragraph_sign": "neutral",
      "default_text": "*3. WEATHER & AGRONOMIC RISK ASSESSMENT*",
      "decay_metrics": {
        "intrinsic_momentum": 0.0,
        "decay_factor": 0.2201,
        "effective_momentum": 0.0
      },
      "vector_field": {
        "x": 6,
        "cumulative_y": -0.1402,
        "direction_degree": 0.0
      }
    },
    {
      "original_index": 44,
      "paragraph_index": 7,
      "consumption_phase": "Opening",
      "paragraph_type": "semantic",
      "paragraph_sign": "-",
      "default_text": "*Dak Lak [MET: NCHMF; NEWS; AMD]* : Scattered rain in the coffee areas, there are no reported floodings for the highlands area of the region, the province was the second most active in today's flow.",
      "decay_metrics": {
        "intrinsic_momentum": -0.35,
        "decay_factor": 0.2709,
        "effective_momentum": -0.1091
      },
      "vector_field": {
        "x": 7,
        "cumulative_y": -0.2493,
        "direction_degree": -6.23
      }
    },
    {
      "original_index": 45,
      "paragraph_index": 8,
      "consumption_phase": "Opening",
      "paragraph_type": "semantic",
      "paragraph_sign": "-",
      "default_text": "*Dak Nong [AMD]* : The most active province today, with less rain than the rest of the region. No station update in the window.",
      "decay_metrics": {
        "intrinsic_momentum": -0.3,
        "decay_factor": 0.2779,
        "effective_momentum": -0.075
      },
      "vector_field": {
        "x": 8,
        "cumulative_y": -0.3243,
        "direction_degree": -4.29
      }
    },
    {
      "original_index": 47,
      "paragraph_index": 9,
      "consumption_phase": "Opening",
      "paragraph_type": "semantic",
      "paragraph_sign": "+",
      "default_text": "*Gia Lai [MET: NCHMF; NEWS; AMD]* : Activity remained weak because of rain. The western coffee areas around Pleiku are under the lighter regional forecast, but the rain is clearly holding back Gia Lai's flow.",
      "decay_metrics": {
        "intrinsic_momentum": 0.38,
        "decay_factor": 0.2852,
        "effective_momentum": 0.1246
      },
      "vector_field": {
        "x": 9,
        "cumulative_y": -0.1997,
        "direction_degree": 7.1
      }
    },
    {
      "original_index": 17,
      "paragraph_index": 10,
      "consumption_phase": "Opening",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "*Farm-gate Price [AMD; ICE; NEWS, VOV]* : Immediate shipment fell to 83,800 to 84,300 VND/kg, -600 at the floor and -700 at the ceiling (-23 to -27 USD/ton). Pass-through of London January's -17 is about 150%. At 25,820 VND/USD, the farm-gate midpoint (84,000) is about 3,255 USD/ton, about +5 over London January. The market is now at a conundrum. The upstream target of 84,000 VND/kg was meant as a quality anchor tied to red cherries at 19,000 to 19,500. Farm gate is now sitting right at it. Further falls would push the market below the level at which buyers can pay for red cherries.",
      "decay_metrics": {
        "intrinsic_momentum": -0.68,
        "decay_factor": 0.2926,
        "effective_momentum": -0.2288
      },
      "vector_field": {
        "x": 10,
        "cumulative_y": -0.4285,
        "direction_degree": -12.89
      }
    },
    {
      "original_index": 3,
      "paragraph_index": 11,
      "consumption_phase": "Opening",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "Falling green prices are now working against the push for ripe picking. Farm gate fell to about 84,000, in line with the upstream target of 84,000 VND/kg for green coffee from red cherries (19,000 to 19,500 VND/kg). Any further fall in farm gate takes away the room to keep paying for red cherries. That gives farmers a reason to pick early before prices fall further, which lowers cherry prices, conversion and quality together. [ *AMD; COMCO assessment* ]",
      "decay_metrics": {
        "intrinsic_momentum": -0.35,
        "decay_factor": 0.3002,
        "effective_momentum": -0.0946
      },
      "vector_field": {
        "x": 11,
        "cumulative_y": -0.5231,
        "direction_degree": -5.4
      }
    },
    {
      "original_index": 5,
      "paragraph_index": 12,
      "consumption_phase": "Opening",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "Middlemen's warehouse offers fell to 85,600 to 86,100 VND/kg. The cherry median rose slightly to 17,500 to 17,800 VND/kg. Picking labour remains extremely scarce, at about 10% of the cherry price. [ *AMD* ]",
      "decay_metrics": {
        "intrinsic_momentum": -0.25,
        "decay_factor": 0.308,
        "effective_momentum": -0.0693
      },
      "vector_field": {
        "x": 12,
        "cumulative_y": -0.5924,
        "direction_degree": -3.96
      }
    },
    {
      "original_index": 19,
      "paragraph_index": 13,
      "consumption_phase": "Opening",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "*Middlemen's Perspective [AMD; COMCO assessment]* : Middlemen's warehouse offers fell to 85,600 to 86,100 VND/kg, -600 at the floor and -700 at the ceiling, still about +1,800 over farm gate at both ends. Middlemen and collectors continue to urge farmers to let cherries ripen on the tree, and they say they will pay more for riper cherries. The upstream target remains 84,000 VND/kg, or 19,000 to 19,500 VND/kg for fully red cherries.",
      "decay_metrics": {
        "intrinsic_momentum": -0.3,
        "decay_factor": 0.316,
        "effective_momentum": -0.0853
      },
      "vector_field": {
        "x": 13,
        "cumulative_y": -0.6777,
        "direction_degree": -4.88
      }
    },
    {
      "original_index": 20,
      "paragraph_index": 14,
      "consumption_phase": "Opening",
      "paragraph_type": "semantic",
      "paragraph_sign": "-",
      "default_text": "Middlemen also note that a lower green price at the wrong time indirectly pushes farmers to pick early, which cuts cherry prices, conversion and bean quality together. Every fall in green prices therefore narrows the red-cherry premium. That premium is the main tool to protect quality, it’s a trade-off that the market needs to assess for symmetry.",
      "decay_metrics": {
        "intrinsic_momentum": -0.2,
        "decay_factor": 0.2702,
        "effective_momentum": -0.0486
      },
      "vector_field": {
        "x": 14,
        "cumulative_y": -0.7263,
        "direction_degree": -2.78
      }
    },
    {
      "original_index": 15,
      "paragraph_index": 15,
      "consumption_phase": "Opening",
      "paragraph_type": "semantic",
      "paragraph_sign": "+",
      "default_text": "Picking labour remains extremely scarce, at about 10% of the cherry price. At the median (17,500 to 17,800) and 4.3:1, labour costs about 7,600 VND/kg of green coffee. For red cherries at 19,500 and 4.0:1 it costs about 7,800.",
      "decay_metrics": {
        "intrinsic_momentum": 0.45,
        "decay_factor": 0.3326,
        "effective_momentum": 0.1721
      },
      "vector_field": {
        "x": 15,
        "cumulative_y": -0.5542,
        "direction_degree": 9.77
      }
    },
    {
      "original_index": 23,
      "paragraph_index": 16,
      "consumption_phase": "Opening",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "*Harvest Conversion [AMD; COMCO assessment]* : Breakeven cherry prices at today's farm-gate midpoint 84,000, with red-only cherries yielding at 4.0:1: about 19,500 VND/kg, mixed lots are yielding at 4.3:1 about 18,200 VND/kg, and green heavy lots are yielding at 5.0:1: and being punished with prices at 15,600 VND/kg. Since Monday, the red-cherry breakeven has fallen from about 19,700 to 19,500. Another 1,000 VND/kg fall in farm gate would push it to about 19,200.",
      "decay_metrics": {
        "intrinsic_momentum": -0.38,
        "decay_factor": 0.3413,
        "effective_momentum": -0.1492
      },
      "vector_field": {
        "x": 16,
        "cumulative_y": -0.7034,
        "direction_degree": -8.49
      }
    },
    {
      "original_index": 24,
      "paragraph_index": 17,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "*New Crop 26/27 Cherry Prices [AMD]* : Exporters' posted Robusta range is unchanged at 17,000 to 19,500 VND/kg in every province. The median firmed slightly to 17,500 to 17,800, and red cherries are still encouraged at 19,500 VND/kg. Arabica cherries fell -500 to -1,000 in every area.",
      "decay_metrics": {
        "intrinsic_momentum": -0.15,
        "decay_factor": 0.3502,
        "effective_momentum": -0.0473
      },
      "vector_field": {
        "x": 17,
        "cumulative_y": -0.7507,
        "direction_degree": -2.71
      }
    },
    {
      "original_index": 25,
      "paragraph_index": 18,
      "consumption_phase": "Mid-day",
      "paragraph_type": "semantic",
      "paragraph_sign": "neutral",
      "default_text": "*Robusta* :",
      "decay_metrics": {
        "intrinsic_momentum": 0.0,
        "decay_factor": 0.2994,
        "effective_momentum": 0.0
      },
      "vector_field": {
        "x": 18,
        "cumulative_y": -0.7507,
        "direction_degree": 0.0
      }
    },
    {
      "original_index": 26,
      "paragraph_index": 19,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "neutral",
      "default_text": "Kon Tum : 17,000 to 19,500 VND/kg (unchanged)",
      "decay_metrics": {
        "intrinsic_momentum": 0.0,
        "decay_factor": 0.3686,
        "effective_momentum": 0.0
      },
      "vector_field": {
        "x": 19,
        "cumulative_y": -0.7507,
        "direction_degree": 0.0
      }
    },
    {
      "original_index": 27,
      "paragraph_index": 20,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "+",
      "default_text": "Gia Lai : 17,000 to 19,500 VND/kg (unchanged)",
      "decay_metrics": {
        "intrinsic_momentum": 0.05,
        "decay_factor": 0.3782,
        "effective_momentum": 0.0189
      },
      "vector_field": {
        "x": 20,
        "cumulative_y": -0.7318,
        "direction_degree": 1.08
      }
    },
    {
      "original_index": 28,
      "paragraph_index": 21,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "neutral",
      "default_text": "Dak Lak : 17,000 to 19,500 VND/kg (unchanged)",
      "decay_metrics": {
        "intrinsic_momentum": 0.0,
        "decay_factor": 0.388,
        "effective_momentum": 0.0
      },
      "vector_field": {
        "x": 21,
        "cumulative_y": -0.7318,
        "direction_degree": 0.0
      }
    },
    {
      "original_index": 29,
      "paragraph_index": 22,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "neutral",
      "default_text": "Dak Nong : 17,000 to 19,500 VND/kg (unchanged)",
      "decay_metrics": {
        "intrinsic_momentum": 0.0,
        "decay_factor": 0.3981,
        "effective_momentum": 0.0
      },
      "vector_field": {
        "x": 22,
        "cumulative_y": -0.7318,
        "direction_degree": 0.0
      }
    },
    {
      "original_index": 30,
      "paragraph_index": 23,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "+",
      "default_text": "Lam Dong : 17,000 to 19,500 VND/kg (unchanged)",
      "decay_metrics": {
        "intrinsic_momentum": 0.05,
        "decay_factor": 0.4084,
        "effective_momentum": 0.0204
      },
      "vector_field": {
        "x": 23,
        "cumulative_y": -0.7114,
        "direction_degree": 1.17
      }
    },
    {
      "original_index": 31,
      "paragraph_index": 24,
      "consumption_phase": "Mid-day",
      "paragraph_type": "semantic",
      "paragraph_sign": "neutral",
      "default_text": "*Arabica* :",
      "decay_metrics": {
        "intrinsic_momentum": 0.0,
        "decay_factor": 0.3492,
        "effective_momentum": 0.0
      },
      "vector_field": {
        "x": 24,
        "cumulative_y": -0.7114,
        "direction_degree": 0.0
      }
    },
    {
      "original_index": 32,
      "paragraph_index": 25,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "Son La : 17,000 to 19,500 VND/kg (floor -1,000, ceiling -500)",
      "decay_metrics": {
        "intrinsic_momentum": -0.3,
        "decay_factor": 0.4299,
        "effective_momentum": -0.129
      },
      "vector_field": {
        "x": 25,
        "cumulative_y": -0.8404,
        "direction_degree": -7.35
      }
    },
    {
      "original_index": 33,
      "paragraph_index": 26,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "Dien Bien : 17,500 to 20,000 VND/kg (floor -1,000, ceiling -500)",
      "decay_metrics": {
        "intrinsic_momentum": -0.3,
        "decay_factor": 0.4411,
        "effective_momentum": -0.1191
      },
      "vector_field": {
        "x": 26,
        "cumulative_y": -0.9595,
        "direction_degree": -6.79
      }
    },
    {
      "original_index": 34,
      "paragraph_index": 27,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "Lam Dong & Dak Lak : 17,000 to 19,200 VND/kg (floor -1,000, ceiling -600)",
      "decay_metrics": {
        "intrinsic_momentum": -0.32,
        "decay_factor": 0.4526,
        "effective_momentum": -0.1303
      },
      "vector_field": {
        "x": 27,
        "cumulative_y": -1.0898,
        "direction_degree": -7.42
      }
    },
    {
      "original_index": 48,
      "paragraph_index": 28,
      "consumption_phase": "Mid-day",
      "paragraph_type": "semantic",
      "paragraph_sign": "-",
      "default_text": "*Northwest Arabica (Son La, Dien Bien) [MET: NCHMF; AMD]* : Cold persists. Lows of 15°C to 18°C, below 13°C in some high mountain areas, and highs of 20°C to 23°C, with showers in the evening and night. Cold, damp nights slow ripening and natural drying. This fits the lower Arabica cherry prices (17,000 to 20,000 VND/kg). The demand for washed coffee favours processors with wet mills, who are less exposed to slow sun-drying.",
      "decay_metrics": {
        "intrinsic_momentum": -0.2,
        "decay_factor": 0.4643,
        "effective_momentum": -0.0836
      },
      "vector_field": {
        "x": 28,
        "cumulative_y": -1.1734,
        "direction_degree": -4.78
      }
    },
    {
      "original_index": 9,
      "paragraph_index": 29,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "New crop Arabica FAQ widened to 140,000 to 144,000 VND/kg as more washed coffee enters the demand pipeline, while northwest cherries fell -500 to -1,000. Scr14 differentials held at +19 to +27 cents/lb against Z and eased to +24 to +32 against H. The outright price slipped to about 290 to 298 cents/lb, below 300 for the first time this month. Washed FAQ rose while the outright fell, so exporters' gross margin shrank to about 14 cents/lb at the midpoints. [ *AMD; ICE; COMCO assessment* ]",
      "decay_metrics": {
        "intrinsic_momentum": -0.35,
        "decay_factor": 0.4764,
        "effective_momentum": -0.1501
      },
      "vector_field": {
        "x": 29,
        "cumulative_y": -1.3235,
        "direction_degree": -8.54
      }
    },
    {
      "original_index": 36,
      "paragraph_index": 30,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "+",
      "default_text": "*New Crop Arabica FAQ & Differentials [AMD; ICE; COMCO assessment]* : New crop Arabica FAQ widened to 140,000 to 144,000 VND/kg (ceiling +2,000), as more washed coffee enters the demand pipeline, naturals FAQ stays resilient at 98,000 to 102,000 (ceiling +2,000), whilst washed FAQ clocks in at 158,000 to 161,500 (ceiling +1,500).",
      "decay_metrics": {
        "intrinsic_momentum": 0.38,
        "decay_factor": 0.4888,
        "effective_momentum": 0.2136
      },
      "vector_field": {
        "x": 30,
        "cumulative_y": -1.1099,
        "direction_degree": 12.06
      }
    },
    {
      "original_index": 37,
      "paragraph_index": 31,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "Scr14 washed differentials continue to stay at +19 to +27 cents/lb against Z for prompt delivery (floor unchanged, ceiling -1), an outright of 290.40 to 298.40 cents/lb, and +24 to +32 cents/lb against H for December to February (floor -2, ceiling -3), an outright of 289.90 to 297.90.",
      "decay_metrics": {
        "intrinsic_momentum": -0.3,
        "decay_factor": 0.5015,
        "effective_momentum": -0.173
      },
      "vector_field": {
        "x": 31,
        "cumulative_y": -1.2829,
        "direction_degree": -9.82
      }
    },
    {
      "original_index": 38,
      "paragraph_index": 32,
      "consumption_phase": "Mid-day",
      "paragraph_type": "semantic",
      "paragraph_sign": "+",
      "default_text": "Exporters still trade only prompt delivery and worry about volatility. Farmers' willingness to sell is tightening, as cherry prices fell to about 18,000 VND/kg or lower and processing yields disappoint. Exporters still prefer outright prices to differentials.",
      "decay_metrics": {
        "intrinsic_momentum": 0.35,
        "decay_factor": 0.5145,
        "effective_momentum": 0.2071
      },
      "vector_field": {
        "x": 32,
        "cumulative_y": -1.0758,
        "direction_degree": 11.7
      }
    },
    {
      "original_index": 4,
      "paragraph_index": 33,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "+",
      "default_text": "Harvest quality is improving broadly across the Central Highlands. Exporters still say cherry quality is not yet good enough and expect better quality from late November. Middlemen and collectors keep paying more for red cherries. The lowest December offer rose to 82,000 VND/kg, and the main band held at 82,500 to 83,500. With spot falling, the December discount narrowed to about 1,000 VND/kg. [ *AMD; PFR: field reports; COMCO assessment* ]",
      "decay_metrics": {
        "intrinsic_momentum": 0.2,
        "decay_factor": 0.5279,
        "effective_momentum": 0.095
      },
      "vector_field": {
        "x": 33,
        "cumulative_y": -0.9808,
        "direction_degree": 5.43
      }
    },
    {
      "original_index": 21,
      "paragraph_index": 34,
      "consumption_phase": "Mid-day",
      "paragraph_type": "semantic",
      "paragraph_sign": "-",
      "default_text": "*Harvest Quality & Ripeness [PFR: field reports; COMCO assessment]* : Harvest quality is improving broadly across the Central Highlands, following better quality from Dak Lak and Gia Lai.  The improvement and the falling price are now in tension. Better ripeness means fewer green cherries per lot and conversion moving from 4.9:1 to 5.0:1 towards 4.3:1 or lower. A falling price could reverse that if farmers rush to pick.",
      "decay_metrics": {
        "intrinsic_momentum": -0.32,
        "decay_factor": 0.5416,
        "effective_momentum": -0.1993
      },
      "vector_field": {
        "x": 34,
        "cumulative_y": -1.1801,
        "direction_degree": -11.27
      }
    },
    {
      "original_index": 16,
      "paragraph_index": 35,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "*Speculators / Forward Contracting & Cash Advances [AMD; COMCO assessment]* : Farmers continue to reject 80,000 to 82,000 VND/kg. The lowest December offer firmed from 80,000 to 82,000, and the main December band held at 82,500 to 83,500 VND/kg. With spot falling to 83,800 to 84,300, the December discount narrowed to about 1,000 VND/kg at the midpoints (-1.2%), from about 1,700 yesterday. The curve is flattening because spot is falling, not because December is rising. That is a sign of pressure, not demand.",
      "decay_metrics": {
        "intrinsic_momentum": -0.28,
        "decay_factor": 0.5557,
        "effective_momentum": -0.14
      },
      "vector_field": {
        "x": 35,
        "cumulative_y": -1.3201,
        "direction_degree": -7.97
      }
    },
    {
      "original_index": 18,
      "paragraph_index": 36,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "*New Crop Price Curve [AMD; COMCO assessment]* : Spot is 83,800 to 84,300. December offers run from 82,000 at the lowest to a main band of 82,500 to 83,500. December farm gate is now almost level with London March, so local buyers are paying nearly the futures price for December coffee. That is consistent with the market's expectation that better quality from late November will be worth paying for. It also means December has little discount left to protect buyers if spot keeps falling.",
      "decay_metrics": {
        "intrinsic_momentum": -0.2,
        "decay_factor": 0.5701,
        "effective_momentum": -0.1026
      },
      "vector_field": {
        "x": 36,
        "cumulative_y": -1.4227,
        "direction_degree": -5.86
      }
    },
    {
      "original_index": 35,
      "paragraph_index": 37,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "+",
      "default_text": "*Intercropping Dynamics [AMD]* : Pepper held at 135,500 to 138,000 VND/kg, and durian at 78,000 to 83,000 VND/kg. Stable intercrop income still supports households that wait for ripe cherries, which partly offsets the price pressure on coffee.",
      "decay_metrics": {
        "intrinsic_momentum": 0.3,
        "decay_factor": 0.585,
        "effective_momentum": 0.2018
      },
      "vector_field": {
        "x": 37,
        "cumulative_y": -1.2209,
        "direction_degree": 11.41
      }
    },
    {
      "original_index": 39,
      "paragraph_index": 38,
      "consumption_phase": "Mid-day",
      "paragraph_type": "semantic",
      "paragraph_sign": "neutral",
      "default_text": "*2. MIDSTREAM & FOB MARKET SENTIMENT*",
      "decay_metrics": {
        "intrinsic_momentum": 0.0,
        "decay_factor": 0.5002,
        "effective_momentum": 0.0
      },
      "vector_field": {
        "x": 38,
        "cumulative_y": -1.2209,
        "direction_degree": 0.0
      }
    },
    {
      "original_index": 6,
      "paragraph_index": 39,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "FOB Gr2 prompt eased to +140 to +160, and December widened to +70 to +130. Indonesia EK-1 rose again to +120 to +170, so Vietnam prompt now trades between 30 below and 40 above Indonesia. Brazil firmed to -20 to +20, and Vietnam December sits +50 to +150 over Brazil. [ *AMD: differentials; COMCO assessment* ]",
      "decay_metrics": {
        "intrinsic_momentum": -0.35,
        "decay_factor": 0.6158,
        "effective_momentum": -0.2155
      },
      "vector_field": {
        "x": 39,
        "cumulative_y": -1.4364,
        "direction_degree": -12.16
      }
    },
    {
      "original_index": 40,
      "paragraph_index": 40,
      "consumption_phase": "Mid-day",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "*Differentials [AMD]* : Prompt Gr2 eased to +140 to +160 (floor -10, ceiling -20). New crop December widened to +70 to +130 (floor -10, ceiling +10). The prompt to December inversion narrowed to about +50 at the midpoints (+10 to +90 across the ranges), from +65. With flow doubling, prompt coffee is less scarce, so prompt differentials eased.",
      "decay_metrics": {
        "intrinsic_momentum": -0.38,
        "decay_factor": 0.6318,
        "effective_momentum": -0.2161
      },
      "vector_field": {
        "x": 40,
        "cumulative_y": -1.6525,
        "direction_degree": -12.19
      }
    },
    {
      "original_index": 41,
      "paragraph_index": 41,
      "consumption_phase": "Afternoon",
      "paragraph_type": "semantic",
      "paragraph_sign": "-",
      "default_text": "*Competing Origins [AMD; NEWS; COMCO assessment]* : Brazil Conilon firmed to -20 to +20 (+10 at both ends). Vietnam December now sits +50 to +150 over Brazil. The real fell +1.48% to 5.59 per dollar, a 15-month low, which makes Brazilian exports more competitive and encourages selling. Indonesia EK-1 rose to +120 to +170 (+20 at both ends), its second straight rise. Vietnam prompt now trades between 30 below and 40 above EK-1, and Vietnam December between 100 below and 10 above it. Indonesian heat (Pasuruan Elevated) and EK-1’s second rise is making Vietnam more competitive against Indonesia, though Pasuruan has now dropped off the drought tracker. Karnataka’s new Watch reading adds weight to the expected shortfall in India’s crop.",
      "decay_metrics": {
        "intrinsic_momentum": -0.25,
        "decay_factor": 0.6482,
        "effective_momentum": -0.1458
      },
      "vector_field": {
        "x": 41,
        "cumulative_y": -1.7983,
        "direction_degree": -8.3
      }
    },
    {
      "original_index": 43,
      "paragraph_index": 42,
      "consumption_phase": "Afternoon",
      "paragraph_type": "semantic",
      "paragraph_sign": "+",
      "default_text": "*Central Highlands [MET: NCHMF; AMD; NEWS]* : cloudy skies with scattered showers by day, and more widespread showers with locally heavy rain in the afternoon and night. Lows are 20°C to 23°C and highs 26°C to 29°C, about 2°C cooler by day than earlier this week. Today Gia Lai is due to experience between 30 to 60 mm alongside with eastern Dak Lak and Khanh Hoa. Another 30 to 60 mm is expected, with a warning of rain above 100 mm in three hours. The rain eases from the night of 12th November. Soils in Gia Lai are close to saturation and Dak Lak will receive a relief when these events materialised. On the western side, today's showers are lighter, which allowed flow to double. Cooler days slow ripening slightly, which supports the market's wish for cherries to ripen on the tree. But afternoon showers still interrupt patio drying.",
      "decay_metrics": {
        "intrinsic_momentum": 0.45,
        "decay_factor": 0.665,
        "effective_momentum": 0.3441
      },
      "vector_field": {
        "x": 42,
        "cumulative_y": -1.4542,
        "direction_degree": 19.0
      }
    },
    {
      "original_index": 46,
      "paragraph_index": 43,
      "consumption_phase": "Afternoon",
      "paragraph_type": "semantic",
      "paragraph_sign": "+",
      "default_text": "*Lam Dong [MET: NCHMF; AMD]* : Scattered rain, afternoon showers keep patio-drying risk high, and leaf rust and coffee berry disease risk remains in the highland Arabica areas.",
      "decay_metrics": {
        "intrinsic_momentum": 0.25,
        "decay_factor": 0.6823,
        "effective_momentum": 0.1535
      },
      "vector_field": {
        "x": 43,
        "cumulative_y": -1.3007,
        "direction_degree": 8.73
      }
    },
    {
      "original_index": 22,
      "paragraph_index": 44,
      "consumption_phase": "Afternoon",
      "paragraph_type": "semantic",
      "paragraph_sign": "+",
      "default_text": "*Premature Flowering Risk (27/28) [PFR; MET; COMCO assessment]* : The heavy rain on the eastern edge of the plateau (173 to 302 mm in 24 hours at eastern stations) and the showers across the coffee belt this week add a rain trigger for more off-season flowering. Flowers that open in cool, wet conditions face poor pollination and fruit set. Wherever fruit does set, the 2027/28 harvest will come early and ripen unevenly.",
      "decay_metrics": {
        "intrinsic_momentum": 0.35,
        "decay_factor": 0.7001,
        "effective_momentum": 0.2205
      },
      "vector_field": {
        "x": 44,
        "cumulative_y": -1.0802,
        "direction_degree": 12.43
      }
    },
    {
      "original_index": 49,
      "paragraph_index": 45,
      "consumption_phase": "Afternoon",
      "paragraph_type": "semantic",
      "paragraph_sign": "+",
      "default_text": "*Drought & Frost Watch [MET; SAT; COMCO assessment]* Brazil’s heat has steadied after last week’s easing. Mato Grosso is at 190.1 (Red), almost unchanged (-0.6). It has been above 180 throughout the tracking period, and now sits about 10 below the 200 drought-development threshold. Parana at 170.2 (Elevated), up +1.8 on yesterday’s 168.4, still well below its 194.2 series high.",
      "decay_metrics": {
        "intrinsic_momentum": 0.2,
        "decay_factor": 0.7183,
        "effective_momentum": 0.1293
      },
      "vector_field": {
        "x": 45,
        "cumulative_y": -0.9509,
        "direction_degree": 7.37
      }
    },
    {
      "original_index": 50,
      "paragraph_index": 46,
      "consumption_phase": "Afternoon",
      "paragraph_type": "semantic",
      "paragraph_sign": "+",
      "default_text": "India, Karnataka came onto Watch at 153.4. Karnataka grows most of India’s coffee, both Robusta and Arabica. This lines up with the expectation of a smaller 2026/27 crop to 380,000 tons (-5%) and its warning that output will fall short after a weak monsoon in Karnataka. Arabica harvesting there starts in November to December and Robusta in December to February. Heat stress during final bean fill would mean smaller beans and lower out turn, the same problem Vietnam had in early picking. A Watch reading is not yet a supply shock. But it backs the India-shortfall story the press cites as support for London, and it would matter more if it rose into Elevated (160) before the harvest.",
      "decay_metrics": {
        "intrinsic_momentum": 0.35,
        "decay_factor": 0.7369,
        "effective_momentum": 0.2321
      },
      "vector_field": {
        "x": 46,
        "cumulative_y": -0.7188,
        "direction_degree": 13.07
      }
    },
    {
      "original_index": 51,
      "paragraph_index": 47,
      "consumption_phase": "Afternoon",
      "paragraph_type": "semantic",
      "paragraph_sign": "-",
      "default_text": "In Peru, the cold eased on both regions Pasco rose +2.8 to 10.2, moving from Elevated to Watch for the first time in the series. Junin rose +3.5 to 8.0 and stays Elevated.",
      "decay_metrics": {
        "intrinsic_momentum": -0.22,
        "decay_factor": 0.7561,
        "effective_momentum": -0.1913
      },
      "vector_field": {
        "x": 47,
        "cumulative_y": -0.9101,
        "direction_degree": -10.83
      }
    },
    {
      "original_index": 57,
      "paragraph_index": 48,
      "consumption_phase": "Afternoon",
      "paragraph_type": "semantic",
      "paragraph_sign": "neutral",
      "default_text": "*6. ARBITRAGE: ORIGIN VS FUTURES*",
      "decay_metrics": {
        "intrinsic_momentum": 0.0,
        "decay_factor": 0.6465,
        "effective_momentum": 0.0
      },
      "vector_field": {
        "x": 48,
        "cumulative_y": -0.9101,
        "direction_degree": 0.0
      }
    },
    {
      "original_index": 58,
      "paragraph_index": 49,
      "consumption_phase": "Afternoon",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "The futures arbitrage eased to about 1.84x on the NY December/London January basis, from 1.85x, and to about 1.82x on the March basis. The Vietnam origin arbitrage rose to about 1.69x, from 1.66x, because Arabica FAQ widened up while Robusta farm gate fell 84,000. The origin/futures ratio rose to about 0.92 on the December basis and 0.93 on the March basis. That is at the very top of the historical range of 0.75 to 0.93.",
      "decay_metrics": {
        "intrinsic_momentum": -0.25,
        "decay_factor": 0.7959,
        "effective_momentum": -0.199
      },
      "vector_field": {
        "x": 49,
        "cumulative_y": -1.1091,
        "direction_degree": -11.25
      }
    },
    {
      "original_index": 59,
      "paragraph_index": 50,
      "consumption_phase": "Afternoon",
      "paragraph_type": "semantic",
      "paragraph_sign": "neutral",
      "default_text": "*7. INTEREST RATES & FX*",
      "decay_metrics": {
        "intrinsic_momentum": 0.0,
        "decay_factor": 0.6805,
        "effective_momentum": 0.0
      },
      "vector_field": {
        "x": 50,
        "cumulative_y": -1.1091,
        "direction_degree": 0.0
      }
    },
    {
      "original_index": 60,
      "paragraph_index": 51,
      "consumption_phase": "Afternoon",
      "paragraph_type": "price",
      "paragraph_sign": "+",
      "default_text": "*SBV Strategy [GOV: SBV; MKT; NEWS]* : The SBV central rate rose +11 to 25,611 VND/USD, the first rise after eight straight falls, with a band of 24,330 to 26,892. Commercial banks also depreciates to 25,410/25,820 (+30). The SBV has added a new tool, from today it will buy dollars for spot delivery at 25,500 VND/USD on Mondays and Wednesdays, from banks with a long dollar position, this mechanics will follow its 182-day USD/VND swap of up to 2 billion USD, started on 6th November. The central rate sits about 0.8% above commercial banks buying rate, and the ceiling is about 4.2% above selling rate.",
      "decay_metrics": {
        "intrinsic_momentum": 0.22,
        "decay_factor": 0.8378,
        "effective_momentum": 0.1843
      },
      "vector_field": {
        "x": 51,
        "cumulative_y": -0.9248,
        "direction_degree": 10.44
      }
    },
    {
      "original_index": 62,
      "paragraph_index": 52,
      "consumption_phase": "Afternoon",
      "paragraph_type": "semantic",
      "paragraph_sign": "+",
      "default_text": "*VND Liquidity & Carry [COMCO assessment]* : The SBV's move to buy dollars at 25,500 sets a floor under USD/VND. It means the SBV does not want the dong to strengthen much beyond current levels. Together with a hawkish Fed, today's turn in the central rate likely marks the end of the dong's two-week rise.",
      "decay_metrics": {
        "intrinsic_momentum": 0.18,
        "decay_factor": 0.8596,
        "effective_momentum": 0.1393
      },
      "vector_field": {
        "x": 52,
        "cumulative_y": -0.7855,
        "direction_degree": 7.93
      }
    },
    {
      "original_index": 63,
      "paragraph_index": 53,
      "consumption_phase": "Afternoon",
      "paragraph_type": "semantic",
      "paragraph_sign": "+",
      "default_text": "For exporters, a stable to slightly weaker dong restores some VND value to FOB sales and eases the margin squeeze. For farmers, a weaker dong would help farm gate hold up against London's falls. But the effect is small compared with today's -650 VND/kg move.",
      "decay_metrics": {
        "intrinsic_momentum": 0.12,
        "decay_factor": 0.8819,
        "effective_momentum": 0.0952
      },
      "vector_field": {
        "x": 53,
        "cumulative_y": -0.6903,
        "direction_degree": 5.44
      }
    },
    {
      "original_index": 52,
      "paragraph_index": 54,
      "consumption_phase": "Afternoon",
      "paragraph_type": "semantic",
      "paragraph_sign": "neutral",
      "default_text": "*4. OIL & GAS: A GLOBAL & LOCAL PERSPECTIVE*",
      "decay_metrics": {
        "intrinsic_momentum": 0.0,
        "decay_factor": 0.754,
        "effective_momentum": 0.0
      },
      "vector_field": {
        "x": 54,
        "cumulative_y": -0.6903,
        "direction_degree": 0.0
      }
    },
    {
      "original_index": 54,
      "paragraph_index": 55,
      "consumption_phase": "Afternoon",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "*Vietnam Fuel Prices [GOV: MOIT/MOF; NEWS]* : The next adjustment is due tomorrow 12th November, and the press expects a cut of under 2,000 VND/litre, the fourth in a row. Since 8th October, E5 has fallen -6,802 and E10 -7,096 VND/litre, while diesel has fallen only -422. Diesel is now -35.9% below its 3rd April 2026 peak of 44,788 VND/litre. Because diesel has lagged gasoline, it has the most room to fall tomorrow. That would help trucking and mechanical drying as flow doubles.",
      "decay_metrics": {
        "intrinsic_momentum": -0.25,
        "decay_factor": 0.9284,
        "effective_momentum": -0.2321
      },
      "vector_field": {
        "x": 55,
        "cumulative_y": -0.9224,
        "direction_degree": -13.07
      }
    },
    {
      "original_index": 11,
      "paragraph_index": 56,
      "consumption_phase": "Closing",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "Brent firmed up slightly, from recent close at 91.5 USD/barrel (-1.2%) and briefly traded near 89.70, its lowest since late August as new attacks on shipping in Hormuz took place. Vietnam's retail fuel adjustment tomorrow and is expected to bring a cut of under -2,000 VND/litre. [ *NEWS* ]",
      "decay_metrics": {
        "intrinsic_momentum": -0.18,
        "decay_factor": 0.9525,
        "effective_momentum": -0.1543
      },
      "vector_field": {
        "x": 56,
        "cumulative_y": -1.0767,
        "direction_degree": -8.77
      }
    },
    {
      "original_index": 53,
      "paragraph_index": 57,
      "consumption_phase": "Closing",
      "paragraph_type": "semantic",
      "paragraph_sign": "-",
      "default_text": "*Global Oil and Gas [NEWS]* : Brent and WTI lowers by the end of yesterday but firmed up slightly from its two-month low as attacks on shipping in Hormuz offset hopes of a US & Iran truce. Broadly speaking, the market is currently hinging on an easing of the US and Iran tensions through signals that Washington is not planning further military action, including remarks at the G7 foreign ministers' meeting, are easing fears of supply disruption. Further news on excess supply as OPEC output rose 1.38 million barrels a day in October to 22.87 million. The US Energy Information Administration expects a prolonged surplus and weak demand. The risk of further Fed hikes weighs on the energy demand outlook. The only upside risk remains is the shipping condition through Hormuz which is now being accounted as a residual risk.",
      "decay_metrics": {
        "intrinsic_momentum": -0.28,
        "decay_factor": 0.9772,
        "effective_momentum": -0.2463
      },
      "vector_field": {
        "x": 57,
        "cumulative_y": -1.323,
        "direction_degree": -13.84
      }
    },
    {
      "original_index": 64,
      "paragraph_index": 58,
      "consumption_phase": "Closing",
      "paragraph_type": "semantic",
      "paragraph_sign": "neutral",
      "default_text": "*8. LOGISTICS & FREIGHT: A GLOBAL & LOCAL PERSPECTIVE*",
      "decay_metrics": {
        "intrinsic_momentum": 0.0,
        "decay_factor": 0.8355,
        "effective_momentum": 0.0
      },
      "vector_field": {
        "x": 58,
        "cumulative_y": -1.323,
        "direction_degree": 0.0
      }
    },
    {
      "original_index": 65,
      "paragraph_index": 59,
      "consumption_phase": "Closing",
      "paragraph_type": "semantic",
      "paragraph_sign": "-",
      "default_text": "*Red Sea & Suez Risk [MKT: Drewry; NEWS; COMCO assessment]* : Signals that Washington is not planning further military action, and the G7 remarks, keep the risk of escalation low. But new attacks on shipping in Hormuz show the risk to tankers persists.",
      "decay_metrics": {
        "intrinsic_momentum": -0.1,
        "decay_factor": 0.8572,
        "effective_momentum": -0.0771
      },
      "vector_field": {
        "x": 59,
        "cumulative_y": -1.4001,
        "direction_degree": -4.41
      }
    },
    {
      "original_index": 12,
      "paragraph_index": 60,
      "consumption_phase": "Closing",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "US October CPI rose 0.4%, 10 basis points higher than expectations. CME FedWatch now puts the odds of a December Fed hike at about 90%, and the Dollar Index rose to about 102.2. The SBV central rate rose +11 to 25,611 VND/USD, ending eight straight falls. The SBV also began buying spot dollars at 25,500 today. [ *GOV: SBV; MKT; NEWS* ]",
      "decay_metrics": {
        "intrinsic_momentum": -0.42,
        "decay_factor": 1.0,
        "effective_momentum": -0.378
      },
      "vector_field": {
        "x": 60,
        "cumulative_y": -1.7781,
        "direction_degree": -20.71
      }
    },
    {
      "original_index": 61,
      "paragraph_index": 61,
      "consumption_phase": "Closing",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "*Dollar & Fed [MKT; NEWS]* : US October CPI rose 0.4% higher than expectations by 10 basis points. CME FedWatch puts the odds of a December Fed hike at about 90%. Waller supports at least a quarter-point hike and does not rule out half a point. The two-year Treasury yield rose about 18 basis points to 4.73%. The Dollar Index rose.",
      "decay_metrics": {
        "intrinsic_momentum": -0.45,
        "decay_factor": 1.0,
        "effective_momentum": -0.405
      },
      "vector_field": {
        "x": 61,
        "cumulative_y": -2.1831,
        "direction_degree": -22.05
      }
    },
    {
      "original_index": 7,
      "paragraph_index": 62,
      "consumption_phase": "Closing",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "The Brazilian real weakened further to 5.59 per dollar, a 15-month low. That encouraged Brazilian selling, and domestic prices in Minas Gerais rose in reais. Bags of Arabica waiting for ICE grading doubled to an eight-month high. [ *ICE; NEWS* ]",
      "decay_metrics": {
        "intrinsic_momentum": -0.78,
        "decay_factor": 1.0,
        "effective_momentum": -0.702
      },
      "vector_field": {
        "x": 62,
        "cumulative_y": -2.8851,
        "direction_degree": -35.07
      }
    },
    {
      "original_index": 55,
      "paragraph_index": 63,
      "consumption_phase": "Closing",
      "paragraph_type": "semantic",
      "paragraph_sign": "neutral",
      "default_text": "*5. EXCHANGE RELATED*",
      "decay_metrics": {
        "intrinsic_momentum": 0.0,
        "decay_factor": 0.9494,
        "effective_momentum": 0.0
      },
      "vector_field": {
        "x": 63,
        "cumulative_y": -2.8851,
        "direction_degree": 0.0
      }
    },
    {
      "original_index": 8,
      "paragraph_index": 64,
      "consumption_phase": "Closing",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "Arabica certified stocks were almost unchanged at 241,368 bags (-35). But bags waiting for grading jumped +52,436 to 104,370. If all of it passes, certified stocks would reach about 345,700 bags. Robusta certified stocks fell -40 tons to 66,420 tons. [ *ICE; COMCO assessment* ]",
      "decay_metrics": {
        "intrinsic_momentum": -0.75,
        "decay_factor": 1.0,
        "effective_momentum": -0.675
      },
      "vector_field": {
        "x": 64,
        "cumulative_y": -3.5601,
        "direction_degree": -34.02
      }
    },
    {
      "original_index": 56,
      "paragraph_index": 65,
      "consumption_phase": "Closing",
      "paragraph_type": "price",
      "paragraph_sign": "-",
      "default_text": "*Certified Stocks [ICE; NEWS; COMCO assessment]* : Arabica certified stocks were almost unchanged at 241,368 bags (-35), 23,722 above September's 27-year low. Bags waiting for grading jumped by +52,436 to 104,370, an eight-month high. If all of them pass, certified stocks would reach about 345,700 bags. Robusta certified stocks fell -40 tons to 66,420 tons (6,642 lots). Today's data puts yesterday's \"draw\" in context. The certified and pending changes together rose +52,401 bags. Because that equals arrivals minus failed lots minus coffee leaving certified stocks, at least 52,401 bags of new coffee arrived in one session. Brazilian coffee is now arriving at the exchange much faster than it is being drawn down. The dominant drivers is solely on the Real's 15-month low, Brazil's strong exports, the grading queue at an eight-month high and Robusta supply incoming as Vietnam's harvest progresses. Low certified stocks remain the underlying immediate risk that the market need to solve before accounting for the macro risk of weather volatility.",
      "decay_metrics": {
        "intrinsic_momentum": -0.85,
        "decay_factor": 1.0,
        "effective_momentum": -0.765
      },
      "vector_field": {
        "x": 65,
        "cumulative_y": -4.3251,
        "direction_degree": -37.42
      }
    }
  ],
  "market_summary": {
    "summary_all_blog_sign": "-",
    "total_effective_momentum": -4.3251,
    "trend_trajectory": "Downward",
    "digestive_journey": "The session opened with immediate physical supply pressure as eased rains in Vietnam's western coffee belt doubled daily farmer flows to 3,800–4,000 tons, pulling farm-gate prices down -600 to -700 VND/kg to the critical 84,000 VND/kg red-cherry anchor, though heavy morning beta decay muted the lasting weight of this early drop. Mid-day price action digested softer FOB prompt differentials (+140 to +160) and falling Northwest Arabica cherry prices alongside stabilizing counter-forces from scarce picking labor, resilient intercrop income, and farmer resistance below 82,000 VND/kg. Afternoon sentiment staged a partial recovery via non-commutative phase shifts triggered by afternoon highland rain risks, Karnataka drought watch signals, and SBV's USD spot-buying floor supporting local VND export margins. However, the closing phase delivered un-decayed macro and exchange shocks—hotter-than-expected US CPI (0.4%) driving a stronger Dollar Index, the Brazilian Real hitting a 15-month low (5.59) spurring aggressive producer selling, and ICE pending Arabica grading stocks surging by +52,436 bags—driving cumulative effective momentum sharply downward into the close."
  }
}

    """
)