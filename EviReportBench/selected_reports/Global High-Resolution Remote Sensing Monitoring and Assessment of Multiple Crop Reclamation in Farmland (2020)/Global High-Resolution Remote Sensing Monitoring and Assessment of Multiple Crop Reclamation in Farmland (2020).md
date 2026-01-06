# **2.2 Remote Sensing Monitoring and Assessment of Global High-Resolution Cropland Multiple Cropping in 2020**

## **Corresponding SDG Target**

**SDG 2.3** By 2030, double the agricultural productivity and incomes of small-scale food producers, particularly women, indigenous peoples, family farmers, pastoralists, and fishers, including through secure and equal access to land, other productive resources and inputs, knowledge, financial services, markets, and opportunities for value addition and non-farm employment.

---

## **Background**

As the fundamental source of food for human survival and development, cropland plays a vital role in ensuring food security and achieving the goal of zero hunger. However, rapid urbanization and industrialization have imposed increasing pressure on cropland resources (Zuo et al., 2018). Under limited land resources, **scientific multiple cropping** and the **intensified use of cropland** represent key strategies for future food production growth (Zhang et al., 2021).

The **cropland multiple cropping index (MCI)** is an important indicator for evaluating the intensity of cropland use. Accurate monitoring of the MCI and assessing its improvement potential are crucial for evaluating countries’ efforts to ensure food security and achieve the zero-hunger target.

High-resolution MCI data are the foundation for assessing SDG 2.3 progress and a prerequisite for guiding sustainable and intensive agricultural production. However, existing MCI datasets generally suffer from **low spatial resolution** and **poor timeliness**, limiting their ability to support precision agriculture.

This case study focuses on **global cropland multiple cropping** and develops an extraction method based on **multi-source remote sensing data fusion and cloud-computing technologies**. The method enables **global high-resolution (30 m) MCI mapping for 2020** and provides a comparative analysis of the multiple cropping patterns and improvement potential between **China and other major agricultural countries**.

---

## **Earth Big Data Utilized**

* **2019–2021**: Global **Sentinel-2**, **Landsat-5/7/8**, and **Gaofen-1 (GF-1)** multispectral imagery; MODIS **250 m NDVI** data.
* **2016–2018**: Global **30 m cropland distribution** and MCI datasets (Zhang et al., 2021); Chinese **ChinaCover 30 m** land-cover product (2017 cropland layer); **GFSAD30**; and **Global Cropland Dynamics 2000–2019 at 30 m** (Potapov et al., 2022).
* **Other auxiliary data**:

  * Global Agro-Ecological Zones (GAEZ v4.0) under rain-fed conditions (Gommes et al., 2016);
  * Global cropland MCI validation samples.

![](images/2f2cfecb8e0bf1be8b6931ccc56af3cf4e353a8d4c3c8bc6af3ec850d5c7d28b.jpg)

---

## **Methodology**

Based on global climatic regions, topography, cropping systems, and cropland distribution, the world was divided into **110 agro-ecological zones (AEZs)**. Within each zone, **16-day composite MODIS 250 m NDVI data** were used to determine the **NDVI minimum (vegetation dormancy)** closest to January 1, 2019, by applying a **time-series NDVI derivative method**. The mode of NDVI minimum timing within cropland masks was taken as the **starting point** for MCI monitoring in each AEZ.

Using each AEZ as a monitoring unit and the start date as a reference, all **Landsat**, **Sentinel-2**, and (for China) **GF-1** imagery acquired over three consecutive years were normalized and composited at 16-day intervals using maximum NDVI synthesis. In regions with severe data gaps, **MODIS 250 m NDVI** data were used for gap filling. The resulting NDVI time series were smoothed using the **Whittaker filter** to generate spatiotemporally continuous vegetation indices.

Based on this smoothed NDVI dataset, the **crop phenological segmentation method** (Liu et al., 2020a; Zhang et al., 2021) was applied to detect key growth-stage transitions — **sowing–growth** and **growth–maturity** turning points. Abnormal phenological cycles shorter than **48 days** were filtered out. Assisted by ancillary datasets, this process yielded the **global 30 m cropland MCI map for 2020**.

Extensive **ground validation samples** collected worldwide were used to verify the accuracy of the MCI remote-sensing results.

Finally, cropland multiple cropping statistics were aggregated by **country** and **AEZ**, enabling global analysis of MCI spatial patterns. Actual MCI values were overlaid with **potential multiple cropping zones** (from GAEZ v4.0) to assess the **improvement potential** of each country.

![](images/98d66227f7bd0ada6230f4345151a20084de09ba6f6367c3dc3f2c43f3b3663d.jpg)

---

## **Results and Analysis**

The **global 30 m cropland MCI** for 2020 shows an **average MCI of 115%**. Among all croplands:

* **Single-cropping systems** account for **85.2%**,
* **Double-cropping systems** for **14.4%**, mainly in **East, Southeast, and South Asia** and parts of **South America**,
* **Triple or higher-cropping systems** for only **0.4%**, scattered across tropical and subtropical regions.

