# 3.2 Spatiotemporal Variations in Water Transparency of Large Lakes and Reservoirs Worldwide

## Corresponding Indicator

**SDG 6.6.1** – Change over time in the extent of water-related ecosystems.

---

## Background

Water transparency in lakes and reservoirs—defined as the depth to which light penetrates the water column—directly affects trophic status and primary productivity, and is a key optical remote-sensing indicator of turbidity (Lee et al., 2015). In situ measurements are simple and cost-effective: a Secchi disk is lowered into the water until it disappears from view; the vertical distance from the surface to the disappearance depth is the transparency, or **Secchi disk depth** (**$Z_{\mathrm{SD}}$**). Transparency is jointly controlled by three optically active constituents: suspended sediments, phytoplankton pigments, and colored dissolved organic matter (CDOM). Compared with other optical water-quality parameters, transparency provides a more integrative reflection of overall water quality. For these reasons, it is among the most fundamental sampling parameters used by monitoring agencies, and it has long, widespread historical records across oceans and inland waters.

Nevertheless, site-based sampling cannot meet today’s need for global, census-like and dynamic monitoring of lake and reservoir water quality. There is a severe lack of global water-quality data, and spatiotemporal variation patterns—and their implications for sustainable management—remain pressing open questions (Kavvada et al., 2020; Spyrakos et al., 2020; Tyler et al., 2016). The **2018 UN Progress on Ambient Water Quality** report noted that, for SDG 6, only **52 of 193 UN Member States** submitted surface-water quality data, often with very few sites (UN-Water, 2018). With advances in satellite and aquatic remote sensing, inland-water optical monitoring has progressed rapidly in recent years (Duan Hongtao et al., 2022; Zhang Bing et al., 2021). Satellite data are becoming the most important, low-cost source for water-quality monitoring, filling data gaps and enabling large-area, long-term assessments of global lakes and reservoirs.

Leveraging Earth observation big data, this case study uses **water transparency** as a monitoring indicator and analyzes **trends from 2000 to 2021** in large lakes and reservoirs (surface area **> 25 km²**) worldwide, producing a new global transparency dataset in support of achieving **SDG 6**.

---

## Earth Big Data Utilized

* **Satellite remote sensing:** MODIS **Terra** surface reflectance (MOD09A1), **500 m** resolution, **2000–2021**, global coverage.
* **In situ water data:** China surface-water transparency datasets; transparency records from the National Earth System Science Data Center and the China Lake Scientific Database; **European Multi-Lake Survey (EMLS)** shared dataset; **AquaSat** dataset (USA).
* **Base geospatial data:** global coastline vector data.

---

## Methodology

We built a satellite-based transparency retrieval model using the **Forel–Ule Index (FUI)** and the **chroma (hue) angle** $\alpha$ (Wang et al., 2020), with **MODIS Terra** reflectance as the primary input. Because $\alpha$ relates better to transparency for **lower color classes** (**FUI < 8**), while **FUI** itself relates better when **FUI ≥ 8**, we applied a **piecewise** formulation:

$$
\begin{aligned}
&\textbf{FUI}<8:\quad Z_{\mathrm{SD}} ;=; 3415.63 \times \alpha^{-1.49} \
&\textbf{FUI}\ge 8:\quad Z_{\mathrm{SD}} ;=; 284.70 \times \mathrm{FUI}^{-2.67}
\end{aligned}
$$

To ensure smooth transition between branches, the empirical parameters for the **FUI < 8** branch were fitted using samples with **$\alpha<195^{\circ}$** (corresponding approximately to **FUI < 11**). Model validation used both Chinese lake/reservoir data and global in situ datasets.

For preprocessing, we applied a near-infrared/shortwave-infrared-based correction to approximate **water-leaving reflectance**, reduced MOD09A1 noise via band-differencing, and converted surface reflectance to the same scale as water-leaving reflectance (Wang et al., 2016). Water bodies were extracted automatically using a **bi-modal thresholding** on **SWIR 1640 nm** water-leaving reflectance. Specifically, we dilated each water mask outward to **2.5×** its area, computed the histogram of pixel values in this ring, and searched for the **valley** within an empirically determined range to set the land–water threshold. To limit adjacency effects, the water mask was then **eroded by one pixel**. We further used the **Global Lakes and Wetlands Database (GLWD)** to flag shallow-water areas and reduce bias in transparency estimates.

For product generation, we computed **summer (June–September)** mean transparency **annually** for all large lakes/reservoirs, creating a **2000–2021 global summer transparency product**. A lake’s annual mean transparency was accepted only if the valid water pixels in the summer composite covered **≥ 30%** of that lake’s standard mask.

---

## Results and Analysis

### 1) Spatial Patterns (2000–2021)

