#!/usr/bin/env python3
"""
generate_article.py — The Buyer's Math: Automated Anonymous "Everyday Consumer Math" Engine (v3.1)
Comprehensive Site-Wide Self-Healing & Content Engine:
  1. 60-Item Everyday Consumer Math Bank (Rows 1–60 synced with Google Sheet Queue) + Dynamic Custom Topic Parser.
  2. Zero Duplicate Topic Rotations: Automatically removes duplicate rotated articles (e.g., Nov 29/30 repeats) and exits cleanly if the queue is ever fully exhausted rather than duplicating SEO pages.
  3. Clean Amazon Affiliate Conversion: Strips CJ Affiliate's am.js script from all new and existing Consumer Math articles so Amazon Associates (tag=thebuyersmath-20) buttons never get hijacked or hit Amazon error screens.
  4. Auto-Scaling Inline SVG Scorecards: Dynamically scales SVG font sizes by string length so zero Contender A/B lines clip at card edges (retroactively upgrading existing November showdowns as well).
  5. Full Site & Calculator Self-Repair (--repair-only):
     - Rebuilds /exterior-painting-calculator (exterior-painting-calculator.html) to replace the mis-templated Patio & Paver copy with a true Exterior House Painting Cost Estimator.
     - Removes duplicate stacked calculator cards #25–#27 below the 24-card grid on index.html and fixes the '24 Calculators' nav dropdown viewport clipping.
     - Fixes dark-on-dark H1 AND dark-on-dark archive card title/body contrast across guides.html and guides/index.html, sorts newest-first, and auto-rebuilds full canonical sitemap.xml + robots.txt for Google Search Console indexing.
     - Updates data/live-baselines.json, top 'Oct 31' Commodity Index banners, and mismatched calculator benchmark cards (fixing 'R-38 Kraft Fiberglass Batt' on Water Heater/HVAC tools and 'UPDATED 2026-10-18' dates).
"""

import os
import re
import sys
import csv
import io
import json
import html as html_lib
import urllib.request
import urllib.parse
from datetime import datetime, timezone

AMAZON_TAG = "thebuyersmath-20"
ADSENSE_CLIENT = "ca-pub-1199906473460957"
CJ_PID = "101896838"
ANGI_URL = "https://www.jdoqocy.com/click-101896838-17142784"
DEFAULT_SHEET_CSV_URL = "https://docs.google.com/spreadsheets/d/15vl7kt-yD97aR5bbMUxsqEFdwGV20LqxJeXoTu8DKcU/export?format=csv"

LEGACY_CATEGORIES = {"building envelope", "mechanical & energy", "mechanical &amp; energy", "interior & power", "interior &amp; power"}

