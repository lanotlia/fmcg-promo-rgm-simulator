# FMCG Promotion Profitability Simulator

![Project Banner](Assets/banner.png)

### Can selling more actually make you less money?

[**Try the Simulator →**](https://fmcg-promo-rgm-simulator.streamlit.app/)

---

## 01. Meet Ada and Amaka

Ada is a commercial analyst at **Bloom Beverages Nigeria**, a fictional
company that manufactures and distributes soft drinks across Nigeria.

Amaka is a wholesaler in Lagos who buys drinks from Bloom and resells
them to smaller retailers.

Every week, Amaka purchases 100 crates of soft drinks from Bloom.

Business is going well, but Bloom wants to increase sales.

So, Ada's manager proposes a **10% discount on every crate purchased
by wholesalers for one week.**

Sounds like a good idea, right?

### From Amaka's Perspective

Amaka receives a call informing her about the promotion.

She immediately thinks...

> "Why should I buy 100 crates this week and another 100 next week
> when I can buy some of next week's stock today at a cheaper price?"

So, instead of buying her usual 100 crates, she buys 140.

She's happy. She's saved money.

### From Bloom's Perspective

At the end of the week, Ada reviews the sales figures.

| | Before the promotion | During the promotion |
|---|---:|---:|
| Crates purchased | 100 | 140 |
| Increase in orders | — | 40% |

**A 40% increase in sales volume.**

The promotion was a success!

Or was it?

The following week, Amaka returns to purchase only 60 crates.
She still has 40 crates left from the previous week.

Let's look at the bigger picture.

| Period | Without the promotion | With the promotion |
|---|---:|---:|
| Week 1 | 100 crates | 140 crates |
| Week 2 | 100 crates | 60 crates |
| **Total** | **200 crates** | **200 crates** |

Over two weeks, Bloom sold exactly the same number of crates
it would normally have sold.

Except this time, it sold 140 of those crates at a discount.

And it may have spent additional money running the promotion.

**Amaka saved money. Bloom made less profit.**

This buying behaviour is known as **forward-buying**.

It happens when customers purchase more than they currently need
to take advantage of a temporary discount, reducing their need
to purchase again in the near future.

---

## 02. The Business Problem

Now imagine this happening across hundreds of wholesalers,
multiple brands, product sizes and regions across Nigeria.

A promotion that appears successful on a weekly sales report
could actually be costing the business millions of naira.

Before approving the next promotion, Ada's manager wants
answers to a few questions.

- How much of our sales increase represents genuinely new demand?
- How much are we giving away through discounts?
- How many additional crates must we sell to cover promotional costs?
- What happens if wholesalers stock up and purchase less afterwards?
- Would a smaller discount generate a better return?
- Should we run the promotion at all?

This is where the **FMCG Promotion Profitability Simulator** comes in.

---

## 03. What Does the Simulator Do?

Think of it as a **what-if calculator for promotional decisions.**

It allows businesses to test different promotional strategies
before committing their budgets.

With the simulator, you can:

- Model different trade discounts and sales scenarios.
- Account for forward-buying and post-promotion dips.
- Estimate profitability and return on investment.
- Calculate the minimum sales uplift required to break even.
- Generate Excel reports and PowerPoint presentations.

No coding or advanced financial knowledge is required.

[**Step into Ada's shoes and try the simulator →**](https://fmcg-promo-rgm-simulator.streamlit.app/)

> [!NOTE]
> The live app comes pre-loaded with standard Nigerian beverage categories 
> and regional territories for realistic testing
---

## 04. Why I Built This

During my Commercial Excellence internship at Coca-Cola HBC Nigeria,
I became increasingly curious about the commercial decisions
behind the promotions we encounter every day.

As consumers, we see discounts and special offers.

Behind each offer is a business trying to balance sales growth,
customer behaviour, marketing expenditure and profitability.

I wanted to explore how data could help businesses make these
decisions before committing their budgets.

I was also interested in automating the repetitive process of
transferring analytical findings into Excel reports and
PowerPoint presentations.

So, I built an application that does both.

## 05. How to Use the Simulator

[**Open the Simulator →**](https://fmcg-promo-rgm-simulator.streamlit.app/)

### Step 1. Enter Your Baseline Data

Enter your normal weekly sales volume, selling price, variable
cost per case and fixed promotional expenses.

![Baseline Data Inputs](Assets/baseline-inputs.png)

### Step 2. Set Your Promotional Assumptions

Adjust the trade discount, expected sales uplift and estimated
forward-buying percentage to model your promotion.

![Promotional Assumptions](Assets/promo-inputs.png)

### Step 3. Review Your Results

Explore the dashboard to see how your promotion affects revenue,
profitability, ROI and break-even volume.

![Simulator Dashboard](Assets/dashboard.png)

> [!TIP]
> Try changing one variable at a time to see how each assumption
> affects profitability.

---
## 06. Understanding Your Results

| Metric | What it means |
|---|---|
| **Promo Net Sales** | Revenue generated after applying the discount. |
| **Net Profit Impact** | How much more or less profit you make compared to normal trading. |
| **Promo ROI** | How much you gain or lose for every ₦1 invested in the promotion. |
| **Break-even Uplift** | The minimum increase in sales volume needed to cover promotional costs. |
| **True Net Uplift** | The actual increase in sales volume after accounting for forward-buying. |

> [!TIP]
> Start with Net Profit Impact. A positive value means the promotion
> generates additional profit, while a negative value means you would
> have earned more without it.

---

## 07. Automated Reporting

Once you've completed your simulation, you can download your
results in two formats without manually creating reports.

### Excel Report

For detailed financial analysis, further calculations and record-keeping.

![Excel Report Preview](Assets/excel-report.png)

### PowerPoint Presentation

For presenting key findings and promotional recommendations
to management and stakeholders.

![PowerPoint Report Preview](Assets/powerpoint-report.png)

---
## 08. Technical Documentation

<details>
<summary><strong>Technology Stack</strong></summary>

| Technology | Purpose |
|---|---|
| Python | Business logic and financial calculations |
| Streamlit | Interactive web application |
| Pandas | Data manipulation and analysis |
| OpenPyXL | Automated Excel reporting |
| python-pptx | Automated PowerPoint generation |
| NumPy | Vectorized conditional math, break-even thresholds, and zero-division guards |
| Altair |Interactive web visualizations with conditional styling and hover tooltips |
| Matplotlib | generates the chart images inside PowerPoint export |

</details>

<details>
<summary><strong>Calculation Methodology</strong></summary>

The simulator evaluates promotional profitability using
contribution margins and incremental sales volume.

- **Baseline Profit** = Normal Volume × Normal Contribution Margin
- **Promotional Profit** = Promotional Volume × Discounted Contribution Margin
- **Forward-Buying Loss** = Forward-Bought Volume × Normal Contribution Margin
- **Net Profit Impact** = Promotional Profit − Baseline Profit − Forward-Buying Loss − Activation Costs
- **Promo ROI (%)** = (Net Profit Impact ÷ Total Promotional Investment) × 100

</details>

<details>
<summary><strong>Running Locally</strong></summary>

1. Clone the repository.
2. Install the required dependencies.

    pip install -r requirements.txt

3. Launch the application.

    streamlit run app.py

</details>

<details>
<summary><strong>Assumptions and Limitations</strong></summary>

- Production costs remain constant throughout the promotion.
- Sales uplift and forward-buying are user-defined estimates.
- The model assumes a one-week promotional period.
- Competitor activity, seasonality and long-term brand effects
  are excluded.
- Results depend on the accuracy of the supplied inputs.

</details>

---
## 09. Future Improvements

- **Scenario Comparison** — Compare multiple promotional strategies side by side.
- **Sensitivity Analysis** — Visualise how changes in discounts, costs and sales uplift affect profitability.
- **Historical Data Upload** — Import previous sales data to establish more realistic baselines.
- **Multi-Product Simulation** — Evaluate promotions across multiple products and pack sizes.
- **Promotional Forecasting** — Use historical performance to estimate sales uplift and post-promotion dips.

---
## 10. About the Author

Hi, I'm **Priscilla Akaniro**, a first-class Computer Science graduate
exploring the intersection of marketing, data analytics and technology.

I'm particularly interested in consumer behaviour, brand strategy
and building tools that help businesses make smarter commercial decisions.

### Let's Connect

[LinkedIn](https://www.linkedin.com/in/amarachi-akaniro-priscilla/) •
[GitHub](https://github.com/lanotlia) •
[Email](mailto:priscillakaniro@gmail.com)

---

If you found this project helpful, consider giving it a ⭐

> [!NOTE]
> This is an independent portfolio project developed after my internship.
> Bloom Beverages Nigeria, Ada and Amaka are fictional.
> All figures and datasets are synthetic and intended for educational
> and demonstration purposes. No confidential company information was used.

---
