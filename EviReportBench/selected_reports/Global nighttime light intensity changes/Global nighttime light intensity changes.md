# 5.2 Global Changes in Nighttime Light Brightness

## Corresponding Target

**SDG 11.3** Strengthen inclusive and sustainable urbanization and capacity for participatory, integrated and sustainable human settlement planning and management by 2030.

## Background

Rational use of urban land resources is a key pillar for achieving urban sustainability (Wu et al., 2011) and also affects biodiversity and ecosystem service value (Estoque & Murayama, 2016; McDonald et al., 2020). Evaluating **urban land-use efficiency** hinges on measuring the **urbanization rate** and **urban land use**. However, indicators used to measure urbanization are mostly derived from statistics, which are fixed in time and space and difficult to compare across scales. Nighttime light (NTL) remote sensing offers a promising pathway, yet differences in data quality and time coverage between **DMSP-OLS** and **NPP-VIIRS** mean they are **not directly comparable**, limiting their use for long time-series assessments of land-use efficiency.

Moreover, different **urban functions** correspond to different **spatial combinations of land-cover types**. Therefore, beyond traditional land-cover metrics (e.g., number and area of patches), **land-cover co-occurrence/adjacency** information should be incorporated into land-use efficiency assessments to improve accuracy and scientific rigor.

## Earth Big Data Utilized

* **DMSP-OLS** annual NTL composites (**2000–2013**).
* **NPP-VIIRS** monthly NTL composites (**Jan 2012–Dec 2021**).
* **GlobeLand30** land-cover data (**2010, 2020**).

---

## Methodology

### 1) Building a Global “VIIRS-Like” Nighttime Light Dataset (2000–2021)

For **2012–2021**, we computed **annual VIIRS composites** by taking the **median** of monthly VIIRS NTL data. Using the **2012–2013** overlap between **DMSP-OLS** and **VIIRS**, we trained an **improved autoencoder** to learn the cross-sensor relationship and **calibrated** the **2000–2012 DMSP-OLS** series into **“VIIRS-like” NTL**. Because the calibrated 2000–2012 data share quality characteristics with 2013–2021 VIIRS, the two were **merged** into a long time-series **(2000–2021)** global NTL dataset (Chen et al., 2021).

### 2) Extracting Land-Cover Feature Information

We designed two categories of features:

* **Traditional land-cover features** dominated by **patch area** and **patch count**.
* **Spatial combination (adjacency) features** based on **co-occurrence counts** of any two land-cover types within a neighborhood (Bamsley & Barr, 1996).

### 3) Evaluating Land-Use Efficiency with Spatial Combination Features

We selected **Fuzhou, Fujian Province (China)** as a study area and used **2010** and **2020** as baseline years. Using the **parcel** as the unit of analysis, we:

* Treated **parcel-level total NTL brightness** as the proxy for **urbanization level** (dependent variable).
* Used **parcel-level patch areas, patch counts, and adjacency features** as explanatory variables.
* Applied **XGBoost** to quantify whether adding **spatial combination (adjacency) features** improves land-use efficiency evaluation accuracy.

## Results and Analysis

As shown in **Figure 5.6**, global NTL brightness is concentrated between **20°N–45°N**, while lower intensities prevail in the Southern Hemisphere. From **2000–2010**, the **30°N–45°N** belt shows little change, followed by significant enhancement **after 2010**. In **15°N–30°N**, NTL increases, largely driven by **China’s development**. Longitudinally, NTL peaks in the **Western Hemisphere** are concentrated in the **United States (70°W–100°W)**; in the **Eastern Hemisphere**, there are three notable peaks across **Europe**, the **Middle East**, and **China** (west to east). At the **city scale**, the long time-series NTL dataset supports finer-grained urbanization analyses, including **road networks** and **urban spatial structure** identification.

![](images/5c6943911f6e7e18128d689dc3425d9463d5efe5c2370168e87a1d3a0dfa5756.jpg)
**Figure 5.6** Global distribution of “VIIRS-like” NTL brightness

The long-term NTL analysis indicates that **global economic activity** generally followed an **orderly growth** trajectory with **fluctuations** during **2000–2021** (Figure 5.7). Short-term **downturns** are observed in **2009–2011** (global financial crisis) and **2020–2021** (COVID-19). Nationally, **China** remained in steady development with limited impact; **the United States, Italy, and Australia** experienced marked NTL declines; **Brazil** and **South Africa** were affected but entered a period of **rapid growth** thereafter.

To test whether **spatial combination features** influence land-use efficiency, we formed **six variable sets** (Table 5.2). Results show that **adding adjacency counts** raises XGBoost’s explanatory power, demonstrating that **land-cover spatial combinations are an essential factor** in evaluating land-use efficiency.

