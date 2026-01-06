# Spatiotemporal Dynamics of Rice Cropping Patterns in the Indochina Peninsula

## Corresponding Target

**SDG 2.4:** By 2030, ensure sustainable food production systems and implement resilient agricultural practices that increase productivity and production, help maintain ecosystems, strengthen capacity for adaptation to climate change, extreme weather, drought, flooding and other disasters, and progressively improve land and soil quality.

## Background

Rice is one of the world’s major staple crops. The **Indochina Peninsula** is among the planet’s key rice-producing regions, where favorable climate and abundant water resources enable **intensive production** and **multiple cropping**. High yields and strong carrying capacity in these rice areas have supported population growth across the region, while surplus production has allowed countries such as **Thailand** and **Vietnam** to export rice globally. Long-term monitoring of rice cultivation in this region is therefore essential for assessing the **sustainability of international rice supply**.

In the UN’s 2015 *Transforming our world: the 2030 Agenda for Sustainable Development*, **SDG 2.4.1** is defined as the **proportion of agricultural area under productive and sustainable agriculture**. Remote sensing is a key means for mapping rice distribution, and substantial work exists domestically and internationally. However, **global-scale** rice maps are still lacking and remain largely reliant on statistics; at **sub-continental** scales, some products exist (Bridhikitti & Overcamp, 2012), but **lack dynamic time-series updates** (Dong & Xiao, 2016). Because rice has a **short growing season** and can be planted **multiple times per year** in the Indochina Peninsula, a comprehensive representation that integrates **total rice-planted area**, **paddy area**, and the **rice multiple-cropping index** is more meaningful for describing the sustainability of rice production than relying on planted-area statistics alone.

For **SDG 2.4.1**, this case uses Earth big data to produce **2000–2019** rice thematic maps for the Indochina Peninsula to support indicator monitoring and evaluation; it analyzes, for five countries in the region, changes in **total rice-planted area**, **paddy area**, and the **multiple-cropping index** to assess sustainability at the national scale; and it examines the main drivers of changes in rice cropping patterns in typical areas.

## Earth Big Data Utilized

* **2000–2019** MODIS **NDVI** daily time series, **250 m** resolution.
* **2000–2019** MODIS **NDWI** daily time series, **500 m** resolution.
* **2015** global land-cover data from the **Copernicus Global Land Service (CGLS)**, **100 m** resolution.
* **2000–2019** Landsat data covering the Indochina Peninsula, including **Landsat-5 (2000–2010)** and **Landsat-8 (2015–2019)**, **30 m** resolution.

---

## Methodology

To ensure product accuracy, the workflow proceeds in three steps:

**Step 1: Extract cropland distribution (every 5 years, 2000–2019).**
Using the **CGLS-LC100** land-cover product, we build a training sample library. We then screen samples with **Landsat** vegetation-index time series and construct a land-cover/land-use **feature dataset**. Cropland masks for each fifth year are derived via **object-based segmentation** and **Random Forest** classification to achieve high-accuracy cropland extraction.

**Step 2: Automated extraction of annual rice multiple-cropping index on GEE.**
Based on the cropland mask, we develop an automated method on **Google Earth Engine**: reconstruct MODIS **NDVI/NDWI** time series; apply smoothing filters to NDVI; perform **similarity matching** against rice sample phenological signatures; exclude non-rice pixels using the **high NDWI** characteristic in rice **sowing periods**; and apply the method to each of the five countries to extract rice distribution and **multiple-cropping** information at **5-year intervals (2000–2019)**.

**Step 3: Spatiotemporal analysis of rice cropping pattern dynamics.**
Following the characteristics of rice cultivation and the definition of **SDG 2.4.1**, rice cropping patterns comprise three sub-indicators:

1. **Total rice-planted area:** the sum of all rice-planted area throughout the year.
2. **Paddy area:** farmland area that grew rice at least once during the year.
3. **Rice multiple-cropping index:** (Total rice-planted area / Paddy area) × 100%.

Using rice distribution and multiple-cropping data for the five countries (2000–2019), we compute these sub-indicators and analyze temporal changes. Spatial overlays between rice distribution and multiple-cropping layers across times extract **changes** (2000–2019) and produce **maps** of dynamic patterns. Two dimensions of change are defined:

* **Paddy change:** for each paddy parcel, classify **Non-paddy → Paddy** (new paddy), **Paddy → Non-paddy** (paddy loss), and **Paddy → Paddy** (stable paddy).
* **Multiple-cropping index change:** for each paddy parcel, compare indices across times and classify as **increase**, **decrease**, or **no change**.

---

## 1. Mapping 2015 Paddy Distribution and Rice Multiple-Cropping

Due to limited reference products, we used two validation strategies:

1. **Random sample validation** across the entire Indochina Peninsula by visually interpreting **2015** MODIS **NDVI/NDWI** time series and **Landsat** imagery to label sample attributes (paddy, non-paddy, and multiple-cropping index). The **overall accuracy (OA)** exceeds **92%** for paddy distribution and **86%** for the multiple-cropping index.

