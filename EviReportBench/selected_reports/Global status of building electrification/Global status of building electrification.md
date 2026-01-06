# 4.1 Global Status of Building Electrification

## Corresponding Target

**SDG 7.1** Ensure universal access to affordable, reliable and modern energy services by 2030.

## Background

Power shortages are a primary energy challenge for developing countries. As of **2020**, about **733 million** people worldwide still lacked access to electricity. **Electrification rate**—an SDG 7 indicator—reflects the extent of electricity access; timely and accurate data are crucial for tracking progress toward **SDG 7.1**. At present, global electrification statistics are mainly compiled through surveys, which suffer from **slow updates**, **poor cross-country comparability**, **variable data quality**, **lack of spatialization**, and **missing data** in several developing countries.

To address these issues, this case produced **global 500 m building-level electrification datasets for 2014 and 2020**, proposed a new **remote sensing–based method** to monitor building electrification status, and analyzed spatial patterns and changes over time. The approach helps fill gaps and lags in national electrification data, **significantly improving global monitoring capacity** and providing an evidence base for targeted electricity-supply strategies.

---

## Earth Big Data Utilized

* **EU Global Human Settlement Layer (GHSL)** building raster layer (**GHS-BUILT**).
  [https://ghsl.jrc.ec.europa.eu/download.php?ds=bu](https://ghsl.jrc.ec.europa.eu/download.php?ds=bu)
* **Suomi NPP VIIRS** annual night-time lights.
  [https://eogdata.mines.edu/nighttime_light/annual/v20/](https://eogdata.mines.edu/nighttime_light/annual/v20/)
* **World Bank** national electrification statistics.
  [https://data.worldbank.org.cn/indicator](https://data.worldbank.org.cn/indicator)

![](images/0e9888857c218e68204a7ce5ca214d38c1fc25829aca9c142a3c9a4b31df9e01.jpg)

---

## Methodology

We propose a **remote sensing approach** to identify building electrification status by leveraging the **significant difference in night-light brightness** between **electrified** and **non-electrified** buildings. Using EU global building data (Corbane et al., 2018):

1. Randomly sample **non-building pixels** as **non-electrified** samples;
2. From countries with **100% electrification**, randomly sample **building pixels** as **electrified** samples;
3. Visually verify all samples against **high-resolution imagery** to build a labeled sample library.

Using **2/3** of the samples, we apply a **threshold-based classification** on the VIIRS night-light histograms (Elvidge et al., 2021) to select the threshold maximizing separability of electrified vs. non-electrified samples, and then compute each country’s **share of non-electrified building area**. The remaining **1/3** of samples are used for **accuracy assessment** (Gao et al., 2022a). Over **10,000** random points are evaluated to quantify product quality. This method produced **global building electrification maps for 2014 and 2020**.

## Results and Analysis

Using global **500 m** VIIRS night lights, we developed a monitoring method for **building-level electrification** (Gao et al., 2022a) and generated **2014** and **2020** products. Validation with **10,000+** random samples yields an overall accuracy of **98.10%**; most errors occur in **rural areas with small building footprints**, largely due to resolution limits.

We analyzed spatial distribution and temporal changes of electrified buildings and assessed progress toward **SDG 7.1**:

* In **2020**, **non-electrified buildings** were concentrated in **Africa** and **Asia** (Figure 4.1). Among the top-20 countries by share of non-electrified building area, **76%** are in **Sub-Saharan Africa**. Achieving SDG 7.1 globally will require **stronger international support** for developing countries.
* Between **2014 and 2020**, **electrified building area** increased by **29,108.62 km²**, and its **share** rose from **96.95%** to **98.68%** (Figure 4.2). According to the **Global Power Plant Database** (World Resources Institute), **117 countries/regions** built **415 power plants** during this period, contributing to increases in electrified-area share. By contrast, among the **18 countries** with the **largest increases in non-electrified share**, only **17** new plants were added.

![](images/bd2cf12fb80fc5346bf43562018fd1df8449993150c1416a10ae6c8c5d6c2e51.jpg)
**Figure 4.1** Share of non-electrified building area by country, 2020

![](images/e741eab1ff50580daa34e6d28237707e1eddb4ef7924f882f582473994d37de8.jpg)
**Figure 4.2** Change in share of electrified building area, 2014→2020

Over **half** of the countries/regions with **significant increases** in non-electrified building share are affected by **fragility and conflict**. In **32** countries/regions the non-electrified share rose, **18** of which increased markedly (**>0.1 pp**). Among these 18, **6** are in **medium-to-high-intensity conflict** (World Bank, 2022), **1** faces **socio-environmental fragility**, **3** experienced **armed conflict/unrest**, and **5** suffered **pandemic-induced recessions**. Hence **political instability, conflict, and economic downturns** are major drivers of rising non-electrified area.

---

## Key Findings

* Delivered a **remote sensing method** and **global 500 m datasets (2014, 2020)** for **building electrification status**, supporting policy design and investment decisions in electrification.
* **Electrified building area increased substantially**: 2014→2020, +**29,108.62 km²**, with the electrified share up **1.73 percentage points**; **117** countries/regions saw notable gains. More than **half** of the places with rising **non-electrified** shares are affected by **fragility or conflict**.

---

## Discussion and Outlook

Focusing on **SDG 7.1**, we developed a **night-lights–based** global monitoring method and produced **2014** and **2020** **500 m** building-electrification datasets. The method enables **rapid, timely, and accurate** assessment of electrification levels worldwide, enhancing monitoring capacity and informing policy.

**Renewable power plant development** is pivotal for alleviating electricity shortages in developing countries—where **most non-electrified buildings are located**. Power-plant additions drove reductions in non-electrified area across **117** countries/regions. Developing countries can leverage the **wide availability and ease of deployment** of **wind** and **solar** resources to expand clean power.

Further strengthening **Earth big data** capacity for **SDG 7** is needed, including sustainable data infrastructure. Although scalable to global monitoring, accuracy in **rural areas with small buildings** is constrained by satellite spatial resolution. Future work can incorporate data from **sustainable development satellite constellations** and higher-resolution sensors to improve performance and further enhance support for **SDG 7**.
