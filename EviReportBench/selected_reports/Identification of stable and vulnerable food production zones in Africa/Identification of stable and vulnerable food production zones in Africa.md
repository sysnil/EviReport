# 2.5 Identification of Stable and Vulnerable Zones of Food Production in Africa

## Corresponding SDG Target

**SDG 2.3** By 2030, double the agricultural productivity and incomes of small-scale food producers, particularly women, indigenous peoples, family farmers, pastoralists, and fishers, including through secure and equal access to land, other productive resources and inputs, knowledge, financial services, markets, and opportunities for value addition and non-farm employment.

---

## Background

The African continent—especially **Sub-Saharan Africa**—faces the greatest difficulty in achieving **SDG 2**. According to FAO’s sustainability assessments, Africa has the highest share of populations experiencing **moderate-to-severe** and **severe food insecurity** worldwide. The *State of Food Security and Nutrition in the World 2021* reports that, even after the SDGs were proposed in 2015, the proportion of people facing moderate-to-severe food insecurity in Africa has remained high, implying enormous pressure to achieve SDG 2.

---

## Earth Big Data Utilized

* **FAO statistics (2010–2020):** total grain production, harvested area, and production/area for **maize, rice, wheat, and soybean**.
* **CropWatch global agricultural monitoring cloud platform:** precipitation, air temperature, radiation, and potential biomass.
* **MODIS** vegetation **NPP** and **LAI** datasets.

## Methodology

We characterize spatiotemporal patterns of African food production during **2010–2020** at **two scales: national and pixel**.

* **National scale:** Linear trend fitting was used to analyze trends in **total grain production** and **per-capita grain production** by country, identifying regions with increasing, decreasing, or stable trajectories.
* **Pixel scale:** A **random forest** approach was used to model the relationships between yields of **maize, wheat, rice, and soybean** and the CropWatch agro-meteorological indices, **NPP**, and **LAI**. This yielded spatial allocation models for each crop, gridding national statistics to produce **2010–2020 spatialized yield maps**. Linear trend fitting at the pixel level then quantified temporal trends in yields of the four crops.

---

## 1) Trends in National Total and Per-Capita Grain Production (2010–2020)

The magnitude of production increases varies widely across Africa. Countries with **significant production growth** are mainly in **West**, **East**, and **Central Africa**, while **Southern** and **Northern Africa** show slower gains (Figure 2.15a). From 2010 to 2020, grain output in West, East, and Central Africa increased steadily, with **annual growth rates of 4.0%, 4.8%, and 5.3%**, respectively. Countries with **notable increases in per-capita grain production** are primarily in **West Africa**, as well as the **Democratic Republic of the Congo** and **Ethiopia**, whereas **Libya, Madagascar, Mozambique, and Uganda** exhibit declining per-capita production (Figure 2.15b). Regionally, **West Africa’s** per-capita grain production increased at **1.2% per year**; **East** and **Central Africa** grew rapidly at **2.0%** and **2.1%** per year, respectively; **Southern Africa** declined markedly at **−2.0% per year**.

![](images/c9cf0f8296ddba0133b8ed7f0bf5650f1b7aba28e372c33226ade36038a6e252.jpg)
**Figure 2.15** Changes in total grain production (a) and per-capita grain production (b) by African country, 2010–2020

By **2020**, Africa’s **per-capita grain production** remained worrisome: in most countries it **still falls below the international food security benchmark of 400 kg/person/year** (Figure 2.16a). From 2015 to 2020, **West Africa** stayed above **300 kg/person**, whereas **East, Central, Southern, and Northern Africa** remained **below 300 kg/person**. Using (i) each country’s 2020 per-capita production and (ii) its 2010–2020 trend, we classified Africa’s food security status into **nine levels** (Figure 2.16b). Combining the benchmark and trend analysis indicates that many African countries face **poor prospects** for achieving **SDG 2**.

![](images/1680385de22ddda65fcf1a760c115c34915ef1d45541a0fa1ae904322f3333f3.jpg)
**Figure 2.16** Per-capita grain production in 2020 and graded food security status across African countries

---

## 2) Spatiotemporal Patterns of Food Production (2010–2020)

