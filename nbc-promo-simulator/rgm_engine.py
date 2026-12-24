from dataclasses import dataclass
import numpy as np
import pandas as pd

@dataclass
class PromoScenario:
    territory_group: str
    region: str
    category: str
    brand: str
    channel: str
    pack_size: str
    baseline_cases: float
    sticker_price: float
    cogs_per_case: float
    fixed_promo_cost: float
    discount_pct: float
    expected_uplift_pct: float
    hoarding_dip_pct: float = 0.0

    def __post_init__(self):
        if self.baseline_cases <= 0 or self.sticker_price <= 0:
            raise ValueError("Baseline volume and selling price must be greater than zero.")
        if self.cogs_per_case < 0 or self.fixed_promo_cost < 0:
            raise ValueError("Costs cannot be negative.")

def evaluate_single_promo(promo: PromoScenario) -> dict:
    df = pd.DataFrame([{
        "Territory_Group": promo.territory_group,
        "Region": promo.region,
        "Category": promo.category,
        "Brand": promo.brand,
        "Channel": promo.channel,
        "Pack_Size": promo.pack_size,
        "Baseline_Cases": promo.baseline_cases,
        "Sticker_Price": promo.sticker_price,
        "COGS_Per_Case": promo.cogs_per_case,
        "Fixed_Promo_Cost": promo.fixed_promo_cost,
        "Discount_Pct": promo.discount_pct,
        "Expected_Uplift_Pct": promo.expected_uplift_pct,
        "Hoarding_Dip_Pct": promo.hoarding_dip_pct
    }])
    return evaluate_batch_dataframe(df).iloc[0].to_dict()

def evaluate_batch_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Vectorized v2 RGM engine: models Promo Week shipments + Post-Promo hoarding dip separately."""
    required_cols = [
        "Region", "Channel", "Pack_Size", "Baseline_Cases",
        "Sticker_Price", "COGS_Per_Case", "Discount_Pct", "Expected_Uplift_Pct"
    ]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in uploaded file: {', '.join(missing)}")

    out = df.copy()
    if "Territory_Group" not in out.columns:
        gl_regions = {"Lagos", "Lagos Central", "Lagos Mainland", "Lagos Rural (Hinterland)", "West"}
        out["Territory_Group"] = np.where(out["Region"].isin(gl_regions), "Greater Lagos", "Greater Nigeria")
    if "Category" not in out.columns:
        out["Category"] = "Core Sparkling"
    if "Brand" not in out.columns:
        out["Brand"] = "Coke"

    out["Fixed_Promo_Cost"] = out.get("Fixed_Promo_Cost", 0).fillna(0)
    out["Hoarding_Dip_Pct"] = out.get("Hoarding_Dip_Pct", 0).fillna(0)

    # 1. Baseline Financials (Normal Week)
    out["Base_NSR"] = out["Baseline_Cases"] * out["Sticker_Price"]
    out["Base_Profit"] = out["Base_NSR"] - (out["Baseline_Cases"] * out["COGS_Per_Case"])

    # 2. Two-Period Volume Accounting (Shipped Promo Volume vs. Post-Promo Hoarding Dip)
    gross_promo_cases = out["Baseline_Cases"] * (1 + out["Expected_Uplift_Pct"] / 100.0)
    hoarded_cases = out["Baseline_Cases"] * (out["Hoarding_Dip_Pct"] / 100.0)
    out["Net_Uplift_Pct"] = out["Expected_Uplift_Pct"] - out["Hoarding_Dip_Pct"]  # Uncapped net cycle uplift
    out["Promo_Cases"] = gross_promo_cases - hoarded_cases  # Net incremental cycle volume

    # 3. Promo Financials (Discount applies to ALL gross promo cases shipped in Week 1)
    promo_gross_rev = gross_promo_cases * out["Sticker_Price"]
    discount_spend = promo_gross_rev * (out["Discount_Pct"] / 100.0)
    out["Promo_NSR"] = (out["Promo_Cases"] * out["Sticker_Price"]) - discount_spend
    out["Total_Trade_Spend"] = discount_spend + out["Fixed_Promo_Cost"]

    # Week 1 Profit minus Lost Full-Margin Profit from Week 2 Hoarding Dip
    week1_profit = (promo_gross_rev - discount_spend) - (gross_promo_cases * out["COGS_Per_Case"]) - out["Fixed_Promo_Cost"]
    lost_dip_profit = hoarded_cases * (out["Sticker_Price"] - out["COGS_Per_Case"])
    out["Promo_Profit"] = week1_profit - lost_dip_profit

    # 4. ROI & Break-Even Thresholds (Accounting for full discount + hoarding leakage)
    out["Net_Profit_Impact"] = out["Promo_Profit"] - out["Base_Profit"]
    out["Promo_ROI_Pct"] = np.where(
        out["Total_Trade_Spend"] > 0,
        (out["Net_Profit_Impact"] / out["Total_Trade_Spend"]) * 100.0,
        0.0
    )

    promo_unit_margin = (out["Sticker_Price"] * (1 - out["Discount_Pct"] / 100.0)) - out["COGS_Per_Case"]
    discount_per_case = out["Sticker_Price"] * (out["Discount_Pct"] / 100.0)
    if isinstance(promo_unit_margin, pd.Series):
        # Total profit needed = Base_Profit + Fixed_Cost + Lost_Dip_Profit + Discount_On_Hoarded_Cases
        required_gross_cases = np.where(
            promo_unit_margin > 0,
            (out["Base_Profit"] + out["Fixed_Promo_Cost"] + lost_dip_profit + (hoarded_cases * discount_per_case)) / promo_unit_margin,
            np.nan
        )
    else:
        required_gross_cases = (out["Base_Profit"] + out["Fixed_Promo_Cost"] + lost_dip_profit + (hoarded_cases * discount_per_case)) / promo_unit_margin if promo_unit_margin > 0 else np.nan

    out["Breakeven_Cases"] = required_gross_cases - hoarded_cases
    out["Breakeven_Uplift_Pct"] = ((out["Breakeven_Cases"] - out["Baseline_Cases"]) / out["Baseline_Cases"]) * 100.0
    out["Status"] = np.where(out["Promo_ROI_Pct"] > 0, "Profitable", "Unprofitable")

    round_cols = ["Base_NSR", "Promo_NSR", "Total_Trade_Spend", "Base_Profit", "Promo_Profit", "Net_Profit_Impact", "Promo_Cases", "Breakeven_Cases"]
    out[round_cols] = out[round_cols].round(0)
    out[["Net_Uplift_Pct", "Breakeven_Uplift_Pct", "Promo_ROI_Pct"]] = out[["Net_Uplift_Pct", "Breakeven_Uplift_Pct", "Promo_ROI_Pct"]].round(2)

    return out