2. **Statistical comparison** of our 2015 product totals with **national statistics** of total rice-planted area in the five countries; all five show **<10%** error. Figure 2.12 shows the **2015** paddy distribution for the five countries.

Major paddy areas include: **Vietnam’s Red River Delta** and **Mekong Delta**; **Thailand’s Khorat Plateau** and **Chao Phraya Delta**; and **Myanmar’s Ayeyarwady Delta**.

![](images/284785387b84c97a6c415d38b52a55f8bad4aa31d585631ab12e437797e7ce3e.jpg)
**Figure 2.12** Paddy distribution in the five countries of the Indochina Peninsula, 2015

---

## 2. Changes in Rice Cropping Patterns, 2000–2019

From the 5-year rice thematic layers (Figure 2.13):

* **Vietnam:** slight **decrease** in paddy area, but a **large increase** in multiple-cropping index from **178 → 191**; total rice-planted area **slightly increases**.
* **Thailand:** both paddy area and total rice-planted area **decline markedly**; multiple-cropping index shows a **small increase** from **121 → 125**.
* **Myanmar** and **Cambodia:** similar patterns—**paddy area**, **total rice-planted area**, and **multiple-cropping index** all **increase**; indices rise **109 → 121** (Myanmar) and **112 → 124** (Cambodia).
* **Laos:** paddy area and total rice-planted area **increase modestly**, while the multiple-cropping index **slightly decreases**.

![](images/92d036a1356b1af9a1a411b723aa141c20d7388452f92ce59b23801f4c0831a1.jpg)
**Figure 2.13** Changes in rice indicators for the five countries, 2000–2019

Figure 2.14 maps the spatial dynamics of rice cropping patterns (2000–2019). Distinct patterns emerge across key paddy regions: the **Red River Delta** shows little change in multiple-cropping index but some **paddy loss**; the **Mekong Delta** exhibits a **high proportion of increased** multiple-cropping; in the **Khorat Plateau**, reductions in the multiple-cropping index are mainly driven by **paddy reduction**; and the **Chao Phraya** and **Ayeyarwady** deltas both display a **notable increase** in multiple-cropping.

![](images/21961b5be74885413ac61c6b53e1374860bd0b2fd4d63e8f166e363148e01184.jpg)
**Figure 2.14** Spatial distribution of changes in rice cropping patterns, 2000–2019

---

## 3. Analysis of Typical Areas

Two typical areas were analyzed (Figure 2.15): **Vietnam’s Mekong Delta** and the **Rohingya-inhabited area of Rakhine State, Myanmar**.

![](images/323ff3a12b33e55ed0b28e403a80e51970fe60c574d4b522b8184441c0067fde.jpg)
**Figure 2.15** Typical change areas in Indochina rice cultivation, 2000–2019

* **Mekong Delta (Vietnam)** — see Figure 2.15(a): Comparing **2000** and **2019** multiple-cropping distributions shows a pronounced increase in **triple-rice cropping** and **two years / seven seasons** patterns: triple-cropping rises from **15.9% → 32.78%**, and two-years-seven-seasons from **1.33% → 2.81%**. The multiple-cropping index increases from **185 (2000)** to **214 (2019)**. Preliminary analysis suggests that **warming climate** and associated changes in **precipitation distribution and intensity** are the primary drivers.

* **Rohingya area, Rakhine State (Myanmar)** — see Figure 2.15(b): Compared with other parts of Rakhine and neighboring **Bangladesh**, the **paddy reduction rate** is markedly higher (over **80%**). The main driver is **human activity**: since the **2017 Rohingya crisis**, more than **700,000** refugees fled from Rakhine to Bangladesh. The loss of agricultural labor and ongoing instability led to widespread **paddy abandonment** in Rohingya communities.

---

## Key Points

* Produced **500 m** resolution rice distribution and cropping-pattern datasets for the Indochina Peninsula at **5-year intervals (2000–2019)**, providing spatial data support for **SDG 2.4.1** and addressing data gaps.
* Conducted spatiotemporal analysis showing that the **rice multiple-cropping index increased** markedly across all **five countries** during **2000–2019**.
* Using the **Mekong Delta** (Vietnam) and **Rohingya areas** (Rakhine, Myanmar) as examples, demonstrated that **climate warming** and **human activities** are major drivers of changes in rice cropping patterns.

## Discussion and Outlook

Leveraging internationally shared datasets, we mapped multi-temporal **rice distribution** and **multiple-cropping indices** for the Indochina Peninsula (2000–2019), proposed an **SDG 2.4.1-aligned** evaluation framework for rice, analyzed spatiotemporal changes in cropping patterns, and clarified national differences regarding SDG 2.4.1. By examining two typical areas, we identified **climate change** and **human factors** as key drivers, providing valuable information in support of **SDG 2.4**.

Future work will integrate the rice products with **population, economy, policy, nighttime lights, urban development, and climate** datasets to probe drivers across the peninsula and within subregions; **extend** and **update** the method annually to other global rice heartlands; and leverage **higher-resolution**—especially **SAR**—data to overcome optical-imagery constraints in rice areas and **significantly improve mapping accuracy**, which is a major development direction for this case.