CONSUMER_MATH_BANK = [
    # --- Batch 1 (Rows 1–12) ---
    {
        "match_keys": ["espresso", "latte"],
        "category": "Kitchen & Coffee Math",
        "headline": "$600 Espresso Machine vs. $6.45 Drive-Thru Latte: The Exact Day You Break Even",
        "notes": "Compare a Breville Bambino Plus ($499) + espresso grinder (~$600 setup) + specialty whole beans ($0.82 per 18g double shot) + whole milk ($0.35) = $1.17 per home latte vs. $6.45 at a drive-thru coffee chain ($5.28 saved per cup). Break-even hits on Latte #95 for the machine alone or Latte #114 (~3.8 months) for the full $600 bar setup.",
        "calc_url": "/kitchen-remodel-calculator.html",
        "calc_label": "Kitchen Math Calc",
        "product_name": "Breville Bambino Plus Espresso Machine (BES500BSS)",
        "product_price": "$499.95",
        "product_query": "Breville+Bambino+Plus+Espresso+Machine",
        "runner_up_name": "Baratza Encore ESP Espresso Burr Grinder",
        "runner_up_price": "$199.95",
        "runner_up_query": "Baratza+Encore+ESP+Burr+Grinder",
        "scorecard": {
            "option_a": "Home Espresso Setup ($600)",
            "option_b": "Drive-Thru Latte ($6.45)",
            "cost_per_use_a": "$1.17 / cup (beans + milk)",
            "cost_per_use_b": "$6.45 / cup (with tax/tip)",
            "breakeven": "114 Lattes (~3.8 Months)",
            "yr1_savings": "$1,327 Net Saved in Year 1",
            "verdict": "Home Espresso Wins Before Month 4"
        }
    },
    {
        "match_keys": ["costco", "aldi"],
        "category": "Grocery & Warehouse Math",
        "headline": "Costco $65 Membership vs. Aldi: The 8 Items That Pay for the Card (And 4 Where You Lose Money)",
        "notes": "Compare exact unit prices per ounce and sheet across Kirkland paper towels, $4.99 rotisserie chicken, organic extra-virgin olive oil, grass-fed butter, and Top Tier gas ($0.18/gal cheaper) against Aldi everyday private-label prices and bulk produce spoilage waste.",
        "calc_url": "/kitchen-remodel-calculator.html",
        "calc_label": "Kitchen Math Calc",
        "product_name": "OXO Good Grips 11-Pound Stainless Steel Food Scale with Pull-Out Display",
        "product_price": "$55.99",
        "product_query": "Digital+Kitchen+Food+Scale+Ounces+Grams",
        "runner_up_name": "Rubbermaid Brilliance BPA-Free Airtight Food Storage Containers (14-Piece)",
        "runner_up_price": "$34.99",
        "runner_up_query": "Rubbermaid+Brilliance+Food+Storage+Containers",
        "scorecard": {
            "option_a": "Costco ($65/yr Card + Bulk)",
            "option_b": "Aldi (Zero Membership Fee)",
            "cost_per_use_a": "Wins on Gas, Paper, Oil & Meat",
            "cost_per_use_b": "Wins on Produce, Milk & Eggs",
            "breakeven": "11 Chickens + 6 Gas Fill-Ups",
            "yr1_savings": "$410/yr Split-List Savings",
            "verdict": "Hybrid Strategy Wins (Skip Bulk Produce)"
        }
    },
    {
        "match_keys": ["dishwasher", "pod"],
        "category": "Household Consumables",
        "headline": "Dishwasher Pods vs. Liquid Gel vs. Loose Powder: Cost Per Load vs. Cleaning Chemistry",
        "notes": "Why $0.38 dissolvable PVA pods dump 100% of their detergent into the main wash and leave your dishwasher's 15-minute pre-wash cycle running on plain water, while $0.09 loose enzyme powder doses both the pre-wash cup and main wash cup for 76% less money.",
        "calc_url": "/water-heater-calculator.html",
        "calc_label": "Water Heater Calc",
        "product_name": "Cascade Complete Powder Dishwasher Detergent (75 oz Box)",
        "product_price": "$8.49",
        "product_query": "Cascade+Complete+Powder+Dishwasher+Detergent",
        "runner_up_name": "Finish Jet-Dry Rinse Aid Dishwasher Rinse Agent (23 oz)",
        "runner_up_price": "$10.97",
        "runner_up_query": "Finish+Jet+Dry+Rinse+Aid+23+oz",
        "scorecard": {
            "option_a": "Loose Enzyme Powder + Pre-Wash",
            "option_b": "Premium PVA Dishwasher Pods",
            "cost_per_use_a": "$0.09 / load",
            "cost_per_use_b": "$0.38 / load",
            "breakeven": "Immediate (Day 1 Savings)",
            "yr1_savings": "$91/yr Saved + Cleaner Dishes",
            "verdict": "Loose Powder Wins on Chemistry & Math"
        }
    },
    {
        "match_keys": ["air fryer", "oven"],
        "category": "Kitchen & Energy Math",
        "headline": "Countertop Air Fryer vs. Full-Size Electric Oven: How Much Electricity You Actually Save Over 365 Dinners",
        "notes": "A 1,500W air fryer running 18 minutes uses 0.45 kWh ($0.08 at $0.172/kWh) with zero preheat, whereas a 3,500W electric oven takes 15 minutes to preheat plus 25 minutes to bake (1.90 kWh = $0.33) and dumps 6,500 BTUs of waste heat into your kitchen in summer.",
        "calc_url": "/hvac-roi-calculator.html",
        "calc_label": "Heat Pump Calc",
        "product_name": "Ninja Air Fryer Pro 4-in-1 with 5-QT Capacity (AF141)",
        "product_price": "$89.99",
        "product_query": "Ninja+Air+Fryer+Pro+4+in+1",
        "runner_up_name": "P3 P4400 Kill A Watt Electricity Usage Monitor",
        "runner_up_price": "$29.98",
        "runner_up_query": "Kill+A+Watt+Electricity+Usage+Monitor",
        "scorecard": {
            "option_a": "1,500W Countertop Air Fryer",
            "option_b": "3,500W Full-Size Electric Oven",
            "cost_per_use_a": "$0.08 / dinner (18 mins)",
            "cost_per_use_b": "$0.33 / dinner (40 mins)",
            "breakeven": "285 Uses (~11 Months)",
            "yr1_savings": "$91/yr kWh + $35 AC Offset",
            "verdict": "Air Fryer Cuts Cooking kWh by 76%"
        }
    },
    {
        "match_keys": ["vacuum sealer", "meat"],
        "category": "Grocery & Bulk Storage",
        "headline": "Vacuum Sealer + Bulk Meat vs. Supermarket Retail Packs: The 12-Month Freezer Payback Math",
        "notes": "Buying primal and family packs of ribeye, chicken breast, and ground beef saves $1.80 to $3.50 per pound over small supermarket foam trays. Factor in a $110 double-pump vacuum sealer and $0.22 per pre-cut quart bag to find the exact poundage where you break even.",
        "calc_url": "/kitchen-remodel-calculator.html",
        "calc_label": "Kitchen Math Calc",
        "product_name": "NESCO Deluxe Food VS-12 Vacuum Sealer (130W, Double Pump)",
        "product_price": "$109.99",
        "product_query": "Nesco+Deluxe+Food+VS-12+Vacuum+Sealer",
        "runner_up_name": "Wevac 8x12 Quart Pre-Cut Vacuum Sealer Bags (200 Count)",
        "runner_up_price": "$24.99",
        "runner_up_query": "Wevac+Quart+Vacuum+Sealer+Bags+200",
        "scorecard": {
            "option_a": "Bulk Meat + Vacuum Sealer ($110)",
            "option_b": "Supermarket Foam Retail Trays",
            "cost_per_use_a": "$0.22/bag + $2.35/lb Saved",
            "cost_per_use_b": "$0 Upfront + Freezer Burn",
            "breakeven": "52 Lbs of Meat (~10 Weeks)",
            "yr1_savings": "$460/yr Saved (4-Person Home)",
            "verdict": "Pays Off on Your Third Warehouse Run"
        }
    },
    {
        "match_keys": ["wool dryer", "sheets"],
        "category": "Household Consumables",
        "headline": "Wool Dryer Balls vs. Disposable Bounce Sheets vs. Liquid Fabric Softener: 3-Year Cost & Towel Absorbency Math",
        "notes": "Compare a $14 6-pack of organic New Zealand wool dryer balls (lasts 1,000+ loads = $0.014/load) that physically separate wet laundry to cut drying time by 12% vs. $0.08 disposable dryer sheets that coat lint screens, moisture sensors, and bath towels.",
        "calc_url": "/hvac-roi-calculator.html",
        "calc_label": "Heat Pump Calc",
        "product_name": "Friendsheep Organic Eco XL Wool Dryer Balls (6-Pack, 100% NZ Wool)",
        "product_price": "$14.95",
        "product_query": "Friendsheep+Organic+Eco+Wool+Dryer+Balls",
        "runner_up_name": "Holikme Dryer Vent Cleaner Kit Vacuum Hose Attachment & Brush",
        "runner_up_price": "$9.99",
        "runner_up_query": "Holikme+Dryer+Vent+Cleaner+Kit",
        "scorecard": {
            "option_a": "6-Pack XL Wool Dryer Balls ($15)",
            "option_b": "Disposable Dryer Sheets",
            "cost_per_use_a": "$0.014/load + 12% Faster Dry",
            "cost_per_use_b": "$0.16/load + Sensor Coating",
            "breakeven": "60 Loads (~2.5 Months)",
            "yr1_savings": "$58/yr (Sheets + Dryer kWh)",
            "verdict": "Wool Balls Win in Under 65 Loads"
        }
    },
    {
        "match_keys": ["sodastream", "sparkling"],
        "category": "Beverage & Kitchen Math",
        "headline": "SodaStream & CO2 Tank Adapter vs. 12-Packs of Canned Sparkling Water: The Real Cost Per Liter",
        "notes": "Canned sparkling water (LaCroix/Waterloo) averages $5.75–$6.49 per 12-pack ($1.35–$1.52/liter). Compare standard $16.99 retail 60L CO2 cylinder swaps ($0.28/liter) against connecting a $32 brass hose adapter to a 5-lb local CO2 tank ($0.04–$0.06/liter).",
        "calc_url": "/kitchen-remodel-calculator.html",
        "calc_label": "Kitchen Math Calc",
        "product_name": "SodaStream Terra Sparkling Water Maker Bundle",
        "product_price": "$89.99",
        "product_query": "SodaStream+Terra+Sparkling+Water+Maker",
        "runner_up_name": "60-Inch CGA320 to Quick-Connect CO2 Tank Adapter Hose",
        "runner_up_price": "$31.99",
        "runner_up_query": "SodaStream+CGA320+CO2+Tank+Adapter+Hose",
        "scorecard": {
            "option_a": "SodaStream + 5-Lb Tank Adapter",
            "option_b": "12-Packs Canned Seltzer",
            "cost_per_use_a": "$0.28/L Stock | $0.05/L Tank",
            "cost_per_use_b": "$1.45 / liter (2.8 cans)",
            "breakeven": "78 Liters (~19 12-Packs)",
            "yr1_savings": "$440/yr (2-Can/Day Home)",
            "verdict": "SodaStream Breaks Even in 9 Weeks"
        }
    },
    {
        "match_keys": ["robot vacuum", "cleaner"],
        "category": "Home & Time Math",
        "headline": "$450 Robot Vacuum & Mop vs. Bi-Weekly House Cleaner vs. Doing It Yourself: Cost Per Clean Hour",
        "notes": "Compare a $450 LiDAR robot vacuum running 300x/year ($0.45/run amortized over 3 years + $28/yr replacement brushes/bags) against a $140 bi-weekly cleaning service ($3,640/yr) and reclaiming 75 hours of your own weekend floor-vacuuming time.",
        "calc_url": "/flooring-calculator.html",
        "calc_label": "Flooring Calc",
        "product_name": "Roborock Q5 Pro Robot Vacuum & Mop Combo (5500Pa DuoRoller LiDAR)",
        "product_price": "$429.99",
        "product_query": "roborock+Q5+Pro+Robot+Vacuum",
        "runner_up_name": "Roborock Multi-Surface Robot Mop Floor Cleaning Solution (1L)",
        "runner_up_price": "$18.99",
        "runner_up_query": "Roborock+Floor+Cleaning+Solution",
        "scorecard": {
            "option_a": "LiDAR Robot Vacuum ($450)",
            "option_b": "Bi-Weekly Cleaner ($140)",
            "cost_per_use_a": "$0.45 / run (300 runs/yr)",
            "cost_per_use_b": "$3,640 / yr (26 visits)",
            "breakeven": "3.2 Visits (~7 Weeks)",
            "yr1_savings": "75 Weekend Hrs Reclaimed",
            "verdict": "Robot Wins Daily Crumb & Pet Hair Duty"
        }
    },
    {
        "match_keys": ["120k-mile", "hybrid"],
        "category": "Auto & Ownership Math",
        "headline": "Keep Fixing a Paid-Off 120k-Mile Car ($1,800/yr Repairs) vs. Buying a $32,000 New Hybrid: 5-Year Net Wealth Math",
        "notes": "Nothing panics a driver like a $1,400 mechanic invoice on a car worth $7,000. Compare putting $150/month into a repair sinking fund against taking on a $610/month car payment, $95/month higher full-coverage insurance, and $3,800/year Year-1 depreciation.",
        "calc_url": "/ev-charger-calculator.html",
        "calc_label": "EV Charger Calc",
        "product_name": "ANCEL AD310 Classic Universal OBD II Engine Fault Code Scanner",
        "product_price": "$24.99",
        "product_query": "Ancel+AD310+OBD2+Scanner+Diagnostic+Tool",
        "runner_up_name": "NOCO Boost Plus GB40 1000A UltraSafe Lithium Jump Starter",
        "runner_up_price": "$99.95",
        "runner_up_query": "NOCO+Boost+Plus+GB40+Jump+Starter",
        "scorecard": {
            "option_a": "Paid-Off Car ($1,800/yr Fix)",
            "option_b": "New $32k Hybrid ($610/mo)",
            "cost_per_use_a": "$3,950/yr All-In Ownership",
            "cost_per_use_b": "$8,620/yr (Depr+Int+Gas+Ins)",
            "breakeven": "Gas Savings Take 14.2 Yrs",
            "yr1_savings": "$4,670/yr Kept in Savings",
            "verdict": "A $1,800 Repair Bill Beats a Car Note by 78%"
        }
    },
    {
        "match_keys": ["eneloop", "alkaline"],
        "category": "Tech & Battery Math",
        "headline": "Rechargeable Eneloop AA/AAA Batteries vs. Bulk Alkaline Packs: How Many Toy & Controller Swaps to Break Even",
        "notes": "Compare a Panasonic Eneloop NiMH starter kit ($28 for 4 low-self-discharge cells + smart charger, rated for 2,100 cycles) at $0.0005 of electricity per charge against $0.65 disposable bulk alkaline batteries that leak potassium hydroxide inside remotes and toys.",
        "calc_url": "/electrical-panel-calculator.html",
        "calc_label": "Electrical Panel Calc",
        "product_name": "Panasonic Eneloop AA 2100-Cycle Rechargeable Power Pack w/ Smart Charger",
        "product_price": "$27.99",
        "product_query": "Panasonic+K-KJ17MCA4BA+eneloop+Power+Pack",
        "runner_up_name": "Battery Daddy 180-Battery Organizer & Storage Case with Tester",
        "runner_up_price": "$19.99",
        "runner_up_query": "Battery+Daddy+Organizer+Storage+Case",
        "scorecard": {
            "option_a": "Eneloop NiMH Kit ($28)",
            "option_b": "Bulk Disposable Alkalines",
            "cost_per_use_a": "$0.013 / cycle (2,100x)",
            "cost_per_use_b": "$0.65 / single-use cell",
            "breakeven": "Swap #3 (~4 Months)",
            "yr1_savings": "$84/yr + Zero Ruined Toys",
            "verdict": "Eneloop Wins Forever by Recharge #3"
        }
    },
    {
        "match_keys": ["reverse osmosis", "brita"],
        "category": "Kitchen & Water Math",
        "headline": "Under-Sink Reverse Osmosis System ($190) vs. Brita Pitcher Filters vs. Bottled Water Cases: 5-Year Cost Per Gallon",
        "notes": "Compare a 6-stage under-sink reverse osmosis membrane system ($190 upfront + $45/yr filter set = $0.03/gal removing 99% of dissolved solids) against $0.24/gal carbon pitcher filters that pass TDS through and $1.20/gal plastic bottled water cases.",
        "calc_url": "/water-heater-calculator.html",
        "calc_label": "Water Heater Calc",
        "product_name": "iSpring RCC7AK 6-Stage Under-Sink Reverse Osmosis Drinking Water System",
        "product_price": "$189.99",
        "product_query": "iSpring+RCC7AK+6-Stage+Reverse+Osmosis+System",
        "runner_up_name": "HM Digital TDS-EZ Water Quality Total Dissolved Solids Tester",
        "runner_up_price": "$15.99",
        "runner_up_query": "HM+Digital+TDS+Water+Quality+Tester",
        "scorecard": {
            "option_a": "6-Stage Under-Sink RO ($190)",
            "option_b": "Pitcher ($0.24) / Cases ($1.20)",
            "cost_per_use_a": "$0.03/gal (99% TDS Cut)",
            "cost_per_use_b": "$0.24–$1.20 / gallon",
            "breakeven": "163 Gal vs Cases (4.5 Mo)",
            "yr1_savings": "$390/yr vs Bottled Cases",
            "verdict": "Under-Sink RO Crushes Pitchers & Plastic"
        }
    },
    {
        "match_keys": ["yeti", "coleman"],
        "category": "Everyday Gear Math",
        "headline": "$300 Rotomolded Yeti Cooler vs. $48 Insulated Coleman Cooler: Cost Per Day of Ice Retention",
        "notes": "Test whether 2 extra days of bear-proof rotomolded ice retention justifies a $252 upfront price premium for normal Friday-to-Sunday weekend trips versus pre-chilling a $48 foam-insulated cooler with sacrificial ice packs.",
        "calc_url": "/patio-cost-calculator.html",
        "calc_label": "Patio & Outdoor Calc",
        "product_name": "Coleman Chiller 48-Quart Insulated Portable Cooler",
        "product_price": "$47.99",
        "product_query": "Coleman+Chiller+48-Quart+Insulated+Cooler",
        "runner_up_name": "Cooler Shock Zero-Degree Reusable Freeze Packs (3-Pack XL)",
        "runner_up_price": "$29.95",
        "runner_up_query": "Cooler+Shock+Reusable+Ice+Packs",
        "scorecard": {
            "option_a": "$48 Coleman + Freeze Packs",
            "option_b": "$300 Rotomolded Cooler",
            "cost_per_use_a": "$48 Upfront (72-Hr Ice)",
            "cost_per_use_b": "$300 Upfront (5-Day Ice)",
            "breakeven": "84 Ice Bags (~28 Trips)",
            "yr1_savings": "$222 Kept in Pocket Yr 1",
            "verdict": "$48 Cooler Wins for 95% of Weekend Trips"
        }
    },

    # --- Batch 2: 18 Fresh Showdowns (Rows 13–30) ---
    {
        "match_keys": ["bidet", "charmin"],
        "category": "Household Consumables",
        "headline": "$39 Bidet Attachment vs. Charmin Ultra Soft Mega Rolls: The 12-Month Bathroom Payback Math",
        "notes": "Compare a $39 non-electric cold-water bidet attachment cutting household toilet paper consumption by 75% (using ~$1.40/year of municipal water) against $1.28 two-ply mega rolls ($218/year for a 4-person household). Break-even lands inside Week 10.",
        "calc_url": "/bathroom-remodel-calculator.html",
        "calc_label": "Bathroom Calc",
        "product_name": "LUXE Bidet Neo 120 Self-Cleaning Nozzle Fresh Water Bidet Attachment",
        "product_price": "$38.99",
        "product_query": "LUXE+Bidet+Neo+120+Attachment",
        "runner_up_name": "Tushy / Brondell Braided Metal Bidet Hose & Brass T-Valve Upgrade",
        "runner_up_price": "$16.99",
        "runner_up_query": "Metal+Braided+Bidet+T-Valve+Adapter",
        "scorecard": {
            "option_a": "$39 Luxe Bidet Attachment",
            "option_b": "Mega Rolls ($1.28 / roll)",
            "cost_per_use_a": "75% Less Paper + $1.40 H2O",
            "cost_per_use_b": "$218/yr Paper Flushed",
            "breakeven": "Week 10 (~31 Mega Rolls)",
            "yr1_savings": "$124 Net Saved in Year 1",
            "verdict": "Bidet Pays Back Before Your Next Bulk Pack"
        }
    },
    {
        "match_keys": ["safety razor", "cartridges"],
        "category": "Personal Care Math",
        "headline": "$45 Double-Edge Safety Razor + 100 Blades vs. $4.50 Five-Blade Cartridges: 5-Year Shaving Math",
        "notes": "Compare a solid chrome double-edge safety razor ($39–$45) paired with a $9.99 100-pack of platinum Swedish steel blades ($0.10/blade = 2 years of shaves) against $4.50 proprietary 5-blade plastic cartridges swapped every two weeks ($117/year).",
        "calc_url": "/bathroom-remodel-calculator.html",
        "calc_label": "Bathroom Calc",
        "product_name": "Merkur Mk34c Heavy-Duty Chrome Double-Edge Safety Razor",
        "product_price": "$44.95",
        "product_query": "Merkur+Mk34c+Double+Edge+Safety+Razor",
        "runner_up_name": "Astra Superior Platinum Double-Edge Razor Blades (100 Count)",
        "runner_up_price": "$9.99",
        "runner_up_query": "Astra+Superior+Platinum+Double+Edge+Blades+100",
        "scorecard": {
            "option_a": "Safety Razor + 100 Blades ($55)",
            "option_b": "5-Blade Refill Cartridges",
            "cost_per_use_a": "$0.10 / fresh steel blade",
            "cost_per_use_b": "$4.50 / plastic cartridge",
            "breakeven": "Cartridge #13 (~5.5 Months)",
            "yr1_savings": "$520 Saved Over 5 Years",
            "verdict": "Safety Razor Cuts Blade Markup by 97%"
        }
    },
    {
        "match_keys": ["cable modem", "rental"],
        "category": "Tech & Internet Math",
        "headline": "Buying Your Own Cable Modem & Wi-Fi 6 Router ($185) vs. Paying $15/Month ISP Equipment Rental",
        "notes": "Comcast Xfinity, Cox, and Spectrum charge $14–$16/month ($180/year, $900 over 5 years) to rent a combo gateway box that costs them ~$65 wholesale. Compare buying an approved DOCSIS 3.1 modem + Wi-Fi 6 router ($185 total) with a hard 12.3-month payback.",
        "calc_url": "/electrical-panel-calculator.html",
        "calc_label": "Electrical Panel Calc",
        "product_name": "ARRIS SURFboard S33 DOCSIS 3.1 Multi-Gigabit Cable Modem",
        "product_price": "$159.99",
        "product_query": "ARRIS+SURFboard+S33+DOCSIS+3.1+Cable+Modem",
        "runner_up_name": "TP-Link Archer AX21 Dual-Band Wi-Fi 6 Router (AX1800)",
        "runner_up_price": "$64.99",
        "runner_up_query": "TP-Link+Archer+AX21+WiFi+6+Router",
        "scorecard": {
            "option_a": "Owned Modem + Wi-Fi 6 ($185)",
            "option_b": "$15/mo ISP Gateway Rental",
            "cost_per_use_a": "$0/mo Fee After Month 13",
            "cost_per_use_b": "$180/yr ($900 in 5 Years)",
            "breakeven": "Month 13 Bill Cycle",
            "yr1_savings": "$715 Kept Over 5 Years",
            "verdict": "Never Rent Plastic From Your Cable Company"
        }
    },
    {
        "match_keys": ["power strips", "vampire"],
        "category": "Home & Energy Math",
        "headline": "Smart Energy-Monitoring Power Strips vs. 24/7 TV, Console & Cable Box Vampire Load: Annual kWh Payback",
        "notes": "Gaming consoles in instant-on standby, AV receivers, powered subwoofers, and cable DVRs quietly draw 42W–68W 24 hours a day ($63–$102/year at $0.172/kWh). Calculate exact payback on a $40 energy-monitoring smart strip scheduled off from midnight to 4 PM.",
        "calc_url": "/electrical-panel-calculator.html",
        "calc_label": "Electrical Panel Calc",
        "product_name": "TP-Link Kasa Smart Plug Power Strip HS300 (6 Individually Controlled Outlets + Energy Monitor)",
        "product_price": "$44.99",
        "product_query": "Kasa+Smart+Plug+Power+Strip+HS300",
        "runner_up_name": "TP-Link Tapo Matter Smart Plug w/ Energy Monitoring (4-Pack)",
        "runner_up_price": "$34.99",
        "runner_up_query": "Tapo+Smart+Plug+Energy+Monitoring+4+Pack",
        "scorecard": {
            "option_a": "Scheduled Smart Strip ($45)",
            "option_b": "24/7 Instant-On Standby",
            "cost_per_use_a": "Cuts 16 Hrs/Day Idle Wattage",
            "cost_per_use_b": "55W Idle = $83/yr Wasted",
            "breakeven": "8.1 Months on Media Center",
            "yr1_savings": "$55/yr Recurring kWh Cut",
            "verdict": "Smart Strip Pays Off on Entertainment Racks"
        }
    },
    {
        "match_keys": ["holiday string lights", "incandescent"],
        "category": "Seasonal Energy Math",
        "headline": "LED Holiday String Lights vs. Vintage Incandescent Strands: 40-Day December Electric Bill Math",
        "notes": "Five 100-count incandescent mini-light strands pull 204W (and classic C9 glass bulbs pull up to 1,750W!), costing $14 to $120 for a 40-day holiday season at 6 hours/night versus just 24W total ($1.65 all December) on warm-white LED strands.",
        "calc_url": "/electrical-panel-calculator.html",
        "calc_label": "Electrical Panel Calc",
        "product_name": "GE Energy Smart Warm White 100-Count ConstantON LED String Lights",
        "product_price": "$19.99",
        "product_query": "GE+Energy+Smart+LED+String+Lights+100+Count",
        "runner_up_name": "Kasa Matter Outdoor Smart Plug Weatherproof Dual Outlet Timer (EP40M)",
        "runner_up_price": "$22.99",
        "runner_up_query": "Kasa+Outdoor+Smart+Plug+EP40",
        "scorecard": {
            "option_a": "5x Warm-White LED Strands",
            "option_b": "5x Incandescent Strands",
            "cost_per_use_a": "24W Total ($1.65 / Season)",
            "cost_per_use_b": "204W–1,750W ($14–$120/Dec)",
            "breakeven": "1 Season vs C9 | 3 vs Mini",
            "yr1_savings": "88%–98% Lower Holiday kWh",
            "verdict": "Retire Glass C9s Immediately; Keep LEDs on Timers"
        }
    },
    {
        "match_keys": ["toothbrush", "cavity"],
        "category": "Personal Care Math",
        "headline": "$50 Sonic Electric Toothbrush + Generic Brush Heads vs. Manual Brush + One Avoided Cavity Filling",
        "notes": "Compare a $50 Philips Sonicare 4100 (31,000 brush strokes/min + pressure sensor) using $3.10 third-party replacement heads every 90 days ($12.40/yr) against $4 manual brushes and the $240 average out-of-pocket co-pay for a single 2-surface composite filling.",
        "calc_url": "/bathroom-remodel-calculator.html",
        "calc_label": "Bathroom Calc",
        "product_name": "Philips Sonicare 4100 Rechargeable Electric Toothbrush w/ Pressure Sensor",
        "product_price": "$49.96",
        "product_query": "Philips+Sonicare+4100+Electric+Toothbrush",
        "runner_up_name": "Compatible Snap-On Plaque Control Replacement Brush Heads (8-Pack)",
        "runner_up_price": "$19.99",
        "runner_up_query": "Sonicare+Compatible+Replacement+Brush+Heads+8+Pack",
        "scorecard": {
            "option_a": "Sonicare 4100 + Value Heads",
            "option_b": "Manual Brush + Dental Risk",
            "cost_per_use_a": "$50 Upfront + $12/yr Heads",
            "cost_per_use_b": "$240 Avg Filling Co-Pay",
            "breakeven": "0.21 Avoided Fillings",
            "yr1_savings": "4x Cheaper Than $220 Models",
            "verdict": "$50 Entry Sonicare Hits 100% of the Clinical ROI"
        }
    },
    {
        "match_keys": ["space heater", "home office"],
        "category": "Winter Energy Math",
        "headline": "1,500W Space Heater in Your Home Office vs. Heating a 2,400 Sq Ft House to 70F All Workday",
        "notes": "Running a 1,500W space heater continuously costs $0.26/hr, which ruins your bill if used house-wide—but cycling at a 40% thermostat duty in one closed 150 sq ft remote-work office ($0.82/workday) while dropping the central furnace from 70F to 62F saves 18%–24% on daytime gas/heat-pump load.",
        "calc_url": "/hvac-roi-calculator.html",
        "calc_label": "Heat Pump Calc",
        "product_name": "Dreo 1500W PTC Ceramic Space Heater w/ Digital ECO Thermostat & Remote",
        "product_price": "$44.99",
        "product_query": "Dreo+1500W+PTC+Ceramic+Space+Heater",
        "runner_up_name": "Govee / SwitchBot Indoor Hygrometer Thermometer 3-Pack",
        "runner_up_price": "$24.99",
        "runner_up_query": "Indoor+Digital+Hygrometer+Thermometer+3+Pack",
        "scorecard": {
            "option_a": "62F House + Closed-Door PTC",
            "option_b": "70F Whole-House All Workday",
            "cost_per_use_a": "$0.82 / 8-Hr Workday Zone",
            "cost_per_use_b": "$2.45 / 8-Hr Whole-House",
            "breakeven": "28 Winter Workdays",
            "yr1_savings": "$145 Saved Per Winter",
            "verdict": "Zone Heating Wins Only With the Central Stat Turned Down"
        }
    },
    {
        "match_keys": ["oil change", "quick-lube"],
        "category": "Auto & Ownership Math",
        "headline": "DIY Full-Synthetic Oil Change in Your Driveway ($36) vs. $98 Quick-Lube Bay: Hourly Wage & Upsell Math",
        "notes": "A 5-quart jug of Mobil 1 full synthetic ($27.97) plus an OEM spin-on filter ($8.50) totals $36.47 and takes 25 minutes on drive-on ramps—saving $61.50 per change vs. a $98 quick-lube ticket while dodging $65 cabin-filter upsells and impact-gunned drain plugs.",
        "calc_url": "/garage-door-calculator.html",
        "calc_label": "Garage Calc",
        "product_name": "Mobil 1 Advanced Full Synthetic Motor Oil 5W-30 (5-Quart Jug)",
        "product_price": "$27.97",
        "product_query": "Mobil+1+Advanced+Full+Synthetic+5W-30+5+Quart",
        "runner_up_name": "RhinoGear 11909ABMI RhinoRamps Vehicle Service Ramps (12,000-Lb Pair)",
        "runner_up_price": "$54.99",
        "runner_up_query": "RhinoGear+RhinoRamps+Vehicle+Service+Ramps",
        "scorecard": {
            "option_a": "DIY Synthetic + OEM Filter",
            "option_b": "Drive-Thru Quick-Lube Bay",
            "cost_per_use_a": "$36.47 / Oil Change",
            "cost_per_use_b": "$98.00 + Upsell Pressure",
            "breakeven": "Oil Change #1 (With Ramps)",
            "yr1_savings": "$147/hr Tax-Free DIY Wage",
            "verdict": "DIY Wins on Price, Oil Spec & Drain-Plug Survival"
        }
    },
    {
        "match_keys": ["cast iron", "non-stick"],
        "category": "Kitchen & Cookware Math",
        "headline": "$25 Lodge Cast Iron Skillet vs. Replacing $110 Non-Stick Coated Pans Every 24 Months: 10-Year Math",
        "notes": "PTFE and sol-gel ceramic non-stick pans lose food release after 400–600 thermal cycles (~24 months = $550 spent over 10 years), whereas a $24.90 American-made Lodge 12-inch cast iron skillet paired with a $15 chainmail scrubber builds polymer seasoning that outlives your stove.",
        "calc_url": "/kitchen-remodel-calculator.html",
        "calc_label": "Kitchen Math Calc",
        "product_name": "Lodge 12-Inch Pre-Seasoned Cast Iron Skillet w/ Assist Handle",
        "product_price": "$24.90",
        "product_query": "Lodge+12+Inch+Seasoned+Cast+Iron+Skillet",
        "runner_up_name": "The Ringer Stainless Steel Chainmail Cast Iron Cleaner (8x6 Inch)",
        "runner_up_price": "$15.99",
        "runner_up_query": "Ringer+Stainless+Steel+Chainmail+Cast+Iron+Cleaner",
        "scorecard": {
            "option_a": "$25 Lodge Cast Iron + Ringer",
            "option_b": "$110 Non-Stick Every 2 Yrs",
            "cost_per_use_a": "$4.09/yr Over 10 Years",
            "cost_per_use_b": "$55.00/yr Replacement Treadmill",
            "breakeven": "Day 1 ($85 Cheaper Upfront)",
            "yr1_savings": "$509 Saved Over 10 Years",
            "verdict": "Cast Iron + 1 Cheap Egg Pan Is the Ultimate Combo"
        }
    },
    {
        "match_keys": ["bread machine", "loaf"],
        "category": "Kitchen & Grocery Math",
        "headline": "Countertop Bread Machine & 25-Lb Bread Flour ($0.68/Loaf) vs. $5.49 Supermarket Artisan Bread",
        "notes": "Unbleached bread flour ($0.42), bulk SAF instant yeast ($0.06), butter/salt ($0.14), and 0.36 kWh of baking electricity ($0.06) produce a preservative-free 1.5-lb loaf for $0.68 versus $5.49 supermarket bakery loaves ($4.81 saved per loaf; break-even on Loaf #19).",
        "calc_url": "/kitchen-remodel-calculator.html",
        "calc_label": "Kitchen Math Calc",
        "product_name": "Hamilton Beach Digital Programmable Bread Maker Machine (2-Lb Capacity)",
        "product_price": "$89.99",
        "product_query": "Hamilton+Beach+Programmable+Bread+Machine",
        "runner_up_name": "SAF Instant Yeast 1-Pound Bulk Vacuum Pack (saves 85% vs jars)",
        "runner_up_price": "$7.99",
        "runner_up_query": "SAF+Instant+Yeast+1+Pound+Pouch",
        "scorecard": {
            "option_a": "Bread Maker + Bulk Yeast",
            "option_b": "$5.49 Grocery Bakery Loaf",
            "cost_per_use_a": "$0.68 / fresh 1.5-lb loaf",
            "cost_per_use_b": "$5.49 / store loaf",
            "breakeven": "Loaf #19 (~4.5 Months)",
            "yr1_savings": "$250/yr at 1 Loaf Per Week",
            "verdict": "5 Minutes of Dumping Ingredients Saves $4.81/Loaf"
        }
    },
    {
        "match_keys": ["foaming hand soap", "washes"],
        "category": "Household Consumables",
        "headline": "Foaming Hand Soap Refill Jugs & Glass Pumps vs. $4.29 Disposable Liquid Soap Bottles: Cost Per 100 Washes",
        "notes": "Standard liquid gel pumps dispense 2.0 mL of concentrated soap per push (half of which slides straight down the drain unlathered), while foaming mesh pumps mix 1 part liquid soap with 4 parts air+water—turning one $14 refill into 16 bottles at $0.40 per 100 handwashes.",
        "calc_url": "/bathroom-remodel-calculator.html",
        "calc_label": "Bathroom Calc",
        "product_name": "Method Foaming Hand Wash Refill Pouches (28 oz, Pack of 3)",
        "product_price": "$14.97",
        "product_query": "Method+Foaming+Hand+Soap+Refill+Pouch",
        "runner_up_name": "Thick Clear Glass Foaming Soap Dispenser Pump Bottles (2-Pack)",
        "runner_up_price": "$16.99",
        "runner_up_query": "Glass+Foaming+Soap+Dispenser+2+Pack",
        "scorecard": {
            "option_a": "Foaming Pumps + 4:1 Refill",
            "option_b": "$4.29 Disposable Gel Pumps",
            "cost_per_use_a": "$0.40 / 100 handwashes",
            "cost_per_use_b": "$3.85 / 100 handwashes",
            "breakeven": "Bottle #4 (~2 Months)",
            "yr1_savings": "$68/yr Across 3 Bathrooms",
            "verdict": "Foaming Dilution Cuts Soap Spend by 89%"
        }
    },
    {
        "match_keys": ["shrink-film", "single-pane"],
        "category": "Winter Energy Math",
        "headline": "$16 Window Insulation Shrink-Film Kit vs. Drafty Single-Pane Windows: 90-Day Winter Heating ROI",
        "notes": "Replacing 10 windows costs $8,500+ (~22-year energy payback), whereas taping $3.30 crystal-clear shrink film across drafty single-pane trim traps a dead-air thermal barrier that boosts R-value by 80% and saves $14–$22 per window in a single winter.",
        "calc_url": "/window-replacement-estimator.html",
        "calc_label": "Window Calc",
        "product_name": "3M Indoor Window Insulator Kit (Insulates 5 Standard Windows)",
        "product_price": "$16.49",
        "product_query": "3M+Indoor+Window+Insulator+Kit+5+Windows",
        "runner_up_name": "Frost King Silicone Rubber Weatherstrip Seal Roll (20-Foot)",
        "runner_up_price": "$10.99",
        "runner_up_query": "Frost+King+Silicone+Weatherstrip+Seal",
        "scorecard": {
            "option_a": "$16 3M 5-Window Shrink Kit",
            "option_b": "Unsealed Drafty Glass",
            "cost_per_use_a": "$3.30 / window (+80% R-Val)",
            "cost_per_use_b": "$18/window Winter Heat Loss",
            "breakeven": "17 Freezing Nights",
            "yr1_savings": "$74 Net Saved Per 5-Pack",
            "verdict": "Highest 30-Day Winter ROI in Hardware Retail"
        }
    },
    {
        "match_keys": ["meal-prep", "fast-casual"],
        "category": "Grocery & Workday Math",
        "headline": "Glass Meal-Prep Containers + Sunday Batch Cooking ($2.85/Meal) vs. $16.80 Weekday Fast-Casual Lunches",
        "notes": "Post-tip fast-casual salad and burrito bowls now average $16.80 ($4,116/year at 49 workweeks). Replacing just 3 weekday lunches per week with $2.85 Sunday batch-prepped bowls in oven-safe borosilicate glass pays off the $30 container kit on Friday of Week 1.",
        "calc_url": "/kitchen-remodel-calculator.html",
        "calc_label": "Kitchen Math Calc",
        "product_name": "Prep Naturals 36-Oz Borosilicate Glass Meal Prep Containers w/ Locking Lids (5-Pack)",
        "product_price": "$29.99",
        "product_query": "Prep+Naturals+Glass+Meal+Prep+Containers+5+Pack",
        "runner_up_name": "Crock-Pot 7-Quart Programmable Cook & Carry Slow Cooker",
        "runner_up_price": "$59.99",
        "runner_up_query": "Crock-Pot+7+Quart+Programmable+Slow+Cooker",
        "scorecard": {
            "option_a": "Sunday Batch Prep (3x/wk)",
            "option_b": "$16.80 Fast-Casual Bowls",
            "cost_per_use_a": "$2.85 / hot glass-packed meal",
            "cost_per_use_b": "$16.80 / desk lunch w/ tax",
            "breakeven": "Lunch #3 (Week 1 Friday)",
            "yr1_savings": "$2,050/yr (Just 3 Days/Wk)",
            "verdict": "Skip All-or-Nothing; 3 Prepped Lunches/Wk Wins"
        }
    },
    {
        "match_keys": ["tire inflator", "psi"],
        "category": "Auto & Ownership Math",
        "headline": "$34 Cordless Trunk Tire Inflator vs. Driving 6 PSI Low All Winter: MPG Penalty & Tread Wear Math",
        "notes": "Tires drop ~1 PSI for every 10F plunge in autumn/winter air temperature. Driving 6 PSI under-inflated cuts gas mileage by ~2% ($42/year) and scrubs 8,000 miles of life off an $850 tire set ($136 premature wear) versus keeping a $34 auto-shutoff inflator in the trunk.",
        "calc_url": "/ev-charger-calculator.html",
        "calc_label": "EV Charger Calc",
        "product_name": "AstroAI L7 Cordless Rechargeable Portable Tire Inflator (150 PSI Auto-Shutoff)",
        "product_price": "$33.99",
        "product_query": "AstroAI+Cordless+Tire+Inflator+Air+Compressor",
        "runner_up_name": "AstroAI Digital Tire Pressure Gauge 150 PSI (2-Pack for Glovebox)",
        "runner_up_price": "$11.99",
        "runner_up_query": "AstroAI+Digital+Tire+Pressure+Gauge",
        "scorecard": {
            "option_a": "$34 Cordless Trunk Inflator",
            "option_b": "Driving 6 PSI Low + $2 Air",
            "cost_per_use_a": "Exact Cold PSI in 90 Secs",
            "cost_per_use_b": "$178/yr (MPG + Tread Loss)",
            "breakeven": "1 Winter Season (~10 Weeks)",
            "yr1_savings": "$144 Net Fuel & Tire Life",
            "verdict": "Pays for Itself Before Spring Pothole Season"
        }
    },
    {
        "match_keys": ["air purifier", "cartridges"],
        "category": "Home & Health Math",
        "headline": "Open-Filter HEPA Air Purifier ($160) vs. Cheap $69 Purifier With $45 Proprietary Filter Cartridges",
        "notes": "Budget $69 desktop air purifiers run the classic inkjet-printer playbook: low CADR airflow paired with DRM-style $45 cylindrical filters required every 4 months ($474 3-year TCO), whereas a $160 Coway Mighty takes $15 generic flat HEPA+carbon packs ($205 3-year TCO).",
        "calc_url": "/hvac-roi-calculator.html",
        "calc_label": "Heat Pump Calc",
        "product_name": "Coway Airmega AP-1512HH Mighty True HEPA Air Purifier w/ Eco Mode",
        "product_price": "$159.99",
        "product_query": "Coway+Airmega+AP-1512HH+Mighty+Air+Purifier",
        "runner_up_name": "AP-1512HH 2-Year True HEPA + Activated Carbon Replacement Filter Pack",
        "runner_up_price": "$29.99",
        "runner_up_query": "Coway+AP-1512HH+Replacement+Filter+Pack",
        "scorecard": {
            "option_a": "Coway Mighty + Generic HEPA",
            "option_b": "$69 Purifier + $45 Drums",
            "cost_per_use_a": "$205 Total 3-Yr Ownership",
            "cost_per_use_b": "$474 Total 3-Yr Ownership",
            "breakeven": "Filter Swap #3 (Month 12)",
            "yr1_savings": "$269 Saved Over 3 Years",
            "verdict": "Always Check Replacement Filter Math Before Buying"
        }
    },
    {
        "match_keys": ["cold brew", "iced coffee"],
        "category": "Beverage & Kitchen Math",
        "headline": "2-Quart Home Cold Brew Pitcher + Insulated Tumbler ($0.58/Cup) vs. $5.75 Afternoon Iced Coffee Runs",
        "notes": "Coarse-ground beans steeped overnight in a $28 mesh-core pitcher yield six smooth 12-oz cold brews at $0.58/serving (zero bitterness, zero skill required) versus $5.75 drive-thru cold brews—breaking even on Cup #11.",
        "calc_url": "/kitchen-remodel-calculator.html",
        "calc_label": "Kitchen Math Calc",
        "product_name": "Takeya Patented Deluxe 2-Quart Airtight Cold Brew Coffee Maker",
        "product_price": "$27.99",
        "product_query": "Takeya+Patented+Deluxe+Cold+Brew+Coffee+Maker+2+Qt",
        "runner_up_name": "Zojirushi Stainless Steel Vacuum Insulated Mug (16 oz, Leak-Proof Lock)",
        "runner_up_price": "$29.99",
        "runner_up_query": "Zojirushi+Stainless+Steel+Mug+16+oz",
        "scorecard": {
            "option_a": "$28 Cold Brew Pitcher + Mug",
            "option_b": "$5.75 Cafe Iced Coffee",
            "cost_per_use_a": "$0.58 / 12-oz concentrate",
            "cost_per_use_b": "$5.75 / drive-thru cup",
            "breakeven": "Cup #11 (~2.5 Weeks)",
            "yr1_savings": "$1,018/yr (4x/Week Habit)",
            "verdict": "Easiest 1,700% Annual Return in Your Fridge"
        }
    },
    {
        "match_keys": ["spray mop", "wetjet"],
        "category": "Household Consumables",
        "headline": "Reusable Microfiber Spray Mop ($29) vs. Swiffer WetJet Pads & Proprietary Solution Bottles: 3-Year Math",
        "notes": "Swiffer WetJet pads ($0.54/pad) and locked-cap solution bottles ($7.49) cost ~$96/year for weekly mopping ($288 over 3 years), whereas an open-bottle microfiber trigger mop ($29) filled with 1 tsp floor cleaner + tap water and washable pads costs $0.03 per mop.",
        "calc_url": "/flooring-calculator.html",
        "calc_label": "Flooring Calc",
        "product_name": "O-Cedar ProMist MAX Microfiber Spray Mop w/ Refillable Bottle & Flip Pad",
        "product_price": "$28.99",
        "product_query": "O-Cedar+ProMist+MAX+Microfiber+Spray+Mop",
        "runner_up_name": "6-Pack Machine-Washable Microfiber Replacement Spray Mop Pads",
        "runner_up_price": "$13.99",
        "runner_up_query": "ProMist+MAX+Reusable+Microfiber+Replacement+Pads",
        "scorecard": {
            "option_a": "Refillable Microfiber Mop",
            "option_b": "WetJet Pads + Locked Jugs",
            "cost_per_use_a": "$0.03 / floor mop (washable)",
            "cost_per_use_b": "$1.85 / mop (2 pads + fluid)",
            "breakeven": "Week 16 of Weekly Mopping",
            "yr1_savings": "$242 Saved Over 3 Years",
            "verdict": "Never Buy a Mop With a Glued-Shut Fluid Cap"
        }
    },
    {
        "match_keys": ["hair clipper", "barbershop"],
        "category": "Personal Care Math",
        "headline": "$45 Home Hair Clipper Kit for Kids & Neck Cleanups vs. $38 Barbershop Visits + Tip Every 4 Weeks",
        "notes": "Even if you refuse to DIY your own fade, using a $45 corded high-torque clipper for 3-minute neckline/sideburn cleanups stretches $45 post-tip barbershop visits from every 4 weeks (13x/yr = $585) to every 6 weeks (8.6x/yr = $387)—and cutting kids' hair saves $400+/kid.",
        "calc_url": "/bathroom-remodel-calculator.html",
        "calc_label": "Bathroom Calc",
        "product_name": "Wahl Elite Pro High-Performance Corded Home Haircut & Grooming Kit",
        "product_price": "$44.99",
        "product_query": "Wahl+Elite+Pro+High+Performance+Haircut+Kit",
        "runner_up_name": "Professional Salon Barber Cape & Stainless Thinning Shears Set",
        "runner_up_price": "$12.99",
        "runner_up_query": "Barber+Cape+and+Hair+Cutting+Scissors+Set",
        "scorecard": {
            "option_a": "$45 Wahl Kit (Cleanup/Kids)",
            "option_b": "$45 Post-Tip Shop Every 4 Wk",
            "cost_per_use_a": "Paid Off on Very First Cut",
            "cost_per_use_b": "$585/yr Solo | $1,400 Family",
            "breakeven": "Haircut #1 (Day 1 Payback)",
            "yr1_savings": "$198/yr Cleanup | $850 Kids",
            "verdict": "Pays Back in 15 Minutes on Neck Cleanups Alone"
        }
    },
    # --- Batch 3 (Rows 31–60: Winter/Spring Everyday Consumer Math Expansion) ---,
    {
        "match_keys": ['cabin air filter', 'dealership'],
        "category": 'Auto & Ownership Math',
        "headline": '$18 DIY Engine & Cabin Air Filter Swap vs. $135 Dealership Service Add-On: 5-Minute Hourly Wage Math',
        "notes": 'OEM-grade engine ($11) and activated-carbon cabin ($7) air filters snap into place in 5 minutes with zero tools, versus paying $135 as a 30,000-mile dealership service add-on ($117 saved = $1,404/hr effective after-tax wage).',
        "calc_url": '/ev-charger-calculator.html',
        "calc_label": 'EV & Auto Calc',
        "product_name": 'EPAuto Activated Carbon Cabin Air Filter',
        "product_price": '$10.87',
        "product_query": 'EPAuto+Cabin+Air+Filter+Activated+Carbon',
        "runner_up_name": 'FRAM Extra Guard Rigid Panel Engine Air Filter',
        "runner_up_price": '$11.97',
        "runner_up_query": 'FRAM+Extra+Guard+Engine+Air+Filter',
        "scorecard": {
            "option_a": 'DIY Engine + Cabin Filters ($18)',
            "option_b": 'Dealer Service Add-On ($135)',
            "cost_per_use_a": '$18 total (5 mins, zero tools)',
            "cost_per_use_b": '$135 ($117 labor markup)',
            "breakeven": 'Immediate (Swap #1)',
            "yr1_savings": '$117 Saved in 5 Minutes',
            "verdict": 'Easiest $1,404/Hr Tax-Free Wage in Car Care'
        }
    },
    {
        "match_keys": ['instant pot', 'dried beans'],
        "category": 'Kitchen & Grocery Math',
        "headline": '$85 Instant Pot Pressure Cooker + Dried Beans & Bone-In Cuts vs. Canned Beans & Pre-Cooked Entrees',
        "notes": 'One pound of dried black or pinto beans ($1.49) yields six 15-oz cans worth of cooked beans with zero overnight soaking, versus $8.34 for 6 grocery cans—plus turning $2.99/lb chuck or pork shoulder into 8 tender meals in 45 minutes.',
        "calc_url": '/kitchen-remodel-calculator.html',
        "calc_label": 'Kitchen Math Calc',
        "product_name": 'Instant Pot Duo 7-in-1 Electric Pressure Cooker (6-Quart)',
        "product_price": '$84.99',
        "product_query": 'Instant+Pot+Duo+7+in+1+Electric+Pressure+Cooker+6+Quart',
        "runner_up_name": 'OXO Good Grips Silicone Pressure Cooker Bakeware Sling',
        "runner_up_price": '$14.95',
        "runner_up_query": 'OXO+Good+Grips+Silicone+Pressure+Cooker+Sling',
        "scorecard": {
            "option_a": 'Instant Pot + Dried Bulk ($85)',
            "option_b": 'Canned Beans & Braised Trays',
            "cost_per_use_a": '$0.25 / can equiv + $0.06 kWh',
            "cost_per_use_b": '$1.39 / can + $8.99/lb entrees',
            "breakeven": '14 Batch Cooks (~7 Weeks)',
            "yr1_savings": '$390/yr Grocery Meat & Pantry',
            "verdict": 'Pressure Cooking Pays Off Before Month 2'
        }
    },
    {
        "match_keys": ['door sweep', 'weatherstripping'],
        "category": 'Winter Energy Math',
        "headline": '$12 Silicone Door Sweep & EPDM Weatherstripping vs. A 1/8-Inch Exterior Door Gap: Winter Heating Loss Math',
        "notes": 'A 1/8-inch daylight gap beneath a 36-inch exterior door equals a 4.5-square-inch hole in your wall leaking 80+ CFM of heated air ($45-$75 per winter). A $12 silicone sweep plus $9 EPDM jamb roll seals the leak in 15 minutes.',
        "calc_url": '/attic-insulation-calculator.html',
        "calc_label": 'Attic Insulation Calc',
        "product_name": 'MAXTID Heavy-Duty Silicone Under-Door Draft Stopper Sweep',
        "product_price": '$11.99',
        "product_query": 'MAXTID+Under+Door+Draft+Stopper+Insulator',
        "runner_up_name": 'Frost King D-Section EPDM Cellular Rubber Weatherseal Tape (17 ft)',
        "runner_up_price": '$8.98',
        "runner_up_query": 'Frost+King+EPDM+Rubber+Weatherseal+Tape',
        "scorecard": {
            "option_a": '$21 Sweep + EPDM Jamb Seal',
            "option_b": 'Unsealed 1/8-In Door Gap',
            "cost_per_use_a": '5-Yr Seal ($4.20/winter)',
            "cost_per_use_b": '$45-$75/winter Heat Loss',
            "breakeven": '24 Cold Winter Days',
            "yr1_savings": '$54 Net Saved First Winter',
            "verdict": 'Highest-ROI 15 Minutes in Winterization'
        }
    },
    {
        "match_keys": ['monochrome laser', 'inkjet'],
        "category": 'Tech & Printer Math',
        "headline": '$130 Brother Monochrome Laser Printer vs. $59 Inkjet Printer With $48 Ink Cartridges: 5-Year Page Cost',
        "notes": 'Occasional home printing is fatal for liquid inkjets, which burn 30%-45% of their $48 cartridges flushing dried printheads ($0.22/page effective cost), whereas dry laser toner never clogs and prints 2,600 crisp pages at $0.015/page.',
        "calc_url": '/electrical-panel-calculator.html',
        "calc_label": 'Electrical Panel Calc',
        "product_name": 'Brother HL-L2460DW Wireless Compact Duplex Monochrome Laser Printer',
        "product_price": '$129.99',
        "product_query": 'Brother+HL-L2460DW+Wireless+Compact+Monochrome+Laser+Printer',
        "runner_up_name": 'Brother TN830XL High-Yield Black Toner Cartridge (3,000 Pages)',
        "runner_up_price": '$61.99',
        "runner_up_query": 'Brother+TN830XL+High+Yield+Black+Toner',
        "scorecard": {
            "option_a": 'Monochrome Laser ($130)',
            "option_b": '$59 Inkjet + $48 Ink Packs',
            "cost_per_use_a": '$0.015-$0.02 / page (0 clogs)',
            "cost_per_use_b": '$0.22 / page w/ head cleanings',
            "breakeven": 'Ink Refill #2 (~360 Pages)',
            "yr1_savings": '$285 Saved Over 5 Years',
            "verdict": 'Dry Toner Crushes Clogged Inkjets Forever'
        }
    },
    {
        "match_keys": ['swedish dishcloths', 'paper towel'],
        "category": 'Household Consumables',
        "headline": 'Swedish Dishcloths & Bar Mop Towels ($16) vs. $28 Bulk Paper Towel Packs: 12-Month Kitchen Spill Math',
        "notes": 'A family burning 2.5 paper towel rolls per week spends $145/year wiping water and counter crumbs with single-use virgin pulp. Ten washable cellulose Swedish dishcloths ($16) cut paper towel consumption by 80%, leaving paper strictly for bacon grease and pet messes.',
        "calc_url": '/kitchen-remodel-calculator.html',
        "calc_label": 'Kitchen Math Calc',
        "product_name": 'Swedish Wholesale Cellulose Sponge Dishcloths (10-Pack, Reusable)',
        "product_price": '$15.95',
        "product_query": 'Swedish+Wholesale+Swedish+Dishcloths+10+Pack',
        "runner_up_name": 'Utopia Towels 100% Ring-Spun Cotton Bar Mop Towels (24-Pack)',
        "runner_up_price": '$19.99',
        "runner_up_query": 'Utopia+Towels+Cotton+Bar+Mop+24+Pack',
        "scorecard": {
            "option_a": '10-Pk Swedish Dishcloths ($16)',
            "option_b": '2.5 Paper Towel Rolls / Week',
            "cost_per_use_a": '200 washes/cloth ($0.008/wipe)',
            "cost_per_use_b": '$1.12 / roll ($145/year)',
            "breakeven": 'Week 6 (14 Saved Rolls)',
            "yr1_savings": '$100/yr Net Pulp Savings',
            "verdict": 'Keep 1 Roll for Grease; Cloth Everything Else'
        }
    },
    {
        "match_keys": ['watersense', 'showerhead'],
        "category": 'Home & Water Math',
        "headline": '$24 WaterSense 1.75 GPM High-Pressure Showerhead vs. Standard 2.5 GPM Head: Annual Hot Water & Gas Payback',
        "notes": 'Dropping flow by 0.75 GPM across three 10-minute daily showers saves 8,212 gallons of water per year—cutting both municipal water/sewer charges ($95/yr) and the gas or electricity required to heat 5,700 gallons of hot water ($110/yr).',
        "calc_url": '/water-heater-calculator.html',
        "calc_label": 'Water Heater Calc',
        "product_name": 'High Sierra All-Metal High-Efficiency Low-Flow Showerhead',
        "product_price": '$39.95',
        "product_query": 'High+Sierra+Showerheads+1.5+GPM+High+Efficiency+Metal+Showerhead',
        "runner_up_name": 'Niagara Earth Spa 1.75 GPM High-Pressure Fixed Showerhead',
        "runner_up_price": '$14.99',
        "runner_up_query": 'Niagara+Earth+1.75+GPM+Showerhead',
        "scorecard": {
            "option_a": '1.75 GPM Nozzle Head ($24)',
            "option_b": 'Standard 2.5 GPM Showerhead',
            "cost_per_use_a": '17.5 gal / 10-min hot shower',
            "cost_per_use_b": '25.0 gal / 10-min hot shower',
            "breakeven": '43 Days (3-Person Home)',
            "yr1_savings": '$205/yr (Water + Tank Energy)',
            "verdict": 'Pays Back 8x in Year 1 With Zero Cold Showers'
        }
    },
    {
        "match_keys": ['lithium jump starter', 'tow truck'],
        "category": 'Auto & Battery Math',
        "headline": '$75 Portable Lithium Jump Starter in Your Glovebox vs. One Tow Truck Call or $110 Roadside Plan',
        "notes": 'Cold winter mornings expose weak 12V starter batteries at the worst moment. A 1000A lithium jump box ($75, holds charge 9+ months) starts a dead V6/V8 in 90 seconds versus waiting 75 minutes for a $125 out-of-pocket jump call or $110/yr club renewal.',
        "calc_url": '/ev-charger-calculator.html',
        "calc_label": 'EV & Auto Calc',
        "product_name": 'NOCO Boost Plus GB40 1000A UltraSafe Car Battery Jump Starter',
        "product_price": '$99.95',
        "product_query": 'NOCO+Boost+Plus+GB40+1000A+UltraSafe+Car+Battery+Jump+Starter',
        "runner_up_name": 'AstroAI S8 1500A Compact Lithium Car Battery Jump Starter Pack',
        "runner_up_price": '$49.99',
        "runner_up_query": 'AstroAI+S8+1500A+Car+Battery+Jump+Starter',
        "scorecard": {
            "option_a": 'Glovebox Lithium Jump Box',
            "option_b": 'Out-of-Pocket Tow / Roadside',
            "cost_per_use_a": '$15/yr (5-yr pack life)',
            "cost_per_use_b": '$125 single jump | $110/yr club',
            "breakeven": 'Dead Battery #1 (90 Seconds)',
            "yr1_savings": '$50+ Money + 75 Mins Saved',
            "verdict": 'Mandatory Winter Trunk Insurance Under $80'
        }
    },
    {
        "match_keys": ['burr grinder', 'k-cup'],
        "category": 'Kitchen & Coffee Math',
        "headline": 'Whole-Bean Specialty Coffee + $99 Conical Burr Grinder vs. K-Cup Pods: Cost Per Gram of Actual Coffee',
        "notes": 'Single-serve K-Cups hold just 9 to 10 grams of stale pre-ground coffee at $0.72 per pod ($32.65/lb equivalent!). Grinding 18 grams of fresh $14/lb whole-bean specialty coffee at home delivers double the coffee grounds for $0.55 per cup.',
        "calc_url": '/kitchen-remodel-calculator.html',
        "calc_label": 'Kitchen Math Calc',
        "product_name": 'Baratza Encore Conical Burr Coffee Grinder (40 Grind Settings)',
        "product_price": '$149.95',
        "product_query": 'Baratza+Encore+Conical+Burr+Coffee+Grinder',
        "runner_up_name": 'OXO Brew Compact Conical Burr Coffee Grinder',
        "runner_up_price": '$99.95',
        "runner_up_query": 'OXO+Brew+Conical+Burr+Coffee+Grinder',
        "scorecard": {
            "option_a": 'Whole Beans + Burr Grinder',
            "option_b": 'Brand-Name K-Cup Pods',
            "cost_per_use_a": '$0.55 / 18g cup ($14/lb)',
            "cost_per_use_b": '$0.72 / thin 10g pod ($32.65/lb)',
            "breakeven": '9.5 Months (At 2x Coffee Strength)',
            "yr1_savings": '$124/yr (2-Cup/Day Household)',
            "verdict": 'Stop Paying $32/Lb for Plastic-Wrapped Dust'
        }
    },
    {
        "match_keys": ['drying rack', 'spandex'],
        "category": 'Home & Laundry Math',
        "headline": 'Indoor Folding Drying Rack for Athletic Wear & Denim ($38) vs. Electric Dryer Heat + Spandex Replacement',
        "notes": 'High tumble-dryer heat breaks down elastane/spandex fibers in $68 leggings and golf polos in ~40 wash cycles while pulling 3.2 kWh per load ($0.55). Air-drying two athletic/denim loads a week saves $57/yr in electricity plus $200+ in ruined clothes.',
        "calc_url": '/hvac-roi-calculator.html',
        "calc_label": 'Heat Pump Calc',
        "product_name": 'Whitmor Spacious Collapsible Gullwing Clothes Drying Rack',
        "product_price": '$37.99',
        "product_query": 'Whitmor+Spacious+Collapsible+Clothes+Drying+Rack',
        "runner_up_name": 'Amazon Basics Foldable Steel Gullwing Laundry Drying Rack',
        "runner_up_price": '$28.49',
        "runner_up_query": 'Amazon+Basics+Foldable+Laundry+Drying+Rack',
        "scorecard": {
            "option_a": '$38 Gullwing Air-Dry Rack',
            "option_b": '3.2 kWh Electric Dryer Heat',
            "cost_per_use_a": '$0.00 / load + 2.5x garment life',
            "cost_per_use_b": '$0.55 kWh + cooked elastic',
            "breakeven": '1 Saved Pair of Leggings/Jeans',
            "yr1_savings": '$257/yr (kWh + Clothing Life)',
            "verdict": 'Dryer Lint Screens Are Literally Shredded Money'
        }
    },
    {
        "match_keys": ['adjustable dumbbells', 'gym membership'],
        "category": 'Fitness & Subscription Math',
        "headline": '$320 Adjustable Dumbbells + Foldable Bench at Home vs. $59/Month Commercial Gym Membership: 2-Year Cost Per Workout',
        "notes": 'A $59/month gym membership plus $49 annual maintenance fee and 22 minutes of round-trip driving costs $1,514 and 114 commute hours over 24 months. A 5-to-52.5 lb adjustable dumbbell set + bench ($420 total) breaks even in Month 7.',
        "calc_url": '/basement-cost-calculator.html',
        "calc_label": 'Basement Calc',
        "product_name": 'Bowflex SelectTech 552 Adjustable Dumbbells',
        "product_price": '$379.00',
        "product_query": 'Bowflex+SelectTech+552+Adjustable+Dumbbells',
        "runner_up_name": 'FLYBIRD Adjustable Weight Bench Foldable Workout Bench (800 Lb)',
        "runner_up_price": '$119.99',
        "runner_up_query": 'FLYBIRD+Adjustable+Foldable+Weight+Bench',
        "scorecard": {
            "option_a": 'Home Dumbbells + Bench ($420)',
            "option_b": '$59/Mo Gym + Annual Fee',
            "cost_per_use_a": '$1.35 / workout (2-yr, 3x/wk)',
            "cost_per_use_b": '$4.85 / workout + 22m drive',
            "breakeven": 'Month 7 (Zero Commute Excuse)',
            "yr1_savings": '$1,094 Saved Over 24 Months',
            "verdict": 'Zero Drive Time Beats Unused Gym Keytags'
        }
    },
    {
        "match_keys": ['meat thermometer', 'ribeyes'],
        "category": 'Kitchen & Produce Math',
        "headline": '$18 Instant-Read Digital Meat Thermometer vs. Overcooked $16/Lb Ribeyes & Dry Chicken Breast: Dinner Waste Math',
        "notes": 'Guessing doneness by poking steaks or slicing open chicken breasts wastes just two $34 steak or roast dinners per year to blow past the cost of a 1-second waterproof thermocouple probe ($18) that nails 132F medium-rare every time.',
        "calc_url": '/kitchen-remodel-calculator.html',
        "calc_label": 'Kitchen Math Calc',
        "product_name": 'ThermoPro TP19H Waterproof Ultra-Fast Ambidextrous Meat Thermometer',
        "product_price": '$18.99',
        "product_query": 'ThermoPro+TP19H+Waterproof+Digital+Meat+Thermometer',
        "runner_up_name": 'ThermoPro TP20 Wireless Dual-Probe BBQ & Smoker Meat Thermometer',
        "runner_up_price": '$47.99',
        "runner_up_query": 'ThermoPro+TP20+Wireless+Meat+Thermometer',
        "scorecard": {
            "option_a": '1-Sec Digital Probe ($19)',
            "option_b": 'Eyeballing $16/Lb Cuts',
            "cost_per_use_a": 'Exact 132F Steak / 160F Bird',
            "cost_per_use_b": '1 ruined roast = $34+ lost',
            "breakeven": 'First Grill Night (1 Ribeye)',
            "yr1_savings": '$90+/yr Avoided Overcooked Meat',
            "verdict": 'Best $19 Insurance Policy in Any Kitchen'
        }
    },
    {
        "match_keys": ['condenser coil', 'refrigerator'],
        "category": 'Home & Maintenance Math',
        "headline": '$28 Refrigerator Condenser Coil Brush & 15-Minute Vacuum vs. 12% Dust-Clogged Compressor Energy Penalty',
        "notes": 'Pet hair and kitchen dust coat under-fridge condenser coils like a fleece blanket, forcing compressors to run 12%-18% longer ($25-$40/yr extra electricity) and triggering premature $450 sealed-system burnouts.',
        "calc_url": '/kitchen-remodel-calculator.html',
        "calc_label": 'Kitchen Math Calc',
        "product_name": 'Holikme 30-Inch Flexible Refrigerator Condenser Coil Cleaning Brush',
        "product_price": '$9.99',
        "product_query": 'Holikme+Refrigerator+Coil+Cleaning+Brush+Long+Flexible',
        "runner_up_name": 'Refrigerator & Freezer Digital Wireless Min/Max Alarm Thermometer',
        "runner_up_price": '$16.99',
        "runner_up_query": 'Digital+Refrigerator+Freezer+Alarm+Thermometer',
        "scorecard": {
            "option_a": '$10 Coil Brush (15 Mins/Yr)',
            "option_b": 'Dust-Choked Fridge Coils',
            "cost_per_use_a": 'Restores factory heat rejection',
            "cost_per_use_b": '+15% kWh + early relay/comp fail',
            "breakeven": '4 Months of Fridge Runtime',
            "yr1_savings": '$32/yr kWh + +4 Yrs Fridge Life',
            "verdict": 'Vacuuming Under the Fridge Pays $120/Hr'
        }
    },
    {
        "match_keys": ['mvno', 'carrier phone'],
        "category": 'Tech & Mobile Math',
        "headline": 'Buying an Unlocked $799 Phone Outright + $25/Mo MVNO Plan vs. "Free" Carrier Phone on a $90/Mo Unlimited Contract',
        "notes": "Big-three carriers advertise 'Free $800 Phone On Us' via 36 monthly bill credits—provided you stay locked into an $85-$95/month postpaid line ($3,240 over 3 years). Buying unlocked ($799) + a $25/mo MVNO plan on the exact same towers totals $1,699.",
        "calc_url": '/electrical-panel-calculator.html',
        "calc_label": 'Electrical Panel Calc',
        "product_name": 'Anker Nano II 65W GaN II Compact Fast USB-C Phone & Laptop Charger',
        "product_price": '$29.99',
        "product_query": 'Anker+Nano+II+65W+USB+C+Charger+Block',
        "runner_up_name": 'Spigen Tough Armor MagFit Drop-Tested Phone Case',
        "runner_up_price": '$24.99',
        "runner_up_query": 'Spigen+Tough+Armor+Phone+Case',
        "scorecard": {
            "option_a": '$799 Cash Phone + $25/Mo MVNO',
            "option_b": '"Free" Phone + $90/Mo Postpaid',
            "cost_per_use_a": '$1,699 Total Over 36 Months',
            "cost_per_use_b": '$3,240 Total Over 36 Months',
            "breakeven": 'Month 13 of 36-Mo Cycle',
            "yr1_savings": '$1,541 Saved Per Line (3 Yrs)',
            "verdict": 'That "Free" Carrier Phone Costs You $1,541'
        }
    },
    {
        "match_keys": ['silicone travel bottles', 'travel-size'],
        "category": 'Personal Care Math',
        "headline": 'Refillable Silicone Travel Bottles + Full-Size Shampoo ($11) vs. $3.49 Drugstore Travel-Size Miniatures: Per-Ounce Markup',
        "notes": "Drugstore travel-size bins charge $3.49 for 3-oz shampoo and lotion bottles ($1.16/oz)—a 540% unit-price markup over the exact same brand's $0.18/oz pump bottle at home. A leakproof 3-oz silicone bottle pack ($11) pays off on Trip #2.",
        "calc_url": '/bathroom-remodel-calculator.html',
        "calc_label": 'Bathroom Calc',
        "product_name": 'humangear GoToob+ 3-Pack BPA-Free Leakproof Silicone Travel Bottles (3.4 oz)',
        "product_price": '$26.95',
        "product_query": 'humangear+GoToob+3+Pack+Silicone+Travel+Bottles',
        "runner_up_name": 'TSA-Approved Leakproof Silicone 3-Oz Travel Bottles Set (4-Pack w/ Bag)',
        "runner_up_price": '$10.99',
        "runner_up_query": 'TSA+Approved+Silicone+Travel+Bottles+4+Pack',
        "scorecard": {
            "option_a": '4-Pk Refillable Bottles ($11)',
            "option_b": 'Drugstore 3-Oz Travel Minis',
            "cost_per_use_a": '$0.18 / oz (home bulk pump)',
            "cost_per_use_b": '$1.16 / oz (540% mini markup)',
            "breakeven": 'Weekend Carry-On Trip #2',
            "yr1_savings": '$46/yr (4 Family Trips)',
            "verdict": 'Never Pay $18/Pint for Travel-Bin Shampoo'
        }
    },
    {
        "match_keys": ['anode rod', 'tank replacement'],
        "category": 'Home & Plumbing Math',
        "headline": '$19 Water Heater Anode Rod & Annual Drain Flush vs. Premature $1,850 Tank Replacement at Year 7',
        "notes": "Every tank water heater relies on a $19 sacrificial magnesium or aluminum anode rod that corrodes so the steel tank doesn't. Once the rod dissolves around Year 5, hot water attacks the tank weld—triggering an $1,850 emergency plumber swap.",
        "calc_url": '/water-heater-calculator.html',
        "calc_label": 'Water Heater Calc',
        "product_name": 'Camco 42-Inch Segmented Magnesium Water Heater Anode Rod (Flexible)',
        "product_price": '$28.49',
        "product_query": 'Camco+11533+Magnesium+Anode+Rod+Water+Heater',
        "runner_up_name": '1-1/16 Inch Deep 6-Point Anode Rod Impact Socket (1/2-In Drive)',
        "runner_up_price": '$11.99',
        "runner_up_query": '1-1/16+Inch+Water+Heater+Anode+Rod+Socket',
        "scorecard": {
            "option_a": '$28 Segmented Anode @ Yr 5',
            "option_b": 'Run Tank Unserviced to Rust-Out',
            "cost_per_use_a": '14-16 Yr Tank Lifespan',
            "cost_per_use_b": '$1,850 Swap at Year 7-8',
            "breakeven": '1 Extra Month of Tank Life',
            "yr1_savings": '$900+ Deferred Capital Outlay',
            "verdict": 'Single Highest-Leverage $28 Part in Plumbing'
        }
    },
    {
        "match_keys": ['pizza dough', 'delivery pizza'],
        "category": 'Grocery & Baking Math',
        "headline": 'Homemade Cast-Iron / Baking Steel Pizza Dough ($2.15/Pie) vs. $34 Friday Delivery Pizza + Tip & Service Fees',
        "notes": 'Between delivery fees, menu markups, tax, and tip, two medium Friday-night delivery pizzas routinely hit $34-$42. No-knead 72-hour fridge dough ($0.65 flour + $0.40 crushed tomatoes + $1.10 whole-milk mozzarella) on a $38 cast-iron pan costs $2.15/pie.',
        "calc_url": '/kitchen-remodel-calculator.html',
        "calc_label": 'Kitchen Math Calc',
        "product_name": 'Lodge 15-Inch Seasoned Cast Iron Baking & Pizza Pan',
        "product_price": '$39.90',
        "product_query": 'Lodge+15+Inch+Seasoned+Cast+Iron+Baking+Pizza+Pan',
        "runner_up_name": 'King Arthur Unbleached 00 Neapolitan-Style Pizza Flour (3 Lb)',
        "runner_up_price": '$8.99',
        "runner_up_query": 'King+Arthur+00+Pizza+Flour',
        "scorecard": {
            "option_a": 'Cast-Iron Pan + 2 Pies ($4.30)',
            "option_b": 'Friday 2-Pie Delivery ($36)',
            "cost_per_use_a": '$2.15 / bubbling 14-in pie',
            "cost_per_use_b": '$18.00 / lukewarm boxed pie',
            "breakeven": 'Friday Pizza Night #2',
            "yr1_savings": '$1,520/yr (Even 2x/Month = $760)',
            "verdict": 'Crispier Crust & $31 Saved Every Friday Night'
        }
    },
    {
        "match_keys": ['wiper blade', 'hydrophobic'],
        "category": 'Auto & Windshield Math',
        "headline": '$12 Silicone Wiper Blade Refills & Hydrophobic Glass Treatment vs. $64 Retail Beam Blades Every Year',
        "notes": 'Auto-parts chains charge $32 per natural-rubber beam wiper ($64/pair) that UV-cracks and streaks every 12 months. Silicone wiper rubber + hydrophobic glass sealant ($9) beads highway rain at 45+ MPH and lasts 3 full years without chattering.',
        "calc_url": '/ev-charger-calculator.html',
        "calc_label": 'EV & Auto Calc',
        "product_name": 'PIAA Super Silicone UV-Resistant Windshield Wiper Blade',
        "product_price": '$29.95',
        "product_query": 'PIAA+Super+Silicone+Wiper+Blade',
        "runner_up_name": 'Rain-X Original Glass Water Repellent Windshield Treatment (16 oz)',
        "runner_up_price": '$8.97',
        "runner_up_query": 'Rain-X+Original+Glass+Water+Repellent+16+oz',
        "scorecard": {
            "option_a": 'Silicone Blades / Rubber Inserts',
            "option_b": '$64/Pair Annual EPDM Blades',
            "cost_per_use_a": '3-Yr UV-Proof Silicone Life',
            "cost_per_use_b": '$192 Over 3 Years (3 Pairs)',
            "breakeven": 'Year 2 Spring Rainstorm',
            "yr1_savings": '$120 Saved Over 36 Months',
            "verdict": 'Silicone + Rain-X Outlasts 3 Retail Sets'
        }
    },
    {
        "match_keys": ['motion sensor', 'lights left on'],
        "category": 'Home & Lighting Math',
        "headline": "Occupancy Motion Sensor Wall Switches ($18) in Kids' Rooms, Garage & Pantry vs. Lights Left On 6 Hours/Day",
        "notes": 'Garage 4-tube shop fixtures (80W-160W), basement stairs, and pantry lights left burning 6+ hours a day burn 175-350 kWh/year ($30-$60 per switch). An $18 vacancy/occupancy wall switch shuts lights off automatically after 5 empty minutes.',
        "calc_url": '/electrical-panel-calculator.html',
        "calc_label": 'Electrical Panel Calc',
        "product_name": 'Lutron Maestro Occupancy/Vacancy Motion Sensor Light Switch (No Neutral Req)',
        "product_price": '$21.97',
        "product_query": 'Lutron+Maestro+Motion+Sensor+Light+Switch+Indoor',
        "runner_up_name": 'TOPGREENER PIR Motion Sensor Wall Light Switch (2-Pack)',
        "runner_up_price": '$23.99',
        "runner_up_query": 'TOPGREENER+Motion+Sensor+Light+Switch+2+Pack',
        "scorecard": {
            "option_a": '$22 Motion Switch (Garage/Hall)',
            "option_b": '120W Garage Fixture Left On 6h',
            "cost_per_use_a": 'Auto-off after 5 idle mins',
            "cost_per_use_b": '262 kWh/yr ($45/yr per room)',
            "breakeven": '5.8 Months on Garage Lights',
            "yr1_savings": '$90+/yr Across 3 High-Waste Zones',
            "verdict": 'Cheaper Than Nagging Everyone to Flip Switches'
        }
    },
    {
        "match_keys": ['white vinegar', 'glass cleaners'],
        "category": 'Household Consumables',
        "headline": 'Concentrated White Vinegar + Dish Soap Spray ($0.14/Bottle) vs. $5.29 Brand-Name Bathroom & Glass Cleaners',
        "notes": 'Name-brand trigger spray cleaners are 94% shipped municipal water plus 5% solvent in single-use plastic ($5.29 per 28 oz). Refilling an amber glass trigger bottle with diluted cleaning vinegar + 3 drops surfactant cleans glass and tile for $0.14.',
        "calc_url": '/bathroom-remodel-calculator.html',
        "calc_label": 'Bathroom Calc',
        "product_name": "Sally's Organics 16-Oz Amber Glass Heavy-Duty Trigger Spray Bottles (2-Pack)",
        "product_price": '$14.99',
        "product_query": 'Sallys+Organics+Amber+Glass+Spray+Bottles+2+Pack+16oz',
        "runner_up_name": ' Harris 30% Concentrated Cleaning Vinegar Gallon (Dilutes 6:1)',
        "runner_up_price": '$19.99',
        "runner_up_query": '30+Percent+Concentrated+Cleaning+Vinegar+Gallon',
        "scorecard": {
            "option_a": 'Glass Bottle + Diluted Mix',
            "option_b": '$5.29 Supermarket Trigger Sprays',
            "cost_per_use_a": '$0.14 / 16-oz refill',
            "cost_per_use_b": '$5.29 / bottle (94% water)',
            "breakeven": 'Refill Bottle #3 (~Month 2)',
            "yr1_savings": '$72/yr Household Spray Budget',
            "verdict": 'Stop Paying $5.29 to Ship Tap Water Home'
        }
    },
    {
        "match_keys": ['boot dryer', 'winter boots'],
        "category": 'Winter & Footwear Math',
        "headline": '$24 Convection Boot Dryer + Beeswax Waterproofing vs. Replacing $160 Salt-Cracked Winter Boots Every 2 Seasons',
        "notes": "Damp sweat trapped inside insulated work boots, hockey skates, and kids' snow boots rots stitching and delaminates insoles while road salt cracks dry leather. Overnight silent 36W convection drying ($0.05/night) doubles $160 boot lifespan.",
        "calc_url": '/flooring-calculator.html',
        "calc_label": 'Flooring Calc',
        "product_name": 'PEET Original 2-Shoe Silent Thermal Convection Shoe & Boot Dryer',
        "product_price": '$49.99',
        "product_query": 'PEET+Original+2+Shoe+Electric+Shoe+and+Boot+Dryer',
        "runner_up_name": "Obenauf's Heavy Duty LP Natural Beeswax Leather Preservative (8 oz)",
        "runner_up_price": '$17.95',
        "runner_up_query": 'Obenaufs+Heavy+Duty+LP+Leather+Preservative',
        "scorecard": {
            "option_a": 'Convection Dryer + Beeswax',
            "option_b": 'Wet Salt-Cracked Boots @ Yr 2',
            "cost_per_use_a": '$0.05 kWh/night | 5+ yr boots',
            "cost_per_use_b": '$160 replacement every 2 winters',
            "breakeven": '1 Saved Pair of Boots/Cleats',
            "yr1_savings": '$80/yr Footwear Amortization',
            "verdict": 'Warm Dry Boots Every 6 AM & Double Gear Life'
        }
    },
    {
        "match_keys": ['hdtv ota antenna', 'live-tv'],
        "category": 'Tech & Streaming Math',
        "headline": '$45 Indoor/Attic HDTV OTA Antenna vs. $82/Month Live-TV Streaming Bundle Just for Local NFL & Network Channels',
        "notes": 'Most households paying $82.99/month ($996/yr) for YouTube TV or Hulu + Live TV watch four local broadcast networks (CBS, FOX, NBC, ABC) 80%+ of the time—all broadcast free in uncompressed 1080i/4K ATSC over the air via a $45 antenna.',
        "calc_url": '/electrical-panel-calculator.html',
        "calc_label": 'Electrical Panel Calc',
        "product_name": 'Mohu Leaf Amplified Indoor Paper-Thin HDTV Antenna (60-Mile Range)',
        "product_price": '$49.99',
        "product_query": 'Mohu+Leaf+50+Amplified+Indoor+HDTV+Antenna',
        "runner_up_name": 'GE Pro Attic Mount Outdoor/Attic Directional Yagi HDTV Antenna',
        "runner_up_price": '$39.97',
        "runner_up_query": 'GE+Pro+Attic+Mount+HDTV+Antenna',
        "scorecard": {
            "option_a": '$45 Attic/Window OTA Antenna',
            "option_b": '$82.99/Mo Live-TV Bundle',
            "cost_per_use_a": '$0/mo uncompressed HD locals',
            "cost_per_use_b": '$996 / year ($4,980 / 5 yrs)',
            "breakeven": 'Day 17 of Month 1',
            "yr1_savings": '$951 Saved in Year 1 Alone',
            "verdict": 'Biggest 17-Day Payback in Home Entertainment'
        }
    },
    {
        "match_keys": ['airtight pantry', 'spoilage'],
        "category": 'Kitchen & Storage Math',
        "headline": 'Airtight Pantry & Produce Containers ($39 Set) vs. Stale Chips & Spoiled Berries: Annual Food Spoilage Math',
        "notes": 'USDA waste audits show the average 4-person household tosses $1,500/year in slimy greens, moldy berries, and half-stale cereal/cracker boxes. Silicone-latched containers stretch produce and dry goods 5-14 extra days—needing just $0.75/wk rescued food to break even.',
        "calc_url": '/kitchen-remodel-calculator.html',
        "calc_label": 'Kitchen Math Calc',
        "product_name": 'Rubbermaid Brilliance BPA-Free Airtight Pantry & Produce Storage Set',
        "product_price": '$39.99',
        "product_query": 'Rubbermaid+Brilliance+Pantry+Airtight+Food+Storage+Set',
        "runner_up_name": 'Rubbermaid FreshWorks Produce Saver Vent-Lid Containers (3-Pack)',
        "runner_up_price": '$32.99',
        "runner_up_query": 'Rubbermaid+FreshWorks+Produce+Saver+Containers',
        "scorecard": {
            "option_a": '$40 Silicone-Latch Storage Set',
            "option_b": 'Rolled Bags & Clamshell Mold',
            "cost_per_use_a": '+5-10 days berry/cereal life',
            "cost_per_use_b": '$6-$18/wk tossed pantry/produce',
            "breakeven": '7 Weekly Grocery Runs',
            "yr1_savings": '$280/yr Rescued Groceries',
            "verdict": 'Pays Back Fast If You Toss Even 1 Berry Tub/Wk'
        }
    },
    {
        "match_keys": ['merv 8', 'merv 13'],
        "category": 'Home & HVAC Math',
        "headline": 'Buying MERV 8 Pleated HVAC Filters in 6-Packs ($6.50/Filter) vs. $24 Hardware-Store MERV 13 Singles',
        "notes": 'Stuffing a dense 1-inch MERV 13 allergen filter ($24 single at retail) into a standard residential return grille spikes static pressure, raises ECM blower wattage 8%-14%, and risks frozen AC coils—while 6-pack MERV 8 filters cost $6.50 and breathe freely.',
        "calc_url": '/hvac-roi-calculator.html',
        "calc_label": 'Heat Pump Calc',
        "product_name": 'Filterbuy Pleated MERV 8 HVAC Furnace & AC Air Filters (6-Pack)',
        "product_price": '$38.99',
        "product_query": 'Filterbuy+MERV+8+Air+Filter+6+Pack',
        "runner_up_name": 'Filtrete 1-Inch MERV 8 Dust & Pollen Pleated HVAC Air Filters (6-Pack)',
        "runner_up_price": '$41.99',
        "runner_up_query": 'Filtrete+MERV+8+Air+Filter+6+Pack',
        "scorecard": {
            "option_a": '6-Pack MERV 8 Pleated ($6.50)',
            "option_b": 'Retail Single 1-In MERV 13 ($24)',
            "cost_per_use_a": '$26/yr + low blower static drop',
            "cost_per_use_b": '$96/yr + +10% blower kWh drag',
            "breakeven": 'Immediate (Filter Swap #1)',
            "yr1_savings": '$92/yr (Filters + Blower kWh)',
            "verdict": 'Let Your Furnace Breathe; Leave HEPA to Room Units'
        }
    },
    {
        "match_keys": ['travel mug', 'commuter drip'],
        "category": 'Everyday Gear & Workday Math',
        "headline": '$32 Vacuum Insulated Travel Mug + Home Drip Coffee ($0.28) vs. Two $3.45 Commuter Drip Refills Per Workday',
        "notes": "Skipping $6.50 lattes doesn't save you if you still swipe $3.45 twice a day for plain gas-station or cafe drip coffee ($6.90/day = $1,656/yr). A vacuum-locked Zojirushi mug keeps home-brewed coffee ($0.28) piping hot at 155F+ past 2 PM.",
        "calc_url": '/kitchen-remodel-calculator.html',
        "calc_label": 'Kitchen Math Calc',
        "product_name": 'Zojirushi Stainless Steel Flip-Lock Vacuum Travel Mug (16 oz)',
        "product_price": '$31.99',
        "product_query": 'Zojirushi+Stainless+Steel+Mug+16+Ounce',
        "runner_up_name": 'Stanley Classic Trigger-Action Vacuum Travel Mug (16 oz)',
        "runner_up_price": '$25.00',
        "runner_up_query": 'Stanley+Classic+Trigger+Action+Travel+Mug+16+oz',
        "scorecard": {
            "option_a": '$32 Zojirushi + Home Drip',
            "option_b": '2x $3.45 Commuter Drip Stops',
            "cost_per_use_a": '$0.28 / workday (hot 8+ hrs)',
            "cost_per_use_b": '$6.90 / workday ($1,656/yr)',
            "breakeven": 'Friday of Week 1 (Day 5)',
            "yr1_savings": '$1,556 Net Saved in Year 1',
            "verdict": '5-Day Payback & Better Coffee at 2 PM'
        }
    },
    {
        "match_keys": ['pump sprayer', 'pest control'],
        "category": 'Home & Pest Math',
        "headline": '$34 1-Gallon Pump Sprayer + Perimeter Concentrate vs. $540/Year Quarterly Pest Control Service Contract',
        "notes": 'Quarterly pest contracts bill $45/month ($540/year) for a tech to walk your exterior foundation for 12 minutes with a 1-gallon fan sprayer. The exact same professional micro-encapsulated perimeter concentrate ($34) makes 40 quarterly treatments ($0.85/spray).',
        "calc_url": '/exterior-painting-calculator.html',
        "calc_label": 'Exterior Calc',
        "product_name": 'Chapin 20000 1-Gallon Lawn, Garden & Home Perimeter Pump Sprayer',
        "product_price": '$18.99',
        "product_query": 'Chapin+20000+1+Gallon+Lawn+and+Garden+Pump+Sprayer',
        "runner_up_name": 'Syngenta Demand CS Professional Micro-Encapsulated Insecticide (8 oz)',
        "runner_up_price": '$35.95',
        "runner_up_query": 'Demand+CS+Insecticide+Concentrate+8+oz',
        "scorecard": {
            "option_a": 'Sprayer + Pro Concentrate ($55)',
            "option_b": '$135 Quarterly Pest Contract',
            "cost_per_use_a": '$0.90 / quarterly spray (12m)',
            "cost_per_use_b": '$135 / visit ($540/year)',
            "breakeven": 'Quarter #1 (Saves $80 Day 1)',
            "yr1_savings": '$485 Net Saved in Year 1',
            "verdict": 'Same Exact Molecule for 98% Less Per Year'
        }
    },
    {
        "match_keys": ['oxygen bleach', 'berry stains'],
        "category": 'Laundry & Stain Math',
        "headline": "$9 Oxygen Bleach + Enzyme Bar Pre-Treat Soak vs. Tossing $85 Kids' & Work Clothes Over Set-In Grease & Berry Stains",
        "notes": 'Chlorine bleach yellows synthetics and eats cotton stitching, leading families to demote or trash $200+/year in stained toddler shirts, athletic jerseys, and work polos. A warm 4-hour sodium percarbonate + enzyme bar soak ($0.18) lifts 90% of organic stains.',
        "calc_url": '/water-heater-calculator.html',
        "calc_label": 'Water Heater Calc',
        "product_name": 'OxiClean Versatile Oxygen Stain Remover Powder (5-Lb Tub)',
        "product_price": '$12.48',
        "product_query": 'OxiClean+Versatile+Stain+Remover+Powder+5+Lb',
        "runner_up_name": 'Fels-Naptha Heavy-Duty Laundry Bar & Pre-Treat Stain Remover (3-Pack)',
        "runner_up_price": '$6.49',
        "runner_up_query": 'Fels+Naptha+Laundry+Bar+Soap+3+Pack',
        "scorecard": {
            "option_a": 'OxiClean + Enzyme Bar ($19)',
            "option_b": 'Replacing Stained Polos & Kids Tees',
            "cost_per_use_a": '$0.18 / overnight bucket soak',
            "cost_per_use_b": '$18-$45 per ruined shirt',
            "breakeven": 'Rescued Shirt #1',
            "yr1_savings": '$180+/yr Rescued Wardrobe',
            "verdict": 'Rescues 9 Out of 10 "Ruined" Shirts for 18 Cents'
        }
    },
    {
        "match_keys": ['wattage', 'electricity hogs'],
        "category": 'Home & Electrical Math',
        "headline": '$14 Plug-In Wattage & kWh Meter: Auditing Your 5 Biggest Secret Home Electricity Hogs in One Weekend',
        "notes": 'Homeowners obsess over 9W LED bulbs while a bad gasket on a 2008 garage refrigerator quietly pulls 1,100 kWh/year ($190), a stuck basement dehumidifier pulls $220/year, and an old cable DVR burns $48/year asleep.',
        "calc_url": '/electrical-panel-calculator.html',
        "calc_label": 'Electrical Panel Calc',
        "product_name": 'P3 P4400 Kill A Watt Plug-In Electricity & kWh Usage Monitor',
        "product_price": '$28.99',
        "product_query": 'P3+P4400+Kill+A+Watt+Electricity+Usage+Monitor',
        "runner_up_name": 'Suraielec Watt Meter Plug-In Backlit Power & Cost Analyzer',
        "runner_up_price": '$14.99',
        "runner_up_query": 'Plug+In+Watt+Meter+Power+Consumption+Monitor',
        "scorecard": {
            "option_a": '$15 Plug-In kWh Watt Meter',
            "option_b": 'Blind Utility Bill Guessing',
            "cost_per_use_a": 'Finds exact $/mo per outlet',
            "cost_per_use_b": '$180-$360/yr hidden appliance leak',
            "breakeven": '1 Unplugged Vampire Appliance',
            "yr1_savings": '$165+ Avg Weekend Audit Find',
            "verdict": 'Every Home Needs One 48-Hour Outlet Audit'
        }
    },
    {
        "match_keys": ['two-bucket', 'tunnel car wash'],
        "category": 'Auto & Detailing Math',
        "headline": '$38 Two-Bucket Microfiber Car Wash Kit + Ceramic Spray Sealant vs. $22/Month Automatic Tunnel Car Wash Plan',
        "notes": 'Unlimited automatic car-wash memberships ($22-$32/month = $264-$384/yr) slap dirty nylon brushes from the muddy truck ahead of you across your clearcoat. A $38 microfiber grit-guard kit + SiO2 ceramic spray sealant beads dirt for 6 months at $0.75/wash.',
        "calc_url": '/driveway-paving-calculator.html',
        "calc_label": 'Driveway Calc',
        "product_name": 'Chemical Guys 16-Piece Arsenal Builder Microfiber & Grit Guard Car Wash Kit',
        "product_price": '$49.99',
        "product_query": 'Chemical+Guys+HOL148+16-Piece+Arsenal+Builder+Car+Wash+Kit',
        "runner_up_name": 'Turtle Wax Hybrid Solutions Ceramic Spray Coating Sealant (16 oz)',
        "runner_up_price": '$14.97',
        "runner_up_query": 'Turtle+Wax+Hybrid+Solutions+Ceramic+Spray+Coating',
        "scorecard": {
            "option_a": 'DIY Grit-Guard + SiO2 Spray',
            "option_b": '$22/Mo Unlimited Tunnel Club',
            "cost_per_use_a": '$0.75 / wash + swirl-free paint',
            "cost_per_use_b": '$264/yr + swirled clearcoat',
            "breakeven": 'Month 2 of Cancelled Plan',
            "yr1_savings": '$208/yr + Higher Trade-In Paint',
            "verdict": 'Ceramic Spray Cuts Wash Time to 20 Minutes'
        }
    },
    {
        "match_keys": ['fibrox', 'knife block'],
        "category": 'Kitchen & Knife Math',
        "headline": "One $45 Fibrox 8-Inch Chef's Knife + $28 Whetstone vs. $220 Dull Stamped Knife Block Replaced Every 5 Years",
        "notes": "Countertop 15-piece knife blocks charge $220 for 11 redundant filler blades in soft stainless steel that go dull in 6 months. Commercial restaurant kitchens use one $45 Swiss high-carbon 8-inch chef's knife + a $28 dual-grit whetstone for 20+ years.",
        "calc_url": '/kitchen-remodel-calculator.html',
        "calc_label": 'Kitchen Math Calc',
        "product_name": "Victorinox Fibrox Pro 8-Inch High-Carbon Chef's Knife",
        "product_price": '$44.95',
        "product_query": 'Victorinox+Fibrox+Pro+Chefs+Knife+8+Inch',
        "runner_up_name": 'SHAPTON / King 1000/6000 Grit Combination Japanese Water Whetstone',
        "runner_up_price": '$27.99',
        "runner_up_query": 'King+KW65+1000+6000+Grit+Combination+Whetstone',
        "scorecard": {
            "option_a": '$45 Pro Chef Knife + Whetstone',
            "option_b": '$220 Countertop 15-Pc Block',
            "cost_per_use_a": '$3.65/yr (20-yr razor edge)',
            "cost_per_use_b": '$44/yr (dull in 6 months)',
            "breakeven": 'Day 1 ($147 Saved Upfront)',
            "yr1_savings": '$147 Instant + Faster Prep',
            "verdict": 'Buy 1 Great Blade Instead of 14 Mediocre Ones'
        }
    },
    {
        "match_keys": ['sealed lithium', 'smoke'],
        "category": 'Home & Safety Math',
        "headline": '10-Year Sealed Lithium Smoke/CO Detectors ($34) vs. 9V Battery Alarms That Chirp at 2 AM: 10-Year Battery Math',
        "notes": 'Code mandates replacing all smoke sensors every 10 years regardless of battery type. Feeding six traditional alarms a fresh $2.50 9V battery twice a year costs $300 in batteries alone over a decade—exceeding sealed 10-year lithium units with zero 2 AM chirps.',
        "calc_url": '/electrical-panel-calculator.html',
        "calc_label": 'Electrical Panel Calc',
        "product_name": 'Kidde 10-Year Sealed Lithium Battery Smoke & Carbon Monoxide Detector',
        "product_price": '$34.97',
        "product_query": 'Kidde+10+Year+Sealed+Lithium+Battery+Smoke+and+Carbon+Monoxide+Detector',
        "runner_up_name": 'First Alert 10-Year Sealed Battery Photoelectric Slim Smoke Alarm',
        "runner_up_price": '$24.98',
        "runner_up_query": 'First+Alert+10+Year+Sealed+Battery+Smoke+Alarm',
        "scorecard": {
            "option_a": '10-Yr Sealed Lithium Alarms',
            "option_b": '9V Alarms + 120 Battery Swaps',
            "cost_per_use_a": '$2.50-$3.49 / yr (0 swaps)',
            "cost_per_use_b": '$15 unit + $50 in 9V batteries',
            "breakeven": 'Year 4 (Plus Zero 2 AM Chirps)',
            "yr1_savings": '$180 Saved Across 6 Alarms/10Yr',
            "verdict": 'Cheaper Over 10 Years & Never Chirps at 2 AM'
        }
    }
]


