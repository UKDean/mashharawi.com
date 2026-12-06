---
title: Rebar weight chart: kg per metre, per 12 m bar and bars per tonne
date: 2027-01-03
summary: Rebar weight per metre is 0.006165 × d². 12 mm weighs 0.888 kg/m; 16 mm weighs 1.578 kg/m, 18.94 kg per 12 m bar, about 53 bars per tonne.
lang: en
image: /assets/img/notes/rebar-weight-chart.jpg
---

**Short answer:** the nominal weight of a rebar in kg per metre is 0.006165 × d², with d in millimetres. A 12 mm bar weighs **0.888 kg/m**, a 16 mm bar **1.578 kg/m**, and a 32 mm bar **6.313 kg/m**. A standard 12 m bar of 16 mm weighs **18.94 kg**, so one tonne holds about **53 bars**. The chart below gives every size sold in Saudi Arabia, from 10 to 32 mm.

![Rebar weight chart for 10 to 32 mm: kg per metre, kg per 12 m bar and bars per tonne](/assets/img/notes/rebar-weight-chart.webp){: style="filter:none;height:auto" width="1400" height="1400" loading="lazy"}

## Rebar weight chart (10 to 32 mm, 12 m bars)

Drawings give bar counts and lengths. Purchase orders and invoices give tonnes. This chart is the bridge between the two. All values are nominal, for 12 m bars, which is the standard stock length in Saudi Arabia.

| Size (mm) | kg per metre | kg per 12 m bar | Bars per tonne | Metres per tonne | Area (mm²) |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 10 | 0.617 | 7.40 | 135.2 | 1,622 | 78.5 |
| 12 | 0.888 | 10.65 | 93.9 | 1,126 | 113.1 |
| 14 | 1.208 | 14.50 | 69.0 | 828 | 153.9 |
| 16 | 1.578 | 18.94 | 52.8 | 634 | 201.1 |
| 18 | 1.997 | 23.97 | 41.7 | 501 | 254.5 |
| 20 | 2.466 | 29.59 | 33.8 | 406 | 314.2 |
| 25 | 3.853 | 46.24 | 21.6 | 260 | 490.9 |
| 32 | 6.313 | 75.76 | 13.2 | 158 | 804.2 |

Bars per tonne are not rounded in the chart, because the decimals matter on large orders. On site, 52.8 bars means 52 full bars and most of a 53rd: on 100 tonnes of 16 mm, rounding to 53 bars per tonne would overstate the count by about 20 bars.

## The rebar weight formula

Weight per metre (kg/m) = 0.006165 × d²

The constant comes from the density of steel, 7,850 kg/m³, times the area of a round bar 1 mm in diameter, over a length of one metre: 7,850 × π ÷ 4 ÷ 1,000,000 = 0.0061654. Many engineers write it as d² ÷ 162. The two give almost the same result; for 16 mm the shortcut gives 1.580 kg/m instead of 1.578.

Three conversions cover almost every question:

1. **Weight of a bar** = kg/m × length. For 16 mm at 12 m: 1.578 × 12 = 18.94 kg.
2. **Bars per tonne** = 1,000 ÷ weight of one bar. For 16 mm: 1,000 ÷ 18.94 = 52.8 bars.
3. **Metres per tonne** = 1,000 ÷ kg/m. For 16 mm: 1,000 ÷ 1.578 = 634 m.

If you need another length or a mix of sizes, the [rebar weight calculator](/tools/rebar-weight/) does the same arithmetic in the browser and converts bars to tonnes and back.

## Worked example: from a bar bending schedule to an order in tonnes

A bar bending schedule for a small building totals these lengths:

| Size | Total length (m) | kg/m | Weight (kg) | 12 m bar equivalents |
|:---:|:---:|:---:|:---:|:---:|
| 16 mm | 3,200 | 1.578 | 5,049.6 | 266.7 |
| 12 mm | 2,400 | 0.888 | 2,131.2 | 200.0 |
| 10 mm | 1,800 | 0.617 | 1,110.6 | 150.0 |
| **Total** | | | **8,291.4** | |

So the net steel is about **8.29 tonnes**: 5.05 t of 16 mm, 2.13 t of 12 mm and 1.11 t of 10 mm.