Multiple cropping intensity is closely related to **temperature and precipitation** conditions. Tropical regions with abundant rainfall and high annual temperatures (e.g., the **Amazon Basin**, **Gulf of Guinea**, and **Congo Basin**) have more than **30% of cropland under multiple cropping**.

Regions such as the **Indo-Gangetic Plain**, **Huang-Huai-Hai Plain**, **Paraná Basin**, **Mato Grosso Plateau**, and **Nile Delta** exhibit the **highest MCI values**, benefiting from extensive irrigation infrastructure that ensures sufficient water for two or more growing seasons annually.

In contrast, **Southern Africa** and **Australia**, despite being in temperate latitudes, experience highly variable rainfall under savanna climates, resulting in lower multiple cropping proportions than subtropical monsoon regions like southeastern Brazil and Argentina’s Pampas.

Across continents, MCI varies significantly (Figure 2.4):

* **South America**: highest average MCI at **134%**
* **Asia**: slightly lower, **120%**
* **Europe** and **Africa**: both **110%**
* **North America** and **Oceania**: lowest, **105%** and **103%**, respectively.

![](images/596a7c8a0f3c11ce18cad1f0f743c47ef214ce77da9204039473246360e72c14.jpg)
**Figure 2.4** Global cropland multiple cropping distribution map

Globally, multiple cropping is **unevenly distributed**:

* **Asia** holds **38.0%** of global cropland but contributes **54.2%** of all multiple-cropped land;
* **South America** has **7.1%** of cropland but contributes **16.1%** of multiple-cropped area;
* **Africa**, despite limited agricultural infrastructure and inputs, achieves **11.6%**, a notable achievement;
* **Europe**, **North America**, and **Oceania** contribute smaller proportions than their shares of total cropland (Figure 2.5).

![](images/4ab6cdfc111a8234d7400e2abe03c21c396fd4bf16c64998e4bbe2218454dc21.jpg)
*(From* *Big Earth Data in Support of the Sustainable Development Goals, 2022 – “Belt and Road” Edition*)*

Areas with **high potential for MCI improvement** are mainly located in **Southeast Asia**, **Central South America**, **southern North America**, and **Central Africa**. Favorable hydrothermal conditions in **Central America**, **Southeast Asia**, and **Equatorial Africa** support further expansion of multiple cropping, with average improvement potentials **greater than 0.75 crop seasons per year**.

In contrast, **South Asia**, the **Arabian Peninsula**, **Egypt**, and parts of **Central Asia**, though generally arid, achieve **higher actual MCI than rain-fed potential** due to large investments in irrigation infrastructure.

In **China**, MCI improvement potential is concentrated **south of the Yangtze River**, where rapid economic growth and rural-to-urban migration have reduced agricultural labor availability. In these regions, balancing economic development and agricultural intensification through technological innovation can enhance production efficiency.

If global actual MCI were elevated to the **potential level under rain-fed conditions**, total grain production could increase by **230 million tons**, equivalent to **6.4% of global grain output in 2020** (Figure 2.6).

![](images/294e5241daadf4b916a7ffeee03ad43a540dc490e84a3600592da1075cb67d5a.jpg)
**Figure 2.5** Proportion of multiple-cropped land by continent
**Figure 2.6** Global cropland multiple cropping improvement potential

---

## **Key Findings**

* Developed the **first global 30 m resolution cropland multiple cropping index dataset (2020)** using **Earth big data and cloud-computing technologies**, enabling quantitative assessment of current MCI patterns and improvement potential.
* In 2020, **85.2% of global cropland** was single-cropped; MCI exhibited strong latitudinal zonality constrained by light, temperature, water, and soil factors. The **Indo-Gangetic Plain**, **Huang-Huai-Hai Plain**, and **Nile Delta** are the world’s major multiple cropping hubs.
* Regions such as **Central America**, **Equatorial Africa**, and **Southeast Asia** show substantial untapped agricultural potential, with **average MCI improvement potential > 0.75 crop seasons**. In China, improvement potential is mainly south of the Yangtze River.
* If global MCI were raised to rain-fed potential, **grain yield could increase by 230 million tons (≈ 6.4% of 2020 global total)**.

---

## **Discussion and Outlook**

High-resolution remote sensing monitoring of the cropland multiple cropping index provides crucial scientific support for **precision-guided intensive and sustainable agriculture**. The global 30 m MCI dataset developed in this study reveals significant spatial heterogeneity across countries and continents, identifying **tropical regions** as the primary zones with large untapped multiple cropping potential. Enhancing MCI in these regions could make substantial contributions to achieving **SDG 2 (Zero Hunger)**.

In **southern China**, where MCI potential is higher than in the north, future strategies should integrate **regional economic sustainability** with **high-standard farmland development**, strengthening the use of regional agricultural resources to stabilize food production.

However, in **tropical cloudy and rainy regions**, the quality of optical satellite data is often degraded, introducing higher uncertainty into MCI extraction. Future research will therefore incorporate **synthetic aperture radar (SAR)** data to improve the accuracy and reliability of MCI products in persistently cloudy areas.