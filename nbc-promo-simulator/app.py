import io
import altair as alt
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

from rgm_engine import PromoScenario, evaluate_single_promo, evaluate_batch_dataframe

st.set_page_config(page_title="ComEx Promo ROI Simulator", layout="wide")

# --- 1. CENTRALIZED DOMAIN CONFIGURATION ---
TERRITORY_MAP = {
    "Greater Lagos": ["All Greater Lagos", "Lagos", "Lagos Central", "Lagos Mainland", "Lagos Rural (Hinterland)", "West"],
    "Greater Nigeria": ["All Greater Nigeria", "Central", "East", "North Central", "North"],
    "Total Nigeria": ["All Regions Combined"]
}

CATEGORY_BRAND_MAP = {
    "Core Sparkling": ["Coke", "Fanta", "Sprite"],
    "Energy": ["Monster", "Predator"],
    "Juice": ["5Alive"],
    "Plasma": ["Plasma Biscuit"],
    "Eva": ["Eva Water"]
}

PACK_SIZES = ["30cl PET", "35cl RGB", "50cl PET", "75cl PET", "1.5 Litres", "33cl Can"]
CHANNELS = ["Traditional Trade (Wholesalers)", "Modern Trade (Supermarkets)", "HoReCa"]

# --- 2. REUSABLE FORMATTING & CHART HELPERS ---
def format_naira(value: float, signed: bool = False) -> str:
    """Prevents KPI card truncation on large Naira figures while preserving 2 decimal precision."""
    sign = "+" if (signed and value > 0) else ("-" if value < 0 else "")
    abs_val = abs(value)
    if abs_val >= 1_000_000_000:
        return f"{sign}₦{abs_val / 1_000_000_000:,.2f}B"
    if abs_val >= 1_000_000:
        return f"{sign}₦{abs_val / 1_000_000:,.2f}M"
    if abs_val >= 100_000:
        return f"{sign}₦{abs_val / 1_000:,.2f}K"
    return f"{sign}₦{abs_val:,.2f}"

def render_bar_chart(df: pd.DataFrame, x_col: str, y_col: str, color_col: str = None, domain: list = None, palette: list = None, height: int = 310):
    """Single reusable Altair bar chart renderer (DRY principle)."""
    encoding = {
        "x": alt.X(f"{x_col}:N", title=None, axis=alt.Axis(labelAngle=0, labelFontSize=12)),
        "y": alt.Y(f"{y_col}:Q", title=None, axis=alt.Axis(format="~s")),
        "tooltip": [x_col, alt.Tooltip(f"{y_col}:Q", format=",.2f")]
    }
    if color_col:
        encoding["xOffset"] = f"{color_col}:N"
        encoding["color"] = alt.Color(
            f"{color_col}:N",
            scale=alt.Scale(domain=domain, range=palette),
            legend=alt.Legend(orient="bottom", direction="horizontal", title=None)
        )
        encoding["tooltip"].insert(1, color_col)
    else:
        encoding["color"] = alt.condition(
            alt.datum[y_col] >= 0,
            alt.value("#D4080B"),
            alt.value("#6D0B0B")
        )

    chart = alt.Chart(df).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=42).encode(**encoding).properties(height=height)
    st.altair_chart(chart, use_container_width=True)

# --- 3. EXECUTIVE STYLING ---
from pathlib import Path

css_path = Path(__file__).parent / "styles.css"
if css_path.exists():
    st.markdown(f"<style>{css_path.read_text()}</style>", unsafe_allow_html=True)


st.markdown("""
<div class="header-banner">
    <h1>FMCG Beverage Promo & RGM Simulator</h1>
    <p>Fragmented Trade Uplift Engine &bull; Automated Excel-to-PowerPoint Reporting</p>
</div>
""", unsafe_allow_html=True)


tab_single, tab_batch = st.tabs([
    ":material/tune: Single Promo Simulator",
    ":material/upload_file: Multi-Region Batch Evaluator"
])