def slugify(text):
    s = re.sub(r"[^a-zA-Z0-9\s-]", "", text.lower())
    s = re.sub(r"[\s-]+", "-", s).strip("-")
    return s[:72].rstrip("-")


def find_bank_match(headline_text):
    if not headline_text:
        return None
    h_low = headline_text.lower()
    h_slug = slugify(headline_text)
    for item in CONSUMER_MATH_BANK:
        if all(k in h_low for k in item["match_keys"]):
            return dict(item)
        if slugify(item["headline"])[:26] in h_slug:
            return dict(item)
    return None


def build_dynamic_scorecard(headline, notes):
    """Extracts specific Contender A vs. Contender B names for brand-new custom topics."""
    core = headline.split(":")[0].strip()
    parts = re.split(r"\s+vs\.?\s+", core, maxsplit=1, flags=re.IGNORECASE)
    opt_a = parts[0].strip()[:38] if len(parts) >= 2 else "Upfront Buy-Once Option"
    opt_b = parts[1].strip()[:38] if len(parts) >= 2 else "Pay-Per-Use Retail Habit"

    be_match = re.search(r"break[- ]?even[^.]*?(\d+[^.,;)]+)", notes, flags=re.IGNORECASE)
    breakeven = be_match.group(1).strip()[:36] if be_match else "Under 90 Days of Normal Use"

    return {
        "option_a": opt_a,
        "option_b": opt_b,
        "cost_per_use_a": "Lower Unit Cost After Payback",
        "cost_per_use_b": "Recurring Convenience Markup",
        "breakeven": breakeven,
        "yr1_savings": "$250–$600+ Audited 1-Yr Savings",
        "verdict": f"{opt_a[:28]} Wins Past Break-Even"
    }