By coupling CropWatch **agro-meteorological** and **agricultural condition** metrics with **GLASS LAI and NPP** datasets, we developed a **data-driven spatial yield model** that grids FAO national statistics for **maize, wheat, rice, and soybean** (2010–2020). We then analyzed spatial distributions (Figure 2.17) and trends (Figure 2.18) of the four crops. Based on per-pixel yield **percentiles (25%, 50%, 75%)** and **trend categories (declining, stable, rising)**, we delineated **12 yield pattern classes** (Figure 2.19).

Due to differences in **geography, climate, and irrigation**, yields vary greatly across space:

* **Maize high-yield areas:** **South Africa**, the **Lake Victoria region**, the **Nile Delta**, the **Lake Malawi region**, and localized zones in **West Africa** with favorable moisture.
* **Wheat high-yield areas:** **North African coast** and **central Ethiopia**.
* **Rice high-yield areas:** the **Nile Delta**, **Nigeria (West Africa)**, **Tanzania**, and **Madagascar**.
* **Soybean high-yield areas:** **South Africa** and **Nigeria (West Africa)**.

Using linear trends at the **95% confidence level**, we find that **50.0%** of maize, **61.5%** of rice, and **60.2%** of soybean growing areas show **significant increases**, whereas only **28.6%** of wheat areas exhibit significant growth.

![](images/265411ebff036273a56f312868fec6589dde529aa046dd75c0da9428390fc22d.jpg)
**Figure 2.17** Spatial distribution of maize, wheat, rice, and soybean yields in Africa

![](images/3a77706c2e4970fc5a6b99d6c1cde36dfd908809f779bf08bbfe193aa3cd1a30.jpg)
**Figure 2.18** Trends in maize, wheat, rice, and soybean yields in Africa

![](images/a6b68704a8662c94b1aadd1937c6c12b97d69ff4b2758137a54db08b3bf06562.jpg)
**Figure 2.19** Yield-pattern classes for maize, wheat, rice, and soybean in Africa

Combining spatial distributions with trends and applying **yield percentile thresholds**:

* Using the **25% percentile** as the **high-yield threshold**, **15.57% (maize)**, **13.90% (wheat)**, **11.89% (rice)**, and **4.14% (soybean)** of growing areas qualify as **high-yield zones**.
* Using the **75% percentile** as the **low-yield threshold**, and considering trends, **49.10% (maize)**, **58.08% (wheat)**, **63.43% (rice)**, and **65.83% (soybean)** of growing areas are identified as **low-yield vulnerable zones**, albeit with **clear upward improvement trends**.

---

## Key Findings

* Quantified spatiotemporal changes in African food production (2010–2020), and clarified trends in both **total** and **per-capita** grain production. Results show **significant growth** in **West, Central, and East Africa**, yet **self-sufficiency goals** remain distant and pressure to achieve **SDG 2** is high.
* Developed a **data-driven gridded yield model**, quantifying the **spatial distributions** and **temporal trends** of **maize, wheat, rice, and soybean** yields across African countries (2010–2020). Key high-yield and rapidly increasing zones include **South Africa**, the **Lake Victoria** and **Lake Malawi** regions, and the **Nile Delta** (maize); the **North African coast** and **central Ethiopia** (wheat); the **Nile Delta**, **Nigeria (West Africa)**, **Tanzania**, and **Madagascar** (rice); and **South Africa** and **Nigeria** (soybean).

## Discussion and Outlook

At both **national (macro)** and **pixel (micro)** scales, this case quantifies spatiotemporal variations in African food production during **2010–2020**. The **data-driven spatial allocation model** enables gridding of statistical yields, producing continent-wide distributions and trends for **maize, wheat, rice, and soybean**. These products provide crucial scientific support for identifying **vulnerable**, **high-yield**, and **stable-production** zones and for analyzing the **drivers** of yield spatial patterns.

Key findings include:

1. **Marked regional disparities** in both total and per-capita production: **West, East, and Central Africa** achieved notable gains from 2010 to 2020, whereas **Southern** and **Northern Africa** largely stagnated.
2. **Per-capita grain production** across Africa remains **well below** the international benchmark, implying **substantial pressure** to achieve **SDG 2**.
3. Spatially, yields of **maize, rice, and soybean** show **overall significant upward trends**, while **wheat** is generally **stable**; approximately **half of maize** and **around 60%** of **wheat, rice, and soybean** growing areas are **low-yield vulnerable zones**.
