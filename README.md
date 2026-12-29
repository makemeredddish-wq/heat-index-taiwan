# Does a Heat Vulnerability Index Show Where Heat Actually Kills?

Testing equal weights with deaths and heat illness data for Taiwan, 2007–2024

Final paper, Data Analysis for Sustainable Development, National Chengchi University (NCCU), Prof. Chung-pei Pien (卞中佩). Author: Maximilian Enders (馬恩德). PDF version: [Enders_Final_Paper.pdf](Enders_Final_Paper.pdf). Detailed presentation: [Enders_Final_Paper_Detailed_Presentation.pdf](slides/Enders_Final_Paper_Detailed_Presentation.pdf)

## Project Description

Heat vulnerability indices tell health bureaus where to help first, but they are rarely tested. I test my own index for Taiwan, which adds hot days, the share of residents aged 65 and over, and low income with equal weights. In 358 townships from 2007 to 2024, a Poisson model with township and year effects shows no robust effect of hot days on yearly deaths. The effect seems to grow with lower income and along the index, both highly significant at first, but this disappears when Taipei City is left out. Daily emergency visits for heat illness in 20 counties are more informative. Visits rise from a county average of about 31 °C, and 91% of them fall on days when no village in the county reaches 36 °C, the level of the official heat warning. A hot day multiplies visits by 2.7 for ages 19 to 64 and by 4.2 for ages 75 and over, while people aged 65 to 74 do not clearly differ from working age. A new score with weights from these data still does not predict which counties report more visits in later years. The data say when heat is dangerous and for whom, but not yet where.

## Getting Started

You need Python 3.11 or newer.

```bash
git clone https://github.com/makemeredddish-wq/heat-index-taiwan.git
cd heat-index-taiwan
pip install -r requirements.txt
```

There are two ways to run the analysis.

1. Without the large input files. All tables that the models need are in `data/derived`, so you can start with step 4 and get every number and figure of the paper:

```bash
cd code
python3 04_models.py
python3 06_monthly.py
python3 07_older_people.py
python3 08_heat_illness.py
python3 09_index.py
python3 10_county_check.py
python3 11_figures.py
```

2. From the raw files. You need the TCCIP grid of daily maximum temperature and the village boundaries, which are not in this repository. [data/README.md](data/README.md) explains where to get them.

```bash
sh run_all.sh <folder with the TCCIP Tmax files> <village boundaries .shp>
```

The complete run takes about five minutes on a normal computer.

## File Structure

```text
├── README.md                  this page, with the full paper
├── Enders_Final_Paper.pdf     the same paper as a PDF
├── requirements.txt
├── run_all.sh                 runs all steps in order
├── code/
│   ├── common.py              township names, folders
│   ├── 00_prepare.py          township centres and borders, population by age group
│   ├── 01_hot_days.py         hot days per township from the TCCIP grid
│   ├── 02_panel.py            township × year panel
│   ├── 03_monthly_panel.py    township × month panel
│   ├── 04_models.py           main models, placebo, robustness, leave one county out
│   ├── 05_county_day.py       daily temperature per county
│   ├── 06_monthly.py          monthly deaths
│   ├── 07_older_people.py     deaths aged 70+, heart and lung disease
│   ├── 08_heat_illness.py     daily heat illness by age
│   ├── 09_index.py            the index under test
│   ├── 10_county_check.py     old index and new score against reported visits
│   └── 11_figures.py          all figures
├── data/
│   ├── README.md              sources, download, known problems
│   ├── raw/                   original open data
│   └── derived/               tables made by the code
├── results/                   all estimates as CSV
├── figures/                   PDF for the paper, PNG for this page
└── slides/                    detailed presentation of the paper, and my class slides of 24 December 2026
```

## Analysis

### 1 Introduction

In Weeks 8 and 9 of this course I built a heat vulnerability index (HVI) for Taiwan's townships. It adds up the number of hot days, the share of residents aged 65 and over, and low income, each with a weight of one third, and a dashboard ranks the townships so that health bureaus (衛生局) can decide where summer outreach should start. Figure 1a shows the result. The index looks precise, but it has a basic problem: I chose the parts and the weights myself, because the literature does it this way, not because data told me that heat harms people more in old and poor townships. Merry (2011) warns that indicators hide such theoretical choices behind a number that looks objective. The handbook of the OECD and JRC (2008) therefore recommends to test how sensitive a composite indicator is to its weights and to compare it with other relevant measures.

Figure 1 already suggests that something is wrong. Nine of the twelve districts of Taipei City are in the highest fifth of the index, and the city reports the second lowest rate of heat illness of all counties. Penghu reports by far the highest rate, and none of its townships is in the highest fifth.

![Figure 1](figures/fig1_index_and_visits.png)

*Figure 1. The index under test and reported heat illness. (a) Index for 358 townships in fifths: hot days, share aged 65 and over and low income, equal weights. (b) Emergency visits for heat illness per 100,000 residents and year in 20 counties, 2018 to 2024. Own calculation, sources in Table 1.*

This paper tests the index against real outcomes. My research questions are:

1. Do more hot days harm people in Taiwan, measured by deaths and by emergency visits for heat illness?
2. Is the harm larger where people are older and poorer, as the index assumes?
3. If not, can weights estimated from data repair the index?

The short answer is that the index does not pass. In yearly township deaths I find no robust average effect of hot days. An income effect and a pattern along the index that looked convincing at first rest on Taipei City alone. Daily visits for heat illness are more informative. They show when heat becomes dangerous, from a county average of about 31 °C, well before the official heat warning, and for whom, above all for people aged 75 and over. They do not show that an index can tell where. Neither my index nor a new score with weights from data is related to the visits that counties report. This matters in practice, because a ranking that looks objective but is not valid can send scarce staff to the wrong places.

### 2 Literature review

Three groups of studies have worked on this question, and each leaves a gap.

The first group builds vulnerability indices. Reid et al. (2009) mapped heat vulnerability in the United States from census variables such as age, poverty and living alone, and many indices copied this design. The weak point is validation. When Reid et al. (2012) tested their index, areas with high scores had more illness and deaths on hot days, but largely also on normal days. Niu et al. (2021) reviewed the studies that did compare an index with health data and found that the relationship was mostly positive but weak. Conlon et al. (2020) found no relation between a standard index and deaths on hot days in Detroit. An index whose variables were selected with health data did better, but it was tested on the same deaths that had been used to build it. This is why I test my own data-based score on later years.

The second group are epidemiological studies. Gasparrini et al. (2015) estimated that heat accounts for about 0.9% of deaths in three Taiwanese cities, and cold for about 3.9%. Lin et al. (2011) found slightly higher mortality among older people in four Taiwanese cities during long and strong heat. Closest to my question, Wu et al. (2011) compared cardiovascular deaths in the two weeks before and after heat and cold events across Taiwan's townships from 1994 to 2003. Mortality after the events was lower in urban townships and where medical resources were better, and a higher share of older residents may have added to the vulnerability. In a review of 61 studies, Benmarhnia et al. (2015) found the strongest evidence of vulnerability for people over 65 and over 75 and for persons with low socioeconomic status. When the status was measured for areas instead of persons, the effect was not significant. That is a warning for my index, which uses exactly such an area measure. For heat illness, Yang et al. (2024) used the same surveillance data as I do to project future cases. They did not estimate the effect of heat by age group. Lung et al. (2026) linked twenty years of health records to daily maximum temperature and found clearly more emergency visits for heat illness from 34 °C, below the official warning levels, which they recommend to revise. Kuo et al. (2025) described more than 100,000 patients with heat illness in Taiwan's health insurance data. They found more cases in Hsinchu, Miaoli and Yilan than in the tropical south and concluded that temperature alone does not explain where heat illness happens. Huang et al. (2026) built an index for 19 cities and counties with the help of health outcomes, and Yang et al. (2026) studied which county characteristics change temperature-related respiratory deaths. Most of these studies work with cities, counties or patients. Wu et al. (2011) work with townships, but they compare places with each other after single events and explain which places are vulnerable. They do not test an index that already ranks them.

The third group comes from climate economics. These studies use weather that changes randomly from year to year to identify a causal effect (Dell et al., 2014). Deschênes and Greenstone (2011) found that one more day with a mean temperature above 90 °F (about 32 °C) raises yearly mortality in the United States by about 0.11%. Barreca et al. (2016) showed that this effect became much smaller during the twentieth century and that air conditioning explains almost all of the decline, and Carleton et al. (2022) that income protects.

My contribution is to use the method of the third group to test the kind of index the first group builds. I compare each township with itself over time and ask whether a ranking that is already finished predicts where a hot day does more harm. As far as I could find, this has not been done for Taiwan's townships.

### 3 Theoretical framework and hypotheses

I use the risk framework of the IPCC (2022). The impact of a climate hazard depends on the hazard itself, on exposure and on vulnerability, and vulnerability consists of sensitivity and a lack of adaptive capacity. A hot day is the hazard and the residents are exposed to it. Older people are more sensitive, because the body regulates temperature less well with age. Income stands for adaptive capacity, since it pays for air conditioning, better housing and health care.

This framework suits my question better than the ones above because it makes a claim that can fail. If vulnerability is real, it has to change the effect of a hot day. In a regression it must show up as an interaction between hot days and local characteristics. The hypotheses are the ones from my proposal:

- H1 (hazard): an additional day of 35 °C or more in a year increases the death rate of a township.
- H2 (sensitivity): this increase is larger in townships with a higher share of residents aged 65 and over.
- H3 (adaptive capacity): this increase is larger in townships with lower income.
- H4 (index validity): the increase grows from the least to the most vulnerable fifth of townships, ranked by the age and income parts of the index. I leave heat out of this ranking, because otherwise it would be on both sides of the test.

After the proposal I added a second test with daily heat illness data, which Professor Pien suggested. It asks the same questions of a direct outcome. For age it is the better test, because I know the age group of the patient and not only the age structure of the place.

### 4 Data sources

**Table 1. Data sources**