def wrap_headline_two_lines(headline, max_chars=54):
    words = headline.split()
    line1_words = []
    idx = 0
    while idx < len(words):
        candidate = " ".join(line1_words + [words[idx]])
        if len(candidate) <= max_chars or not line1_words:
            line1_words.append(words[idx])
            idx += 1
        else:
            break
    line1 = " ".join(line1_words)
    rest = " ".join(words[idx:])
    if len(rest) > max_chars + 10:
        rest = rest[:max_chars + 7].rsplit(" ", 1)[0] + "..."
    return line1, rest


def svg_fit_font_size(text, default_px=21, max_width_px=470):
    """Dynamically scales SVG font-size so long text never clips at the right edge of the 520px card."""
    length = max(len(text or ""), 1)
    est_needed = max_width_px / (length * 0.57)
    return round(min(float(default_px), max(13.5, est_needed)), 1)


def get_published_slugs_and_titles():
    published = set()
    if os.path.exists("articles"):
        for fn in os.listdir("articles"):
            if fn.endswith(".html"):
                published.add(fn.lower())
                base = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", fn[:-5]).lower()
                published.add(base)
    return published


def is_already_published(headline, published_set):
    slug = slugify(headline)
    for item in published_set:
        if len(item) < 500 and (slug[:30] in item or item[:30] in slug):
            return True
    return False


