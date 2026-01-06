# **2.1 Assessment of Global Arable Land Change from 1985 to 2020**

## **Corresponding SDG Target**

**SDG 2.3** By 2030, double the agricultural productivity and incomes of small-scale food producers, in particular women, indigenous peoples, family farmers, pastoralists, and fishers, including through secure and equal access to land, other productive resources and inputs, knowledge, financial services, markets, and opportunities for value addition and non-farm employment.

## **Background**

SDG 2.3 is one of the key indicators directly related to global food security and sustainable development. In recent decades, with the sharp growth of the global population and the acceleration of industrialization and urbanization, both per capita arable land area and food availability have faced severe challenges. According to statistics from the **Food and Agriculture Organization of the United Nations (FAO)**, the global number of people suffering from hunger showed a decreasing trend in the early 21st century, but this trend has reversed in recent years — the number of undernourished people increased from **604 million in 2014 to 768 million in 2020** (FAOa, 2020).

To address global food security challenges, the total area of arable land worldwide has shown a clear increasing trend. Since the beginning of the 21st century, the expansion of cultivable land has accounted for approximately **9% of the total cropland area in 2000** (Potapov et al., 2022). Therefore, monitoring changes in cropland area using remote sensing data plays a vital role in assessing global food security.

---

## **Earth Big Data Utilized**

* **1985–2020:** Global **30 m Landsat satellite imagery** time series data.

* **2020:** Global **30 m land-cover products**, including:

  * The team’s self-developed fine classification product **GLC_FCS30 (2020, 30 m)**;
  * The **GlobeLand30 (2020, 30 m)** product from the National Geomatics Center of China;
  * The **Global Food Security Analysis Data at 30 m (GFSAD30)** cropland product from the U.S. Geological Survey.

* **1985–2020:** Global and national **population statistics** from the UN Department of Economic and Social Affairs, Population Division.

## **Methodology**

For long-term cropland dynamic monitoring, traditional period-by-period supervised classification often suffers from significant uncertainty due to the propagation and accumulation of classification errors. To overcome this limitation, this study employs a **continuous change detection model** based on full-sequence satellite observations. The model fits the temporal reflectance spectra of land surface features, capturing the timing and frequency of surface changes in real time by comparing the **fitted reflectance** $\rho_{i,t}^{*}$ with the **observed reflectance** $\rho_{i,t}$, defined as:

$$
\rho_{i,t}^{*}=a_{0,i}+\sum_{k=1}^{n}\left[a_{k,i}\cos\left(\frac{2\pi t}{kT}\right)+b_{k,i}\sin\left(\frac{2\pi t}{kT}\right)\right]+c_{0,i}\times t
$$

$$
\Delta\rho=\rho_{i,t}^{*}-\rho_{i,t}
$$

where $a_{0,i}$ denotes the mean reflectance of band $i$, $a_{k,i}$ and $b_{k,i}$ are coefficients of cosine and sine terms, $c_{0,i}$ is the slope of the temporal trend, and $n$ and $T$ represent the order and period of the Fourier terms, respectively. The variable $t$ refers to the day of the year of the observation.

Based on this approach, to accurately characterize cropland dynamics across the time series, the study first extracts high-precision and temporally stable cropland samples using three global **30 m** land-cover products as prior knowledge. These samples are then combined with **multi-temporal phenological features** and a **locally adaptive random forest model** to update land-cover changes related to cropland in real time. This enables global **30 m cropland dynamic monitoring** from **1985 to 2020**.

Finally, by integrating global population and agricultural production statistics, the study quantitatively analyzes **per-capita arable land at the national scale**, providing scientific insights and data support for food security assessments.

## **Results and Analysis**

The global 30 m cropland dynamic monitoring results for **1985–2020** are shown in **Figure 2.1**. Spatially, global croplands are mainly concentrated in **flat and well-watered regions**, such as South Asia, Europe, the Great Plains of North America, and the La Plata Plain in southern South America.

Using eight temporal snapshots from 1985 to 2020, **cropland expansion and loss** were quantified for each country. The results reveal significant national disparities in cropland dynamics:

* In populous countries such as **China and India**, portions of cropland were converted into **impervious surfaces** due to economic growth and urban development;
* In contrast, countries in **South America and Southeast Asia** (e.g., Brazil, Argentina, and Indonesia) experienced cropland expansion as forest lands were cleared for agriculture. Notably, **Brazil alone gained approximately 134,800 km²** of cropland from 1985 to 2020.

![](images/673d6fcabeef3581ca075a8b5b5fac200abd14f3ad90a8d7917852ff9aa09dca.jpg)

**Figure 2.2** quantitatively summarizes total cropland area change by continent (in 5-year intervals). The results indicate a **steady global increase** of about **423,000 km²** from 1985 to 2020.

* **Africa** and **South America** contributed most to this increase — with expansions of **454,900 km²** and **266,300 km²**, respectively — mainly due to the conversion of idle land and deforestation for cultivation.
* Conversely, **Europe**, **North America**, **Asia**, and **Oceania** experienced varying degrees of cropland loss. For example, Eastern Europe saw farmland abandonment, and parts of North America faced urban encroachment, leading to cropland decreases of **178,300 km²** and **76,200 km²**, respectively.

![](images/b579d0e342a6d75f4a4b5a0efa2ad8f96f22d640d8b6e779d4b2de9bbd204d4f.jpg)

**Figure 2.2** Changes in total cropland area by continent, 1985–2020

Moreover, combining cropland dynamics with population statistics, **Figure 2.3** illustrates the **per-capita cropland area** of the world’s top 20 most populous countries from 1985 to 2020. The results highlight a severe **“more people, less land”** situation in Asian countries (e.g., Japan, Bangladesh, India, and China), where per-capita cropland area is **below 2 km² per 1,000 people** — Japan being the lowest at approximately **0.438 km² per 1,000 people**. As population continues to grow, per-capita arable land in Asia is becoming increasingly scarce.

In contrast, **the United States, Russia, and Brazil** maintain relatively high per-capita cropland availability. Despite significant population growth, their per-capita cropland remains far above Asian levels.

![](images/e0dbeca6dabb6c7081bb8971210d6223275b83f3139de05ffab1182e95c39521.jpg)

**Figure 2.3** Per-capita cropland area of the world’s 20 most populous countries (1985–2020)

---

## **Key Findings**

* Developed a **global 30 m cropland dynamic monitoring dataset (1985–2020)**. Over the 35-year period, global cropland area increased steadily, with a **net gain of approximately 4.23 × 10⁵ km²**.
* Cropland change exhibited **strong national heterogeneity**: tropical countries such as **Brazil** and **Indonesia** showed significant **deforestation and land reclamation**, while many developing countries saw **cropland converted to impervious surfaces** due to urbanization and economic growth.

## **Discussion and Outlook**

This study, based on long-term Landsat satellite observations (1985–2020), proposed a **coupled continuous change detection and dynamic updating model** for cropland monitoring, significantly improving the **temporal continuity and reliability** of cropland dynamics assessment. The resulting **global 30 m cropland dynamic dataset (1985–2020)** provides high-resolution insights into land-use transitions.

Further analyses at national and continental scales revealed the **spatial divergence** of cropland expansion and loss, as well as the growing pressure on **per-capita arable land availability**.

In the future, the monitoring model will be further optimized to **distinguish major crop types**, and multi-source datasets such as **global crop yield statistics** will be integrated to quantitatively assess **food security** at global and national levels. These efforts will provide more **scientific understanding** and **reliable data support** for achieving sustainable development goals.