# ==========================================
# TAB 1: FOCUSED SINGLE SCENARIO SIMULATOR
# ==========================================
with tab_single:
    st.sidebar.markdown("### 1. Territory & OBPPC Scope")
    territory_group = st.sidebar.selectbox("Territory Division", list(TERRITORY_MAP.keys()))
    region = st.sidebar.selectbox("Region", TERRITORY_MAP[territory_group], key=f"reg_{territory_group}")
    category = st.sidebar.selectbox("Category", list(CATEGORY_BRAND_MAP.keys()))
    brand = st.sidebar.selectbox("Brand", CATEGORY_BRAND_MAP[category], key=f"brd_{category}")
    channel = st.sidebar.selectbox("Channel", CHANNELS)
    pack_size = st.sidebar.selectbox("Pack Size", PACK_SIZES, index=2)

    st.sidebar.divider()
    st.sidebar.markdown("### 2. Baseline & Unit Economics")
    baseline_cases = st.sidebar.number_input("Normal Weekly Volume (Cases)", min_value=100, value=2000, step=100)
    sticker_price = st.sidebar.number_input("Selling Price per Case (₦)", min_value=500, value=4800, step=100)
    cogs_per_case = st.sidebar.number_input("Variable Cost / COGS per Case (₦)", min_value=200, value=3100, step=100)
    fixed_promo_cost = st.sidebar.number_input("Fixed Activation / POSM Cost (₦)", min_value=0, value=250000, step=50000)

    st.sidebar.divider()
    st.sidebar.markdown("### 3. Discount & Market Dynamics")
    discount_pct = st.sidebar.slider("Trade Discount Offered (%)", 0, 40, 10)
    expected_uplift_pct = st.sidebar.slider("Expected Gross Volume Uplift (%)", 0, 100, 25)
    hoarding_dip_pct = st.sidebar.slider(
        "Wholesaler Forward-Buying / Dip (%)", 0, 50, 10,
        help="Subtracts early wholesaler hoarding that causes post-promo order dips."
    )

    scenario = PromoScenario(
        territory_group, region, category, brand, channel, pack_size,
        baseline_cases, sticker_price, cogs_per_case, fixed_promo_cost,
        discount_pct, expected_uplift_pct, hoarding_dip_pct
    )
    res = evaluate_single_promo(scenario)
    be_text = f"{res['Breakeven_Uplift_Pct']:.2f}%" if pd.notna(res["Breakeven_Uplift_Pct"]) else "Unprofitable"

    def build_single_ppt(r):
        prs = Presentation()
        s1 = prs.slides.add_slide(prs.slide_layouts[5])
        t1 = s1.shapes.title
        verdict = "delivers positive ROI" if r["Promo_ROI_Pct"] > 0 else "dilutes net profit margin"
        t1.text = f"{r['Region']} | {r['Brand']} {r['Pack_Size']} ({discount_pct}% Off) {verdict}"
        t1.text_frame.paragraphs[0].font.size = Pt(20)
        t1.text_frame.paragraphs[0].font.bold = True
        t1.text_frame.paragraphs[0].font.color.rgb = RGBColor(212, 8, 11)

        box = s1.shapes.add_textbox(Inches(0.6), Inches(1.5), Inches(8.8), Inches(4.5))
        tf = box.text_frame
        tf.word_wrap = True
        bullets = [
            f"Scope: {r['Territory_Group']} ({r['Region']}) | {r['Category']} - {r['Brand']} | {r['Channel']}",
            f"Net Volume Uplift: {r['Baseline_Cases']:,.0f} to {r['Promo_Cases']:,.0f} cases ({r['Net_Uplift_Pct']:.2f}% true growth after {hoarding_dip_pct}% hoarding adjustment).",
            f"Financial Waterfall: Promo NSR = ₦{r['Promo_NSR']:,.2f} | Total Trade Spend = ₦{r['Total_Trade_Spend']:,.2f}.",
            f"Bottom-Line Impact: Net Profit changed by {'-' if r['Net_Profit_Impact'] < 0 else '+'}₦{abs(r['Net_Profit_Impact']):,.2f} (Promo ROI: {r['Promo_ROI_Pct']:.2f}%).",
            f"Break-Even Target: Requires {be_text} net uplift to protect baseline profit."
        ]
        for b in bullets:
            p = tf.add_paragraph()
            p.text = f"- {b}"
            p.font.size = Pt(15)
            p.space_after = Pt(12)

        buf = io.BytesIO()
        prs.save(buf)
        return buf.getvalue()

    # Subheader + Export Button
    bar_left, bar_right = st.columns([3, 1])
    with bar_left:
        st.markdown(f"#### {brand} ({pack_size}) &bull; {region} ({territory_group})")
    with bar_right:
        st.download_button(
            "Export PowerPoint (.pptx)",
            data=build_single_ppt(res),
            file_name=f"ComEx_{brand}_{region}_{pack_size.replace(' ', '')}.pptx",
            mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
            icon=":material/slideshow:",
            use_container_width=True
        )

    # Compact, Truncation-Proof KPI Row (2 Decimal Places)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Promo Net Sales Revenue", format_naira(res["Promo_NSR"]), f"{format_naira(res['Promo_NSR'] - res['Base_NSR'], signed=True)} vs Base")
    c2.metric("Net Profit Impact", format_naira(res["Net_Profit_Impact"], signed=True), "+Profitable" if res["Promo_ROI_Pct"] > 0 else "-Unprofitable")
    c3.metric("Promo ROI %", f"{res['Promo_ROI_Pct']:.2f}%", f"Spend: {format_naira(res['Total_Trade_Spend'])}", delta_color="off")
    c4.metric("Break-Even Uplift Needed", be_text, f"True Growth: {res['Net_Uplift_Pct']:.2f}%", delta_color="off")

    # Plain-English Executive Callout
    if pd.isna(res["Breakeven_Uplift_Pct"]):
        st.error("**Critical Alert:** Discount exceeds unit gross margin. Every case sold loses money.", icon=":material/error:")
    elif res["Promo_ROI_Pct"] <= 0:
        st.warning(
            f"**Unprofitable Promo:** After removing {hoarding_dip_pct}% from wholesaler hoarding, "
            f"true sales growth is only {res['Net_Uplift_Pct']:.2f}%—below the {be_text} needed to break even.",
            icon=":material/warning:"
        )
    else:
        st.success(
            f"**Profitable Promo:** True sales growth ({res['Net_Uplift_Pct']:.2f}%) beats the {be_text} "
            f"break-even target, adding {format_naira(res['Net_Profit_Impact'])} in extra profit.",
            icon=":material/check_circle:"
        )
        st.divider()

    # Exact Full-Precision Financial Waterfall Table
    st.markdown("#### Exact Financial Waterfall Summary")
    waterfall_df = pd.DataFrame({
        "Commercial Metric": [
            "Volume (Cases)",
            "Net Sales Revenue (₦)",
            "Total Trade & Promo Spend (₦)",
            "Net Profit (₦)"
        ],
        "Baseline (No Promo)": [
            f"{res['Baseline_Cases']:,.0f}",
            f"₦{res['Base_NSR']:,.2f}",
            "₦0.00",
            f"₦{res['Base_Profit']:,.2f}"
        ],
        "Promo Scenario": [
            f"{res['Promo_Cases']:,.0f}",
            f"₦{res['Promo_NSR']:,.2f}",
            f"₦{res['Total_Trade_Spend']:,.2f}",
            f"₦{res['Promo_Profit']:,.2f}"
        ],
        "Variance": [
            f"{res['Promo_Cases'] - res['Baseline_Cases']:+,.0f}",
            f"{'-' if (res['Promo_NSR'] - res['Base_NSR']) < 0 else '+'}₦{abs(res['Promo_NSR'] - res['Base_NSR']):,.2f}",
            f"+₦{res['Total_Trade_Spend']:,.2f}",
            f"{'-' if res['Net_Profit_Impact'] < 0 else '+'}₦{abs(res['Net_Profit_Impact']):,.2f}"
        ]
    })
    st.dataframe(waterfall_df, width="stretch", hide_index=True)

    st.divider()

    # Clean, Purpose-Built Side-by-Side Visuals (No Fake Regional Extrapolation)
    v_left, v_right = st.columns(2)
    with v_left:
        st.markdown("#### Financial Impact: Baseline vs. Promo (₦)")
        fin_df = pd.DataFrame({
            "Stage": ["Baseline", "Baseline", "Promo", "Promo"],
            "Metric": ["Net Sales Revenue", "Net Profit", "Net Sales Revenue", "Net Profit"],
            "Value": [res["Base_NSR"], res["Base_Profit"], res["Promo_NSR"], res["Promo_Profit"]]
        })
        render_bar_chart(
            fin_df,
            "Stage",
            "Value",
            "Metric",
            ["Net Sales Revenue", "Net Profit"],
            ["#CFD6D3", "#D4080B"]
        )

    with v_right:
        st.markdown("#### Volume Threshold: Actual vs. Break-Even (Cases)")
        be_cases_val = res["Breakeven_Cases"] if pd.notna(res["Breakeven_Cases"]) else 0
        vol_df = pd.DataFrame({
            "Stage": ["1. Baseline", "2. Net Promo", "3. Break-Even"],
            "Metric": ["Volume", "Volume", "Volume"],
            "Value": [res["Baseline_Cases"], res["Promo_Cases"], be_cases_val]
        })
        render_bar_chart(vol_df, "Stage", "Value")