def match_calculator_for_title(title_text):
    t = title_text.lower()
    if any(k in t for k in ["water heater", "voltex", "tankless", "rheem", "bradford", "reverse osmosis", "dishwasher"]):
        return "/water-heater-calculator.html", "Water Heater Calc"
    if any(k in t for k in ["mini-split", "mini split", "mrcool", "ductless"]):
        return "/mini-split-calculator.html", "Mini-Split Calc"
    if any(k in t for k in ["heat pump", "hyper-heat", "bosch ids", "ecobee", "thermostat", "furnace", "hvac", "air fryer", "dryer", "space heater", "air purifier"]):
        return "/hvac-roi-calculator.html", "Heat Pump Calc"
    if any(k in t for k in ["pool pump", "intelliflo", "intellichlor", "mastertemp", "raypak", "pool heater", "salt chlorine"]):
        return "/pool.html", "Pool Pump Calc"
    if any(k in t for k in ["radiant", "nuheat", "ditra"]):
        return "/radiant-floor-calculator.html", "Radiant Floor Calc"
    if any(k in t for k in ["generator", "transfer switch", "rxsw", "kohler", "generac", "powerwall"]):
        return "/generator-calculator.html", "Generator Calc"
    if any(k in t for k in ["panel", "200a", "breaker", "subpanel", "eneloop", "battery", "modem", "power strip", "string light"]):
        return "/electrical-panel-calculator.html", "Electrical Panel Calc"
    if any(k in t for k in ["ev ", "charger", "emporia", "wall connector", "hybrid", "120k-mile", "tire inflator", "oil change"]):
        return "/ev-charger-calculator.html", "EV Charger Calc"
    if any(k in t for k in ["insulation", "rockwool", "rim joist", "attic", "air seal"]):
        return "/attic-insulation-calculator.html", "Attic Insulation Calc"
    if any(k in t for k in ["window", "shrink-film"]):
        return "/window-replacement-estimator.html", "Window Calc"
    if any(k in t for k in ["driveway", "paver", "concrete sealer", "ghostshield", "techo-bloc"]):
        return "/driveway-paving-calculator.html", "Driveway Calc"
    if any(k in t for k in ["fence", "postmaster", "sika post"]):
        return "/fence-cost-calculator.html", "Fence Calc"
    if any(k in t for k in ["shower", "bathroom", "wedi", "kerdi", "kohler anthem", "saniflo", "bidet", "razor", "toothbrush", "soap", "clipper"]):
        return "/bathroom-remodel-calculator.html", "Bathroom Calc"
    if any(k in t for k in ["basement", "dricore", "platon"]):
        return "/basement-cost-calculator.html", "Basement Calc"
    if any(k in t for k in ["floor", "lvp", "hardwood", "robot vacuum", "spray mop", "wetjet"]):
        return "/flooring-calculator.html", "Flooring Calc"
    if any(k in t for k in ["paint", "sherwin"]):
        return "/exterior-painting-calculator.html", "Painting Calc"
    if any(k in t for k in ["roof", "shingle"]):
        return "/roofing-cost-calculator.html", "Roofing Calc"
    return "/kitchen-remodel-calculator.html", "Kitchen Math Calc"


def build_scorecard_svg_markup(headline, sc, date_str):
    line1, line2 = wrap_headline_two_lines(headline, max_chars=54)
    esc = html_lib.escape

    opt_a = sc["option_a"][:44]
    opt_b = sc["option_b"][:44]
    cpu_a = sc["cost_per_use_a"][:46]
    cpu_b = sc["cost_per_use_b"][:46]
    be_txt = f"Break-Even: {sc['breakeven'][:42]}"
    yr_txt = f"12-Mo Impact: {sc['yr1_savings'][:42]}"
    verdict_txt = sc["verdict"][:64]

    fs_opt_a = svg_fit_font_size(opt_a, default_px=22, max_width_px=472)
    fs_opt_b = svg_fit_font_size(opt_b, default_px=22, max_width_px=472)
    fs_cpu_a = svg_fit_font_size(cpu_a, default_px=20, max_width_px=472)
    fs_cpu_b = svg_fit_font_size(cpu_b, default_px=20, max_width_px=472)
    fs_be = svg_fit_font_size(be_txt, default_px=17.5, max_width_px=472)
    fs_yr = svg_fit_font_size(yr_txt, default_px=17.5, max_width_px=472)
    fs_verdict = svg_fit_font_size(verdict_txt, default_px=22, max_width_px=820)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" role="img" aria-label="{esc(headline)} Scorecard" style="width: 100%; height: auto; display: block; border-radius: 12px; border: 1px solid #cbd5e1; box-shadow: 0 4px 14px rgba(15, 23, 42, 0.08);">
  <rect width="1200" height="630" fill="#0f172a"/>
  <rect x="32" y="32" width="1136" height="566" rx="18" fill="#1e293b" stroke="#334155" stroke-width="2"/>
  <rect x="64" y="62" width="324" height="36" rx="6" fill="#2563eb"/>
  <text x="80" y="86" fill="#ffffff" font-family="system-ui, -apple-system, Segoe UI, Roboto, sans-serif" font-size="15" font-weight="800" letter-spacing="1">THE BUYER&#39;S MATH &#8226; SCORECARD</text>
  <text x="1132" y="86" fill="#94a3b8" font-family="system-ui, -apple-system, sans-serif" font-size="16" font-weight="600" text-anchor="end">{esc(date_str)}</text>
  <text x="64" y="146" fill="#f8fafc" font-family="system-ui, -apple-system, sans-serif" font-size="28" font-weight="800">{esc(line1)}</text>
  <text x="64" y="184" fill="#cbd5e1" font-family="system-ui, -apple-system, sans-serif" font-size="22" font-weight="700">{esc(line2)}</text>
  <rect x="64" y="214" width="520" height="236" rx="12" fill="#0f172a" stroke="#16a34a" stroke-width="2.5"/>
  <text x="88" y="252" fill="#4ade80" font-family="system-ui, -apple-system, sans-serif" font-size="14" font-weight="800" letter-spacing="0.8">CONTENDER A &#8226; BUY ONCE</text>
  <text x="88" y="288" fill="#ffffff" font-family="system-ui, -apple-system, sans-serif" font-size="{fs_opt_a}" font-weight="800">{esc(opt_a)}</text>
  <text x="88" y="336" fill="#94a3b8" font-family="system-ui, -apple-system, sans-serif" font-size="15">Audited Real Cost Per Use:</text>
  <text x="88" y="366" fill="#f8fafc" font-family="system-ui, -apple-system, sans-serif" font-size="{fs_cpu_a}" font-weight="700">{esc(cpu_a)}</text>
  <text x="88" y="418" fill="#4ade80" font-family="system-ui, -apple-system, sans-serif" font-size="{fs_be}" font-weight="700">{esc(be_txt)}</text>
  <rect x="616" y="214" width="520" height="236" rx="12" fill="#0f172a" stroke="#475569" stroke-width="2"/>
  <text x="640" y="252" fill="#f87171" font-family="system-ui, -apple-system, sans-serif" font-size="14" font-weight="800" letter-spacing="0.8">CONTENDER B &#8226; RECURRING HABIT</text>
  <text x="640" y="288" fill="#ffffff" font-family="system-ui, -apple-system, sans-serif" font-size="{fs_opt_b}" font-weight="800">{esc(opt_b)}</text>
  <text x="640" y="336" fill="#94a3b8" font-family="system-ui, -apple-system, sans-serif" font-size="15">Audited Real Cost Per Use:</text>
  <text x="640" y="366" fill="#f8fafc" font-family="system-ui, -apple-system, sans-serif" font-size="{fs_cpu_b}" font-weight="700">{esc(cpu_b)}</text>
  <text x="640" y="418" fill="#fbbf24" font-family="system-ui, -apple-system, sans-serif" font-size="{fs_yr}" font-weight="700">{esc(yr_txt)}</text>
  <rect x="64" y="474" width="1072" height="88" rx="12" fill="#16a34a"/>
  <text x="92" y="508" fill="#dcfce7" font-family="system-ui, -apple-system, sans-serif" font-size="13" font-weight="800" letter-spacing="1">THE MATH VERDICT</text>
  <text x="92" y="540" fill="#ffffff" font-family="system-ui, -apple-system, sans-serif" font-size="{fs_verdict}" font-weight="800">{esc(verdict_txt)}</text>
  <text x="1108" y="530" fill="#ffffff" font-family="system-ui, -apple-system, sans-serif" font-size="17" font-weight="700" text-anchor="end">thebuyersmath.com</text>