| Role | Variable | Source | Main weakness |
|---|---|---|---|
| Outcome, test A | Deaths per township and year, all causes, 2007–2024 | Ministry of the Interior<sup>a</sup> | No cause and no age; registered address |
| Check of A | Deaths per township and month, 2018–2024 | Ministry of the Interior<sup>b</sup> | Month of registration, not of death |
| Check of A | Deaths aged 70 and over, heart and lung disease, 2008–2024 | Ministry of Health and Welfare<sup>c</sup> | Only since 2008 |
| Outcome, test B | Daily emergency visits for heat illness by county and age, 2011–2024 | Health Promotion Administration<sup>d</sup> | Not all hospitals report |
| Hazard | Daily maximum temperature, grid of about 1 km | TCCIP, version 2<sup>e</sup> | Interpolated between stations, smooths extremes |
| Sensitivity | Population by single year of age | Ministry of the Interior<sup>a</sup> | Describes the place, not the person |
| Adaptive capacity | Median income per tax filer, 2012–2024 | Fiscal Information Agency<sup>f</sup> | Misses households without a tax return |
| Control | Monthly rainfall | NASA POWER, MERRA-2<sup>g</sup> | Coarse grid |

<sub><sup>a</sup> Household registration statistics, www.ris.gov.tw.<br><sup>b</sup> Open data interface of the Department of Household Registration, datasets ODRP010 and ODRP060.<br><sup>c</sup> Cause of death statistics, data.gov.tw, dataset 46077.<br><sup>d</sup> Real-time surveillance system for emergency departments, heat illness, data.gov.tw, dataset 157637.<br><sup>e</sup> Taiwan Climate Change Projection Information and Adaptation Knowledge Platform, gridded observations, tccip.ncdr.nat.gov.tw.<br><sup>f</sup> Income tax statistics by village, www.fia.gov.tw.<br><sup>g</sup> power.larc.nasa.gov.</sub>

#### 4.1 Hot days

The hazard comes from the TCCIP grid of observed daily maximum temperature (version 2, about 1 km). I read it at 7,746 villages and average over the villages of each of the 358 townships inside the grid. Kinmen and Lienchiang are outside. A hot day has a maximum of 35 °C or more. I fixed this threshold in the proposal, because the yellow heat signal of the Central Weather Administration (n.d.) starts at 36 °C and the grid smooths extremes. The number of hot days per resident changes a lot, from 4.3 in 2018 to 15.4 in 2024 (Figure 2). After taking out township and year averages, 29% of the variance is left. This is what the estimates use.

For the daily data I need one temperature per county. I use the average over all villages, weighted by residents. An average hides hot places, so I also record the hottest village of the county on each day.

![Figure 2](figures/fig2_hot_days.png)

*Figure 2. Days with a maximum temperature of 35 °C or more per resident and year. Own calculation from the TCCIP grid, weighted by village population.*

#### 4.2 Deaths

The main outcome is the number of deaths from all causes per township and year, 2007 to 2024, from the Ministry of the Interior. That gives 6,444 observations and 3,016,731 deaths. There is no category for heat in the township statistics, and heat is rarely written on a death certificate, so all-cause deaths are the standard outcome in this literature. The townships add up exactly to the national total in every year. As a check I use deaths of people aged 70 and over, and deaths from heart and lung disease, from the Ministry of Health and Welfare for 2008 to 2024. Both sources agree almost perfectly on total deaths (r = 0.9999).

#### 4.3 Heat illness

The second outcome is the number of daily emergency visits for heat illness by county and age group, 2011 to 2024, from the Health Promotion Administration. A visit means that a patient is treated for heat illness in the emergency department of a hospital. It is not a death, and because the data count visits and not persons, somebody who comes twice can appear twice. I use 32,437 visits in 20 counties. The main weakness is coverage. The surveillance system does not include all hospitals (Yang et al., 2024), and I do not know how the coverage differs between counties. This is a small problem when I compare a hot and a cooler day in the same county and month, but a large one when I compare counties with each other.

#### 4.4 Age and income

Population by single year of age comes from the Ministry of the Interior. Income is the median income per tax filer from the tax statistics. I use the geometric mean of 2012 to 2024. The level of the series jumps in 2019 in all townships, but a jump that is common to all does not change the relative position of a township. The result is almost the same as with 2024 alone (r = 0.98). Income covers tax filers only and misses the poorest households.

### 5 Methods

#### 5.1 Test A: yearly deaths in townships

I estimate a Poisson regression with two-way fixed effects. Deaths are counts, some townships are very small, and the fixed-effects Poisson estimator is consistent as long as the mean is specified correctly (Wooldridge, 1999):

