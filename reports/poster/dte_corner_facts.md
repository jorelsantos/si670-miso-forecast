# DTE corner: fact sheet (public rate sheets only)

- Scope: DTE Electric residential service (includes Ann Arbor). All numbers come from public DTE and MPSC documents. No customer bill was used.
- Sources re-checked Sun Dec 6, 2026: every URL below returned HTTP 200. DTE pricing page still shows 24.13 / 18.44 / 20.05 cents. Rate book last-modified Oct 23, 2026 (unchanged). Case U-22046 still Open.
- Re-check the pricing page before the print order (DTE can change surcharges monthly).

## Facts

1. Default plan for a smart-meter renter: Time of Day 3 p.m. to 7 p.m., tariff D1.11. DTE labels it "Our standard base rate favored by most." Source: DTE Residential Pricing Options page, https://www.dteenergy.com/us/en/residential/service-request/pricing/rate-options/residential-pricing-options.html
2. D1.11 peak window: Monday to Friday, 3:00 to 7:00 p.m. All other hours, including weekends, are off-peak. The D1.11 sheet states no holiday exception. Source: DTE Electric Rate Book, M.P.S.C. No. 1 (Oct 23, 2026), https://www.dteenergy.com/content/dam/dteenergy/deg/website/common/service-and-price/rate-cards/DTEElectricRateBook.pdf
3. Summer base rate (Jun 1 to Sep 30): peak 24.13 cents per kWh, off-peak 18.44 cents per kWh. Effective for service on and after Mar 5, 2026. Source: DTE pricing page, https://www.dteenergy.com/us/en/residential/service-request/pricing/rate-options/residential-pricing-options.html ; DTE Residential Electric Rate Card, https://www.dteenergy.com/content/dam/dteenergy/deg/website/residential/Service-Request/pricing/residential-pricing-options/ResidentialElectricRateCard.pdf
4. Non-summer base rate (Oct 1 to May 31): peak 20.05 cents per kWh, off-peak 18.44 cents per kWh. Source: DTE pricing page, https://www.dteenergy.com/us/en/residential/service-request/pricing/rate-options/residential-pricing-options.html
5. What the base rate holds: power supply capacity + non-capacity (these change by hour) + distribution 9.726 cents per kWh (same at all hours). Summer peak 5.360 + 9.047 + 9.726 = 24.133 cents. Source: DTE Rate Book, https://www.dteenergy.com/content/dam/dteenergy/deg/website/common/service-and-price/rate-cards/DTEElectricRateBook.pdf
6. Fixed monthly charges on a typical D1.11 meter: $8.50 service charge, plus $1.50 LIEAF factor (from the September 2026 billing month). The $8.50 RIA credit is for income-eligible customers only. Source: DTE Rate Book, https://www.dteenergy.com/content/dam/dteenergy/deg/website/common/service-and-price/rate-cards/DTEElectricRateBook.pdf
7. Not in the base rate: PSCR 1.877 cents per kWh (Mar to Dec 2026, per the Oct 2026 rate book) and other volumetric surcharges, total add-on 3.104 cents per kWh, same at all hours on D1.11. Michigan sales tax 4% applies to all charges except LIEAF. Sources: DTE Rate Book, https://www.dteenergy.com/content/dam/dteenergy/deg/website/common/service-and-price/rate-cards/DTEElectricRateBook.pdf ; DTE Explanation of Current Charges, https://www.dteenergy.com/content/dam/dteenergy/deg/website/common/billing-and-payment/billing/understanding-your-bill/ExplanationCharges.pdf
8. Worked example, ASSUMPTION 3 kWh per dryer load, summer weekday on D1.11: base rates only, 5 p.m. = 72.4 cents, 10 p.m. = 55.3 cents, difference 17.1 cents. With surcharges and 4% tax: about $0.85 vs $0.67. Monthly fees not included. Source: arithmetic on facts 3, 5, 7 (rates from https://www.dteenergy.com/us/en/residential/service-request/pricing/rate-options/residential-pricing-options.html and https://www.dteenergy.com/content/dam/dteenergy/deg/website/common/service-and-price/rate-cards/DTEElectricRateBook.pdf).
9. Rate basis: MPSC order in Case U-21860, Feb 19, 2026, effective Mar 5, 2026. Typical 500 kWh per month residential customer: +$4.93 (4.6%). Sources: MPSC news release PDF, https://mi-psc.my.site.com/sfc/servlet.shepherd/version/download/068cs00001kIEEWAA4 ; MPSC order PDF, https://mi-psc.my.site.com/sfc/servlet.shepherd/version/download/068cs00001kHayeAAC
10. Link to this project's data: in 2025, 86 of 87 summer weekday (Jun to Sep) MISO daily demand peaks fell inside the D1.11 window (3 to 7 p.m. Eastern), 98.9%. For all 2025 weekdays: 138 of 261 (52.9%). Caveat: MISO system-wide load, not DTE's own load. Source: `results/dte_peak_window.json` (`make peak-window`), built from EIA-930 hourly data, https://www.eia.gov/electricity/gridmonitor/

## Pending change (context only, not a current rate)
- Case U-22046: status Open on Dec 6, 2026. DTE asks for about $474.3 million more per year, residential class +9.7%, D1.11 +9.5%, as early as Mar 1, 2027. Requested, not approved. Sources: https://openmpsc.com/cases/U-22046 ; docket brief PDF, https://mi-psc.my.site.com/sfc/servlet.shepherd/version/download/068cs00002ekbsXAAQ

## Unknown (keep as unknown)
- Whether a weekday holiday is off-peak on D1.11 (the sheet is silent).
- Any Ann Arbor local utility tax or franchise fee (not found).
- The real kWh of any specific dryer, washer, or AC (3 kWh is an assumption).
- A single official all-in cents-per-kWh number (DTE does not publish one; the add-on in fact 7 is a sum of official parts).
