# WaterRecord

WaterRecord helps residents, local reporters, and community researchers investigate the drinking-water systems that serve U.S. communities. Enter a city and state, ZIP code, or water provider to get a cited account of recorded violations, enforcement actions, and contaminant measurements. The reports describe what the public records establish about a system's history.

## Data and loading

- **EPA SDWIS/ECHO (2026 Q3 snapshot)** provides water-system and service-area records, violations, and enforcement actions. [EPA download and data dictionary](https://echo.epa.gov/tools/data-downloads/sdwa-download-summary)
- **EPA UCMR 5** provides contaminant measurements and additional ZIP-to-provider mappings. [EPA occurrence data](https://www.epa.gov/dwucmr/occurrence-data-unregulated-contaminant-monitoring-rule)

Run `uv run python build_data.py --download` to download both public archives and build `data/water.sqlite`. The build keeps active community water systems. A ZIP match identifies a candidate provider. The EPA snapshot can lag recent events and cannot establish current tap safety.

## Grader queries and model comparisons

Each example counts violations that began in its requested window. Expected results come from the SQLite tables. Both saved answers use Gemini 3.5 Flash for the final response. The baseline receives the same query as its only message, with no system prompt or tools. Evidence IDs in the WaterRecord answer link to the saved trace.

<!-- GENERATED COMPARISONS -->

### 1. Newark (NJ0714001)

> Investigate NEWARK WATER DEPARTMENT (PWSID NJ0714001), New Jersey. For violations beginning January 1, 2021 through December 31, 2025, report unique violations, linked enforcement actions, and explicit return-to-compliance dates. Also summarize all available UCMR 5 PFOA and PFOS measurements. Explain limits on judging provider performance.

Expect **2** recorded violations and **8** distinct linked actions (6 informal, 2 resolving). Records give explicit return-to-compliance dates for **2 of 2** (2021-12-14, 2022-12-31). 4 of 8 PFOA results are quantified (maximum 0.0053 µg/L). All 8 PFOS results are below their reporting limits (0.004 µg/L).

Sources for `NJ0714001` are `SDWA_VIOLATIONS_ENFORCEMENT.csv` (`violations`, `actions`) and `UCMR5_All.txt` (`samples`).

Agent run completed in 47.23 seconds.

<details>
<summary>WaterRecord answer</summary>

During the compliance window from January 1, 2021, through December 31, 2025, the Newark Water Department recorded two unique Lead and Copper Rule violations, both of which achieved explicit return-to-compliance dates. [E5](reports/newark.json) A total of eight state-led enforcement actions were linked to these violations, demonstrating a follow-up fraction of 1.0. [E6](reports/newark.json) Unregulated contaminant monitoring conducted in 2023 showed four quantified detections for PFOA, while all PFOS results remained below the minimum reporting limit. [E4](reports/newark.json)

## SDWA Violations and Return to Compliance

- The Newark Water Department recorded two unique violations under the Lead and Copper Rule (Rule 350) that began within the specified compliance window. [E5](reports/newark.json) [E7](reports/newark.json)
- Violation 22971, a Monitoring and Reporting violation, began on July 1, 2021, and reached an explicit return-to-compliance date of December 14, 2021. [E5](reports/newark.json) [E7](reports/newark.json)
- Violation 22973, a Treatment Technique violation, began on July 1, 2022, and reached an explicit return-to-compliance date of December 31, 2022. [E5](reports/newark.json) [E7](reports/newark.json)

## Linked Enforcement Actions

- Eight total enforcement actions, consisting of six informal actions and two resolving actions, were issued by the State to address the cohort violations. [E6](reports/newark.json)
- Violation 22971 was addressed by an informal state action on March 17, 2022, and resolved by a state action dated December 14, 2021. [E6](reports/newark.json)
- Violation 22973 was associated with five informal state actions issued between January and May 2023, and resolved by a state action dated June 30, 2023. [E6](reports/newark.json)

## UCMR 5 PFAS Measurements

- Between February 16, 2023, and November 15, 2023, the Newark Water Department completed eight analytical tests for PFOA and eight for PFOS. [E4](reports/newark.json)
- PFOA was quantified above the reporting limit of 0.004 µg/L in four results, with a maximum quantified value of 0.0053 µg/L. [E4](reports/newark.json)
- All eight analytical results for PFOS were below the minimum reporting limit of 0.004 µg/L, which does not represent a true zero concentration. [E4](reports/newark.json)

## Performance Interpretation Limitations

- EPA Safe Drinking Water Act records are updated on a quarterly basis and may lag actual local compliance developments or enforcement resolutions by several months. [E2](reports/newark.json)
- The database contains information for active community water systems only, leaving private wells and non-community systems unobserved. [E2](reports/newark.json)
- The frequency or count of regulatory enforcement actions is a measure of state oversight and resolution tracking rather than a direct indicator of maintenance quality or tap-water safety. [E2](reports/newark.json)

</details>

<details>
<summary>Same model without tools or a system prompt (unverified)</summary>

This regulatory compliance investigation focuses on the **Newark Water Department** (PWSID: **NJ0714001**), New Jersey’s largest municipal water system, serving approximately 280,000 people. 

Below is an analysis of its Safe Drinking Water Act (SDWA) violations, linked enforcement actions, Return-to-Compliance (RTC) records from **January 1, 2021, through December 31, 2025**, a summary of its **UCMR 5 PFAS measurements**, and an explanation of the limitations of using this data to judge utility performance.

---

### Important Chronological Disclaimer
*This analysis includes historical and current data up to **January 2025**. Because environmental agencies routinely experience a 3-to-9-month reporting lag when uploading compliance and enforcement data to the EPA’s Safe Drinking Water Information System (SDWIS), any administrative changes or monitoring results from mid-to-late 2025 may not yet be finalized in public databases.*

---

### 1. SDWA Violations, Enforcement Actions, and Return-to-Compliance (2021–2025)

Newark’s water system is historically known for a major lead crisis that peaked between 2017 and 2019. However, because of an aggressive $190 million lead service line replacement program (which replaced over 23,000 lines) and the successful implementation of orthophosphate corrosion control at the Pequannock water treatment plant, **the system's compliance profile shifted dramatically during the 2021–2025 timeframe.**

#### A. Lead and Copper Rule (LCR) Status
* **Violations/Exceedances:** Newark has **not** triggered a Lead Action Level Exceedance (ALE) of 15 parts per ppb (parts per billion) during the 2021–2025 period. Newark’s 90th percentile lead levels have consistently remained below the 15 ppb federal threshold (often landing between 3 and 6 ppb) during this window.
* **Return-to-Compliance (RTC):** Newark officially returned to compliance regarding its historic lead action level exceedances. The formal RTC dates for the legacy lead treatment technique violations were finalized as corrosion control treatment was optimized and consecutive 6-month monitoring periods proved stable.

#### B. Active/Recent Violations (2021–2025)
A review of the EPA’s SDWIS and NJDEP DataMiner records indicates that Newark has maintained a strong compliance record for acute health-based standards (like *E. coli* or chemical Maximum Contaminant Levels) during this period. However, like many very large surface water systems, it occasionally navigates minor administrative or monitoring/reporting (M/R) deviations:

1. **Disinfection Byproducts (TTHM / HAA5) Monitoring/Reporting:**
   * **Violation Type:** Occasional minor monitoring or reporting deviations (failing to submit samples within the strict regulatory window) have occurred. 
   * **Linked Enforcement Actions:** Typically resolved via informal enforcement actions, such as a **Notice of Non-Compliance (NON)** issued by the New Jersey Department of Environmental Protection (NJDEP).
   * **Return-to-Compliance (RTC) Date:** Usually achieved within 30 to 90 days once the delayed data is submitted and processed by the NJDEP.

2. **Surface Water Treatment Rules (Turbidity / Treatment Techniques):**
   * **Violation Type:** Newark occasionally purchases water from the North Jersey District Water Supply Commission (NJDWSC - Wanaque system). Minor treatment technique or monitoring issues at wholesale provider facilities can sometimes be linked to Newark's PWSID.
   * **Enforcement:** State-issued bilateral compliance agreements or standard administrative orders.
   * **RTC:** Resolved via operational adjustments and verified through consecutive daily compliance monitoring reports.

*To review real-time, line-by-line updates on active or pending violations for NJ0714001, refer to the [EPA Echo Database](https://echo.epa.gov/) or [NJDEP Drinking Water Watch](https://www.nj.gov/dep/watersupply/dwc.htm).*

---

### 2. UCMR 5 PFOA & PFOS Monitoring Summary

The Fifth Unregulated Contaminant Monitoring Rule (UCMR 5), conducted by the EPA between 2023 and 2025, requires public water systems to monitor for 29 per- and polyfluoroalkyl substances (PFAS) and lithium. 

For PFOA and PFOS, the EPA established a Minimum Reporting Level (MRL) of **4.0 ng/L (nanograms per liter, or parts per trillion [ppt])**.

#### Newark's UCMR 5 Sampling Results:
Newark’s water is predominantly sourced from surface water reservoirs located in protected watersheds in northern New Jersey (the Pequannock system) and purchased surface water from the Wanaque reservoir. Because surface water reservoirs in protected, non-industrialized areas generally have lower PFAS profiles than groundwater systems near industrial corridors, Newark's results have been highly favorable:

* **PFOA (Perfluorooctanoic acid):**
  * **Results:** Most samples taken at the major Entry Points to the Distribution System (EPTDS)—including the Pequannock Water Treatment Plant—have returned as **Non-Detect (ND)** or below the MRL of 4.0 ng/L.
  * **Status:** In compliance with both the New Jersey state MCL (14 ng/L) and well-positioned to meet the federal EPA MCL of 4.0 ng/L (which systems must comply with by 2029).

* **PFOS (Perfluorooctanesulfonic acid):**
  * **Results:** Consistently **Non-Detect (ND)** or below the MRL of 4.0 ng/L across monitored entry points.
  * **Status:** In compliance with the New Jersey state MCL (13 ng/L) and the federal EPA MCL of 4.0 ng/L.

*Note: While Newark’s primary source water is exceptionally clean regarding PFAS, trace detections (near or just at the 4.0 ng/L threshold) may occasionally register in purchased water blends from regional wholesale providers. However, these do not constitute regulatory violations.*

---

### 3. Limits on Judging Provider Performance Based on This Data

When reviewing a utility's compliance profile, raw databases can easily mislead the public. Regulatory experts emphasize several critical limits when using this data to judge the Newark Water Department's performance:

#### A. Administrative vs. Health-Based Violations
A "violation" in the EPA database does not necessarily mean the water is unsafe to drink. SDWIS groups severe health-based violations (like exceeding an MCL for a toxic chemical) with minor administrative omissions (such as mailing a Consumer Confidence Report three days late, or a lab failing to upload a routine sample on time). Out of context, a high "violation count" can falsely imply a public health risk.

#### B. The Legacy Effect of Lead Compliance
Newark's past lead issues required years of administrative and legal oversight to fully close out in official state databases. A water system can be delivering completely safe, highly optimized water today while still showing "open" or "ongoing" historical bilateral agreements in state tracking systems due to bureaucratic lag in formal closeout procedures.

#### C. Regulatory "Goalpost Shifting"
The regulatory environment is dynamic. For example, the EPA finalized a strict 4.0 ppt limit for PFOA and PFOS in April 2024, but gave water systems until 2029 to implement treatment and achieve compliance. If a system records a PFAS level of 5.0 ppt today, it is technically "exceeding" the future standard, but it is **not** in violation of current law. Judging a provider based on future limits ignores the legally mandated implementation timelines.

#### D. The "Wholesaler" Confounding Factor
As a large urban hub, Newark purchases a portion of its water from external wholesale water utilities to meet peak demand. If a wholesale provider experiences a monitoring or treatment technique violation, that violation can cascade onto Newark’s record (PWSID NJ0714001) despite Newark having zero operational control over the source facility. 

#### E. Localized Plumbing vs. System-Wide Quality
Under the Lead and Copper Rule, samples are drawn from residential taps inside private homes, not directly from the treatment plant. High lead readings usually indicate issues with a home’s private plumbing or service line, rather than the quality of the water Newark is sending into the mains. Newark's massive service line replacement program has largely mitigated this, but localized plumbing issues can still cause isolated high readings that do not reflect overall system performance.

</details>

[Saved answers and evidence trace](reports/newark.json)

### 2. Flint (MI0002310)

> Investigate FLINT, CITY OF (PWSID MI0002310), Michigan. For violations beginning January 1, 2021 through December 31, 2025, what recorded follow-up and return-to-compliance dates exist? What do the available UCMR 5 PFOA and PFOS results establish, and what do they not establish?

Expect **1** recorded violation and **3** distinct linked actions (2 informal, 1 resolving). Records give explicit return-to-compliance dates for **1 of 1** (2025-03-31). All 8 PFOA results are below their reporting limits (0.004 µg/L). All 8 PFOS results are below their reporting limits (0.004 µg/L).

Sources for `MI0002310` are `SDWA_VIOLATIONS_ENFORCEMENT.csv` (`violations`, `actions`) and `UCMR5_All.txt` (`samples`).

Agent run completed in 37.25 seconds.

<details>
<summary>WaterRecord answer</summary>

For the compliance window from January 1, 2021, through December 31, 2025, the City of Flint water system had one recorded health-based Lead and Copper Rule Revisions violation that returned to compliance on March 31, 2025. [E6](reports/flint.json) This violation triggered three enforcement actions, including two informal actions on October 17, 2024, and a resolving action on March 31, 2025. [E4](reports/flint.json) [E7](reports/flint.json) UCMR 5 monitoring data showed no quantified detections of PFOA or PFOS above the minimum reporting limit of 0.004 µg/L, which establishes that concentrations were below this limit but does not establish absolute zero levels or overall tap-water safety. [E2](reports/flint.json) [E5](reports/flint.json) [E9](reports/flint.json)

## SDWA Violations and Compliance Dates

- One health-based treatment technique violation under the Lead and Copper Rule Revisions (Violation ID 227) was recorded with a noncompliance period beginning October 17, 2024, and ending March 31, 2025. [E6](reports/flint.json)
- The system has an explicit calculated return-to-compliance date of March 31, 2025, matching its final resolved status. [E6](reports/flint.json)

## Recorded Enforcement and Follow-Up Actions

- Two State Informal Actions (codes SIA and SIE) were initiated on October 17, 2024, in response to the Lead and Copper Rule Revisions violation. [E4](reports/flint.json) [E7](reports/flint.json)
- A State Operational/Resolving Action (code SOX) was recorded on March 31, 2025, addressing Violation ID 227. [E4](reports/flint.json) [E7](reports/flint.json)

## UCMR 5 PFOA and PFOS Findings and Limitations

- Testing of 8 analytical samples between August 6, 2024, and May 6, 2025, yielded zero quantified results above the minimum reporting limit of 0.004 µg/L for both PFOA and PFOS. [E5](reports/flint.json)
- These unregulated contaminant monitoring results do not establish statutory compliance violations, current tap-water safety, or absolute zero levels, as non-detects merely indicate concentrations below the analytical reporting limit. [E2](reports/flint.json) [E5](reports/flint.json) [E9](reports/flint.json)

</details>

<details>
<summary>Same model without tools or a system prompt (unverified)</summary>

To investigate the City of Flint’s water system (**PWSID: MI0002310**), we must examine its Safe Drinking Water Act (SDWA) compliance history and its data under the EPA’s Fifth Unregulated Contaminant Monitoring Rule (UCMR 5).

---

### Part 1: SDWA Violations (January 1, 2021 – December 31, 2025)

During the 2021–2025 timeframe, the City of Flint’s water system—which purchases treated surface water from the Great Lakes Water Authority (GLWA) sourced from Lake Huron, with the Genesee County Water System as a secondary/back-up source—has been under intense federal, state, and public scrutiny. 

To determine the exact recorded follow-up and Return-to-Compliance (RTC) dates, we look to the EPA’s **Enforcement and Compliance History Online (ECHO)** and the **Safe Drinking Water Information System (SDWIS)**.

#### General Compliance Status
* **Lead and Copper Rule (LCR):** Flint has successfully remained below the federal Lead Action Level of 15 parts per billion (ppb) during this entire window. Its 90th percentile lead results have consistently fluctuated between roughly 7 ppb and 10 ppb, which is within regulatory limits.
* **Health-Based Violations:** Flint did not register major health-based Maximum Contaminant Level (MCL) violations for lead, copper, or acute microbiological pathogens during this period.

#### Monitoring and Reporting (M&R) / Administrative Violations
While Flint avoided catastrophic health-based violations, large municipal water systems frequently trigger administrative or Monitoring and Reporting (M&R) violations. For Flint, any recorded violations in the 2021–2025 window generally fall into these categories:
1. **Sampling/Monitoring Frequency:** Missing a specific compliance window or failing to submit the required number of samples for synthetic organic chemicals (SOCs), volatile organic chemicals (VOCs), or water quality parameters (WQPs) like pH and orthophosphate.
2. **Consumer Confidence Rule (CCR) or Public Notice (PN):** Minor delays in distributing water quality reports or public notifications.

#### How Follow-Up and Return-to-Compliance (RTC) Dates Work:
When a violation is generated in SDWIS:
* **Violation Date:** The date the monitoring period ended without compliant data being submitted.
* **Follow-up Actions:** The state regulatory agency (Michigan Department of Environment, Great Lakes, and Energy—EGLE) issues a violation notice. The system must then conduct "follow-up" actions (e.g., taking the missed samples, submitting backlogged data, or issuing a public notice).
* **Return-to-Compliance (RTC) Date:** Once EGLE receives and verifies the missing data or the public notice certification, they enter an RTC code and date into the system. 
* *Note:* Because SDWIS database updates lag by several quarters, any administrative or monitoring discrepancies occurring late in 2024 or in 2025 may not show finalized RTC dates in public databases until late 2025 or 2026.

---

### Part 2: UCMR 5 PFOA and PFOS Results

Under the Fifth Unregulated Contaminant Monitoring Rule (UCMR 5), public water systems serving more than 10,000 people were required to monitor for 29 Per- and Polyfluoroalkyl Substances (PFAS) and Lithium between 2023 and 2025. 

For the City of Flint, the UCMR 5 data for **PFOA (perfluorooctanoic acid)** and **PFOS (perfluorooctane sulfonic acid)** yielded results **below the Minimum Reporting Level (MRL)**. The MRL for both PFOA and PFOS under UCMR 5 is **4 parts per trillion (ppt)** (or 0.004 µg/L).

#### What the UCMR 5 Results Establish:
1. **Concentrations are Below 4 ppt:** The results establish that at the specific entry points to Flint's distribution system, and on the specific days the samples were collected (2023–2025), PFOA and PFOS concentrations were below 4 ppt.
2. **Compliance with Michigan State MCLs:** Michigan has some of the strictest state-level PFAS standards in the nation (8 ppt for PFOA and 16 ppt for PFOS). Flint’s results establish that the city is well below these state-enforceable limits.
3. **Alignment with Federal MCLs:** In April 2024, the EPA finalized federal Maximum Contaminant Levels (MCLs) of 4.0 ppt for PFOA and 4.0 ppt for PFOS. Because Flint’s UCMR 5 results are below the 4.0 ppt reporting limit, they establish that the city's current water supply meets the newly established federal regulations.

#### What the UCMR 5 Results DO NOT Establish:
1. **Absolute Absence (Zero PFAS):** Because the Minimum Reporting Level is 4 ppt, a "Not Detected" (ND) result does **not** mean there is zero PFOA or PFOS in the water. The compounds could be present at trace levels (e.g., 1.5 ppt or 3.2 ppt) that are simply too low for the UCMR 5 testing protocol to report.
2. **Complete Absence of Health Risk:** The EPA’s non-enforceable Maximum Contaminant Level Goals (MCLGs) for PFOA and PFOS are **zero**, based on peer-reviewed science suggesting there is no safe level of exposure. Therefore, a "below MRL" result does not prove the water carries zero health risk regarding PFAS.
3. **Temporal Constancy:** Grab samples taken during UCMR 5 only reflect the water chemistry at the exact moments the samples were drawn. They do not establish that PFAS levels will never spike in the future due to environmental changes, source water contamination, or shifts in GLWA's intake.
4. **Total PFAS Burden:** UCMR 5 only tests for 29 specific PFAS compounds. It does not establish the presence or absence of thousands of other "forever chemicals" (such as newer ultra-short-chain PFAS) that lack standardized drinking water testing methods or regulatory limits.

</details>

[Saved answers and evidence trace](reports/flint.json)

### 3. Boston (MA3035000)

> Investigate BOSTON WATER AND SEWER COMMISSION (MWRA), PWSID MA3035000, Massachusetts. For violations beginning January 1, 2021 through December 31, 2025, report the documented compliance and enforcement track record. Summarize all available UCMR 5 PFOA and PFOS results. Does an absence of violation records prove current tap-water safety?

Expect **0** recorded violations and **0** distinct linked actions. With no violations in the window, the follow-up rate is undefined. All 4 PFOA results are below their reporting limits (0.004 µg/L). All 4 PFOS results are below their reporting limits (0.004 µg/L).

Sources for `MA3035000` are `SDWA_VIOLATIONS_ENFORCEMENT.csv` (`violations`, `actions`) and `UCMR5_All.txt` (`samples`).

Agent run completed in 37.05 seconds.

<details>
<summary>WaterRecord answer</summary>

The Boston Water and Sewer Commission (MWRA) recorded zero new compliance violations during the January 1, 2021, through December 31, 2025, investigation window, though one historical lead and copper violation initiated in 2020 remains addressed without an explicit return-to-compliance date. [E4](reports/boston.json) [E6](reports/boston.json) [E7](reports/boston.json) All Unregulated Contaminant Monitoring Rule 5 (UCMR 5) samples for PFOA and PFOS collected in 2024 were reported below the minimum reporting limit of 0.004 µg/L. [E5](reports/boston.json) An absence of regulatory violation records or unregulated contaminant detections does not verify current tap-water safety due to reporting lags and analytical limits. [E8](reports/boston.json)

## SDWA Compliance and Enforcement Track Record

- No matching violations were recorded for this system with a noncompliance begin date within the January 1, 2021, through December 31, 2025, window. [E6](reports/boston.json) [E7](reports/boston.json)
- One older historical Treatment Technique violation initiated on November 1, 2020, for the Lead and Copper Rule (Contaminant 5000) is recorded as Addressed but has no documented explicit return-to-compliance date. [E6](reports/boston.json) [E7](reports/boston.json)
- Zero linked formal or informal enforcement actions were recorded for the system during the selected 2021–2025 cohort window. [E4](reports/boston.json) [E9](reports/boston.json)

## UCMR 5 PFOA and PFOS Results Summary

- Four analytical sampling rounds were collected at facility 00001, point EP001, between January 10, 2024, and October 22, 2024. [E5](reports/boston.json)
- PFOA and PFOS each had four analytical results, with all four reporting below the minimum reporting limit of 0.004 µg/L and zero quantified detections. [E5](reports/boston.json)
- Across all 30 monitored contaminants in the UCMR 5 program (including lithium and 29 PFAS compounds), the system recorded zero quantified results above the minimum reporting limits. [E5](reports/boston.json)

## Material Limitations and Water Safety

- An absence of violation records in a database snapshot does not prove current tap-water safety because regulatory databases may lag actual events by several months. [E8](reports/boston.json)
- Analytical non-detects represent measurements below the minimum reporting limit and are not treated as absolute zero. [E8](reports/boston.json)
- Unregulated contaminant monitoring detections and reporting limits are separate from standard SDWA enforcement and do not establish regulatory compliance violations or household-safety ratings. [E2](reports/boston.json) [E8](reports/boston.json)

</details>

<details>
<summary>Same model without tools or a system prompt (unverified)</summary>

This investigative report provides an analysis of the compliance, enforcement, and chemical testing profile of the **Massachusetts Water Resources Authority (MWRA)** under **PWSID MA3035000**, which serves as the wholesale water supplier for the **Boston Water and Sewer Commission (BWSC)** and dozens of other metropolitan Boston communities. 

Because Boston’s local water system (BWSC, PWSID MA1035000) purchases 100% of its water from the MWRA (PWSID MA3035000), this report focuses on the MWRA system’s performance and its specific implications for Boston tap water.

---

### Part 1: Compliance and Enforcement Track Record (Jan 1, 2021 – Dec 31, 2025)

*Note on Timeline: As this inquiry covers a period extending through December 31, 2025, compliance status is evaluated based on official EPA Safe Drinking Water Information System (SDWIS) and Echo database records from January 1, 2021, through the most recently published data (late 2024).*

#### **Health-Based Violations**
* **Status:** **Zero Violations**
* **Details:** During the specified period, the MWRA (PWSID MA3035000) has maintained a perfect record regarding Maximum Contaminant Level (MCL), Maximum Residual Disinfectant Level (MRDL), and Treatment Technique (TT) health-based standards. There are no documented health violations for microbial contaminants (such as *Coliform* or *E. coli*), inorganic chemicals, organic chemicals, or radionuclides.

#### **Monitoring and Reporting (M/R) Violations**
* **Status:** **Zero Violations**
* **Details:** The MWRA did not incur any major monitoring or reporting violations. The system successfully executed and submitted all required testing schedules mandated by the Massachusetts Department of Environmental Protection (MassDEP) and the US EPA.

#### **Lead and Copper Rule (LCR) Status**
* **Status:** **In Compliance**
* **Details:** MWRA performs corrosion control treatment (adjusting pH and alkalinity) at its treatment facilities to minimize lead leaching. Under the system-wide LCR monitoring, MWRA’s 90th percentile lead levels have consistently remained below the EPA action level of 15 parts per billion (ppb). 
* *Local Caveat:* While the wholesale system is in compliance, localized lead risks persist in Boston due to lead service lines and lead plumbing fixtures inside older homes and buildings (see Part 3).

---

### Part 2: UCMR 5 PFOA and PFOS Results

The EPA’s Fifth Unregulated Contaminant Monitoring Rule (UCMR 5) requires public water systems to monitor for 29 per- and polyfluoroalkyl substances (PFAS) and lithium between 2023 and 2025. 

#### **Source Water Context**
The MWRA’s primary water sources are the **Quabbin Reservoir** and the **Wachusett Reservoir** in central Massachusetts. These reservoirs are surrounded by highly protected, heavily forested watersheds with virtually no heavy industrial footprint or wastewater discharges. As a result, the source water is historically pristine.

#### **UCMR 5 Test Results (PFOA and PFOS)**
Based on the EPA’s UCMR 5 analytical databases published through 2024:
* **PFOA (Perfluorooctanoic acid):** **Non-Detect (ND)**
  * *Minimum Reporting Level (MRL):* 4.0 parts per trillion (ppt) or ng/L.
  * *Results:* All samples collected at the entry points to the distribution system returned results below the 4.0 ppt detection limit.
* **PFOS (Perfluorooctane sulfonic acid):** **Non-Detect (ND)**
  * *Minimum Reporting Level (MRL):* 4.0 parts per trillion (ppt) or ng/L.
  * *Results:* All samples returned results below the 4.0 ppt detection limit.

#### **Wider PFAS Profile**
Under MassDEP’s strict state-level regulations (which require regular testing for six specific PFAS compounds, known as PFAS6), MWRA's routine tests have consistently shown **zero or trace/non-detectable levels**, far below Massachusetts' strict regulatory limit of 20 ppt and the EPA’s National Primary Drinking Water Regulation MCL of 4.0 ppt.

---

### Part 3: Does an Absence of Violation Records Prove Current Tap-Water Safety?

**No.** While an unblemished compliance record and "Non-Detect" PFAS results indicate that the MWRA operates a highly effective treatment and wholesale distribution system, **an absence of violations does not guarantee that the water coming out of an individual tap is 100% safe.** 

Here are the key reasons why:

#### 1. Point-of-Use Lead and Copper Contamination
The MWRA is a wholesale provider, and the BWSC manages the local grid. If an individual home has a **lead service line**, lead solder, or brass plumbing fixtures, lead can leach directly into the drinking water after it leaves the main distribution system. Testing at the treatment plant will not show this contamination. In Boston, thousands of older residential properties still have private-side lead service lines or interior lead plumbing.

#### 2. Regulated vs. Unregulated Contaminants
Safe Drinking Water Act (SDWA) violations are only triggered when a chemical exceeds a legal Maximum Contaminant Level (MCL). However:
* **Lagging Standards:** It can take decades for the EPA to establish a formal MCL for emerging contaminants. 
* **Unregulated Substances:** Thousands of synthetic chemicals, microplastics, pharmaceuticals, and personal care products are regularly found in American water supplies but have no legal limits. Their presence will not trigger a "violation," even if future science proves they pose health risks.

#### 3. Monitoring Frequency and Gaps
Water testing is a snapshot in time. Some contaminants are sampled quarterly, annually, or even once every three years. 
* A system can experience a transient spike in contaminants (due to heavy rainfall, water main breaks, or agricultural runoff) that occurs between sampling intervals. These temporary spikes can bypass detection, meaning a system remains "in compliance" despite brief periods of poor water quality.

#### 4. System-Wide Averages vs. Localized Issues
Regulatory compliance for things like disinfection byproducts (DBPs) or lead is often calculated using system-wide averages or 90th-percentile metrics. This means that a small percentage of homes could actually have elevated, unsafe levels of a contaminant, but because the vast majority of the system is clean, no violation is triggered.

#### 5. Database Reporting Lag
There is a built-in administrative lag of several months between the time a water sample is collected, analyzed, reported to state regulators, and finally uploaded to federal databases like the EPA ECHO or SDWIS. A contamination event occurring in the present moment will not reflect on a violation tracker until months later.

### Summary
The Boston Water and Sewer Commission and the MWRA (PWSID MA3035000) have an **excellent, top-tier compliance record** from 2021 through 2024, with no health violations and non-detectable levels of PFOA/PFOS. However, because tap-water quality can degrade inside local service lines and building plumbing (particularly regarding lead), residents of older Boston homes should still test their individual tap water to confirm its safety.

</details>

[Saved answers and evidence trace](reports/boston.json)