$$\mathrm{E}[\mathit{Deaths}_{it}] = \mathit{Pop}_{it}\,\exp(\beta_1 \mathit{Hot}_{it} + \beta_2 \mathit{Hot}_{it}\times\mathit{Age65}_i + \beta_3 \mathit{Hot}_{it}\times\mathit{Income}_i + \gamma' X_{it} + \alpha_i + \delta_t) \qquad (1)$$

Here *i* is the township and *t* the year. The township effects *α* take out everything that is constant for a place, for example altitude. The year effects *δ* take out everything that hit all of Taiwan in a year, such as COVID-19. What is left is the comparison of the same township in a hotter and a cooler year. Age65 and Income (in logs) are centred period means, so *β*₁ is the effect in an average township (H1), and *β*₂ and *β*₃ test H2 and H3. The controls *X* are the yearly share aged 65 and over and the days with a maximum below 15 °C. Standard errors are clustered by township.

This is the model of the proposal. A weakness is that rich and poor townships may be on different mortality trends for other reasons. I therefore also estimate a version in which mortality can follow a linear trend that depends on income and on age. For H4 I replace the interactions by one coefficient for each fifth of the ranking, and in a second version by one slope along the ranking.

#### 5.2 Test B: daily heat illness in counties

For heat illness I estimate the same type of model for county *c*, age group *a* and day *d*, from April to October:

$$\mathrm{E}[\mathit{Visits}_{cad}] = \mathit{Pop}_{ca}\,\exp(\theta_a \mathit{Hot}_{cd} + \mu) \qquad (2)$$

Hot is the share of the county's residents who live in a place with 35 °C or more on that day. The fixed effects *μ* are county by age, county by month of each year, age by calendar month, age by year, and day of the week. The model compares days in the same county and the same month. Exp(*θ*) is the factor by which a hot day multiplies the visits of an age group. Standard errors are clustered by county, with only 20 clusters, so I also cluster by date. In a second version I replace the hot day by the degrees above 30 °C. In a third and strict version I add an effect for every single day in every county. It takes out everything that is common to a county on a day, for example how its hospitals report, and compares only the age groups with each other.

#### 5.3 Test C: can better weights repair the index?

A score with weights from data should predict where heat illness happens. I take the national visit rate for every temperature class and age group in 2011 to 2017 and apply it to the weather and the population of each county in 2018 to 2024. The prediction uses no information about the visits in these later years. Then I compare the prediction, and my index, with the visits that were reported. I use rank correlations, because there are only 20 counties and Penghu is an extreme value.

#### 5.4 What was planned and what I added

A result found by trying many models is worth less than one that was announced before. Table 2 separates the two.

**Table 2. Tests planned in the proposal and tests added later**

| Planned in the proposal, November 2026 | Added afterwards |
|---|---|
| Township model for H1 to H4 | Income and age trends, because the placebo failed |
| County × year effects | Leaving out one county at a time |
| Without 38 townships far from weather stations<sup>a</sup> | Deaths of people aged 70 and over, heart and lung disease |
| Placebo with hot days of the next year | Daily heat illness by age (test B) |
| Threshold of 33 °C instead of 35 °C | Score with weights from data, checked on later years (test C) |
| Monthly deaths | Rainfall as a control<sup>b</sup> |

<sub><sup>a</sup> More than 15 km from the centre of the township to the nearest station of the Central Weather Administration.<br><sup>b</sup> Named in the proposal as a possible control.</sub>

#### 5.5 Validation of data and code

All steps run in Python from the raw files to the tables and figures, and a complete run in an empty folder gave the same results. The code stops if the townships do not add up to the national deaths, if a township or a year is missing, or if a temperature cell is empty. Three problems came up that would have changed the data without a visible error: districts that are split into two registration offices in the monthly deaths before 2020, township names that changed in the mergers of 2010 and 2014, and missing years that shifted the placebo variable by one year. All three are fixed in the code and described in the data folder.

## Results


### 6.1 Deaths: no robust effect of hot days

**Table 3. Effect of one more day of 35 °C or more on yearly deaths (%)**

|  | (1) Proposal model | (2) With trends | (3) County × year effects | (4) Trends, without Taipei City |
|---|---|---|---|---|
| Hot days (H1) | 0.005 (0.023) | −0.015 (0.023) | −0.034 (0.027) | −0.004 (0.023) |
| Hot days × share 65+ (H2)<sup>a</sup> | −0.019\*\*\* (0.005) | −0.022\*\*\* (0.005) | −0.009 (0.006) | −0.018\*\* (0.006) |
| Hot days × income (H3)<sup>b</sup> | −0.803\*\*\* (0.116) | −0.493\*\*\* (0.104) | −0.217 (0.142) | −0.059 (0.165) |
| Township effects | yes | yes | yes | yes |
| Year effects | yes | yes | county × year | yes |
| Income and age trends | no | yes | yes | yes |
| Observations | 6,444 | 6,444 | 6,444 | 6,228 |

<sub>Poisson regression, offset: population in the middle of the year. Standard errors clustered by township in brackets. All models control for the yearly share aged 65 and over; (1), (2) and (4) also for cold days. Own calculation from the sources in Table 1. \* p &lt; 0.05, \*\* p &lt; 0.01, \*\*\* p &lt; 0.001.<br><sup>a</sup> Per percentage point of the share aged 65 and over.<br><sup>b</sup> Per log point of income. A negative value means less harm where income is higher.</sub>

In an average township one more hot day changes yearly deaths by +0.005% (p = 0.82) (column 1), which is not different from zero. With trends the estimate is −0.015% (p = 0.52). Without the two interactions the average is −0.076% (p = 0.012), which would mean that hot days save lives. This number comes from Taipei City. Without the city it is +0.016% (p = 0.48). H1 is not supported.

The interaction with the share of older residents is significant, but it has the opposite sign of H2. A hot day is followed by fewer additional deaths in older townships, not by more. Within the same county and year the interaction disappears (column 3). I do not read this as evidence that older people are safe. The share of older residents describes a place, and older townships in Taiwan differ from younger ones in many ways. To conclude from this that older persons are safe would be an ecological fallacy, and Section 6.4 shows the opposite. It also differs from Wu et al. (2011), but they look at the two weeks around single events, which is a much sharper comparison than a whole year.

H4 looks better at first. If the index were valid, the effect should grow from the first to the fifth group. In the proposal model it rises by 0.09 percentage points per standard deviation of the ranking (p < 0.001). But it does not grow step by step. It is −0.18% in the least vulnerable fifth (p < 0.001) and between −0.03% and +0.03% in the other four, none of them significant. Ten of the twelve districts of Taipei City are in this least vulnerable fifth. Without Taipei City the slope is −0.02 (p = 0.44). With trends it is not significant with the city (p = 0.20), and without it it even points against the index (−0.06, p = 0.01). H4 is not supported either.

### 6.2 The income effect rests on Taipei City

At first sight H3 looks like the part of the index that works. In the proposal model the interaction with income is −0.80% per log point (p < 0.001), so a hot day is worse where income is lower. I tried to break this result in three ways.

The first is a placebo test. Hot days of the next year cannot cause deaths in this year. In the proposal model they seem to do so (−0.29%, p = 0.005), which suggests that rich and poor townships were on different trends. With trends the placebo is clean (+0.01%, p = 0.91), and the income interaction becomes smaller but stays significant (−0.49%, p < 0.001). The second is the comparison within the same county and year. Here the interaction is only −0.22% and not significant (p = 0.13). With the 33 °C threshold it disappears as well (−0.02%, p = 0.68), while it does not change much without the 38 townships that are far from a weather station (−0.43%, p < 0.001).

The third test is the decisive one. I leave out one county at a time and estimate the model again (Figure 3). For 19 of 20 counties nothing changes. Without Taipei City the interaction shrinks to −0.23% (p = 0.15) in the proposal model and to −0.06% (p = 0.72) with trends. Broderick et al. (2023) show that the results of several well-known papers in economics can be overturned by removing less than 1% of the sample, and that standard errors do not reveal this. My case is similar: the twelve districts are 3% of the townships.

![Figure 3](figures/fig3_leave_one_out.png)

*Figure 3. Interaction of hot days and income when one county is left out, with 95% confidence intervals. The dashed line is the estimate with all counties.*

Taipei is special in several ways at once. Eleven of its twelve districts are in the richest tenth of townships, it has 19.3 hot days a year compared with 3.5 in the rest, and its death rate relative to the rest of Taiwan was lowest in 2017 and 2020, two very hot years. The reason may be income, but it may also be hospitals, public transport or a change in who lives there. One city cannot separate these explanations. I conclude that H3 is not supported for Taiwan as a whole, and the same is true for the pattern along the index in Section 6.1.

### 6.3 Why yearly deaths say so little

No significant effect does not mean that heat is harmless. One day is 1/365 of a year. If 10% more people died on a hot day, yearly deaths would rise by only 0.027%, while the 95% confidence interval of my estimate reaches about 0.045 percentage points to each side. With this standard error, a hot day would have to raise deaths on that day by roughly a quarter before the design found it reliably (80% power). The interval does speak against an effect in the average township as large as the 0.11% of Deschênes and Greenstone (2011), but their threshold refers to the daily mean and describes much hotter days than mine.

Other data on deaths do not change this picture. In monthly deaths from 2018 to 2024, one more hot day in the month goes along with 0.29% more deaths (p = 0.001), but without 2021 the estimate is 0.09% (p = 0.33), and hot days of the next month are significant as well. This is not a reliable heat effect. For people aged 70 and over, deaths from heart and lung disease rise by 0.08% per hot day (p = 0.12), and by 0.11% without Taipei City (p = 0.05). This is the expected sign, but it is one of many tests, so I treat it as a hint and not as a result.

### 6.4 Heat illness: when and for whom

The daily data give a clear picture (Figure 4). Below a county average of 28 °C there are almost no visits. Then the rate rises quickly, from 0.14 per million residents and day at 28 to 30 °C to 0.43 at 31 to 32 °C and almost 1 at 35 to 36 °C. There is no sharp threshold, but 81% of all visits happen at 31 °C or more, which is why I name this value. Because days of 32 to 34 °C are much more frequent than hotter ones, half of all visits happen on them. Only 5% fall on days when the county average reaches 35 °C.

![Figure 4](figures/fig4_heat_illness.png)

*Figure 4. Emergency visits for heat illness by daily maximum temperature, 2011 to 2024. The temperature is the average over the residents of the county. In the hottest village it is about 1 °C higher.*

These values are averages and must not be compared directly with a heat warning, which refers to the maximum in a place. When the county average is between 31 and 32 °C, the hottest village has 32.8 °C on average. The result does not depend on this. 73% of all visits fall on days when not a single village of the county reaches 35 °C, and 91% on days when none reaches 36 °C, the level at which the official warning starts. The grid smooths extremes, so a weather station can show more than my hottest village, and the true shares may be somewhat lower. The direction agrees with Lung et al. (2026), who work with other health data and also find that the warning levels are too high. The threshold of my index has the same problem and misses most cases.

**Table 4. Heat illness by age group**

| Age | Visits, below 35 °C<sup>a</sup> | Visits, 35 °C or more<sup>a</sup> | Factor of a hot day<sup>b</sup> | Compared with 19–64 (95% CI)<sup>c</sup> | p |
|---|---|---|---|---|---|
| 0–12 | 0.07 | 0.22 | 2.33 | 0.87 (0.67 to 1.13) | 0.29 |
| 13–18 | 0.20 | 0.69 | 2.18 | 0.81 (0.59 to 1.13) | 0.21 |
| 19–64 | 0.29 | 1.03 | 2.68 | 1 (reference) |  |
| 65–74 | 0.27 | 0.96 | 2.95 | 1.10 (0.86 to 1.40) | 0.45 |
| 75 and over | 0.40 | 2.17 | 4.20 | 1.57 (1.22 to 2.02) | < 0.001 |

<sub><sup>a</sup> Per million residents and day, all days 2011 to 2024, by county average of the daily maximum. Own calculation from the data of the Health Promotion Administration (Table 1).<br><sup>b</sup> Exp(θ) from equation (2), April to October, 283,350 observations of county, age group and day.<br><sup>c</sup> Ratio of the factors. Standard errors clustered by county.</sub>

Age matters, but not in the way the index assumes (Table 4). A hot day multiplies the visits of people aged 19 to 64 by 2.68. For people aged 75 and over the factor is 4.20, which is 1.57 times as strong (95% CI 1.22 to 2.02, p < 0.001). For people aged 65 to 74 I find no clear difference to working age (1.10, p = 0.45). The result for the oldest group is 1.63 when I compare only age groups within the same county and day (p < 0.001). It stays between 1.40 and 1.76 when I leave out any single county, it is almost the same in 2011 to 2017 (1.54) and in 2018 to 2024 (1.55), and it holds with degrees above 30 °C (p < 0.001) and with standard errors clustered by date (p < 0.001). As a placebo, heat two weeks later has no significant effect on the oldest group (p = 0.09). For ages 65 to 74 this placebo is significant (p = 0.03), one more reason not to read much into the results for that group. This supports the sensitivity argument behind H2, but with a line at 75 and not at 65. The review of Benmarhnia et al. (2015) points in the same direction, with a larger effect over 75 than over 65. It also matters for practice, because the Health Promotion Administration (2016) names people aged 65 and over as a risk group, and studies such as Lung et al. (2026) report one result for everybody from 65.

Most patients are still of working age (74% of visits), because this group is much larger. The data do not say how many of them were working outside.

For income the picture is again open. In counties with lower income a hot day increases visits more (p = 0.004), but without Taipei City this is no longer significant (p = 0.12).

### 6.5 Better weights do not tell where

If temperature and age were enough to say where heat illness happens, the score with weights from data should predict the visits of the following years. It does not (Figure 5). The rank correlation between predicted and reported visits is −0.20 (p = 0.39). For my index it is 0.01 (p = 0.96). Of the three parts of the index only income is related to the visits: poorer counties report more (−0.46, p = 0.04; without Taipei City −0.39, p = 0.10). With 20 counties and three parts tested, this is again only a hint.

![Figure 5](figures/fig5_where.png)

*Figure 5. Reported visits for heat illness per 100,000 residents and year, 2018 to 2024, against the county mean of my index and against a score with weights estimated from 2011 to 2017. Each point is one of 20 counties.*

The differences between counties are large. New Taipei reports 3.4 visits per 100,000 residents and year and Penghu 46.3, although Penghu has almost no days of 35 °C in my data. Taipei City has the highest average index of all counties and reports 6.0. Given their weather and age structure, New Taipei reports about a third of the visits I would expect and Penghu almost nine times as many. This is not random noise. The ratio of reported to expected visits in 2011 to 2017 is strongly correlated with the same ratio in 2018 to 2024 (rank correlation 0.91).

There are at least three possible reasons. Hospitals may report differently. People may be used to the heat where it is common, and indeed each additional degree has a weaker effect in counties that usually have more hot days (p < 0.001). And places differ in outdoor work, tourism and air conditioning. My data cannot separate these reasons. Differences in reporting are probably not the whole story, because Kuo et al. (2025) also found that the hottest regions do not have the most cases, with insurance data that cover almost everybody.

### 7 Conclusions

Does a heat vulnerability index show where heat actually kills? For my index I find no reliable evidence that it does. In yearly township deaths H1 and H2 are not supported, H3 and H4 only hold as long as Taipei City is in the sample, and Table 5 shows what remains of each part of the index.

**Table 5. What remains of each part of the index**

| Part of the index | Assumption | What the data say |
|---|---|---|
| Hot days, 35 °C or more | More hot days, more harm | Visits rise strongly with temperature, but 95% of them happen below a county average of 35 °C, and hotter counties do not report more<sup>a</sup> |
| Share aged 65 and over | Older places are more at risk | Not visible for places. For persons the risk is clearly higher from 75, not from 65<sup>b</sup> |
| Low income | Poorer places are more at risk | For deaths only with Taipei City in the sample. For heat illness a weak sign in 20 counties. Open<sup>c</sup> |
| Equal weights | All parts count the same | Not supported. Weights from data do not show where either<sup>a</sup> |

<sub><sup>a</sup> Sections 6.4 and 6.5.<br><sup>b</sup> Section 6.1 and Table 4.<br><sup>c</sup> Section 6.2, Figure 3 and Section 6.5.</sub>

The main lesson is that the data answer the questions of when and who better than the question of where. For health bureaus this suggests three things. First, outreach should not wait for the official heat warning. It should start when the average maximum in a county reaches about 31 °C, which means about 33 °C in its hottest places. Before this becomes a rule, the value has to be translated into the forecast temperatures that the bureaus really use. For this, the forecasts of past summers can be compared with the county averages of my data. Second, within every county, people aged 75 and over should come first. Third, a ranking like mine should not be used to leave a township out. If a bureau had sent its staff to the highest fifth of my index, nine districts of Taipei City would have been on the list and no township in Penghu. For the design of indices it means that equal weights are not neutral. In my index the ranking mostly follows the share of older residents (rank correlation 0.82), which is the part with the weakest support at the level of places. For the assessment of indicators in general, my own first result is a warning: it had the expected sign and a p value below 0.001, and it still depended on one city.

The study has clear limits. The results are for townships and counties and not for individuals. The yearly data are too coarse for effects of a realistic size. A visit for heat illness is not a death, not all hospitals report, and with 20 counties the comparison of places has little power. The tests of heat illness were not part of my proposal, so they should be repeated with other data. Rainfall as a control does not change the results, but I did not include air pollution, which my proposal named as a possible control. I also have no humidity, although humid heat is harder on the body. The comparison within a county and month removes a part of this problem but not all of it.

The next step follows from this. The cause of death register of the Ministry of Health and Welfare records the date of death. It is not open data, but universities can apply to use it at the ministry's Data Science Center. An application needs approval by an ethics board, and the staff who work with the data must have a Taiwanese ID (Ministry of Health and Welfare, 2026). As an exchange student I would need a partner at NCCU, so this is a project for a year and not for a semester. With daily deaths by county and age, the model of Section 5.2 can be estimated with deaths instead of visits, and with the temperature of the days before as an additional variable, because deaths can follow a hot day with some delay. It would show whether the line at 75 also holds for deaths, and a revised index could then be tested in the way that this paper tests the old one. For heat illness, a list of the reporting hospitals by county and year would show how much of the difference between places is real.

Taipei City deserves its own study. It is the one place where yearly deaths and income seem to be connected, and I cannot explain why. A first step is possible with the data of this paper: daily emergency visits by age group in Taipei, with hot and cooler days of the same month compared. Income differences inside the city need finer data. The tax statistics are published by village, but the visits are only published for the whole city, so this second step also depends on daily deaths or visits by district.


## Contributors

Maximilian Enders (馬恩德), exchange student at National Chengchi University, M.Sc. Environmental and Resource Economics, Kiel University

## Acknowledgments

I thank Professor Chung-pei Pien for his feedback on my index and my proposal, for pointing me to the TCCIP data and for suggesting the daily heat illness data. The data come from the Taiwan Climate Change Projection Information and Adaptation Knowledge Platform (TCCIP), the Ministry of the Interior, the Ministry of Health and Welfare, the Health Promotion Administration, the Fiscal Information Agency and NASA POWER. 感謝臺灣氣候變遷推估資訊與調適知識平台計畫提供之資料。 The structure of this page follows the [ICI template](https://github.com/advapplab/ici_template).

Use of AI: I used Claude (Anthropic) to process the data, to write and run the code, to check the results, and to help with drafting and language. The research question, the index and the main design come from my Week 8 and 9 assignments and my proposal. I am responsible for the content.

## References

Barreca, A., Clay, K., Deschênes, O., Greenstone, M., & Shapiro, J. S. (2016). Adapting to climate change: The remarkable decline in the US temperature-mortality relationship over the twentieth century. *Journal of Political Economy, 124*(1), 105–159.

Benmarhnia, T., Deguen, S., Kaufman, J. S., & Smargiassi, A. (2015). Vulnerability to heat-related mortality: A systematic review, meta-analysis, and meta-regression analysis. *Epidemiology, 26*(6), 781–793.

Broderick, T., Giordano, R., & Meager, R. (2023). *An automatic finite-sample robustness metric: When can dropping a little data make a big difference?* (arXiv:2011.14999v5).

Carleton, T., Jina, A., Delgado, M., Greenstone, M., Houser, T., Hsiang, S., … Zhang, A. T. (2022). Valuing the global mortality consequences of climate change accounting for adaptation costs and benefits. *Quarterly Journal of Economics, 137*(4), 2037–2105.

Central Weather Administration. (n.d.). *High temperature information: Product description* [高溫資訊, in Chinese]. https://www.cwa.gov.tw/V8/assets/pdf/HeatInformation_ProductDescription.pdf

Conlon, K. C., Mallen, E., Gronlund, C. J., Berrocal, V. J., Larsen, L., & O'Neill, M. S. (2020). Mapping human vulnerability to extreme heat: A critical assessment of heat vulnerability indices created using principal components analysis. *Environmental Health Perspectives, 128*(9), 097001.

Dell, M., Jones, B. F., & Olken, B. A. (2014). What do we learn from the weather? The new climate-economy literature. *Journal of Economic Literature, 52*(3), 740–798.

Deschênes, O., & Greenstone, M. (2011). Climate change, mortality, and adaptation: Evidence from annual fluctuations in weather in the US. *American Economic Journal: Applied Economics, 3*(4), 152–185.

Gasparrini, A., Guo, Y., Hashizume, M., Lavigne, E., Zanobetti, A., Schwartz, J., … Armstrong, B. (2015). Mortality risk attributable to high and low ambient temperature: A multicountry observational study. *The Lancet, 386*(9991), 369–375.

Health Promotion Administration. (2016). *Six groups at high risk of heat injury* [in Chinese]. Ministry of Health and Welfare. https://www.mohw.gov.tw/fp-16-19091-1.html

Huang, C.-S., Lin, H.-C., Yang, H.-Y., Tsai, K.-H., Hung, H., Lin, S.-Y., Tsai, L.-Y., Chen, Y.-M., & Wu, C.-F. (2026). A health outcome-informed vulnerability index and two-stage risk matrix approach to assessing future heat risk in Taiwan. *International Journal of Disaster Risk Reduction, 143*, 106296.

IPCC. (2022). *Climate change 2022: Impacts, adaptation and vulnerability. Working Group II contribution to the Sixth Assessment Report.* Cambridge University Press.

Kuo, W.-Y., Huang, C.-C., Chen, C.-A., Ho, C.-H., Hsu, C.-C., Lin, H.-J., Su, S.-B., Wang, J.-J., & Guo, H.-R. (2025). Epidemiological characteristics of heat-related illness: A nationwide study in Taiwan. *BMC Public Health, 25*, 3063.

Lin, Y.-K., Ho, T.-J., & Wang, Y.-C. (2011). Mortality risk associated with temperature and prolonged temperature extremes in elderly populations in Taiwan. *Environmental Research, 111*(8), 1156–1163.

Lung, S.-C. C., Yeh, J.-C. J., Hwang, J.-S., & Chen, L.-S. (2026). Evaluation of heat warning thresholds with multiple lagged and cumulative health impacts based on a 20-year population database. *Scientific Reports, 16*, 4328.

Merry, S. E. (2011). Measuring the world: Indicators, human rights, and global governance. *Current Anthropology, 52*(S3), S83–S95.

Ministry of Health and Welfare. (2026). *Health and Welfare Data Science Center: Rules and documents for data applications* [in Chinese], version of 24 November 2026. https://www.mohw.gov.tw/dl-70450-035edd51-f15f-4eb2-a006-5811544da9a3.html

Niu, Y., Li, Z., Gao, Y., Liu, X., Xu, L., Vardoulakis, S., Yue, Y., Wang, J., & Liu, Q. (2021). A systematic review of the development and validation of the heat vulnerability index: Major factors, methods, and spatial units. *Current Climate Change Reports, 7*(3), 87–97.

OECD & JRC. (2008). *Handbook on constructing composite indicators: Methodology and user guide.* OECD Publishing.

Reid, C. E., Mann, J. K., Alfasso, R., English, P. B., King, G. C., Lincoln, R. A., … Balmes, J. R. (2012). Evaluation of a heat vulnerability index on abnormally hot days: An environmental public health tracking study. *Environmental Health Perspectives, 120*(5), 715–720.

Reid, C. E., O'Neill, M. S., Gronlund, C. J., Brines, S. J., Brown, D. G., Diez-Roux, A. V., & Schwartz, J. (2009). Mapping community determinants of heat vulnerability. *Environmental Health Perspectives, 117*(11), 1730–1736.

Wooldridge, J. M. (1999). Distribution-free estimation of some nonlinear panel data models. *Journal of Econometrics, 90*(1), 77–97.

Wu, P.-C., Lin, C.-Y., Lung, S.-C., Guo, H.-R., Chou, C.-H., & Su, H.-J. (2011). Cardiovascular mortality during heat and cold events: Determinants of regional vulnerability in Taiwan. *Occupational and Environmental Medicine, 68*(7), 525–530.

Yang, H.-Y., Chen, S.-C., Chang, H.-Y., & Wang, Y.-Y. (2026). Climate vulnerability factors for temperature-related respiratory mortality: A nationwide two-stage time-series study from 2008 to 2021. *Environmental Health, 25*, 63.

Yang, H.-Y., Wu, C.-F., & Tsai, K.-H. (2024). Projections of climate change impact on acute heat illnesses in Taiwan: Case-crossover study. *JMIR Public Health and Surveillance, 10*, e57948.
