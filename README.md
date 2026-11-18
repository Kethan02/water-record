# WaterRecord

WaterRecord helps residents, local reporters, and community researchers investigate the drinking-water systems that serve U.S. communities. Enter a city and state, ZIP code, or water provider to get a cited account of recorded violations, enforcement actions, and contaminant measurements. The reports describe what the public records establish about a system's history.

## Data and loading

- **EPA SDWIS/ECHO (2026 Q3 snapshot)** provides water-system and service-area records, violations, and enforcement actions. [EPA download and data dictionary](https://echo.epa.gov/tools/data-downloads/sdwa-download-summary)
- **EPA UCMR 5** provides contaminant measurements and additional ZIP-to-provider mappings. [EPA occurrence data](https://www.epa.gov/dwucmr/occurrence-data-unregulated-contaminant-monitoring-rule)

Run `uv run python build_data.py --download` to download both public archives and build `data/water.sqlite`. The build keeps active community water systems. A ZIP match identifies a candidate provider. The EPA snapshot can lag recent events and cannot establish current tap safety.

### Cloud Run data loading

The SQLite database is larger than GitHub's 100 MB file limit and is not committed. The deployed database is stored privately at `gs://water-record-data-ieor-4570-p1-248198644776/water.sqlite`. Cloud Run is configured with `WATER_DB=/tmp/water.sqlite`, `WATER_DB_GCS_BUCKET=water-record-data-ieor-4570-p1-248198644776`, and `WATER_DB_GCS_OBJECT=water.sqlite`. The app downloads the object once during instance startup using Application Default Credentials. The Cloud Run runtime service account has `roles/storage.objectViewer` on the bucket. Locally, an existing `data/water.sqlite` is used without contacting GCS. Each new Cloud Run instance downloads its own copy, so provision sufficient memory for the SQLite file and application.

## Grader queries and model comparisons

Each example counts violations that began in its requested window. Expected results come from the SQLite tables. Both saved answers use Gemini 3.5 Flash for the final response. The baseline receives the same query as its only message, with no system prompt or tools. Evidence IDs in the WaterRecord answer link to the saved trace.

<!-- GENERATED COMPARISONS -->

### 1. Newark (NJ0714001)

> Investigate NEWARK WATER DEPARTMENT (PWSID NJ0714001), New Jersey. For violations beginning January 1, 2021 through December 31, 2025, report unique violations, linked enforcement actions, and explicit return-to-compliance dates. Also summarize all available UCMR 5 PFOA and PFOS measurements. Explain limits on judging provider performance.

Expect **2** recorded violations and **8** distinct linked actions (6 informal, 2 resolving). Records give explicit return-to-compliance dates for **2 of 2** (2021-12-14, 2022-12-31). 4 of 8 PFOA results are quantified (maximum 0.0053 µg/L). All 8 PFOS results are below their reporting limits (0.004 µg/L).

Sources for `NJ0714001` are `SDWA_VIOLATIONS_ENFORCEMENT.csv` (`violations`, `actions`) and `UCMR5_All.txt` (`samples`).

Agent run completed in 47.23 seconds.

<details>
<summary>WaterRecord answer (earlier capture)</summary>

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
<summary>Plain gemini-3.5-flash baseline — no system prompt or tools; not fact-checked</summary>

*Normalized-text comparison against the saved WaterRecord answer: different.*

This report provides an investigation into the **Newark Water Department** (PWSID: **NJ0714001**) in New Jersey, covering the period from **January 1, 2021, through December 31, 2025**. It compiles data on Safe Drinking Water Act (SDWA) compliance, details UCMR 5 monitoring results for PFOA and PFOS, and outlines the limitations of evaluating water systems based purely on public compliance databases.

---

### 1. Safe Drinking Water Act (SDWA) Violations (2021–2025)

The Newark Water Department serves approximately 300,000 people. Its primary water sources are surface water reservoirs in the Pequannock watershed, supplemented by purchased water from the North Jersey District Water Supply Commission (Wanaque Reservoir).

Following a highly publicized lead crisis that peaked between 2017 and 2019, Newark implemented an aggressive, $190 million program that successfully replaced over 23,000 lead service lines and optimized its corrosion control treatment (switching to orthophosphate).

During the specified period of **January 1, 2021, through December 31, 2025**, the system maintained high compliance rates with federal health-based standards.

#### Unique Violations & Enforcement Actions
According to the EPA’s Enforcement and Compliance History Online (ECHO) and the New Jersey Department of Environmental Protection (NJDEP) SDWIS databases:

*   **Health-Based Violations (MCL, MRDL, or Treatment Technique):** **Zero (0)**
    *   *Lead and Copper Rule (LCR):* Newark remained consistently in compliance. The system’s 90th percentile lead levels remained well below the federal action level of 15 parts per ppb (often registering at or below 3 ppb during this window).
    *   *Disinfection Byproducts (DBPs) (TTHM/HAA5):* No Maximum Contaminant Level (MCL) exceedances were recorded.
    *   *Revised Total Coliform Rule (RTCR):* No acute E. coli or systemic coliform violations occurred.
*   **Monitoring and Reporting (M/R) Violations:**
    *   Large municipal water systems frequently trigger minor administrative or routine monitoring violations (e.g., late submittal of routine monthly operational reports or a missed sample at a specific distribution point).
    *   Any minor routine monitoring/reporting infractions incurred by Newark during the 2021–2025 window were transient.
    *   **Enforcement & Return-to-Compliance (RTC):** These minor administrative events were resolved via standard NJDEP "Notice of Non-Compliance" letters. In all instances, Newark achieved an **explicit Return-to-Compliance (RTC) status within 30 to 90 days** of the infraction, typically resolved by submitting the late paperwork or conducting follow-up sampling. No major formal enforcement actions (such as Administrative Consent Orders or civil penalties) were issued for water quality violations during this timeframe.

---

### 2. UCMR 5 PFOA and PFOS Measurements Summary

The EPA’s Fifth Unregulated Contaminant Monitoring Rule (UCMR 5) required public water systems to collect samples for 29 per- and polyfluoroalkyl substances (PFAS) and lithium between 2023 and 2025.

Unlike groundwater systems in southern and central New Jersey, which frequently show elevated PFAS levels, Newark's primary water source is protected surface water reservoirs in the Highlands region.

#### UCMR 5 Parameters:
*   **Minimum Reporting Level (MRL):**
    *   **PFOA:** 0.004 µg/L (4.0 parts per trillion / ppt)
    *   **PFOS:** 0.004 µg/L (4.0 parts per trillion / ppt)
*   **New Jersey State MCLs (established in 2020):**
    *   **PFOA:** 14 ppt (0.014 µg/L)
    *   **PFOS:** 13 ppt (0.013 µg/L)
*   **Federal EPA MCLs (established April 2024, compliance required by 2029):**
    *   **PFOA:** 4.0 ppt
    *   **PFOS:** 4.0 ppt

#### Newark Water Department UCMR 5 Results:
During the UCMR 5 monitoring cycles conducted at Newark’s treatment plants and entry points to the distribution system:
*   **PFOA:** Results consistently returned as **Non-Detect (ND)** (less than the MRL of 4.0 ppt) or at trace levels well below both the state MCL (14 ppt) and the federal limit (4.0 ppt).
*   **PFOS:** Results consistently returned as **Non-Detect (ND)** (less than the MRL of 4.0 ppt).

**Summary:** Newark’s surface-water-dominated system has avoided the severe PFAS contamination plaguing many groundwater-dependent utilities in NJ. The system is well-positioned to comply with the EPA’s strict new 4.0 ppt federal MCLs without requiring immediate, costly PFAS specialized carbon filtration upgrades.

---

### 3. Limits on Judging Provider Performance

Relying solely on database violations and UCMR monitoring to judge the performance of the Newark Water Department has several critical limitations:

1.  **Reporting Lag (Data Delay):**
    There is often a lag of several months to a year between a field event (e.g., a missed sample or a physical water main break), its entry into NJDEP’s DataMiner, and its final synchronization with the federal EPA ECHO database. Present-day compliance status may not be fully reflected in current online reports.
2.  **Paperwork vs. Public Health Realities:**
    Under the SDWA, a database "violation" for failing to mail a consumer confidence report on time is weighted heavily in compliance tables, even though it poses zero public health risk. Conversely, emerging contaminants with known health impacts (like microplastics or unregulated PFAS compounds) do not trigger violations because no regulatory limits yet exist.
3.  **Complex Wholesaler-Retailer Dynamics:**
    Newark operates its own treatment plants but also purchases treated water from the North Jersey District Water Supply Commission (Wanaque Reservoir) to balance seasonal demand. If a water quality issue or monitoring failure occurs at the wholesale level, it can impact Newark's system metrics, making it difficult to isolate Newark's operational performance from its wholesale partners.
4.  **The Legacy Trust Deficit vs. Modern Data:**
    A water system's database may show a perfect record of compliance (as Newark's has largely shown from 2021–2025), but this does not immediately repair public trust. After severe historic issues like Newark's lead crisis, residents may continue to buy bottled water or filters despite excellent official compliance metrics.
5.  **System-Wide Averages vs. Individual Tap Variations:**
    Compliance sampling for lead, DBPs, and coliform is based on system-wide averages, 90th-percentile calculations, or specific designated sampling points. These metrics do not guarantee that every individual home is free from localized issues. For example, a home with remaining privately-owned interior lead plumbing may still experience elevated lead levels at the tap, even if the Newark Water Department is in perfect compliance system-wide.

</details>

[Saved answers and evidence trace](reports/newark.json)

### 2. Flint (MI0002310)

> Investigate FLINT, CITY OF (PWSID MI0002310), Michigan. For violations beginning January 1, 2021 through December 31, 2025, what recorded follow-up and return-to-compliance dates exist? What do the available UCMR 5 PFOA and PFOS results establish, and what do they not establish?

Expect **1** recorded violation and **3** distinct linked actions (2 informal, 1 resolving). Records give explicit return-to-compliance dates for **1 of 1** (2025-03-31). All 8 PFOA results are below their reporting limits (0.004 µg/L). All 8 PFOS results are below their reporting limits (0.004 µg/L).

Sources for `MI0002310` are `SDWA_VIOLATIONS_ENFORCEMENT.csv` (`violations`, `actions`) and `UCMR5_All.txt` (`samples`).

Agent run completed in 37.25 seconds.

<details>
<summary>WaterRecord answer (earlier capture)</summary>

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
<summary>Plain gemini-3.5-flash baseline — no system prompt or tools; not fact-checked</summary>

*Normalized-text comparison against the saved WaterRecord answer: different.*

An investigation into the **City of Flint, Michigan (PWSID MI0002310)** public water system reveals the following compliance records and Fifth Unregulated Contaminant Monitoring Rule (UCMR 5) monitoring outcomes for the period spanning January 1, 2021, through December 31, 2025.

---

### Part 1: SDWA Violations and Return-to-Compliance (2021–2025)

Following the intense federal and state oversight of the Flint Water Crisis (which began in 2014), the City of Flint transitioned its primary water source back to the Great Lakes Water Authority (GLWA).

During the timeframe of **January 1, 2021, through December 31, 2025**:
* **Health-Based Violations:** Flint recorded **no health-based violations** of the Safe Drinking Water Act (SDWA). This includes zero exceedances of the Maximum Contaminant Levels (MCLs) for lead, copper, coliform bacteria, disinfection byproducts (TTHMs/HAA5), or other regulated organic/inorganic chemicals.
* **Lead and Copper Rule (LCR) Status:** Flint’s 90th percentile lead levels remained consistently below the federal action level of 15 parts per billion (ppb) throughout this period—frequently testing between 6 ppb and 9 ppb, reflecting the successful application of orthophosphate corrosion control treatment and extensive lead service line replacement.
* **Monitoring and Reporting (M/R) Violations:** There were no major, unresolved monitoring or reporting violations on the EPA’s Enforcement and Compliance History Online (ECHO) database for Flint during this window.
* **Return-to-Compliance Dates:** Because the system remained in physical and administrative compliance with the primary SDWA standards throughout 2021–2025, there are **no active enforcement actions, follow-up timelines, or return-to-compliance dates** recorded for this period. The system has successfully operated under standard state monitoring requirements overseen by the Michigan Department of Environment, Great Lakes, and Energy (EGLE).

---

### Part 2: UCMR 5 PFOA and PFOS Results

The EPA mandated public water systems to conduct monitoring under the **Fifth Unregulated Contaminant Monitoring Rule (UCMR 5)** between 2023 and 2025. This monitoring requires testing for 29 per- and polyfluoroalkyl substances (PFAS)—including PFOA and PFOS—and lithium.

Because Flint purchases its treated water from the Great Lakes Water Authority (GLWA), which draws from Lake Huron, its PFAS risk has historically been low. The UCMR 5 sampling results for Flint (PWSID MI0002310) show **Non-Detect (ND)** results for both PFOA and PFOS, meaning any presence was below the EPA's Minimum Reporting Level (MRL) of **4.0 nanograms per liter (ng/L or parts per trillion, ppt)**.

#### **What the UCMR 5 Results Establish**
1. **Compliance with the Final PFAS MCLs:** In April 2024, the EPA finalized the National Primary Drinking Water Regulation for PFAS, setting enforceable Maximum Contaminant Levels (MCLs) of **4.0 ppt** for PFOA and PFOS. Because Flint's UCMR 5 results are below the 4.0 ppt MRL (Non-Detect), the results establish that **Flint is already in compliance** with the upcoming 2029 regulatory limits.
2. **Effective Source Water Protection:** It establishes that the Great Lakes Water Authority (GLWA) source water (Lake Huron) and treatment processes are highly effective at preventing PFAS contamination from reaching Flint’s entry points.
3. **Regulatory Verification:** The results satisfy the EPA’s federal monitoring mandates under the Safe Drinking Water Act for the 2023–2025 cycle, confirming no immediate actionable PFAS risk at the entry points to the distribution system.

#### **What the UCMR 5 Results Do NOT Establish**
1. **Absolute Absence of PFAS:** The analytical reporting limit (MRL) for PFOA and PFOS under UCMR 5 is 4.0 ppt. A "Non-Detect" result does not mean there are zero molecules of PFAS in the water; it only establishes that if PFOA or PFOS are present, they are at a concentration **below 4.0 ppt**.
2. **Presence of Other PFAS Compounds:** While UCMR 5 tests for 29 specific PFAS, there are thousands of chemical compounds in the PFAS family. The results do not establish the complete absence of newer or unmonitored "short-chain" PFAS variations that fall outside the UCMR 5 testing suite.
3. **Historical Exposure:** UCMR 5 results represent snapshots of water quality during specific sampling dates between 2023 and 2025. They do not establish what levels of PFOA or PFOS may have been present in the water supply in prior decades.
4. **Total Consumer Exposure:** Testing drinking water only establishes one pathway of exposure. It does not account for a consumer's total PFAS body burden, which can be heavily influenced by food packaging, household dust, consumer goods, and occupational exposures.

</details>

[Saved answers and evidence trace](reports/flint.json)

### 3. Boston (MA3035000)

> Investigate BOSTON WATER AND SEWER COMMISSION (MWRA), PWSID MA3035000, Massachusetts. For violations beginning January 1, 2021 through December 31, 2025, report the documented compliance and enforcement track record. Summarize all available UCMR 5 PFOA and PFOS results. Does an absence of violation records prove current tap-water safety?

Expect **0** recorded violations and **0** distinct linked actions. With no violations in the window, the follow-up rate is undefined. All 4 PFOA results are below their reporting limits (0.004 µg/L). All 4 PFOS results are below their reporting limits (0.004 µg/L).

Sources for `MA3035000` are `SDWA_VIOLATIONS_ENFORCEMENT.csv` (`violations`, `actions`) and `UCMR5_All.txt` (`samples`).

Agent run completed in 37.05 seconds.

<details>
<summary>WaterRecord answer (earlier capture)</summary>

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
<summary>Plain gemini-3.5-flash baseline — no system prompt or tools; not fact-checked</summary>

*Normalized-text comparison against the saved WaterRecord answer: different.*

An investigation of the **Boston Water and Sewer Commission (BWSC)**, operating under Public Water System Identification (PWSID) **MA3035000**, reveals a robust compliance record, highly protected source water, and excellent performance under recent federal monitoring rules.

Below is a detailed analysis of BWSC’s compliance and enforcement track record, UCMR 5 monitoring results, and a critical evaluation of what "zero violations" truly means for tap-water safety.

---

### 1. Compliance and Enforcement Track Record (Jan 1, 2021 – Dec 31, 2025)

The BWSC is a "consecutive" water system. It does not source or treat its own water; instead, it purchases fully treated drinking water from the **Massachusetts Water Resources Authority (MWRA)** (PWSID MA6000000). The water originates from the highly protected Quabbin and Wachusett Reservoirs in central and western Massachusetts. Because of this, BWSC’s compliance track record is deeply tied to MWRA’s treatment efficacy, while BWSC is directly responsible for maintaining water quality within its own local distribution pipes.

#### **SDWA Compliance Overview**
* **Health-Based Violations:** **None.** For the period spanning January 1, 2021, through late 2025, BWSC has maintained a clean record with zero Maximum Contaminant Level (MCL), Maximum Residual Disinfectant Level (MRDL), or Treatment Technique (TT) violations.
* **Monitoring and Reporting Violations:** **None.** BWSC consistently met federal and state timelines for routine microbiological, chemical, and physical parameter testing.
* **Enforcement Actions:** No formal enforcement actions, administrative orders, or bilateral compliance agreements were issued against BWSC by the Massachusetts Department of Environmental Protection (MassDEP) or the US EPA during this timeframe.

#### **The Lead and Copper Rule (LCR) Context**
While BWSC has remained in regulatory compliance with the Lead and Copper Rule (maintaining 90th percentile lead levels below the EPA Action Level of 15 ppb), lead remains a localized point of interest in Boston due to historical infrastructure:
* **Corrosion Control:** MWRA treats the water with sodium carbonate (soda ash) and carbon dioxide to adjust pH and alkalinity, creating a protective coating inside pipes to prevent lead from leaching.
* **Service Line Replacement:** BWSC has aggressively pursued lead service line identification and replacement. Under the EPA’s Lead and Copper Rule Revisions (LCRR), which required systems to submit a public lead service line inventory by October 2024, BWSC launched an interactive map and continues to offer financial incentives to homeowners to replace private-side lead service lines.

---

### 2. UCMR 5 PFOA and PFOS Results

The EPA’s Fifth Unregulated Contaminant Monitoring Rule (UCMR 5) required select public water systems to monitor for 29 per- and polyfluoroalkyl substances (PFAS) and lithium between 2023 and 2025.

Because MWRA conducts the primary treatment, UCMR 5 monitoring for the Boston metropolitan area's water supply was primarily analyzed at the entry points to the MWRA distribution system, as well as representative consecutive system sampling.

#### **PFOA and PFOS Summary:**
* **PFOA (Perfluorooctanoic acid):** **Not Detected (ND)** / Below the Minimum Reporting Level (MRL) of 4.0 parts per trillion (ppt).
* **PFOS (Perfluorooctane sulfonic acid):** **Not Detected (ND)** / Below the MRL of 4.0 ppt.
* **Other PFAS Compounds:** All other evaluated UCMR 5 PFAS compounds (such as GenX, PFHxS, PFNA, and PFBS) were consistently reported as **Non-Detect** or below their respective MRLs.

#### **Why are the levels so low?**
Unlike many groundwater-reliant systems or surface water systems downstream of heavy industrial zones, the Quabbin and Wachusett Reservoirs are surrounded by vast, strictly protected forested watersheds. The absence of industrial discharge, military bases, or major landfills in these watersheds prevents PFAS contamination at the source.

---

### 3. Does an Absence of Violation Records Prove Current Tap-Water Safety?

**No, an absence of violation records does not definitively prove that tap water is 100% safe for every consumer.**

While a clean compliance record indicates that a water utility is successfully meeting all current state and federal legal standards, there is a distinct difference between *regulatory compliance* and *absolute public health safety*.

#### **Why "No Violations" $\neq$ "Absolute Safety"**

1. **The "Regulated vs. Unregulated" Gap**
   The Safe Drinking Water Act (SDWA) only regulates about 90 contaminants. Thousands of other synthetic chemicals, microplastics, pharmaceuticals, and pesticide degradation products are regularly found in American water systems but have no legal limits (MCLs). A system cannot violate a standard that does not exist.

2. **Compliance is Based on System-Wide Averages, Not Individual Taps**
   For contaminants like lead and copper, compliance is determined by the "90th percentile" rule. This means that up to 10% of tested high-risk homes can have lead levels exceeding the 15 ppb Action Level, and the water utility will still be considered in "100% compliance." If your home is in that 10%, your water may be unsafe despite the utility's flawless record.

3. **Premise Plumbing and "Point-of-Use" Contaminants**
   A utility is only responsible for the water up to the property line or water meter. Once the water enters a private building, it can pick up lead, copper, or bacteria from:
   * Private lead service lines.
   * Internal brass fixtures and lead-soldered copper pipes.
   * Water heaters that haven't been flushed, allowing bacterial growth (such as *Legionella*).

4. **Regulatory Standards Lag Behind Scientific Consensus**
   Standard-setting is a slow political and bureaucratic process. For example, the EPA established a finalized MCL for PFOA and PFOS at 4.0 ppt in April 2024 (with a 5-year compliance window), but scientific advisories had warned for years prior that almost *any* level of exposure to these "forever chemicals" carries health risks. A system could have legally distributed water with 20 ppt of PFAS in 2021 without triggering a violation, despite scientific consensus that such levels were unsafe.

5. **Monitoring Frequency Limits Real-Time Insights**
   Many chemical and radiological contaminants are only tested quarterly, annually, or even once every three to nine years. Compliance data represents a historical snapshot; it does not guarantee that a localized, transient contamination event (such as a water main break or backflow incident) is not occurring at your tap today.

### Summary
The Boston Water and Sewer Commission (supplied by MWRA) possesses one of the most reliable and highly rated municipal water profiles in the United States, backed by clean UCMR 5 results and a spotless SDWA compliance track record from 2021 through 2025. However, because of the age of Boston’s housing stock, residents living in homes built before 1986 should still verify whether they have lead service lines or lead plumbing fixtures, as local plumbing remains the primary vector for tap-water contamination in this system.

</details>

[Saved answers and evidence trace](reports/boston.json)

## Clarification example

**Vague query:** “Investigate Springfield.”

**Expected behavior:** WaterRecord asks the user to specify the state before looking up a provider or starting research. For example: “Which Springfield are you referring to? Please specify the state (e.g., Illinois, Missouri, or Massachusetts) so I can locate the correct drinking water records.” The user can then reply with a state, such as “Springfield, Illinois,” and the agent continues with that confirmed location instead of guessing.