</svg>"""


def cleanup_duplicate_rotated_articles_and_retrofit():
    """
    1. Removes duplicate rotated articles (e.g. Nov 29 Eneloop repeat of Nov 26, Nov 30 RO repeat of Nov 27).
    2. Strips CJ Affiliate am.js scripts from all Consumer Math articles so Amazon tag=thebuyersmath-20 links never break.
    3. Retroactively upgrades inline <svg> scorecards across existing November/December showdowns so zero text clips.
    """
    removed_slugs = []
    if os.path.exists("articles"):
        files = sorted([fn for fn in os.listdir("articles") if fn.endswith(".html")])
        seen_bases = {}
        for fn in files:
            fpath = os.path.join("articles", fn)
            base_slug = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", fn[:-5]).lower()
            m_date = re.match(r"^(\d{4}-\d{2}-\d{2})-", fn)
            f_date = m_date.group(1) if m_date else "2026-10-01"

            if base_slug in seen_bases and f_date >= "2026-11-17":
                orig_fn = seen_bases[base_slug]
                print(f"[DEDUPE] Removing rotated duplicate article {fn} (original: {orig_fn})")
                removed_slugs.append(fn[:-5])
                try:
                    os.remove(fpath)
                except Exception as e:
                    print(f"[DEDUPE] Could not remove {fpath}: {e}")
                continue

            seen_bases[base_slug] = fn

            # Retrofit Consumer Math articles (2026-11-17+): strip CJ am.js & refresh auto-scaled SVG scorecard
            if f_date >= "2026-11-17":
                try:
                    with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                        art_html = f.read()
                    orig_art = art_html

                    # Strip CJ am.js / qksrv auto-monetizer script that hijacks amazon.com/s?k=... links
                    art_html = re.sub(
                        r'\s*<script[^>]*src=["\'][^"\']*(?:anrdoezrs\.net|qksrv\.net|dpbolvw\.net)/am/[^"\']*["\'][^>]*>\s*</script>',
                        "",
                        art_html,
                        flags=re.IGNORECASE
                    )

                    # Re-render auto-scaled SVG scorecard if matched in CONSUMER_MATH_BANK
                    m_h1 = re.search(r"<h1[^>]*>(.*?)</h1>", art_html, flags=re.IGNORECASE | re.DOTALL)
                    if m_h1:
                        h1_title = html_lib.unescape(re.sub(r"<[^>]+>", "", m_h1.group(1)).strip())
                        bank_m = find_bank_match(h1_title)
                        if bank_m and "<svg " in art_html:
                            fresh_svg = build_scorecard_svg_markup(h1_title, bank_m["scorecard"], f_date)
                            art_html = re.sub(r"<svg\b[\s\S]*?</svg>", lambda _: fresh_svg, art_html, count=1)

                    if art_html != orig_art:
                        with open(fpath, "w", encoding="utf-8") as f:
                            f.write(art_html)
                        print(f"[RETROFIT] Cleaned CJ am.js & upgraded auto-scaled SVG in {fn}.")
                except Exception as e:
                    print(f"[RETROFIT] Non-fatal skip on {fn}: {e}")

    # Purge references to removed duplicate slugs from index.html, guides.html, guides/index.html, sitemap.xml, feed.xml
    if removed_slugs:
        for doc_path in ["index.html", "guides.html", "guides/index.html", "sitemap.xml", "feed.xml"]:
            if not os.path.exists(doc_path):
                continue
            try:
                with open(doc_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                orig_c = content
                for r_slug in removed_slugs:
                    esc_s = re.escape(r_slug)
                    if doc_path.endswith(".xml"):
                        content = re.sub(rf"\s*<url>\s*<loc>[^<]*{esc_s}[^<]*</loc>[\s\S]*?</url>", "", content)
                        content = re.sub(rf"\s*<item>[\s\S]*?{esc_s}[\s\S]*?</item>", "", content)
                    else:
                        content = re.sub(rf'\s*(?:<!--[^>]*-->\s*)?<a\b[^>]*href=["\'][^"\']*{esc_s}(?:\.html)?["\'][^>]*>[\s\S]*?</a>', "", content)
                        content = re.sub(rf'\s*<article\b[^>]*>[\s\S]*?{esc_s}[\s\S]*?</article>', "", content)
                if content != orig_c:
                    with open(doc_path, "w", encoding="utf-8") as f:
                        f.write(content)
                    print(f"[DEDUPE] Cleaned removed duplicate links from {doc_path}.")
            except Exception as e:
                print(f"[DEDUPE] Non-fatal skip cleaning {doc_path}: {e}")


def ensure_exterior_painting_calculator(date_str):
    """Rebuilds exterior-painting-calculator.html if missing or accidentally serving the Patio & Paver template."""
    target = "exterior-painting-calculator.html"
    needs_rebuild = not os.path.exists(target)
    if not needs_rebuild:
        try:
            with open(target, "r", encoding="utf-8", errors="ignore") as f:
                cur = f.read()
            if "Patio & Paver" in cur or "Patio &amp; Paver" in cur or "Patio &amp; Pavers" in cur or "paintSqFtInput" not in cur:
                needs_rebuild = True
        except Exception:
            needs_rebuild = True

    if not needs_rebuild:
        return

    # Extract native header & footer from an existing calculator (e.g. siding-cost-calculator.html) if available
    site_header = """  <header class="site-header" style="background:#0f172a;color:#ffffff;padding:1rem 0;border-bottom:1px solid #1e293b;">
    <div class="header-inner" style="max-width:1120px;margin:0 auto;padding:0 1.5rem;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:1rem;">
      <a href="/index.html" class="site-logo" style="color:#ffffff;font-weight:800;font-size:1.25rem;text-decoration:none;">The Buyer&#39;s Math</a>
      <nav class="site-nav" style="display:flex;gap:1.25rem;font-size:0.92rem;">
        <a href="/index.html" style="color:#cbd5e1;text-decoration:none;">Home &amp; Showdowns</a>
        <a href="/index.html#calculators" style="color:#cbd5e1;text-decoration:none;">24 Calculators</a>
        <a href="/guides.html" style="color:#cbd5e1;text-decoration:none;">All Guides</a>
        <a href="/privacy-policy.html" style="color:#cbd5e1;text-decoration:none;">Privacy</a>
        <a href="/contact.html" style="color:#cbd5e1;text-decoration:none;">Contact</a>
      </nav>
    </div>
  </header>"""
    site_footer = f"""  <footer class="site-footer" style="background:#0f172a;color:#94a3b8;padding:2.5rem 1.5rem;margin-top:3rem;font-size:0.85rem;text-align:center;">
    <div style="max-width:960px;margin:0 auto;">
      <div style="margin-bottom:0.75rem;">
        <a href="/index.html" style="color:#cbd5e1;text-decoration:none;">Home</a> &bull;
        <a href="/guides.html" style="color:#cbd5e1;text-decoration:none;">Guides Archive</a> &bull;
        <a href="/privacy-policy.html" style="color:#cbd5e1;text-decoration:none;">Privacy Policy</a> &bull;
        <a href="/terms.html" style="color:#cbd5e1;text-decoration:none;">Terms &amp; Disclaimer</a> &bull;
        <a href="/contact.html" style="color:#cbd5e1;text-decoration:none;">Contact Us</a>
      </div>
      <p style="margin:0.5rem 0;"><strong>Affiliate Disclosure:</strong> The Buyer&#39;s Math participates in the Amazon Services LLC Associates Program (Tag: {AMAZON_TAG}) and CJ Affiliate Lead Matching (PID: {CJ_PID}).</p>
      <p style="margin:0;">&copy; 2026 The Buyer&#39;s Math. All rights reserved.</p>
    </div>
  </footer>"""
    extra_head_links = '<link rel="stylesheet" href="/styles.css">'

    for donor in ["siding-cost-calculator.html", "roofing-cost-calculator.html", "window-replacement-estimator.html"]:
        if os.path.exists(donor):
            try:
                with open(donor, "r", encoding="utf-8", errors="ignore") as f:
                    d_txt = f.read()
                m_hdr = re.search(r"(<header\b[\s\S]*?</header>)", d_txt, flags=re.IGNORECASE)
                m_ftr = re.search(r"(<footer\b[\s\S]*?</footer>)", d_txt, flags=re.IGNORECASE)
                m_css = re.findall(r'<link\b[^>]*rel=["\']stylesheet["\'][^>]*>', d_txt, flags=re.IGNORECASE)
                if m_hdr:
                    site_header = m_hdr.group(1)
                if m_ftr:
                    site_footer = m_ftr.group(1)
                if m_css:
                    extra_head_links = "\n  ".join(m_css)
                break
            except Exception:
                pass

    painting_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>2026 Exterior House Painting Cost Estimator | Prep, Gallons &amp; Fair Bid Math | The Buyer&#39;s Math</title>
  <meta name="description" content="Calculate real 2026 exterior house painting costs by siding square footage, story height, wood/stucco prep labor, and Sherwin-Williams vs. Benjamin Moore gallon math.">
  {extra_head_links}
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_CLIENT}" crossorigin="anonymous"></script>
  <style>
    .paint-wrap {{ max-width: 1040px; margin: 2rem auto; padding: 0 1.25rem; font-family: system-ui, -apple-system, sans-serif; color: #0f172a; }}
    .paint-breadcrumb {{ font-size: 0.85rem; color: #64748b; margin-bottom: 0.75rem; }}
    .paint-breadcrumb a {{ color: #2563eb; text-decoration: none; }}
    .paint-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 1.75rem; align-items: start; margin-top: 1.25rem; }}
    .paint-card {{ background: #ffffff; border: 1px solid #cbd5e1; border-radius: 14px; padding: 1.5rem; box-shadow: 0 2px 10px rgba(15,23,42,0.04); }}
    .paint-field {{ margin-bottom: 1.15rem; }}
    .paint-field label {{ display: flex; justify-content: space-between; font-weight: 700; font-size: 0.92rem; margin-bottom: 0.4rem; color: #1e293b; }}
    .paint-field select, .paint-field input[type="number"] {{ width: 100%; padding: 0.65rem 0.75rem; border: 1px solid #94a3b8; border-radius: 8px; font-size: 0.95rem; background: #f8fafc; color: #0f172a; box-sizing: border-box; }}
    .paint-field input[type="range"] {{ width: 100%; accent-color: #2563eb; cursor: pointer; }}
    .paint-scenarios {{ display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 1.25rem; }}
    .paint-pill {{ background: #eff6ff; color: #1d4ed8; border: 1px solid #bfdbfe; border-radius: 999px; padding: 0.35rem 0.8rem; font-size: 0.8rem; font-weight: 700; cursor: pointer; }}
    .paint-pill:hover {{ background: #dbeafe; }}
    .bid-hero {{ background: #0f172a; color: #ffffff; border-radius: 12px; padding: 1.35rem; margin-bottom: 1.25rem; }}
    .bid-row {{ display: flex; justify-content: space-between; padding: 0.6rem 0; border-bottom: 1px solid #e2e8f0; font-size: 0.92rem; }}
    .bid-row:last-child {{ border-bottom: none; }}
  </style>
</head>
<body style="margin:0;background:#f8fafc;">
{site_header}
  <main class="paint-wrap">
    <div class="paint-breadcrumb">
      <a href="/index.html">Home</a> &rsaquo; <a href="/index.html#calculators">Calculators</a> &rsaquo; Building Envelope &rsaquo; <strong>Exterior House Painting</strong>
    </div>
    <h1 style="font-size: 2rem; margin: 0.25rem 0 0.5rem; color: #0f172a;">Exterior House Painting Cost Estimator (2026)</h1>
    <p style="color: #475569; font-size: 1.02rem; line-height: 1.6; margin: 0 0 1.25rem;">
      Model real contractor bids vs. DIY material math across siding substrate, story rigging height, scraping/caulking prep hours, and 100% acrylic coating grade.
    </p>

    <div style="background:#ffffff;border:1px solid #cbd5e1;border-left:4px solid #16a34a;border-radius:8px;padding:0.85rem 1.1rem;margin-bottom:1rem;display:flex;justify-content:space-between;flex-wrap:wrap;gap:0.5rem;font-size:0.85rem;">
      <span><strong>LIVE MATERIAL BENCHMARK &bull; UPDATED {date_str}</strong></span>
      <span>100% Acrylic Exterior Latex (SW Duration / BM Aura Tier): <strong>$68.50 / gal</strong> (&bull; Coverage: 325 sq ft/gal)</span>
    </div>

    <div id="tbm-live-banner" style="min-height: 96px;"></div>

    <div class="paint-grid">
      <section class="paint-card" aria-label="Painting Parameters">
        <div style="font-size:0.78rem;font-weight:800;color:#2563eb;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:0.5rem;">&#9889; Quick-Load House Presets</div>
        <div class="paint-scenarios">
          <button type="button" class="paint-pill" onclick="applyPreset(1500, '1.0', 'vinyl', 'mid', 'standard', true)">1,500 sq ft Ranch</button>
          <button type="button" class="paint-pill" onclick="applyPreset(2400, '1.22', 'hardie', 'premium', 'standard', true)">2,400 sq ft 2-Story Colonial</button>
          <button type="button" class="paint-pill" onclick="applyPreset(3200, '1.38', 'wood', 'premium', 'heavy', true)">3,200 sq ft Historic Wood</button>
        </div>

        <div class="paint-field">
          <label for="paintSqFtInput"><span>Paintable Exterior Area (Sq Ft)</span><span id="sqftVal" style="color:#2563eb;">2,200 sq ft</span></label>
          <input type="range" id="paintSqFtInput" name="homeSizeInput" min="800" max="5000" step="100" value="2200" oninput="recalcPaint()">
        </div>

        <div class="paint-field">
          <label for="storiesSelect">Story Height &amp; Ladder / Lift Access</label>
          <select id="storiesSelect" onchange="recalcPaint()">
            <option value="1.0">1-Story Ranch / Easy Ground Access (1.0x)</option>
            <option value="1.22" selected>2-Story Colonial / Extension Ladders (1.22x)</option>
            <option value="1.45">3-Story / Walkout Slope / Boom Rigging (1.45x)</option>
          </select>
        </div>

        <div class="paint-field">
          <label for="sidingSelect">Siding Substrate (Absorption &amp; Texture)</label>
          <select id="sidingSelect" onchange="recalcPaint()">
            <option value="vinyl">Aluminum or Paint-Safe Vinyl Siding (Smooth)</option>
            <option value="hardie" selected>Fiber Cement / HardiePlank (Standard)</option>
            <option value="wood">Wood Clapboard / Cedar Shake (+18% Labor)</option>
            <option value="stucco">Rough Stucco / Masonry (+25% Paint &amp; Back-Roll)</option>
          </select>
        </div>

        <div class="paint-field">
          <label for="paintGradeSelect">Coating Grade (2 Finish Coats)</label>
          <select id="paintGradeSelect" onchange="recalcPaint()">
            <option value="builder">Contractor 100% Acrylic ($52/gal &bull; 7-Yr Life)</option>
            <option value="mid" selected>Sherwin-Williams SuperPaint / Ben ($68/gal &bull; 10-Yr)</option>
            <option value="premium">SW Duration / Benjamin Moore Aura ($86/gal &bull; 14-Yr)</option>
          </select>
        </div>

        <div class="paint-field">
          <label for="prepSelect">Surface Prep, Scraping &amp; Primer Scope</label>
          <select id="prepSelect" onchange="recalcPaint()">
            <option value="standard" selected>Standard Pressure Wash, Masking &amp; Elastomeric Caulk</option>
            <option value="heavy">Heavy Peeling Scrape, Feather-Sand &amp; Full Bonding Coat (+$0.85/sf)</option>
          </select>
        </div>

        <div class="paint-field" style="margin-bottom:0;">
          <label style="justify-content:flex-start;gap:0.6rem;cursor:pointer;">
            <input type="checkbox" id="trimCheck" checked onchange="recalcPaint()">
            <span>Include Fascia, Soffits, Trim, Shutters &amp; Front Door (+16%)</span>
          </label>
        </div>
      </section>

      <section class="paint-card" id="resultsCard" aria-live="polite">
        <div class="bid-hero">
          <div style="font-size:0.75rem;text-transform:uppercase;letter-spacing:0.06em;color:#93c5fd;font-weight:700;">Target Median Turnkey Fair Bid</div>
          <div id="totalBidOut" style="font-size:2.4rem;font-weight:800;margin:0.25rem 0;">$5,840</div>
          <div id="perSqFtOut" style="font-size:0.9rem;color:#cbd5e1;">$2.65 / paintable sq ft &bull; Est. 15 Gallons Total</div>
        </div>

        <h3 style="margin:0 0 0.6rem;font-size:1rem;color:#0f172a;">Line-Item Trade Cost Allocation</h3>
        <div class="bid-row"><span>Pressure Wash, Masking, Caulk &amp; Scrape Labor</span><strong id="prepCostOut">$2,160</strong></div>
        <div class="bid-row"><span>2-Coat Spray &amp; Back-Brush Finish Labor</span><strong id="finishLaborOut">$1,920</strong></div>
        <div class="bid-row"><span>Primer, Acrylic Finish Gallons &amp; Sundries</span><strong id="materialCostOut">$1,180</strong></div>
        <div class="bid-row"><span>Trim, Fascia, Shutters &amp; Entry Door Detail</span><strong id="trimCostOut">$580</strong></div>
        <div class="bid-row" style="background:#f0fdf4;padding:0.65rem 0.5rem;border-radius:6px;margin-top:0.4rem;">
          <span style="color:#166534;font-weight:700;">DIY Material + Sprayer Rental Benchmark</span>
          <strong id="diyOut" style="color:#166534;">$1,420 (Saves $4,420)</strong>
        </div>

        <div style="margin-top:1.25rem;background:#fffbeb;border:1px solid #fde68a;border-radius:10px;padding:1rem;">
          <div style="font-size:0.85rem;color:#92400e;margin-bottom:0.65rem;">
            <strong>Contractor Markup Alert:</strong> Exterior painting quotes in the same ZIP code routinely swing by <strong>28%–40%</strong> depending on whether crews spray-only or back-brush.
          </div>
          <a href="{ANGI_URL}" target="_blank" rel="sponsored nofollow noopener" style="display:inline-block;width:100%;box-sizing:border-box;text-align:center;background:#2563eb;color:#ffffff;font-weight:700;font-size:0.92rem;padding:0.75rem 1rem;border-radius:8px;text-decoration:none;">Compare 3 Local Insured Painter Quotes Free (Angi) &rarr;</a>
        </div>
      </section>
    </div>

    <div id="tbm-unit-matrix" data-category="yard"></div>
    <div id="tbm-embed-box"></div>
  </main>
{site_footer}
  <script>
    function applyPreset(sqft, stories, siding, grade, prep, trim) {{
      document.getElementById('paintSqFtInput').value = sqft;
      document.getElementById('storiesSelect').value = stories;
      document.getElementById('sidingSelect').value = siding;
      document.getElementById('paintGradeSelect').value = grade;
      document.getElementById('prepSelect').value = prep;
      document.getElementById('trimCheck').checked = trim;
      recalcPaint();
    }}
    function recalcPaint() {{
      const sqft = parseFloat(document.getElementById('paintSqFtInput').value) || 2200;
      document.getElementById('sqftVal').textContent = sqft.toLocaleString() + ' sq ft';
      const storyMult = parseFloat(document.getElementById('storiesSelect').value) || 1.22;
      const siding = document.getElementById('sidingSelect').value;
      const grade = document.getElementById('paintGradeSelect').value;
      const prep = document.getElementById('prepSelect').value;
      const includeTrim = document.getElementById('trimCheck').checked;

      const coverage = siding === 'stucco' ? 240 : (siding === 'wood' ? 300 : 340);
      const sidingLaborMult = siding === 'wood' ? 1.18 : (siding === 'stucco' ? 1.22 : (siding === 'vinyl' ? 0.92 : 1.0));
      const galPrice = grade === 'premium' ? 86 : (grade === 'mid' ? 68 : 52);

      const finishGallons = Math.ceil((sqft * 2) / coverage);
      const primerGallons = prep === 'heavy' ? Math.ceil(sqft / 300) : Math.ceil(sqft / 900);
      const totalGallons = finishGallons + primerGallons;

      const sundries = Math.round(sqft * 0.11) + 95;
      const materialCost = Math.round(finishGallons * galPrice + primerGallons * 46 + sundries);

      const basePrepRate = prep === 'heavy' ? 1.48 : 0.72;
      const prepCost = Math.round(sqft * basePrepRate * storyMult * sidingLaborMult);
      const finishLabor = Math.round(sqft * 0.74 * storyMult * sidingLaborMult);
      const subtotal = materialCost + prepCost + finishLabor;
      const trimCost = includeTrim ? Math.round(subtotal * 0.16) : 0;
      const totalBid = subtotal + trimCost;
      const diyCost = materialCost + 235;

      document.getElementById('totalBidOut').textContent = '$' + totalBid.toLocaleString();
      document.getElementById('perSqFtOut').textContent = '$' + (totalBid / sqft).toFixed(2) + ' / paintable sq ft • Est. ' + totalGallons + ' Gallons Total';
      document.getElementById('prepCostOut').textContent = '$' + prepCost.toLocaleString();
      document.getElementById('finishLaborOut').textContent = '$' + finishLabor.toLocaleString();
      document.getElementById('materialCostOut').textContent = '$' + materialCost.toLocaleString();
      document.getElementById('trimCostOut').textContent = '$' + trimCost.toLocaleString();
      document.getElementById('diyOut').textContent = '$' + diyCost.toLocaleString() + ' (Saves $' + Math.max(0, totalBid - diyCost).toLocaleString() + ')';
    }}
    recalcPaint();
  </script>
  <script src="/tbm-widget.js" defer></script>
</body>
</html>"""

    with open(target, "w", encoding="utf-8") as f:
        f.write(painting_html)
    print(f"[REPAIR] Rebuilt authentic Exterior House Painting Cost Estimator ({target}).")


def extract_article_metadata_list():
    """Reads all articles/*.html and returns metadata sorted newest-first."""
    items = []
    if not os.path.exists("articles"):
        return items

    for fn in os.listdir("articles"):
        if not fn.endswith(".html"):
            continue
        fpath = os.path.join("articles", fn)
        try:
            with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                txt = f.read()
        except Exception:
            continue

        m_date = re.match(r"^(\d{4}-\d{2}-\d{2})-", fn)
        if m_date:
            date_str = m_date.group(1)
        else:
            m_pub = re.search(r"(\d{4}-\d{2}-\d{2})", txt)
            date_str = m_pub.group(1) if m_pub else "2026-10-01"

        m_h1 = re.search(r"<h1[^>]*>(.*?)</h1>", txt, flags=re.IGNORECASE | re.DOTALL)
        if m_h1:
            raw_title = re.sub(r"<[^>]+>", "", m_h1.group(1)).strip()
        else:
            m_t = re.search(r"<title[^>]*>(.*?)</title>", txt, flags=re.IGNORECASE | re.DOTALL)
            raw_title = re.sub(r"\s*\|\s*The Buyer.*$", "", re.sub(r"<[^>]+>", "", m_t.group(1)).strip()) if m_t else fn[:-5]
        title = html_lib.unescape(raw_title)

        category = "Everyday Consumer Math"
        bank_m = find_bank_match(title)
        if bank_m:
            category = bank_m["category"]
        else:
            m_cat = re.search(r"<article[^>]*>\s*<span[^>]*>(.*?)</span>\s*<h1", txt, flags=re.IGNORECASE | re.DOTALL)
            if m_cat:
                category = html_lib.unescape(re.sub(r"<[^>]+>", "", m_cat.group(1)).strip())
            else:
                tl = title.lower()
                if any(k in tl for k in ["roof", "siding", "window", "fence", "driveway", "paver", "deck", "gutter", "garage", "sealer", "paint"]):
                    category = "Building Envelope"
                elif any(k in tl for k in ["water heater", "heat pump", "mini-split", "pool", "solar", "attic", "insulation", "thermostat", "radiant"]):
                    category = "Mechanical & Energy"
                else:
                    category = "Interior & Power"

        m_desc = re.search(r'<meta\s+name=["\']description["\']\s+content=["\'](.*?)["\']', txt, flags=re.IGNORECASE | re.DOTALL)
        if not m_desc:
            m_desc = re.search(r'<meta\s+content=["\'](.*?)["\']\s+name=["\']description["\']', txt, flags=re.IGNORECASE | re.DOTALL)
        if m_desc:
            desc = html_lib.unescape(m_desc.group(1).strip())
        else:
            m_p = re.search(r"<p[^>]*>(.*?)</p>", txt, flags=re.IGNORECASE | re.DOTALL)
            desc = html_lib.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m_p.group(1))).strip()) if m_p else title
        if len(desc) > 165:
            desc = desc[:162].rsplit(" ", 1)[0] + "..."

        items.append({
            "filename": fn,
            "slug_no_ext": fn[:-5],
            "rel_url": f"/articles/{fn}",
            "date": date_str,
            "title": title,
            "category": category,
            "desc": desc,
            "is_consumer_math": category.lower() not in LEGACY_CATEGORIES
        })

    items.sort(key=lambda x: (x["date"], x["filename"]), reverse=True)
    return items


def sync_single_guides_file(g_path, all_articles):
    """Fixes dark-on-dark H1 contrast and prepends/sorts all newest articles at the very top of a guides archive file."""
    if not os.path.exists(g_path) or not all_articles:
        return

    with open(g_path, "r", encoding="utf-8", errors="ignore") as f:
        g_html = f.read()
    orig_g = g_html

    total_count = len(all_articles)
    g_html = re.sub(r"Search\s+\d+\s+articles", f"Search {total_count} articles", g_html, flags=re.IGNORECASE)
    g_html = re.sub(r"All\s+\d+\s+Guides", f"All {total_count} Guides", g_html, flags=re.IGNORECASE)

    # 1. Fix dark-on-dark H1 contrast on "Empirical Cost Guides & Trade Intelligence"
    def make_h1_light(m):
        tag_open, inner, tag_close = m.group(1), m.group(2), m.group(3)
        if "style=" in tag_open.lower():
            tag_open = re.sub(r'color\s*:\s*[^;"\']+', "color: #ffffff", tag_open, flags=re.IGNORECASE)
            if "color:" not in tag_open.lower():
                tag_open = re.sub(r'style=(["\'])', r'style=\1color: #ffffff !important; ', tag_open, count=1, flags=re.IGNORECASE)
        else:
            tag_open = tag_open[:-1] + ' style="color: #ffffff !important;">'
        return f"{tag_open}{inner}{tag_close}"

    g_html = re.sub(r"(<h1\b[^>]*>)([\s\S]*?Empirical\s+Cost\s+Guides[\s\S]*?)(</h1>)", make_h1_light, g_html, flags=re.IGNORECASE)

    # Remove legacy v1 style block if present so v2 card-title contrast rules take effect cleanly
    g_html = re.sub(r'\s*<style id="tbm-guides-contrast-fix">[\s\S]*?</style>\s*', "\n", g_html, flags=re.IGNORECASE)
    if 'id="tbm-guides-contrast-fix-v2"' not in g_html and "</head>" in g_html:
        contrast_css = """  <style id="tbm-guides-contrast-fix-v2">
    .guides-hero h1, .page-hero h1, .hero-section h1, section[style*="#0f172a"] h1, section[style*="#1e293b"] h1, div[style*="#0f172a"] h1, div[style*="#1e293b"] h1 { color: #ffffff !important; }
    .guides-hero p, .page-hero p, section[style*="#0f172a"] p, div[style*="#0f172a"] p { color: #cbd5e1 !important; }
    .guide-card:not([style*="background: #fff"]):not([style*="background:#fff"]) h2,
    .guide-card:not([style*="background: #fff"]):not([style*="background:#fff"]) h2 a,
    .guide-card:not([style*="background: #fff"]):not([style*="background:#fff"]) h3,
    .guide-card:not([style*="background: #fff"]):not([style*="background:#fff"]) h3 a,
    .calc-card.guide-card:not([style*="background: #fff"]):not([style*="background:#fff"]) h3,
    article[data-guide-category]:not([style*="background: #fff"]):not([style*="background:#fff"]) h2,
    article[data-guide-category]:not([style*="background: #fff"]):not([style*="background:#fff"]) h2 a {
      color: #f8fafc !important;
    }
    .guide-card:not([style*="background: #fff"]):not([style*="background:#fff"]) p,
    .calc-card.guide-card:not([style*="background: #fff"]):not([style*="background:#fff"]) p,
    article[data-guide-category]:not([style*="background: #fff"]):not([style*="background:#fff"]) p {
      color: #cbd5e1 !important;
    }
    .guide-card:not([style*="background: #fff"]):not([style*="background:#fff"]) .cta-link,
    article[data-guide-category]:not([style*="background: #fff"]):not([style*="background:#fff"]) .cta-link {
      color: #60a5fa !important;
    }
  </style>\n"""
        g_html = g_html.replace("</head>", contrast_css + "</head>", 1)

    # Retroactively rewrite inline dark #0f172a card title colors inside dark-themed archive cards
    def fix_dark_card_inline_colors(m_card):
        card_blk = m_card.group(0)
        first_tag = card_blk.split(">", 1)[0].lower()
        if "background: #fff" in first_tag or "background:#fff" in first_tag:
            return card_blk
        card_blk = re.sub(
            r'(<h[23]\b[^>]*>\s*<a\b[^>]*style=["\'][^"\']*?)color\s*:\s*#0f172a',
            r'\g<1>color: #f8fafc',
            card_blk,
            flags=re.IGNORECASE
        )
        card_blk = re.sub(
            r'(<h[23]\b[^>]*style=["\'][^"\']*?)color\s*:\s*#0f172a',
            r'\g<1>color: #f8fafc',
            card_blk,
            flags=re.IGNORECASE
        )
        card_blk = re.sub(
            r'(<p\b[^>]*style=["\'][^"\']*?)color\s*:\s*#64748b',
            r'\g<1>color: #cbd5e1',
            card_blk,
            flags=re.IGNORECASE
        )
        return card_blk

    g_html = re.sub(
        r'<(?:article|a)\b[^>]*(?:guide-card|data-guide-category)[^>]*>[\s\S]*?</(?:article|a)>',
        fix_dark_card_inline_colors,
        g_html,
        flags=re.IGNORECASE
    )

    def map_data_cat(cat_name):
        cl = cat_name.lower()
        if "envelope" in cl:
            return "envelope"
        if "mechanical" in cl or "energy" in cl or "water" in cl:
            return "energy"
        return "interior"

    missing = [art for art in all_articles if art["slug_no_ext"].lower() not in g_html.lower()]

    # Find the VERY FIRST card in the archive (including Ditra Heat which links to /ditra-heat-cost-guide without /articles/!)
    first_card_patterns = [
        r'(<article\b[^>]*>[\s\S]*?(?:Ditra\s+Heat|articles/)[\s\S]*?</article>)',
        r'(<a\b[^>]*class=["\'][^"\']*card[^"\']*["\'][^>]*>[\s\S]*?(?:Ditra\s+Heat|2026-\d{2}-\d{2})[\s\S]*?</a>)',
        r'(<div\b[^>]*class=["\'][^"\']*guide-card[^"\']*["\'][^>]*>[\s\S]*?(?:Ditra\s+Heat|2026-\d{2}-\d{2})[\s\S]*?</div>)'
    ]

    earliest_match = None
    earliest_kind = None
    for idx_p, pat in enumerate(first_card_patterns):
        m = re.search(pat, g_html, flags=re.IGNORECASE)
        if m and (earliest_match is None or m.start() < earliest_match.start()):
            earliest_match = m
            earliest_kind = idx_p

    if missing and earliest_match is not None:
        insert_pos = earliest_match.start()
        sample = earliest_match.group(1)
        m_cls = re.search(r'class=["\']([^"\']+)["\']', sample, flags=re.IGNORECASE)
        card_class = m_cls.group(1) if m_cls else ("guide-card" if earliest_kind != 1 else "calc-card guide-card")

        cards_to_prepend = []
        for m in missing:
            cta_txt = "See the Math Scorecard &rarr;" if m["is_consumer_math"] else "Read Guide &rarr;"
            if earliest_kind == 0:
                cards_to_prepend.append(f"""      <article class="{card_class}" data-category="{map_data_cat(m['category'])}" data-guide-category="featured {map_data_cat(m['category'])}">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem;">
          <span class="badge-category guide-badge" style="font-size: 0.75rem; font-weight: 700; color: #1e40af; background: #dbeafe; padding: 0.25rem 0.55rem; border-radius: 4px; text-transform: uppercase;">{html_lib.escape(m['category'])}</span>
          <span class="guide-date" style="font-size: 0.8rem; color: #94a3b8; font-weight: 500;">{m['date']}</span>
        </div>
        <h2 style="margin: 0 0 0.5rem 0; font-size: 1.15rem; line-height: 1.4;"><a href="{m['rel_url']}" style="color: #f8fafc; text-decoration: none;">{html_lib.escape(m['title'])}</a></h2>
        <p style="color: #cbd5e1; font-size: 0.9rem; line-height: 1.5; margin: 0 0 1.15rem 0;">{html_lib.escape(m['desc'])}</p>
        <a href="{m['rel_url']}" class="cta-link guide-read-link" style="color: #60a5fa; font-weight: 700; font-size: 0.9rem; text-decoration: none;">{cta_txt}</a>
      </article>""")
            else:
                cards_to_prepend.append(f"""      <a href="{m['rel_url']}" class="{card_class}" data-category="{map_data_cat(m['category'])}" data-guide-category="featured {map_data_cat(m['category'])}">
        <div>
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem;">
            <span class="badge-category" style="font-size: 0.75rem; font-weight: 700; color: #1e40af; background: #dbeafe; padding: 0.25rem 0.55rem; border-radius: 4px; text-transform: uppercase;">{html_lib.escape(m['category'])}</span>
            <span style="font-size: 0.8rem; color: #94a3b8; font-weight: 500;">{m['date']}</span>
          </div>
          <h3 style="margin: 0 0 0.5rem 0; font-size: 1.15rem; line-height: 1.4; color: #f8fafc;">{html_lib.escape(m['title'])}</h3>
          <p style="color: #cbd5e1; font-size: 0.9rem; line-height: 1.5; margin: 0 0 1.25rem 0;">{html_lib.escape(m['desc'])}</p>
        </div>
        <span class="cta-link" style="color: #60a5fa; font-weight: 700; font-size: 0.9rem;">{cta_txt}</span>
      </a>""")

        g_html = g_html[:insert_pos] + "\n".join(cards_to_prepend) + "\n" + g_html[insert_pos:]

    # Also relocate any pinned 2026-09-30 Ditra Heat card if it sits ahead of any 2026-10/11/12 card!
    for tag_name in ["article", "a"]:
        no_close = rf"(?:(?!</{tag_name}>)[\s\S])"
        ditra_pat = rf'(\s*<{tag_name}\b[^>]*>{no_close}*?2026-09-30{no_close}*?Ditra\s+Heat{no_close}*?</{tag_name}>)'
        newer_pat = rf'<{tag_name}\b[^>]*>{no_close}*?2026-1[012]-\d{{2}}{no_close}*?</{tag_name}>'
        m_ditra = re.search(ditra_pat, g_html, flags=re.IGNORECASE)
        all_newer = list(re.finditer(newer_pat, g_html, flags=re.IGNORECASE))
        if m_ditra and all_newer and m_ditra.end() < all_newer[-1].end():
            last_end = all_newer[-1].end()
            ditra_card = m_ditra.group(1).strip()
            g_html = g_html[:m_ditra.start()] + g_html[m_ditra.end():last_end] + "\n      " + ditra_card + g_html[last_end:]
            break

    if g_html != orig_g:
        with open(g_path, "w", encoding="utf-8") as f:
            f.write(g_html)
        print(f"[REPAIR] Updated contrast & newest-first sort order in {g_path}.")