![](images/6c2042f10033aaceb74ce903001bc2b153c9c501c4bb82dc9de31c76cde9acef.jpg)
**Figure 5.7** Global and six representative countries’ total NTL brightness, 2000–2021

**Table 5.2  Accuracy of Land-Use Efficiency Evaluation**

| Land-cover features |     Model 1 |    Model 2 |         Model 3 |                 Model 4 |                Model 5 |                              Model 6 |
| ------------------- | ----------: | ---------: | --------------: | ----------------------: | ---------------------: | -----------------------------------: |
| Contents            | Patch count | Patch area | Adjacency count | Patch count + Adjacency | Patch area + Adjacency | Patch count + Patch area + Adjacency |
| **R² (2010)**       |       63.4% |      69.1% |           67.0% |                   74.9% |                  77.5% |                            **82.4%** |
| **R² (2020)**       |       71.8% |      83.9% |           79.6% |                   85.1% |                  91.0% |                            **98.1%** |

Using **SHAP** to interpret **Model 6**, we quantified contributions of **spatial combination features** to NTL brightness. **Figure 5.8** shows that, beyond traditional **patch area** and **patch count**, **adjacency features** also matter. In **2010**, the nine top contributors include **AS-a, CL-a, AS-b, F-a, B-a, WB-AS, CL-c, CL-F, I-c**; in **2020**, they include **AS-a, CL-a, WB-a, AS-c, F-a, WB-AS, F-B, CL-AS, CL-G**. Both **artificial surfaces** and **non-artificial covers** (cropland, vegetation, forest, etc.) influence NTL brightness.

![](images/25227526cee35c92d3316f4fefb23167c7c3f83ea54e3e8c1361e85a5868b9cb.jpg)
**Figure 5.8** SHAP summary plots for Model 6 (2010 vs. 2020)

Among **built-up–related** combinations, contributions vary (Figure 5.9). In **2020**, **waterbody–artificial surface** (**WB-AS**) has a **positive** effect on NTL, reflecting the concentration of residential and commercial activity along the **Min** and **Wulong** rivers traversing **Fuzhou**. **Grassland–artificial surface** (**G-AS**) has a **positive** effect in residential/industrial parcels but a **negative** effect in mountainous and hilly terrain.

![](images/36f1f3a91373ce31ccefd2923da54e8d7283b2f243f996d29bf7ab31ec9f5983.jpg)
**Figure 5.9** SHAP dependence plots and sample parcels for **WB-AS** (a) and **G-AS** (b), 2010 vs. 2020

For **forest–artificial surface** (**F-AS**), the relationship with NTL shows an **inverted-U** pattern (Figure 5.10): lower SHAP values occur in suburban parcels dominated by extensive forest/grassland; higher SHAP values occur in parcels with **rich urban forests**. Urban vegetation helps improve air quality and livability, thereby **attracting human activity**.

![](images/50eeef2826ecbc4502c862a4a4c9cf65eebcdeed77b5cef0cc2a48f6ad523723.jpg)
**Figure 5.10** SHAP dependence for **F-AS** (2010 vs. 2020) and sample parcels (b–d)

**Non-artificial–related** combinations tend to **suppress** NTL. For **cropland–grassland** (**CL-G**), SHAP values fluctuate around zero in **2010**, but show a **declining** trend in **2020** (Figure 5.11). From **2010–2020**, Fuzhou’s urbanization and resident population increased, strengthening linkages between the core city and surrounding towns. As human activity expanded and urban land was intensively developed, **non-artificial areas** became **more sensitive** to NTL change. Because such areas typically have **high vegetation cover** and do **not** promote nocturnal human aggregation, their combinations **inhibit** increases in NTL brightness.

![](images/549744da3c680f8ec11eea6416309cde3fffff26ddd73c48b9361acc31bbea39.jpg)
**Figure 5.11** SHAP dependence for **CL-G** (2010 vs. 2020)

---

## Key Findings

* Produced a **global “VIIRS-like” NTL dataset (2000–2021)**.
* Broadened the research perspective of **SDG 11.3.1** by demonstrating that **different land-cover spatial combinations** affect the **urbanization process**—i.e., **land-cover spatial combinations are a critical factor** in land-use efficiency studies.

## Discussion and Outlook

Using two mainstream NTL datasets, we produced a **2000–2021 global “VIIRS-like” NTL time series** and, for the first time, introduced **land-cover spatial combination** features into **land-use efficiency evaluation**. Results show that the “VIIRS-like” dataset objectively captures **economic dynamics** across scales. Incorporating **adjacency features** substantially **improves** evaluation accuracy.

Future work will further probe how **specific land-cover combinations** contribute to NTL brightness, quantify their **land-use efficiency**, and provide robust data-driven evidence for **new-type urbanization** and **sustainable city development**.