![Worked example: bar bending schedule lengths converted to kg and tonnes, and the ASTM A615 94% weight check for a 16 mm bar](/assets/img/notes/rebar-weight-chart-2.webp){: style="filter:none;height:auto" width="1400" height="1400" loading="lazy"}

Net weight is not the purchase quantity. If the bars are cut on site from 12 m stock, the offcuts that no other bar mark can use are bought and thrown away. How much depends on the cut lengths: a schedule full of 4.5 m pieces wastes 3.0 m of every 12 m bar, while 6 m pieces waste nothing. Work out the cutting plan per size before you add a percentage, or ask the supplier to cut and bend to the schedule so the order follows the schedule.

The reverse calculation is just as common. An order of 20 tonnes of 16 mm gives 20,000 ÷ 18.94 = about **1,056 bars**, or about 12,674 m of bar. That is the number the storekeeper should expect to count.

## Why the invoice weight can differ from the chart

The chart gives nominal weight. Real bars are rolled within a tolerance. ASTM A615, the standard most Saudi drawings call for, requires a test specimen to weigh at least **94%** of its nominal weight per metre. Heavier bars are not rejected for weight.

For a 16 mm bar that limit is 0.94 × 1.578 = **1.483 kg/m**, or 17.80 kg for a 12 m bar. Anything lighter fails the weight requirement. Anything above it passes, so two compliant lots can weigh a few percent apart. On an 8.29 t order, a lot rolled 3% heavy weighs about 8.54 t.

That gap is why the quotation should say whether you pay on **theoretical weight** (bar count × length × nominal kg/m) or **actual weight** (the weighbridge ticket). The note on [weight tolerance](/writing/weight-tolerance/) explains who carries the difference in each case. To compare a weighbridge ticket with the theoretical weight of a delivery, use the [steel weight verification tool](/tools/steel-weight-verification/).

## Metric sizes and ASTM bar numbers are not the same bar

One trap catches engineers who move between US and Saudi documents. ASTM A615 lists bars by designation, for example No. 5 [16]. The [16] is a rounded label: the bar's nominal diameter is 15.9 mm and its nominal mass in the standard's table is **1.552 kg/m**.

A true 16 mm bar, the size rolled and sold in Saudi Arabia, weighs **1.578 kg/m** nominal, about 1.7% more. On a 500 tonne project that is a gap of more than 8 tonnes between two tables that both say "16". Before you check a delivery or an invoice, confirm which nominal mass table the specification, the mill certificate and the invoice use, and make sure they are the same one.

## Frequently asked questions

### How much does 12 mm rebar weigh per metre?

0.888 kg per metre (0.006165 × 12²). A 12 m bar of 12 mm weighs 10.65 kg, and one tonne holds about 94 bars.

### How many 16 mm bars are in one tonne?

About 52.8 bars of 12 m. Each bar weighs 18.94 kg (1.578 kg/m × 12 m), and 1,000 ÷ 18.94 = 52.8.

### What is the rebar weight formula?

Weight in kg/m = 0.006165 × d², with d in millimetres. It comes from the density of steel, 7,850 kg/m³. The shortcut d² ÷ 162 gives nearly the same answer.

### How much does a 12 m bar of 32 mm weigh?

75.76 kg nominal (6.313 kg/m × 12 m). One tonne holds about 13.2 bars of 32 mm.

### How many metres of rebar are in a tonne?

Divide 1,000 by the weight per metre: about 1,126 m of 12 mm, 634 m of 16 mm and 406 m of 20 mm.

## What to send for a rebar quotation

Once you have tonnes per size, a supplier can quote quickly. Send:

- Tonnes per size, or the bar bending schedule itself.
- The standard and grade from the specification (for example ASTM A615 Grade 60).
- Straight 12 m bars or cut and bent to the schedule, and any epoxy-coated items.
- Whether you expect theoretical or actual weight on the invoice.
- The delivery city and the required dates.

Al Rajhi Steel makes reinforcing steel only, at its mills in Riyadh and Jeddah: 10, 12, 14, 16, 18, 20, 25 and 32 mm in 12 m bars, Grade 60 and Grade 80, cut to specified lengths on request, with epoxy-coated rebar available and test certificates for the sizes ordered, shipped across Saudi Arabia. See the [rebar supply page](/rebar/) for details.