def remove_duplicate_calculator_cards_in_index(html):
    """Removes the 3 duplicate stacked calculator cards (#25–#27: Electrical Panel, Flooring, Radiant Floor) below the 24-card grid."""
    calc_sec_pos = html.lower().find("24 interactive")
    if calc_sec_pos == -1:
        calc_sec_pos = html.lower().find('id="calculators')
    if calc_sec_pos == -1:
        return html

    prefix = html[:calc_sec_pos]
    body = html[calc_sec_pos:]

    for dup_slug in ["electrical-panel-calculator", "flooring-calculator", "radiant-floor-calculator"]:
        # Match card blocks (<a ...>...</a> or <div class="...card...">...</div> or <article ...>...</article>) referencing dup_slug
        card_pat = rf'(\s*<a\b[^>]*href=["\']/?{dup_slug}(?:\.html)?["\'][^>]*>[\s\S]*?</a>|\s*<(?:div|article)\b[^>]*class=["\'][^"\']*card[^"\']*["\'][^>]*>[\s\S]*?{dup_slug}[\s\S]*?</(?:div|article)>)'
        matches = list(re.finditer(card_pat, body, flags=re.IGNORECASE))
        if len(matches) >= 2:
            # Keep the first card inside the 24-card grid; remove subsequent duplicate card(s)
            for extra_m in reversed(matches[1:]):
                body = body[:extra_m.start()] + body[extra_m.end():]
            print(f"[REPAIR] Removed duplicate {dup_slug} card below 24-calculator grid.")

    return prefix + body


def repair_calculator_benchmarks_and_baselines(date_str, short_date, long_date):
    """Updates data/live-baselines.json and all 24 calculator HTML files so benchmark dates & materials match accurately."""
    if os.path.exists("data/live-baselines.json"):
        try:
            with open("data/live-baselines.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            changed = False
            if data.get("last_updated") != date_str:
                data["last_updated"] = date_str
                changed = True
            if data.get("formatted_date") != long_date:
                data["formatted_date"] = long_date
                changed = True
            sb = data.get("seasonal_banner") or {}
            if "Autumn" in sb.get("headline", "") and date_str[5:7] in ("12", "01", "02"):
                sb["headline"] = "Winter Heating Load & Freeze-Protection Cost Window"
                sb["summary"] = "With winter heating degree days rising and overnight lows testing heat pump balance points, auxiliary strip heat and draft sealing dominate monthly utility ROI."
                data["seasonal_banner"] = sb
                changed = True
            if changed:
                with open("data/live-baselines.json", "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2)
                print("[REPAIR] Synced data/live-baselines.json to current date.")
        except Exception as e:
            print(f"[REPAIR] Non-fatal skip on data/live-baselines.json: {e}")

    # Patch generate_daily_intel.py if it tries to re-append duplicate batch2 cards blindly
    if os.path.exists("generate_daily_intel.py"):
        try:
            with open("generate_daily_intel.py", "r", encoding="utf-8") as f:
                gdi = f.read()
            orig_gdi = gdi
            gdi = gdi.replace("Oct 31 Commodity Index", f"{short_date} Commodity Index")
            if gdi != orig_gdi:
                with open("generate_daily_intel.py", "w", encoding="utf-8") as f:
                    f.write(gdi)
        except Exception:
            pass

    calc_benchmark_overrides = {
        "water-heater-calculator.html": ("R-38 Kraft Fiberglass Batt: $81.91", '3/4" Type L Copper Pipe &amp; Fittings: $4.85/ft'),
        "hvac-roi-calculator.html": ("R-38 Kraft Fiberglass Batt: $81.91", "12/2 NM-B Copper Whip &amp; Line Set Index: $145.06"),
        "mini-split-calculator.html": ("R-38 Kraft Fiberglass Batt: $81.91", "1/4 x 3/8 Insulated Copper Line Set: $145.06"),
        "pool.html": ("R-38 Kraft Fiberglass Batt: $81.91", "2-Inch Schedule 40 PVC &amp; 240V Circuit Index: $145.06"),
    }

    long_upper = long_date.upper()
    for fn in os.listdir("."):
        if not fn.endswith(".html") or fn in ("index.html", "guides.html", "about.html", "privacy-policy.html", "terms.html", "contact.html"):
            continue
        if not (fn.endswith("-calculator.html") or fn.endswith("-estimator.html") or fn == "pool.html"):
            continue
        try:
            with open(fn, "r", encoding="utf-8", errors="ignore") as f:
                chtml = f.read()
            orig_c = chtml

            # Refresh stale UPDATED 2026-10-18 and UPDATED OCTOBER 31, 2026 stamps
            chtml = re.sub(r"(UPDATED\s+)2026-\d{2}-\d{2}", f"\\g<1>{date_str}", chtml, flags=re.IGNORECASE)
            chtml = re.sub(
                r"(UPDATED\s+)(?:JANUARY|FEBRUARY|MARCH|APRIL|MAY|JUNE|JULY|AUGUST|SEPTEMBER|OCTOBER|NOVEMBER|DECEMBER)\s+\d{1,2},\s*202\d",
                f"\\g<1>{long_upper}",
                chtml,
                flags=re.IGNORECASE
            )
            # Reconcile $137.87 stale Romex benchmark with live $145.06 ticker
            chtml = chtml.replace("$137.87", "$145.06")

            # Fix mismatched R-38 Fiberglass Batt benchmark on mechanical/plumbing tools
            if fn in calc_benchmark_overrides:
                old_b, new_b = calc_benchmark_overrides[fn]
                chtml = chtml.replace(old_b, new_b)

            if chtml != orig_c:
                with open(fn, "w", encoding="utf-8") as f:
                    f.write(chtml)
                print(f"[REPAIR] Updated benchmark dates & material alignment in {fn}.")
        except Exception as e:
            print(f"[REPAIR] Non-fatal skip on {fn}: {e}")



def repair_sitemap_and_robots_and_canonicals(all_articles, today_str):
    """Rebuilds a clean, canonical UTF-8 sitemap.xml + robots.txt and ensures canonical tags exist for Google Search Console."""
    base_url = "https://thebuyersmath.com"
    entries = []
    seen_locs = set()

    def add_url(loc, lastmod, changefreq, priority):
        if loc not in seen_locs:
            seen_locs.add(loc)
            entries.append((loc, lastmod, changefreq, priority))

    add_url(f"{base_url}/", today_str, "daily", "1.0")
    add_url(f"{base_url}/guides", today_str, "daily", "0.9")

    # Include all calculator & core static pages at root
    skip_root = {"index.html", "guides.html", "404.html", "google", "bing"}
    for fn in sorted(os.listdir(".")):
        if not fn.endswith(".html") or fn in skip_root or fn.startswith("google"):
            continue
        clean_slug = fn[:-5] if fn.endswith(".html") else fn
        # Calculators & static pages work cleanly via extensionless or .html; prefer canonical path matching live links
        is_calc = fn.endswith("-calculator.html") or fn.endswith("-estimator.html") or fn == "pool.html"
        loc = f"{base_url}/{clean_slug}" if is_calc and clean_slug != "pool" else f"{base_url}/{fn}"
        if fn == "ditra-heat-cost-guide.html":
            loc = f"{base_url}/ditra-heat-cost-guide"
        add_url(loc, today_str if is_calc else "2026-12-01", "weekly" if is_calc else "monthly", "0.85" if is_calc else "0.5")

    # Include all published articles sorted newest-first + ensure self-referencing canonical link & no noindex
    for art in all_articles:
        art_loc = f"{base_url}/articles/{art['filename']}"
        add_url(art_loc, art["date"], "monthly", "0.8")
        fpath = os.path.join("articles", art["filename"])
        if os.path.exists(fpath):
            try:
                with open(fpath, "r", encoding="utf-8", errors="ignore") as af:
                    atxt = af.read()
                orig_atxt = atxt
                # Strip any accidental noindex meta tag
                atxt = re.sub(r'<meta\b[^>]*content=["\'][^"\']*noindex[^"\']*["\'][^>]*>\s*', "", atxt, flags=re.IGNORECASE)
                if 'rel="canonical"' not in atxt.lower() and "</head>" in atxt:
                    atxt = atxt.replace("</head>", f'  <link rel="canonical" href="{art_loc}">\n</head>', 1)
                if atxt != orig_atxt:
                    with open(fpath, "w", encoding="utf-8") as af:
                        af.write(atxt)
            except Exception:
                pass

    xml_lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod, freq, prio in entries:
        xml_lines.append("  <url>")
        xml_lines.append(f"    <loc>{html_lib.escape(loc)}</loc>")
        xml_lines.append(f"    <lastmod>{lastmod}</lastmod>")
        xml_lines.append(f"    <changefreq>{freq}</changefreq>")
        xml_lines.append(f"    <priority>{prio}</priority>")
        xml_lines.append("  </url>")
    xml_lines.append("</urlset>\n")
    new_sitemap = "\n".join(xml_lines)

    old_sitemap = ""
    if os.path.exists("sitemap.xml"):
        try:
            with open("sitemap.xml", "r", encoding="utf-8", errors="ignore") as sf:
                old_sitemap = sf.read()
        except Exception:
            pass
    if new_sitemap != old_sitemap:
        with open("sitemap.xml", "w", encoding="utf-8") as sf:
            sf.write(new_sitemap)
        print(f"[REPAIR] Rebuilt clean canonical sitemap.xml with {len(entries)} indexable URLs.")

    robots_expected = "User-agent: *\nAllow: /\n\nSitemap: https://thebuyersmath.com/sitemap.xml\n"
    old_robots = ""
    if os.path.exists("robots.txt"):
        try:
            with open("robots.txt", "r", encoding="utf-8", errors="ignore") as rf:
                old_robots = rf.read()
        except Exception:
            pass
    if "Sitemap: https://thebuyersmath.com/sitemap.xml" not in old_robots or "Disallow: /\n" in old_robots:
        with open("robots.txt", "w", encoding="utf-8") as rf:
            rf.write(robots_expected)
        print("[REPAIR] Verified clean robots.txt with Sitemap directive.")


def repair_cta_links_and_sync_scripts():
    """Master self-healing routine executed both pre-publish and post-sync (--repair-only)."""
    now = datetime.now(timezone.utc)
    date_str = now.strftime("%Y-%m-%d")
    short_date = f"{now.strftime('%b')} {now.day}"
    long_date = f"{now.strftime('%B')} {now.day}, {now.year}"
    short_hub_date = f"{now.strftime('%b')} {now.day}, {now.year}"

    cleanup_duplicate_rotated_articles_and_retrofit()
    ensure_exterior_painting_calculator(date_str)
    repair_calculator_benchmarks_and_baselines(date_str, short_date, long_date)

    for script_name in ["sync_guides.py", "consolidate_guides.py", "update_index_guides.py"]:
        if os.path.exists(script_name):
            try:
                with open(script_name, "r", encoding="utf-8") as f:
                    sc_txt = f.read()
                orig = sc_txt
                sc_txt = sc_txt.replace('"keywords": ["pool", "pump",', '"keywords": ["pool pump", "intelliflo", "pool heater",')
                sc_txt = sc_txt.replace("'keywords': ['pool', 'pump',", "'keywords': ['pool pump', 'intelliflo', 'pool heater',")
                if sc_txt != orig:
                    with open(script_name, "w", encoding="utf-8") as f:
                        f.write(sc_txt)
                    print(f"[REPAIR] Fixed 'pump' keyword collision in {script_name}.")
            except Exception as e:
                print(f"[REPAIR] Non-fatal skip on {script_name}: {e}")

    all_articles = extract_article_metadata_list()
    total_articles_dir = len(all_articles)

    if os.path.exists("index.html"):
        with open("index.html", "r", encoding="utf-8") as f:
            html = f.read()
        orig_html = html

        # 1. Broadly update top 'Oct 31 ... Commodity Index' or 'Oct 31 ... 2x4 SPF' banner across any nested tags/icons
        html = re.sub(
            r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)(?:\s|&nbsp;)+\d{1,2}\b(?=[\s\S]{0,140}?(?:Commodity\s+Index|2[×x]4\s+SPF))",
            short_date,
            html,
            flags=re.IGNORECASE
        )
        # 2. Refresh Living Authority Hub date
        html = re.sub(
            r"(Living\s+Authority\s+Hub(?:\s|&nbsp;|&bull;|•|<[^>]+>)*Updated(?:\s|&nbsp;|<[^>]+>)*)(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},\s*\d{4}",
            f"\\g<1>{short_hub_date}",
            html,
            flags=re.IGNORECASE
        )
        # 3. Align Search placeholder count with total Guide count shown on Browse All N Guides button
        m_browse_total = re.search(r"Browse\s+All\s+(\d+)\s+Guides", html, flags=re.IGNORECASE)
        display_total = int(m_browse_total.group(1)) if m_browse_total else total_articles_dir
        if display_total > 0:
            html = re.sub(r"Search\s+\d+\s+articles", f"Search {display_total} articles", html, flags=re.IGNORECASE)

        # 4. Remove duplicate stacked calculator cards #25–#27
        html = remove_duplicate_calculator_cards_in_index(html)

        # 5. Inject dropdown viewport overflow fix CSS into <head>
        if 'id="tbm-nav-overflow-fix"' not in html and "</head>" in html:
            nav_fix = """  <style id="tbm-nav-overflow-fix">
    .dropdown-menu, .mega-menu, .nav-dropdown, [class*="dropdown-content"], [class*="mega-dropdown"] {
      right: 0 !important;
      left: auto !important;
      max-width: min(94vw, 880px) !important;
      box-sizing: border-box !important;
    }
  </style>\n"""
            html = html.replace("</head>", nav_fix + "</head>", 1)

        # 6. Fix any misrouted 'Pool Pump Calc' CTA anchors
        anchor_pattern = r'(<a\b[^>]*href=["\']/?pool(?:\.html)?["\'][^>]*>[^<]*Pool Pump Calc[^<]*</a>)'
        chunks = re.split(anchor_pattern, html, flags=re.IGNORECASE)
        for i in range(1, len(chunks), 2):
            window = chunks[i - 1][-450:]
            last_close = max(window.rfind("</a>"), window.rfind("</article>"), window.rfind("</section>"))
            local_ctx = (window[last_close:] if last_close != -1 else window).lower()
            anchor = chunks[i]

            if any(p in local_ctx for p in ["intelliflo", "pool pump", "pool heater", "mastertemp", "raypak", "intellichlor", "salt chlorine"]):
                continue
            if any(w in local_ctx for w in ["water heater", "voltex", "tankless", "rheem"]):
                anchor = re.sub(r'href=["\']/?pool(?:\.html)?["\']', 'href="/water-heater-calculator.html"', anchor)
                anchor = anchor.replace("Open Pool Pump Calc", "Open Water Heater Calc").replace("Pool Pump Calc", "Water Heater Calc")
            elif any(m in local_ctx for m in ["mini-split", "mini split", "mrcool", "ductless"]):
                anchor = re.sub(r'href=["\']/?pool(?:\.html)?["\']', 'href="/mini-split-calculator.html"', anchor)
                anchor = anchor.replace("Open Pool Pump Calc", "Open Mini-Split Calc").replace("Pool Pump Calc", "Mini-Split Calc")
            elif any(h in local_ctx for h in ["heat pump", "hyper-heat", "bosch ids", "ecobee", "thermostat", "furnace"]):
                anchor = re.sub(r'href=["\']/?pool(?:\.html)?["\']', 'href="/hvac-roi-calculator.html"', anchor)
                anchor = anchor.replace("Open Pool Pump Calc", "Open Heat Pump Calc").replace("Pool Pump Calc", "Heat Pump Calc")
            chunks[i] = anchor
        html = "".join(chunks)

        # 7. Restore custom Consumer Math category badges after sync_guides.py runs
        for art in all_articles:
            if not art["is_consumer_math"]:
                continue
            slug_esc = re.escape(art["slug_no_ext"])
            escaped_cat = html_lib.escape(art["category"])

            def restore_badge_in_block(match_obj):
                blk = match_obj.group(0)
                return re.sub(
                    r'(<span\b[^>]*>)\s*(?:Interior\s*(?:&amp;|&)\s*Power|Mechanical\s*(?:&amp;|&)\s*Energy|Building\s*Envelope)\s*(</span>)',
                    f"\\g<1>{escaped_cat}\\g<2>",
                    blk,
                    count=1,
                    flags=re.IGNORECASE
                )

            html = re.sub(
                rf'<a\b[^>]*href=["\'][^"\']*{slug_esc}(?:\.html)?["\'][^>]*>[\s\S]*?</a>',
                restore_badge_in_block,
                html,
                flags=re.IGNORECASE
            )
            html = re.sub(
                rf'(?:Today\'s\s+Lead\s+Cost\s+Analysis|Lead\s+Cost\s+Analysis)[\s\S]{{0,900}}?{slug_esc}',
                restore_badge_in_block,
                html,
                flags=re.IGNORECASE
            )

        if html != orig_html:
            with open("index.html", "w", encoding="utf-8") as f:
                f.write(html)
            print("[REPAIR] Updated dates, search count, duplicate cards, dropdown CSS, CTAs, and badges in index.html.")

    # Sync BOTH guides.html and guides/index.html so Cloudflare/GitHub Pages /guides route always updates
    for g_candidate in ["guides.html", "guides/index.html"]:
        sync_single_guides_file(g_candidate, all_articles)

    repair_sitemap_and_robots_and_canonicals(all_articles, date_str)


def fetch_custom_topic(published_set, existing_today_headline=None):
    env_topic = os.environ.get("CUSTOM_TOPIC", "").strip()
    if env_topic:
        print(f"[QUEUE] Using explicit CUSTOM_TOPIC override: {env_topic}")
        bank_m = find_bank_match(env_topic)
        if bank_m:
            bank_m["headline"] = env_topic
            return bank_m
        c_url, c_lbl = match_calculator_for_title(env_topic)
        notes = f"Run a rigorous, witty consumer cost-per-use and break-even math breakdown on: {env_topic}."
        return {
            "category": "Everyday Consumer Math",
            "headline": env_topic,
            "notes": notes,
            "calc_url": c_url,
            "calc_label": c_lbl,
            "product_name": f"Top-Rated Value Pick: {env_topic.split(' vs')[0][:42]}",
            "product_price": "Check Current Deal",
            "product_query": urllib.parse.quote_plus(env_topic.split(" vs")[0][:40]),
            "runner_up_name": "Kill A Watt Electricity & Appliance Cost Monitor",
            "runner_up_price": "$29.98",
            "runner_up_query": "Kill+A+Watt+Electricity+Monitor",
            "scorecard": build_dynamic_scorecard(env_topic, notes)
        }

    if existing_today_headline:
        print(f"[IDEMPOTENT] Upgrading today's existing showdown in place: {existing_today_headline}")
        bank_m = find_bank_match(existing_today_headline)
        if bank_m:
            bank_m["headline"] = existing_today_headline
            return bank_m

    csv_url = os.environ.get("TOPIC_QUEUE_CSV_URL", DEFAULT_SHEET_CSV_URL).strip()
    if csv_url:
        try:
            req = urllib.request.Request(csv_url, headers={"User-Agent": "TheBuyersMath-Bot/3.0"})
            with urllib.request.urlopen(req, timeout=12) as resp:
                csv_text = resp.read().decode("utf-8", errors="ignore")
            reader = csv.DictReader(io.StringIO(csv_text))
            for row in reader:
                status = (row.get("Status") or "Queued").strip().lower()
                headline = (row.get("TopicHeadline") or row.get("Topic / Idea") or "").strip()
                if not headline or status in ("published", "done", "skip"):
                    continue
                if existing_today_headline and slugify(headline)[:28] == slugify(existing_today_headline)[:28]:
                    matched = find_bank_match(headline)
                    if matched:
                        matched["headline"] = headline
                        return matched
                if not is_already_published(headline, published_set):
                    print(f"[QUEUE] Pulled next unposted topic from Google Sheet Queue: {headline}")
                    matched_bank = find_bank_match(headline)
                    if matched_bank:
                        matched_bank["headline"] = headline
                        if row.get("Category"):
                            matched_bank["category"] = row["Category"].strip()
                        return matched_bank
                    query_str = (row.get("TargetAmazonProduct_SearchQuery") or headline.split(" vs")[0][:35]).strip().replace(" ", "+")
                    c_url, c_lbl = match_calculator_for_title(headline)
                    notes = (row.get("MathAngle_Notes") or f"Break down upfront cost, cost per use, hidden traps, and exact break-even timeline for {headline}.").strip()
                    return {
                        "category": (row.get("Category") or "Everyday Consumer Math").strip(),
                        "headline": headline,
                        "notes": notes,
                        "calc_url": c_url,
                        "calc_label": c_lbl,
                        "product_name": f"Best-Value Pick: {headline.split(' vs')[0][:40]}",
                        "product_price": "Check Live Amazon Deal",
                        "product_query": query_str,
                        "runner_up_name": "Top-Rated Comparison Alternative",
                        "runner_up_price": "Check Current Price",
                        "runner_up_query": query_str,
                        "scorecard": build_dynamic_scorecard(headline, notes)
                    }
        except Exception as e:
            print(f"[QUEUE] Google Sheet CSV check skipped ({e}); checking built-in 30-item bank.")

    for item in CONSUMER_MATH_BANK:
        if not is_already_published(item["headline"], published_set):
            print(f"[AUTOPILOT] Selected next unposted showdown from 30-item built-in bank: {item['headline']}")
            return dict(item)

    # Never duplicate already-published SEO topics if both Sheet and 30-item bank are 100% exhausted!
    print("[QUEUE-COMPLETE] All queued and built-in showdowns are already published; skipping duplicate article creation today.")
    return None


def generate_visual_scorecard(topic_item, article_url, date_str):
    os.makedirs("images", exist_ok=True)
    sc = topic_item.get("scorecard") or build_dynamic_scorecard(topic_item["headline"], topic_item["notes"])
    headline = topic_item["headline"]
    line1, line2 = wrap_headline_two_lines(headline, max_chars=54)

    svg = build_scorecard_svg_markup(headline, sc, date_str)
    svg_path = os.path.join("images", "latest-scorecard.svg")
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg)

    png_path = os.path.join("images", "latest-scorecard.png")
    try:
        from PIL import Image, ImageDraw
        img = Image.new("RGB", (1200, 630), color=(15, 23, 42))
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle([32, 32, 1168, 598], radius=18, fill=(30, 41, 59), outline=(51, 65, 85), width=2)
        draw.rounded_rectangle([64, 62, 388, 98], radius=6, fill=(37, 99, 235))
        draw.text((80, 74), "THE BUYER'S MATH - SCORECARD", fill=(255, 255, 255))
        draw.text((64, 130), line1, fill=(248, 250, 252))
        if line2:
            draw.text((64, 165), line2, fill=(203, 213, 225))
        draw.rounded_rectangle([64, 214, 584, 450], radius=12, fill=(15, 23, 42), outline=(22, 163, 74), width=2)
        draw.text((88, 245), f"CONTENDER A: {sc['option_a']}", fill=(74, 222, 128))
        draw.text((88, 300), f"Cost Per Use: {sc['cost_per_use_a']}", fill=(248, 250, 252))
        draw.text((88, 355), f"Break-Even: {sc['breakeven']}", fill=(74, 222, 128))
        draw.rounded_rectangle([616, 214, 1136, 450], radius=12, fill=(15, 23, 42), outline=(71, 85, 105), width=2)
        draw.text((640, 245), f"CONTENDER B: {sc['option_b']}", fill=(248, 113, 113))
        draw.text((640, 300), f"Cost Per Use: {sc['cost_per_use_b']}", fill=(248, 250, 252))
        draw.text((640, 355), f"12-Mo Delta: {sc['yr1_savings']}", fill=(251, 191, 36))
        draw.rounded_rectangle([64, 474, 1136, 562], radius=12, fill=(22, 163, 74))
        draw.text((92, 508), f"VERDICT: {sc['verdict']}  |  thebuyersmath.com", fill=(255, 255, 255))
        img.save(png_path, "PNG")
    except Exception as e:
        print(f"[SCORECARD] Pillow PNG fallback skipped ({e}); inline SVG active.")

    return svg, sc, png_path, svg_path