The climatological mean distribution of transparency for large lakes/reservoirs (2000–2021) is shown in **Figure 3.5**, with continental and climatic-zone summaries in **Figure 3.6**. Transparency exhibits strong regional contrasts and a **concave** meridional pattern: **high latitudes** near the poles show relatively **high transparency** (averaging around **4 m**), while **low latitudes** near the equator to about **±20°** show **lower transparency** (averaging **< 1 m**). Among continents, **Asia and Europe** have higher mean transparency, while **Africa** is lowest. In terms of counts, **Asia and North America** host more large lakes/reservoirs; **Oceania** has the fewest. By climate zone, **polar** and **cold-temperate** regions have higher average transparency, whereas the **tropics** are lower; large-lake counts are higher in **cold-temperate** and **arid** zones, and lowest in **polar** regions.

![](images/d8f2e4a1b7c93d58e2f6a0b4c7d1e9f2a5b8c3d6e1f4a7b0c2d5e8f1a3b6c9d0.jpg)
*Figure 3.5.* Climatological mean transparency (2000–2021) of large lakes/reservoirs worldwide

![](images/f7c392b1e8d4a650c291b8f4e7d3a205b6c9d1e4f8a0b3c2d5e7f9a1b4c6d8e0.jpg)
*Figure 3.6.* Comparison of mean transparency and counts of large lakes/reservoirs by continent and climate zone (2000–2021)

### 2) Long-Term Changes (2000–2021)

Spatial patterns of **annual transparency change rates** by region and climate zone are shown in **Figure 3.7**, with continental and climatic-zone summaries in **Figures 3.8–3.10**. Transparency change displays clear regional structuring with marked inter-zone differences. **Globally, transparency shows a significant overall increase** from 2000 to 2021: **44.2%** of large lakes/reservoirs exhibit a **significant upward trend** (**$p<0.05$**), while only **10.6%** show a **significant decline** (**$p<0.05$**).

By continent, mean **annual change rates** are **positive on all six continents**. In **Asia** and **Africa**, increases are modest (**1.4 cm/a** and **1.5 cm/a**, respectively), whereas **Europe** shows a pronounced rise (**9.0 cm/a**). By climate zone, the **cold-temperate** zone has the strongest increase (**6.8 cm/a**), the **polar** zone also increases (**3.5 cm/a**), while **tropical** and **arid** zones show weaker gains; notably, **warm-temperate low-transparency** lakes (**< 0.5 m**) tend to **decline further**.

![](images/0d5a2f8c1b9e4d73a6c0b5f2e8d1a974b3c6d5e2f1a8b0c4d7e9f2a3b6c5d8e1.jpg)
*Figure 3.7.* Annual rate of transparency change (2000–2021) by region and climate zone

![](images/8b1d9c2a7f0e4b3d6a5c8e1f2b9d0a74b3c6d5e2f1a8b0c4d7e9f2a3b6c5d8e1.jpg)
*Figure 3.8.* Mean annual transparency change by continent (2000–2021)

![](images/e2a5f8b1c4d79e0a3b6d9f2c5e8b1a47d0c3e6f9b2a5d8c1e4f7b0a3d6c9e2f5.jpg)
*Figure 3.9.* Mean transparency vs. annual change rate by climate zone (2000–2021)

![](images/4c9d1a8b0e7f2b3d6a5c8e1f9b2d0a74b3c6d5e2f1a8b0c4d7e9f2a3b6c5d8e1.jpg)
*Figure 3.10.* Number of lakes/reservoirs and mean annual transparency change by climate zone

---

## Key Results

* Proposed and validated a **satellite-based global transparency inversion model** for large lakes/reservoirs, and produced **global transparency maps for summers 2000–2021**.
* For **SDG 6.6.1**, we provide spatiotemporal information on transparency dynamics of large lakes/reservoirs globally. From **2000 to 2021**, transparency **increased overall**. Increases are **notable in cold-temperate regions**, while **warm-temperate low-transparency** lakes show a tendency toward **further decline**.

---

## Conclusions and Outlook

Using an optical color-parameter-based inversion model, satellite remote sensing as the primary data source, and domestic/international in situ datasets for support, we constructed and validated a global transparency model and produced a **2000–2021 transparency product** for large lakes/reservoirs. Transparency is used here as an indicator of large-lake water quality to support global monitoring of **SDG 6.6.1**. Analyses by **continent** and **climate zone** reveal spatial contrasts and long-term trends: a **general global increase** in transparency from **2000 to 2021**, with **clear gains in cold-temperate zones** and **declines among warm-temperate low-transparency lakes**. These results provide important datasets and empirical insights into the spatiotemporal dynamics of inland-water quality in support of **SDG 6**.

We note that satellite-based lake/reservoir ecological assessments still focus mainly on **optical** water-quality parameters (as in this transparency-based case). Future work will: (i) further elucidate links between optical parameters and the **“water quality”/“water ecosystem”** dimensions of **SDG 6**, strengthening alignment between remote-sensing indicators and SDG metrics; (ii) integrate **multiple sensors** to improve reliability of spatiotemporal monitoring; and (iii) extend monitoring to **smaller lakes and rivers** to better serve SDG 6 assessments.