# ==========================================
# TAB 2: MULTI-REGION BATCH UPLOADER & CHART MIXER
# ==========================================
with tab_batch:
    st.markdown("#### Multi-Region & Category Promo Evaluator")
    st.write("Analyze real multi-region promo tables across all 8 Nigerian markets, mix dimensions dynamically, and export a 2-slide executive deck.")

    sample_data = pd.DataFrame([
        {"Territory_Group": "Greater Lagos", "Region": "Lagos", "Category": "Core Sparkling", "Brand": "Coke", "Channel": "Modern Trade", "Pack_Size": "50cl PET", "Baseline_Cases": 5000, "Sticker_Price": 4800, "COGS_Per_Case": 3100, "Fixed_Promo_Cost": 250000, "Discount_Pct": 8, "Expected_Uplift_Pct": 40, "Hoarding_Dip_Pct": 5},
        {"Territory_Group": "Greater Lagos", "Region": "Lagos Central", "Category": "Core Sparkling", "Brand": "Fanta", "Channel": "Modern Trade", "Pack_Size": "33cl Can", "Baseline_Cases": 3200, "Sticker_Price": 6200, "COGS_Per_Case": 3900, "Fixed_Promo_Cost": 200000, "Discount_Pct": 10, "Expected_Uplift_Pct": 38, "Hoarding_Dip_Pct": 5},
        {"Territory_Group": "Greater Lagos", "Region": "Lagos Mainland", "Category": "Core Sparkling", "Brand": "Sprite", "Channel": "Traditional Trade", "Pack_Size": "35cl RGB", "Baseline_Cases": 6500, "Sticker_Price": 3600, "COGS_Per_Case": 2300, "Fixed_Promo_Cost": 300000, "Discount_Pct": 6, "Expected_Uplift_Pct": 42, "Hoarding_Dip_Pct": 10},
        {"Territory_Group": "Greater Lagos", "Region": "Lagos Rural (Hinterland)", "Category": "Energy", "Brand": "Predator", "Channel": "Traditional Trade", "Pack_Size": "30cl PET", "Baseline_Cases": 3500, "Sticker_Price": 3200, "COGS_Per_Case": 2000, "Fixed_Promo_Cost": 180000, "Discount_Pct": 15, "Expected_Uplift_Pct": 25, "Hoarding_Dip_Pct": 12},
        {"Territory_Group": "Greater Lagos", "Region": "West", "Category": "Eva", "Brand": "Eva Water", "Channel": "Traditional Trade", "Pack_Size": "75cl PET", "Baseline_Cases": 5500, "Sticker_Price": 2800, "COGS_Per_Case": 1800, "Fixed_Promo_Cost": 200000, "Discount_Pct": 9, "Expected_Uplift_Pct": 36, "Hoarding_Dip_Pct": 8},
        {"Territory_Group": "Greater Nigeria", "Region": "Central", "Category": "Juice", "Brand": "5Alive", "Channel": "Modern Trade", "Pack_Size": "1.5 Litres", "Baseline_Cases": 2600, "Sticker_Price": 7200, "COGS_Per_Case": 4600, "Fixed_Promo_Cost": 220000, "Discount_Pct": 10, "Expected_Uplift_Pct": 34, "Hoarding_Dip_Pct": 5},
        {"Territory_Group": "Greater Nigeria", "Region": "East", "Category": "Energy", "Brand": "Monster", "Channel": "HoReCa", "Pack_Size": "33cl Can", "Baseline_Cases": 1900, "Sticker_Price": 8500, "COGS_Per_Case": 5200, "Fixed_Promo_Cost": 150000, "Discount_Pct": 8, "Expected_Uplift_Pct": 32, "Hoarding_Dip_Pct": 0},
        {"Territory_Group": "Greater Nigeria", "Region": "North Central", "Category": "Plasma", "Brand": "Plasma Biscuit", "Channel": "Traditional Trade", "Pack_Size": "30cl PET", "Baseline_Cases": 4200, "Sticker_Price": 3000, "COGS_Per_Case": 1950, "Fixed_Promo_Cost": 180000, "Discount_Pct": 14, "Expected_Uplift_Pct": 22, "Hoarding_Dip_Pct": 10},
        {"Territory_Group": "Greater Nigeria", "Region": "North", "Category": "Core Sparkling", "Brand": "Coke", "Channel": "Traditional Trade", "Pack_Size": "50cl PET", "Baseline_Cases": 7000, "Sticker_Price": 4800, "COGS_Per_Case": 3100, "Fixed_Promo_Cost": 450000, "Discount_Pct": 12, "Expected_Uplift_Pct": 35, "Hoarding_Dip_Pct": 15},
    ])

    c_chk, c_dl = st.columns([1.3, 2])
    with c_chk:
        use_sample = st.checkbox("Load 8-Region NBC Sample Dataset", value=True)
    with c_dl:
        st.download_button(
            "Download Sample CSV Template",
            data=sample_data.to_csv(index=False).encode("utf-8"),
            file_name="nbc_8_regions_promos.csv",
            mime="text/csv",
            icon=":material/download:"
        )

    uploaded = st.file_uploader("Or Upload Your Own CSV / Excel Database", type=["csv", "xlsx"])
    active_df = (
        pd.read_csv(uploaded) if (uploaded and uploaded.name.endswith(".csv"))
        else (pd.read_excel(uploaded) if uploaded else (sample_data if use_sample else None))
    )

    if active_df is not None:
        try:
            eval_df = evaluate_batch_dataframe(active_df)
            st.success(f"Evaluated {len(eval_df)} regional promotions.", icon=":material/check_circle:")
            st.dataframe(eval_df, width="stretch", hide_index=True)

            st.divider()
            st.markdown("#### Interactive Dimension & Metric Builder")
            m1, m2, m3 = st.columns(3)
            with m1:
                x_dim = st.selectbox("Group By (X-Axis)", ["Region", "Territory_Group", "Category", "Brand", "Channel", "Pack_Size", "Status"])
            with m2:
                y_metric = st.selectbox("Metric (Y-Axis)", ["Net_Profit_Impact", "Promo_NSR", "Total_Trade_Spend", "Promo_Cases", "Promo_ROI_Pct", "Net_Uplift_Pct"])
            with m3:
                agg_method = st.selectbox("Aggregation", ["Sum", "Average"])

            grouped_df = (
                eval_df.groupby(x_dim, as_index=False)[y_metric].sum()
                if agg_method == "Sum"
                else eval_df.groupby(x_dim, as_index=False)[y_metric].mean().round(2)
            )
            render_bar_chart(grouped_df, x_dim, y_metric, height=340)

            def create_chart_image(df_plot, x_col, y_col, agg_label):
                fig, ax = plt.subplots(figsize=(8.6, 4.1), dpi=200)
                colors = ["#D4080B" if val >= 0 else "#6D0B0B" for val in df_plot[y_col]]
                bars = ax.bar(df_plot[x_col], df_plot[y_col], color=colors, width=0.5)
                ax.axhline(0, color="#666666", linewidth=0.9)
                ax.set_title(f"{agg_label} of {y_col.replace('_', ' ')} by {x_col.replace('_', ' ')}", fontsize=13, fontweight="bold", pad=12)
                ax.spines["top"].set_visible(False)
                ax.spines["right"].set_visible(False)
                ax.grid(axis="y", linestyle="--", alpha=0.35)
                plt.xticks(rotation=15, ha="right", fontsize=9)
                for bar in bars:
                    h = bar.get_height()
                    offset = max(abs(df_plot[y_col])) * 0.03 if max(abs(df_plot[y_col])) > 0 else 1
                    ax.text(
                        bar.get_x() + bar.get_width() / 2,
                        h + offset if h >= 0 else h - offset,
                        f"{h:,.2f}",
                        ha="center",
                        va="bottom" if h >= 0 else "top",
                        fontsize=8,
                        fontweight="bold"
                    )
                plt.tight_layout()
                img_buf = io.BytesIO()
                plt.savefig(img_buf, format="png")
                plt.close(fig)
                img_buf.seek(0)
                return img_buf

            def build_batch_ppt(full_df, df_plot, x_col, y_col, agg_label):
                prs = Presentation()
                s1 = prs.slides.add_slide(prs.slide_layouts[5])
                t1 = s1.shapes.title
                prof_cnt = (full_df["Status"] == "Profitable").sum()
                net_tot = full_df["Net_Profit_Impact"].sum()
                t1.text = f"8-Region Promo Review: {prof_cnt}/{len(full_df)} deals profitable (₦{net_tot:+,.2f} net)"
                t1.text_frame.paragraphs[0].font.size = Pt(19)
                t1.text_frame.paragraphs[0].font.bold = True
                t1.text_frame.paragraphs[0].font.color.rgb = RGBColor(212, 8, 11)

                box = s1.shapes.add_textbox(Inches(0.6), Inches(1.5), Inches(8.8), Inches(4.5))
                tf = box.text_frame
                tf.word_wrap = True
                top_r = full_df.loc[full_df["Net_Profit_Impact"].idxmax()]
                worst_r = full_df.loc[full_df["Net_Profit_Impact"].idxmin()]
                for b in [
                    f"Total Promo NSR: ₦{full_df['Promo_NSR'].sum():,.2f} across {len(full_df)} campaigns.",
                    f"Total Trade & Activation Spend: ₦{full_df['Total_Trade_Spend'].sum():,.2f}.",
                    f"Top Performer: {top_r['Region']} ({top_r['Brand']} {top_r['Pack_Size']}) at ₦{top_r['Net_Profit_Impact']:+,.2f} ({top_r['Promo_ROI_Pct']:.2f}% ROI).",
                    f"Primary Margin Risk: {worst_r['Region']} ({worst_r['Brand']} {worst_r['Pack_Size']}) at ₦{worst_r['Net_Profit_Impact']:+,.2f} ({worst_r['Promo_ROI_Pct']:.2f}% ROI)."
                ]:
                    p = tf.add_paragraph()
                    p.text = f"- {b}"
                    p.font.size = Pt(15)
                    p.space_after = Pt(12)

                s2 = prs.slides.add_slide(prs.slide_layouts[5])
                t2 = s2.shapes.title
                t2.text = f"Breakdown: {agg_label} {y_col.replace('_', ' ')} by {x_col.replace('_', ' ')}"
                t2.text_frame.paragraphs[0].font.size = Pt(19)
                t2.text_frame.paragraphs[0].font.bold = True
                t2.text_frame.paragraphs[0].font.color.rgb = RGBColor(212, 8, 11)
                s2.shapes.add_picture(create_chart_image(df_plot, x_col, y_col, agg_label), Inches(0.7), Inches(1.5), width=Inches(8.6))

                ppt_out = io.BytesIO()
                prs.save(ppt_out)
                return ppt_out.getvalue()

            st.divider()
            dl_x, dl_p = st.columns(2)
            out_buf = io.BytesIO()
            with pd.ExcelWriter(out_buf, engine="openpyxl") as writer:
                eval_df.to_excel(writer, sheet_name="Evaluated_Promos", index=False)

            with dl_x:
                st.download_button(
                    "Download Evaluated Excel (.xlsx)",
                    data=out_buf.getvalue(),
                    file_name="ComEx_Evaluated_Promos.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    icon=":material/table_view:",
                    use_container_width=True
                )
            with dl_p:
                st.download_button(
                    "Export 2-Slide Deck with Chart (.pptx)",
                    data=build_batch_ppt(eval_df, grouped_df, x_dim, y_metric, agg_method),
                    file_name=f"ComEx_Deck_{y_metric}by{x_dim}.pptx",
                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                    icon=":material/slideshow:",
                    use_container_width=True
                )

        except Exception as e:
            st.error(f"Input Validation Error: {e}", icon=":material/error:")
            
st.caption("Disclaimer: Portfolio prototype built with 100% synthetic data for commercial analytics demonstration. No proprietary data is used.")