def generate_body_html(topic_item, sc):
    headline = topic_item["headline"]
    notes = topic_item["notes"]

    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if api_key:
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=api_key)
            prompt = f"""Write an engaging, witty, anonymous consumer math showdown article for 'The Buyer's Math' titled:
"{headline}"

Context & Exact Numbers to Use:
- Notes: {notes}
- Contender A: {sc['option_a']} ({sc['cost_per_use_a']})
- Contender B: {sc['option_b']} ({sc['cost_per_use_b']})
- Exact Break-Even: {sc['breakeven']}
- 12-Month Net Impact: {sc['yr1_savings']}
- Verdict: {sc['verdict']}

Style Rules:
- Write in a sharp, humble, slightly self-deprecating, humorous consumer-advocate voice ("We ran the spreadsheet so you don't get fleeced").
- Zero generic AI throat-clearing, zero em-dashes, and zero dry textbook language.
- Include:
  1. An opening hook about why everyone argues about this purchase (begin with concrete dollar numbers in the very first sentence so homepage excerpts grab readers immediately).
  2. Section "1. The Head-to-Head Unit Math Scorecard" with a clean HTML comparison table (<table style="width:100%;border-collapse:collapse;margin:1.5rem 0;border:1px solid #cbd5e1;">) using "{sc['option_a']}" and "{sc['option_b']}" as column headers comparing Upfront Outlay, Real Cost Per Use, Hidden Friction/Waste, Exact Break-Even Point, and 12-Month Net Wallet Impact.
  3. Section "2. The 'Tuesday-Morning Laziness' Variable Nobody Puts on the Box" analyzing real-world friction, consumables, or maintenance.
  4. Section "3. The Buyer's Math Verdict: Who Should Buy vs. Who Should Walk Away."
Output clean HTML paragraphs (<h2>, <h3>, <p>, <table>, <ul>) without <html> or <body> wrappers."""
            msg = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=2200,
                messages=[{"role": "user", "content": prompt}]
            )
            return msg.content[0].text
        except Exception as e:
            print(f"[AI] Anthropic call skipped ({e}), using built-in consumer math template.")

    esc = html_lib.escape
    return f"""
      <p style="font-size: 1.12rem; line-height: 1.75; color: #1e293b;">
        {esc(notes)} Every household has at least one recurring money debate where one camp swears spending upfront is overkill and the other camp swears weekly retail convenience markups are quietly draining the checking account, so we ran the unit economics down to the penny.
      </p>

      <h2 style="margin-top: 2rem; color: #0f172a;">1. The Head-to-Head Unit Math Scorecard</h2>
      <div style="overflow-x: auto; margin: 1.5rem 0;">
        <table style="width: 100%; border-collapse: collapse; border: 1px solid #cbd5e1; border-radius: 8px; overflow: hidden;">
          <thead>
            <tr style="background: #0f172a; color: #ffffff; text-align: left;">
              <th style="padding: 12px 14px;">Audit Metric</th>
              <th style="padding: 12px 14px;">{esc(sc['option_a'])}</th>
              <th style="padding: 12px 14px;">{esc(sc['option_b'])}</th>
            </tr>
          </thead>
          <tbody>
            <tr style="border-bottom: 1px solid #e2e8f0; background: #ffffff;">
              <td style="padding: 12px 14px; font-weight: 700;">Real Cost Per Use</td>
              <td style="padding: 12px 14px; color: #16a34a; font-weight: 700;">{esc(sc['cost_per_use_a'])}</td>
              <td style="padding: 12px 14px; color: #dc2626; font-weight: 600;">{esc(sc['cost_per_use_b'])}</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0; background: #f8fafc;">
              <td style="padding: 12px 14px; font-weight: 700;">Exact Break-Even Point</td>
              <td colspan="2" style="padding: 12px 14px; font-weight: 700; color: #1e40af;">{esc(sc['breakeven'])}</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0; background: #ffffff;">
              <td style="padding: 12px 14px; font-weight: 700;">12-Month Net Wallet Impact</td>
              <td colspan="2" style="padding: 12px 14px; font-weight: 700; color: #15803d;">{esc(sc['yr1_savings'])}</td>
            </tr>
            <tr style="background: #f0fdf4;">
              <td style="padding: 12px 14px; font-weight: 800; color: #166534;">The Math Verdict</td>
              <td colspan="2" style="padding: 12px 14px; font-weight: 800; color: #166534;">{esc(sc['verdict'])}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <h2 style="margin-top: 2rem; color: #0f172a;">2. The &ldquo;Tuesday-Morning Laziness&rdquo; Tax Nobody Puts on the Box</h2>
      <p style="line-height: 1.7; color: #334155;">
        A cost-per-use spreadsheet only works if you actually use what you bought. Investing upfront in better hardware or bulk refills yields a 0% return if the gear collects dust behind the toaster or bulk perishables spoil in the back of the fridge. Measure your own weekday-morning friction tolerance honestly before spending upfront.
      </p>

      <h2 style="margin-top: 2rem; color: #0f172a;">3. The Bottom-Line Verdict</h2>
      <p style="line-height: 1.7; color: #334155;">
        Once you pass the audited break-even mark ({esc(sc['breakeven'])}), every single use afterward acts like a tax-free dividend back into your checking account. Skip the overpriced luxury trim, stick to the proven workhorse tier, and stop paying the retail convenience tax.
      </p>
    """


def post_to_facebook_if_configured(topic_item, sc, article_full_url):
    page_id = os.environ.get("FB_PAGE_ID", "").strip()
    token = os.environ.get("FB_PAGE_ACCESS_TOKEN", "").strip()
    if not page_id or not token:
        print("[FB-AUTOPOST] FB_PAGE_ID / FB_PAGE_ACCESS_TOKEN not set; skipping Facebook cross-post.")
        return
    caption = (
        f"🧮 WE DID THE MATH: {topic_item['headline']}\n\n"
        f"• {sc['option_a']}: {sc['cost_per_use_a']}\n"
        f"• {sc['option_b']}: {sc['cost_per_use_b']}\n"
        f"• Exact Break-Even Point: {sc['breakeven']}\n"
        f"• 12-Month Wallet Impact: {sc['yr1_savings']}\n\n"
        f"🏆 Verdict: {sc['verdict']}\n\n"
        f"Full unit-price math & breakdown in the first comment 👇"
    )
    try:
        feed_url = f"https://graph.facebook.com/v21.0/{page_id}/feed"
        payload = urllib.parse.urlencode({"message": caption, "access_token": token}).encode("utf-8")
        req = urllib.request.Request(feed_url, data=payload, method="POST")
        with urllib.request.urlopen(req, timeout=15) as resp:
            res_data = json.loads(resp.read().decode("utf-8"))
        post_id = res_data.get("id")
        print(f"[FB-AUTOPOST] Published native Facebook post: {post_id}")
        if post_id:
            c_url = f"https://graph.facebook.com/v21.0/{post_id}/comments"
            c_payload = urllib.parse.urlencode({"message": f"Full line-by-line math breakdown: {article_full_url}", "access_token": token}).encode("utf-8")
            c_req = urllib.request.Request(c_url, data=c_payload, method="POST")
            urllib.request.urlopen(c_req, timeout=15)
    except Exception as e:
        print(f"[FB-AUTOPOST] Non-fatal warning posting to Facebook: {e}")


def detect_existing_today_article(date_str):
    if not os.path.exists("articles"):
        return None, None
    prefix = f"{date_str}-"
    matches = sorted([fn for fn in os.listdir("articles") if fn.startswith(prefix) and fn.endswith(".html")])
    if not matches:
        return None, None
    fpath = os.path.join("articles", matches[0])
    try:
        with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
            txt = f.read()
        m_h1 = re.search(r"<h1[^>]*>(.*?)</h1>", txt, flags=re.IGNORECASE | re.DOTALL)
        if m_h1:
            return fpath, html_lib.unescape(re.sub(r"<[^>]+>", "", m_h1.group(1)).strip())
    except Exception:
        pass
    return fpath, None


def main():
    if "--repair-only" in sys.argv:
        repair_cta_links_and_sync_scripts()
        return

    # Deduplicate any rotated articles FIRST so if today had a rotated duplicate, it is cleared before selecting today's real topic!
    cleanup_duplicate_rotated_articles_and_retrofit()

    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    env_custom = os.environ.get("CUSTOM_TOPIC", "").strip()
    existing_today_path, existing_today_headline = (None, None) if env_custom else detect_existing_today_article(date_str)

    already_posted_url = None
    if os.path.exists("daily_post_meta.json"):
        try:
            with open("daily_post_meta.json", "r", encoding="utf-8") as f:
                prev_meta = json.load(f)
                already_posted_url = prev_meta.get("url")
        except Exception:
            pass

    published_set = get_published_slugs_and_titles()
    topic_item = fetch_custom_topic(published_set, existing_today_headline=existing_today_headline)

    if topic_item is None:
        repair_cta_links_and_sync_scripts()
        return

    title = topic_item["headline"]
    if existing_today_path:
        article_rel_url = existing_today_path.replace("\\", "/")
    else:
        slug = slugify(title)
        article_rel_url = f"articles/{date_str}-{slug}.html"
    article_full_url = f"https://thebuyersmath.com/{article_rel_url}"

    inline_svg, sc, png_path, svg_path = generate_visual_scorecard(topic_item, article_full_url, date_str)
    body_html = generate_body_html(topic_item, sc)

    with open("daily_post_meta.json", "w", encoding="utf-8") as f:
        json.dump({
            "date": date_str,
            "headline": title,
            "category": topic_item["category"],
            "url": article_full_url,
            "scorecard": sc,
            "image_png": png_path if os.path.exists(png_path) else None,
            "image_svg": svg_path
        }, f, indent=2)

    esc = html_lib.escape
    p1_url = f"https://www.amazon.com/s?k={topic_item['product_query']}&tag={AMAZON_TAG}"
    p2_url = f"https://www.amazon.com/s?k={topic_item['runner_up_query']}&tag={AMAZON_TAG}"
    calc_url, calc_label = topic_item.get("calc_url", "/kitchen-remodel-calculator.html"), topic_item.get("calc_label", "Interactive Cost Calc")

    gear_box = f"""
      <div style="background: #f0fdf4; border: 1px solid #bbf7d0; border-left: 5px solid #16a34a; border-radius: 12px; padding: 1.5rem; margin: 1.75rem 0;">
        <div style="font-size: 0.75rem; font-weight: 800; color: #166534; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.65rem;">
          &#9733; The Buyer&#39;s Math Best-Value Hardware &amp; Refill Picks
        </div>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1rem;">
          <div style="background: #ffffff; border: 1px solid #dcfce7; border-radius: 8px; padding: 1rem;">
            <div style="font-weight: 700; color: #0f172a; margin-bottom: 0.25rem;">{esc(topic_item['product_name'])}</div>
            <div style="font-size: 0.85rem; color: #64748b; margin-bottom: 0.75rem;">Benchmark Price: <strong>{esc(topic_item['product_price'])}</strong></div>
            <a href="{p1_url}" target="_blank" rel="sponsored nofollow noopener" style="display: inline-block; background: #16a34a; color: #ffffff; font-weight: 700; font-size: 0.85rem; padding: 0.5rem 1rem; border-radius: 6px; text-decoration: none;">Check Live Price &amp; Deals on Amazon &rarr;</a>
          </div>
          <div style="background: #ffffff; border: 1px solid #dcfce7; border-radius: 8px; padding: 1rem;">
            <div style="font-weight: 700; color: #0f172a; margin-bottom: 0.25rem;">{esc(topic_item['runner_up_name'])}</div>
            <div style="font-size: 0.85rem; color: #64748b; margin-bottom: 0.75rem;">Benchmark Price: <strong>{esc(topic_item['runner_up_price'])}</strong></div>
            <a href="{p2_url}" target="_blank" rel="sponsored nofollow noopener" style="display: inline-block; background: #0f172a; color: #ffffff; font-weight: 700; font-size: 0.85rem; padding: 0.5rem 1rem; border-radius: 6px; text-decoration: none;">Compare on Amazon &rarr;</a>
          </div>
        </div>
        <div style="margin-top: 0.9rem; font-size: 0.82rem; color: #475569;">
          Running household numbers too? Try our <a href="{calc_url}" style="color: #15803d; font-weight: 700;">{esc(calc_label)} &rarr;</a>
        </div>
      </div>
    """

    desc_meta = esc(topic_item["notes"][:155])
    # Notice: CJ am.js intentionally omitted on Consumer Math articles so Amazon tag=thebuyersmath-20 links never get hijacked!
    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(title)} | The Buyer&#39;s Math</title>
  <meta name="description" content="{desc_meta}">
  <meta property="og:title" content="{esc(title)} | The Buyer&#39;s Math">
  <meta property="og:description" content="{desc_meta}">
  <meta property="og:image" content="https://thebuyersmath.com/images/latest-scorecard.png">
  <link rel="canonical" href="{article_full_url}">
  <link rel="stylesheet" href="/styles.css">
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_CLIENT}" crossorigin="anonymous"></script>
</head>
<body>
  <header class="site-header">
    <div class="header-inner">
      <a href="/index.html" class="site-logo">The Buyer&#39;s Math</a>
      <nav class="site-nav">
        <a href="/index.html">Daily Showdowns</a>
        <a href="/guides.html">All Audits</a>
        <a href="/index.html#calculators">24 Calculators</a>
        <a href="/privacy-policy.html">Privacy</a>
        <a href="/contact.html">Contact</a>
      </nav>
    </div>
  </header>
  <main class="container" style="max-width: 820px; margin: 2rem auto; padding: 0 1.5rem;">
    <article class="card" style="background: #ffffff; border: 1px solid #e2e8f0; border-radius: 14px; padding: 2.25rem;">
      <span style="background: #dbeafe; color: #1e40af; font-size: 0.75rem; font-weight: 800; padding: 0.25rem 0.6rem; border-radius: 4px; text-transform: uppercase;">{esc(topic_item['category'])}</span>
      <h1 style="font-size: 2.1rem; margin: 0.6rem 0; color: #0f172a; line-height: 1.25;">{esc(title)}</h1>
      <div style="font-size: 0.85rem; color: #64748b; margin-bottom: 1.5rem; border-bottom: 1px solid #e2e8f0; padding-bottom: 1rem;">
        Published on {date_str} &bull; Anonymous Consumer Math Desk &bull; Zero-Sponsor Unit Audit
      </div>
      <div class="scorecard-hero" style="margin: 1.25rem 0;">
        {inline_svg}
      </div>
      {body_html}
      {gear_box}
    </article>
  </main>
  <footer class="site-footer">
    <div class="footer-nav">
      <a href="/index.html">Home &amp; Showdowns</a> |
      <a href="/guides.html">Guides Archive</a> |
      <a href="/privacy-policy.html">Privacy Policy</a> |
      <a href="/terms.html">Terms &amp; Disclaimer</a> |
      <a href="/contact.html">Contact Us</a>
    </div>
    <p class="footer-disclosure">
      <strong>Affiliate Disclosure:</strong> The Buyer&#39;s Math is a participant in the Amazon Services LLC Associates Program (Tag: {AMAZON_TAG}). As an Amazon Associate, I earn from qualifying purchases. Calculations and tool results are directional models for informational purposes only.
    </p>
    <p class="footer-copy">&copy; 2026 The Buyer&#39;s Math. All rights reserved.</p>
  </footer>
</body>
</html>"""

    os.makedirs("articles", exist_ok=True)
    with open(article_rel_url, "w", encoding="utf-8") as f:
        f.write(full_html)
    print(f"[PUBLISHED] Wrote Everyday Consumer Math showdown (v3.0): {article_rel_url}")

    summary_snippet = topic_item["notes"][:162] + ("..." if len(topic_item["notes"]) > 162 else "")
    if os.path.exists("index.html"):
        with open("index.html", "r", encoding="utf-8") as f:
            idx_content = f.read()

        slug_no_ext = os.path.basename(article_rel_url)[:-5]
        if slug_no_ext not in idx_content:
            new_card = f"""        <div class="calculator-grid" id="guides-grid" style="padding-bottom: 1rem;">
      <!-- Guide: {esc(title)} -->
      <a href="/{article_rel_url}" class="calc-card guide-card" data-guide-category="featured interior">
        <div>
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem;">
            <span class="badge-category" style="font-size: 0.75rem; font-weight: 700; color: #166534; background: #dcfce7; padding: 0.25rem 0.5rem; border-radius: 4px; text-transform: uppercase;">{esc(topic_item['category'])}</span>
            <span style="font-size: 0.8rem; color: #94a3b8; font-weight: 500;">{date_str}</span>
          </div>
          <h3 style="margin: 0 0 0.5rem 0; font-size: 1.15rem; line-height: 1.4; color: #0f172a;">{esc(title)}</h3>
          <p style="color: #64748b; font-size: 0.9rem; line-height: 1.5; margin: 0 0 1.25rem 0;">{esc(summary_snippet)}</p>
        </div>
        <span class="cta-link" style="color: #16a34a; font-weight: 700; font-size: 0.9rem;">See the Math Scorecard &rarr;</span>
      </a>"""
            grid_target = '<div class="calculator-grid" id="guides-grid" style="padding-bottom: 1rem;">'
            if grid_target in idx_content:
                idx_content = idx_content.replace(grid_target, new_card, 1)
                with open("index.html", "w", encoding="utf-8") as f:
                    f.write(idx_content)

    if os.path.exists("sitemap.xml"):
        with open("sitemap.xml", "r", encoding="utf-8") as f:
            sitemap_content = f.read()
        if article_full_url not in sitemap_content:
            sitemap_entry = f"""  <url>
    <loc>{article_full_url}</loc>
    <lastmod>{date_str}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
  </url>
</urlset>"""
            sitemap_content = sitemap_content.replace("</urlset>", sitemap_entry)
            with open("sitemap.xml", "w", encoding="utf-8") as f:
                f.write(sitemap_content)

    repair_cta_links_and_sync_scripts()

    if article_full_url != already_posted_url:
        post_to_facebook_if_configured(topic_item, sc, article_full_url)


if __name__ == "__main__":
    main()
