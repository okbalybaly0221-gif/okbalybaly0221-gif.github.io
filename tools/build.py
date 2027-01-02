#!/usr/bin/env python3
"""Build Seoul Beauty Note from the fragments in src/.

Usage:
    python3 tools/build.py

The output is plain static HTML at the project root (index.html, posts/*.html),
ready for GitHub Pages or Cloudflare Pages. Re-run after editing anything in
src/ or the metadata below.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from string import Template

from lxml import html as LH

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"

# --------------------------------------------------------------------------
# Site configuration
# --------------------------------------------------------------------------
SITE_URL = "https://seoulbeautynote.com"
SITE_HOST = re.sub(r"^https?://", "", SITE_URL).rstrip("/")
SITE_NAME = "Seoul Beauty Note"
SITE_TAGLINE = "The K-beauty & Seoul shopping edit"
SITE_DESC = ("An independent Seoul shopping edit: Korean men's skincare and grooming, "
             "cover lotions, sun sticks and the 2026 Olive Young Awards men's winners, "
             "Chicor, The Hyundai Seoul and department "
             "store beauty halls versus Olive Young, luxury and niche K-beauty prices in Seoul, "
             "Korean contour, shading, bronzer and "
             "highlighter, Korean BB creams, tone-up creams and serum "
             "foundations, Korean concealers, colour correctors and "
             "pot concealers, Korean primers, setting sprays, "
             "setting fixers and finishing powders, Korean eye creams, retinal eye serums "
             "and hydrogel eye patches, Olive Young must-buys, "
             "Korean toners, milky toners, first essences and mist toners, "
             "Korean lip balms, lip masks, lip oils and winter lip care, "
             "Korean hair styling tools, curling irons and hair rollers, "
             "Korean makeup brushes, puffs and beauty tools, "
             "Incheon airport duty free versus city prices, "
             "Korean pore care, exfoliants, sebum softeners and blackhead treatments, "
             "Korean inner beauty, collagen and wellness supplements, "
             "Korean pimple patches and acne spot treatments, "
             "Korean at-home beauty devices such as Medicube AGE-R, "
             "the Olive Young sale calendar and tax refund tricks, Korean fragrance houses "
             "and body care, Korean pharmacy skincare, "
             "personal color analysis and skin scans, "
             "Korean cleansing oils, balms and low-pH cleansers, hair care and scalp "
             "care, lip tints and cushion foundations, eye makeup, eyeshadow palettes "
             "and blush, sheet masks and toner pads, "
             "Daiso finds under 5,000 won, Myeongdong vs Seongsu, Korean sunscreen, "
             "and how Korea tax-refund rules actually work.")
OG_IMAGE = "/assets/img/og-image.jpg"
PUBLISHED = "2026-12-10"
UPDATED = "2027-01-02"

_MONTHS = ["January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"]


def human_date(iso: str) -> str:
    """'2026-12-11' -> '11 December 2026'."""
    y, m, d = iso.split("-")
    return f"{int(d)} {_MONTHS[int(m) - 1]} {y}"


def short_date(iso: str) -> str:
    """'2026-12-11' -> '11 Dec 2026'."""
    y, m, d = iso.split("-")
    return f"{int(d)} {_MONTHS[int(m) - 1][:3]} {y}"

# --------------------------------------------------------------------------
# Accounts (leave blank until you have them)
# --------------------------------------------------------------------------
# GA4 Measurement ID, e.g. "G-ABC123XYZ4". Analytics loads only when set.
GA_ID = "G-1WKYRJ38XT"
# AdSense publisher ID, e.g. "ca-pub-1234567890123456". The loader is added
# to every page only when set; ad units still go in the .ad-slot divs.
ADSENSE_CLIENT = "ca-pub-1506833048445598"

NAV = [
    ("Olive Young", "/posts/olive-young-korea-shopping-guide.html", "olive"),
    ("Daiso", "/posts/daiso-korea-beauty-travel-finds.html", "daiso"),
    ("Seoul Guides", "/posts/myeongdong-vs-seongsu-kbeauty-shopping.html", "seoul"),
    ("Tax Refund", "/posts/korea-tax-refund-guide-tourists.html", "tax"),
    ("About", "/about.html", "about"),
]

POSTS = [
    {
        "slug": "olive-young-korea-shopping-guide",
        "file": "olive-young-korea-shopping-guide.html",
        "category": "Olive Young",
        "filter": "olive-young",
        "title": "Olive Young Korea Shopping Guide: Best K-Beauty Must-Buys, Instant Tax Refund & Store Tips",
        "short_title": "The Olive Young shopping guide",
        "h1": "Olive Young Korea Shopping Guide",
        "subtitle": "Best K-beauty must-buys, instant tax refund and store tips",
        "desc": ("How to shop Olive Young in Seoul: which store to pick, what is worth "
                 "buying, how the instant tax refund works, and the mistakes that cost "
                 "tourists money."),
        "excerpt": ("A practical walk through Korea's biggest beauty store: the "
                    "Myeongdong flagships, the shelves worth your suitcase "
                    "space, and the five-minute tax refund you should never skip."),
        "image": "/assets/images/olive-young-storefront.jpg",
        "image_alt": "The Olive Young sign above a store entrance in Seoul, with a street vendor awning below",
        "read": "9 min read",
        "toc": [
            ("what-is-olive-young", "What Olive Young actually is"),
            ("which-store", "Which store to visit"),
            ("what-to-buy", "What is worth buying"),
            ("tax-refund", "The instant tax refund, step by step"),
            ("store-tips", "Store tips that save time"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "daiso-korea-beauty-travel-finds",
        "file": "daiso-korea-beauty-travel-finds.html",
        "category": "Daiso",
        "filter": "daiso",
        "title": "Daiso Korea Beauty & Travel Finds Under 5,000 Won: What Actually Works",
        "short_title": "Daiso under 5,000 won",
        "h1": "Daiso Korea: What Actually Works Under 5,000 Won",
        "subtitle": "Beauty, travel and souvenir finds worth the suitcase space",
        "desc": ("A practical guide to Daiso Korea: the six price tiers, the beauty and "
                 "travel finds worth buying, what to skip, and how the tax refund "
                 "works."),
        "excerpt": ("Daiso is not a 1,000-won store anymore, but the ceiling is "
                    "still 5,000 won. Here is what is genuinely good, what is a "
                    "waste of luggage, and how to buy it tax-free."),
        "image": "/assets/images/daiso-pens.jpg",
        "image_alt": "Colourful rows of pens and stationery on shelves in a value store",
        "read": "8 min read",
        "toc": [
            ("prices", "How Daiso pricing works"),
            ("beauty", "Beauty finds that work"),
            ("travel", "Travel kit for under 20,000 won"),
            ("compare", "Daiso or Olive Young?"),
            ("skip", "What to skip"),
            ("refund", "Tax refund at Daiso"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "myeongdong-vs-seongsu-kbeauty-shopping",
        "file": "myeongdong-vs-seongsu-kbeauty-shopping.html",
        "category": "Seoul Guides",
        "filter": "seoul",
        "title": "Myeongdong vs Seongsu-dong: Where to Shop for K-Beauty Flagships & Pop-Ups",
        "short_title": "Myeongdong or Seongsu?",
        "h1": "Myeongdong vs Seongsu-dong",
        "subtitle": "Where to shop for K-beauty flagships, pop-ups and quiet finds",
        "desc": ("Myeongdong or Seongsu for K-beauty? Compare the flagships, prices, "
                 "crowds, services and pop-ups, with a half-day plan that fits both "
                 "into one trip."),
        "excerpt": ("One neighbourhood is a 24-hour beauty conveyor belt; the "
                    "other is where brands open their strangest, best-designed "
                    "spaces. Here is how to choose — or do both in a day."),
        "image": "/assets/images/seongsu-cafe.jpg",
        "image_alt": "Two people sitting at a small orange street-food counter in a Seoul neighbourhood",
        "read": "10 min read",
        "toc": [
            ("quick-answer", "The quick answer"),
            ("myeongdong", "Myeongdong: the beauty conveyor belt"),
            ("seongsu", "Seongsu-dong: the brand playground"),
            ("compare", "Side by side"),
            ("plan", "A half-day plan"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "korea-tax-refund-guide-tourists",
        "file": "korea-tax-refund-guide-tourists.html",
        "category": "Tax Refund",
        "filter": "tax",
        "title": "Korea Tax Refund Guide for Tourists: Olive Young, Department Stores & Airport Claims",
        "short_title": "Korea tax refund guide",
        "h1": "Korea Tax Refund Guide for Tourists",
        "subtitle": "Olive Young, department stores and airport claims, explained",
        "desc": ("Korea tax refunds in plain English: the 15,000 won minimum, the "
                 "1,000,000 won instant cap, the 5,000,000 won trip limit, and the "
                 "airport steps."),
        "excerpt": ("Korea's refund system is generous but fussy: three limits, "
                    "two systems and one passport. This is the version you can "
                    "read in the taxi to the airport."),
        "image": "/assets/images/tax-receipts.jpg",
        "image_alt": "A shopper sorting paper receipts from a black wallet",
        "read": "11 min read",
        "toc": [
            ("who", "Who qualifies"),
            ("numbers", "The four numbers"),
            ("instant", "Instant refund at the till"),
            ("downtown", "Downtown and airport refunds"),
            ("airport", "At Incheon airport, step by step"),
            ("mistakes", "Mistakes that cost money"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "best-korean-sunscreens-seoul-guide",
        "file": "best-korean-sunscreens-seoul-guide.html",
        "category": "Skin Care",
        "filter": "skincare",
        "published": "2026-12-11",
        "title": "Best Korean Sunscreens to Buy in Seoul: Prices, Formulas & the 100 ml Carry-On Rule",
        "short_title": "Korean sunscreen guide",
        "h1": "Best Korean Sunscreens to Buy in Seoul",
        "subtitle": "Five formulas, real won prices, and why the tube you buy here is not the tube sold at home",
        "desc": ("Korean sunscreen shopping in Seoul: the five formulas worth buying, "
                 "Olive Young won and dollar prices, how the Korean and US versions "
                 "differ, and the carry-on and tax refund rules."),
        "excerpt": ("The one thing visitors buy by the armful. Five formulas, what "
                    "they cost in won, why the US version is a different product, "
                    "and the 100 ml rule that decides what flies home."),
        "image": "/assets/images/sunscreen-tube-hand.jpg",
        "image_alt": "Two hands squeezing a pale blue tube of cream onto the back of a hand against a pastel yellow background",
        "read": "10 min read",
        "toc": [
            ("why-different", "Why the tube is different"),
            ("read-label", "How to read the label"),
            ("five-picks", "Five formulas worth buying"),
            ("prices", "What a haul costs"),
            ("carry-on", "1+1 sets and the 100 ml rule"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "best-korean-sheet-masks-toner-pads-seoul",
        "file": "best-korean-sheet-masks-toner-pads-seoul.html",
        "category": "Skin Care",
        "filter": "skincare",
        "published": "2026-12-12",
        "title": "Best Korean Sheet Masks & Toner Pads to Buy in Seoul: Olive Young Favorites, Prices & Packing Tips",
        "short_title": "Sheet masks & toner pads",
        "h1": "Best Korean Sheet Masks & Toner Pads to Buy in Seoul",
        "subtitle": "Olive Young favourites, real won prices, and how to pack a mask haul that still fits the cabin rules",
        "desc": ("Korean sheet masks and toner pads in Seoul: the five Olive Young "
                 "favourites worth buying, won and dollar prices per use, the 15,000 "
                 "won tax refund, and the 100 ml carry-on rule."),
        "excerpt": ("Sheet mask or toner pad? Five Olive Young favourites, what they "
                    "cost per use, and the packing rules that decide what flies home "
                    "in your cabin bag."),
        "image": "/assets/images/sheet-mask-applying.jpg",
        "image_alt": "A woman pressing a thin white sheet mask smooth across her cheek and jaw",
        "read": "10 min read",
        "toc": [
            ("aisle", "Why the aisle mixes both"),
            ("five-picks", "Five things worth buying"),
            ("rules", "Smart buying rules"),
            ("packing", "Packing and flight rules"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "best-korean-lip-tints-cushions-seoul",
        "file": "best-korean-lip-tints-cushions-seoul.html",
        "category": "Makeup",
        "filter": "makeup",
        "published": "2026-12-12",
        "title": "Best Korean Lip Tints & Cushion Foundations to Buy in Seoul: Olive Young Favorites, Prices & Shade Tips",
        "short_title": "Lip tints & cushions",
        "h1": "Best Korean Lip Tints & Cushion Foundations to Buy in Seoul",
        "subtitle": "Five Olive Young picks, real won prices, and how to read a cushion shade before you pay",
        "desc": ("Korean lip tints and cushions in Seoul: the five Olive Young picks worth "
                 "buying, won and dollar prices per gram, how to read 19C, 21N and 23N, "
                 "tester hygiene, the 15,000 won refund and the 100 ml carry-on rule."),
        "excerpt": ("The two things visitors carry home from the makeup floor: a liquid "
                    "tint and a cushion. Five picks, what they cost per gram, and the "
                    "shade system that decides whether the cushion works."),
        "image": "/assets/images/lip-tint-flatlay.jpg",
        "image_alt": "Lip tint sample vials and their caps arranged in a loose circle on a pale pink surface",
        "read": "9 min read",
        "toc": [
            ("shelf-tags", "How the shelf tag works"),
            ("five-picks", "Five picks, with won prices"),
            ("shades", "Reading a cushion shade"),
            ("tester", "Testers, till and refund"),
            ("packing", "What flies home"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "best-korean-hair-care-scalp-care-seoul",
        "file": "best-korean-hair-care-scalp-care-seoul.html",
        "category": "Hair Care",
        "filter": "haircare",
        "published": "2026-12-13",
        "title": "Korean Hair Care & Scalp Care to Buy in Seoul: Olive Young Best-Sellers, Prices & Carry-On Tips",
        "short_title": "Hair & scalp care",
        "h1": "Korean Hair Care & Scalp Care to Buy in Seoul",
        "subtitle": "Six Olive Young best-sellers, real won prices, and which bottles fly and which get checked",
        "desc": ("Korean hair care and scalp care in Seoul: six Olive Young best-sellers "
                 "including UNOVE, Labo-H and Aromatica, won and dollar prices per 100 ml, "
                 "what the hair-loss labels mean, the 15,000 won refund and the 100 ml "
                 "carry-on rule."),
        "excerpt": ("The hair aisle nobody plans for: the treatment Korea has bought for "
                    "five years straight, the shampoo behind the scalp claim, and the two "
                    "bottles small enough to fly in your cabin bag."),
        "image": "/assets/images/hair-serum-dropper.jpg",
        "image_alt": "A hand holding a glass dropper above a section of long red hair",
        "read": "10 min read",
        "toc": [
            ("aisle", "How the hair floor works"),
            ("awards", "What the 2026 awards say"),
            ("six-picks", "Six picks, with won prices"),
            ("routine", "The three-step routine"),
            ("scalp", "Scalp claims, decoded"),
            ("haul", "What a haul costs"),
            ("packing", "Cabin bag or checked?"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "best-korean-serums-barrier-creams-seoul",
        "file": "best-korean-serums-barrier-creams-seoul.html",
        "category": "Skin Care",
        "filter": "skincare",
        "published": "2026-12-13",
        "title": "Best Korean Serums, Ampoules & Barrier Creams to Buy in Seoul: Olive Young Favorites, Prices & Packing Tips",
        "short_title": "Serums & barrier creams",
        "h1": "Best Korean Serums, Ampoules & Barrier Creams to Buy in Seoul",
        "subtitle": "Six Olive Young favourites, real won prices, and the order that makes them work",
        "desc": ("Korean serums, ampoules and barrier creams in Seoul: the six Olive Young "
                 "favourites behind the 2026 awards, won prices per 100 ml, the toner-serum-cream "
                 "order, what 미백 and 주름개선 labels mean, the 15,000 won refund and the "
                 "100 ml carry-on rule."),
        "excerpt": ("The shelf that decides whether the rest of your routine works: Korea's "
                    "number-one serum, the PDRN bottle behind the glass-skin look, and two barrier "
                    "creams — with won prices and the order to use them."),
        "image": "/assets/images/serum-dropper-bottle.jpg",
        "image_alt": "A glass serum bottle with a white dropper cap and a blank white label against a pale wall in hard sunlight",
        "read": "10 min read",
        "toc": [
            ("aisle", "How the shelf is organised"),
            ("awards", "What the 2026 awards say"),
            ("six-picks", "Six picks, with won prices"),
            ("routine", "Toner, serum, cream"),
            ("labels", "Reading the label"),
            ("haul", "What a haul costs"),
            ("packing", "Cabin bag or checked?"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "best-korean-cleansers-double-cleansing-seoul",
        "file": "best-korean-cleansers-double-cleansing-seoul.html",
        "category": "Skin Care",
        "filter": "skincare",
        "published": "2026-12-14",
        "title": "Best Korean Cleansing Oils, Balms & Foam Cleansers to Buy in Seoul: Olive Young Favorites, Prices & Double-Cleansing Tips",
        "short_title": "Cleansing oils & balms",
        "h1": "Best Korean Cleansing Oils, Balms & Foam Cleansers to Buy in Seoul",
        "subtitle": "Six Olive Young picks, real won prices, and the two-step order that decides whether they work",
        "desc": ("Korean cleansing in Seoul: the six Olive Young cleansing oils, balms, "
                 "foams and milks worth buying, won prices per 100 ml, double cleansing "
                 "in the right order, what 약산성 and 유화 mean, the 15,000 won refund "
                 "and the 100 ml carry-on rule."),
        "excerpt": ("The shelf visitors understand least: Korea's number-one foam, the oil "
                    "that has won for eight years straight, and a pore treatment that is "
                    "not a face wash — with won prices and the order to use them."),
        "image": "/assets/images/foam-cleanser-face.jpg",
        "image_alt": "A woman with white cleansing foam across her face, massaging it in while looking into a mirror",
        "read": "10 min read",
        "toc": [
            ("aisle", "How the cleansing floor works"),
            ("awards", "What the 2026 awards say"),
            ("six-picks", "Six picks, with won prices"),
            ("method", "Oil first, foam second"),
            ("labels", "Reading the box"),
            ("haul", "What a haul costs"),
            ("packing", "Cabin bag or checked?"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "incheon-airport-duty-free-vs-olive-young",
        "file": "incheon-airport-duty-free-vs-olive-young.html",
        "category": "Shopping Guides",
        "filter": "shopping",
        "published": "2026-12-14",
        "title": "Incheon Airport Duty-Free vs. Olive Young: Where Should Tourists Buy K-Beauty in Seoul?",
        "short_title": "Airport duty free or Olive Young?",
        "h1": "Incheon Airport Duty-Free vs. Olive Young",
        "subtitle": "Three products priced both ways, the collection counters and cut-offs, and the sealed-bag rule that decides what flies home",
        "desc": ("Duty free or Olive Young? Sulwhasoo, Laneige and Torriden priced both ways, "
                 "the 2026 Incheon operator change, online order cut-offs and collection counters, "
                 "the 5-8% instant tax refund, and the sealed-bag rule for liquids over 100 ml."),
        "excerpt": ("The airport and the city are not the same shop with different prices. "
                    "Three products priced both ways, the counters and cut-offs nobody tells you, "
                    "and the bag that decides whether a 200 ml bottle flies."),
        "image": "/assets/images/shopping-bags-street.jpg",
        "image_alt": "A shopper in a brown coat holding plain paper shopping bags on a city street",
        "read": "11 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("what-changed", "What changed at Incheon"),
            ("two-systems", "Two kinds of tax-free"),
            ("prices", "Priced both ways"),
            ("where-duty-free", "Where duty free wins"),
            ("where-olive-young", "Where Olive Young wins"),
            ("brand-map", "The brand map"),
            ("pickup", "Cut-offs and counters"),
            ("steb", "The 100 ml rule"),
            ("scenarios", "Three trips, three lists"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "korean-fragrance-hand-creams-body-care-seoul",
        "file": "korean-fragrance-hand-creams-body-care-seoul.html",
        "category": "Shopping Guides",
        "filter": "shopping",
        "published": "2026-12-15",
        "title": "Korean Fragrance, Hand Creams & Body Care to Buy in Seoul: Tamburins, Nonfiction, Granhand & Olive Young Favorites",
        "short_title": "Korean fragrance & body care",
        "h1": "Korean Fragrance, Hand Creams & Body Care to Buy in Seoul",
        "subtitle": "Tamburins, Nonfiction and Granhand priced side by side, the Olive Young body shelf that beats them all on value, and the two 100 ml rules that decide what flies home",
        "desc": ("Korean fragrance and body care in Seoul: Tamburins, Nonfiction and Granhand "
                 "priced per 100 ml, the 2026 Olive Young body and hand award winners with real "
                 "won prices, free engraving, the 15,000 won tax refund, the 100 ml carry-on rule "
                 "and the separate 100 ml perfume allowance."),
        "excerpt": ("Three houses that look alike in photographs and are nothing alike in price: "
                    "from ₩350 a millilitre to ₩3,900, the hand cream that costs ₩7,500 per 100 ml "
                    "and the one that costs ₩107,000, and the two luggage rules nobody plans for."),
        "image": "/assets/images/perfume-bottle-blank-label.jpg",
        "image_alt": "A clear glass perfume bottle with a blank tan label and a rose-gold cap on a plain white surface",
        "read": "12 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("three-houses", "Three houses, three jobs"),
            ("prices", "What it all costs"),
            ("olive-young", "The Olive Young body shelf"),
            ("testing", "How to smell things"),
            ("gifts", "Gifting, engraving, tax refund"),
            ("packing", "Two 100 ml rules"),
            ("haul", "Three lists, three budgets"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "hongdae-gangnam-hannam-kbeauty-shopping",
        "file": "hongdae-gangnam-hannam-kbeauty-shopping.html",
        "category": "Shopping Guides",
        "filter": "shopping",
        "published": "2026-12-15",
        "title": "Hongdae, Gangnam & Hannam-dong K-Beauty Shopping Guide: Where to Shop Beyond Myeongdong and Seongsu",
        "short_title": "Hongdae, Gangnam or Hannam?",
        "h1": "Hongdae, Gangnam & Hannam-dong: Where to Shop K-Beauty Beyond Myeongdong",
        "subtitle": "Three districts, three jobs, one subway map — the stores that exist today, their hours and exits, and what each district is actually good for",
        "desc": ("K-beauty shopping in Hongdae, Gangnam, Sinsa and Hannam-dong: address, hours "
                 "and station exits for Olive Young Town stores, CHICOR, Tamburins, Nonfiction and "
                 "Aesop, three price baskets, the tax refund rules and two half-day plans."),
        "excerpt": ("Beyond Myeongdong there are three districts with different jobs: one cheap "
                    "and open late, one holding every flagship, and one street of fragrance houses "
                    "that shuts at 20:30. Here is where each one starts and stops."),
        "image": "/assets/images/unlabeled-pump-bottle-tray.jpg",
        "image_alt": "A plain white pump bottle with a blank label lying on a black tray beside green leaves and a piece of driftwood",
        "read": "11 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("three-districts", "What each district is"),
            ("hongdae", "Hongdae"),
            ("gangnam", "Gangnam, Sinsa and Dosan"),
            ("hannam", "Hannam-dong"),
            ("compare", "Hours, exits and refunds"),
            ("haul", "What a haul costs"),
            ("refund", "Tax refund at the till"),
            ("plan", "Two plans that fit"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "best-korean-eye-makeup-eyeshadow-blush-seoul",
        "file": "best-korean-eye-makeup-eyeshadow-blush-seoul.html",
        "category": "Makeup",
        "filter": "makeup",
        "published": "2026-12-16",
        "title": "Best Korean Eye Makeup, Eyeshadow Palettes, Mascara & Blush to Buy in Seoul: Olive Young Favorites, Prices & Shade Tips",
        "short_title": "Eye makeup, palettes & blush",
        "h1": "Best Korean Eye Makeup, Eyeshadow & Blush to Buy in Seoul",
        "subtitle": "Eight 2026 Olive Young award picks, real won prices, the tone codes behind the numbers, and which formulas fly in your cabin bag",
        "desc": ("Korean eye makeup and blush in Seoul: the 2026 Olive Young award winners — "
                 "eyeshadow palettes from WAKEMAKE, CLIO and Dasique, mascara, brow pencils and "
                 "cream blush — priced in won, how to read palette numbers and tone words, "
                 "the 15,000 won tax refund and the 100 ml carry-on rule."),
        "excerpt": ("The eye wall is where a whole Korean look costs less than a cushion "
                    "refill: three 2026 award-winning palettes, a mascara set that is cheaper "
                    "than one tube, a 1.5 mm brow pencil and two cream blushes — with won "
                    "prices and the tone words behind the numbers."),
        "image": "/assets/images/makeup-flatlay-brushes.jpg",
        "image_alt": "A flat lay of makeup brushes, a cream blush pan and a pressed powder compact on a beige background",
        "read": "11 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("awards", "What the 2026 awards say"),
            ("shelf-codes", "Numbers, tone words and shelf tags"),
            ("picks", "Eight picks, with won prices"),
            ("routine", "Base, shade, line, curl"),
            ("haul", "Three baskets, three budgets"),
            ("refund", "The till: ₩15,000 and your passport"),
            ("packing", "What flies: 100 ml or powder"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "korean-pharmacy-skincare-guide-seoul",
        "file": "korean-pharmacy-skincare-guide-seoul.html",
        "category": "Skin Care",
        "filter": "skincare",
        "published": "2026-12-16",
        "title": "Korean Pharmacy Skincare Guide: Best OTC Creams, Scar Gels & PDRN Finds in Seoul (Prices, Names & Carry-On Tips)",
        "short_title": "Korean pharmacy skincare guide",
        "h1": "Korean Pharmacy Skincare Guide: OTC Creams, Scar Gels & PDRN Finds in Seoul",
        "subtitle": "Seven pharmacy-counter products with real won prices, the box words that separate medicine from cosmetic, and how to shop with no Korean",
        "desc": ("Korean pharmacy skincare in Seoul: Acnon, Aclean, Noscarna, Rejuvenex, "
                 "D-Panthenol, Melatoning and Madecassol priced in won, the box words that "
                 "separate cosmetic, quasi-drug and OTC medicine, Namdaemun versus Myeongdong "
                 "pharmacies, pharmacy Tax Free and the 100 ml carry-on rule."),
        "excerpt": ("The second stop after Olive Young: seven creams and gels from the pharmacy "
                    "counter — the red-spot dabber, the scar gel, the PDRN medicine and the "
                    "PDRN cosmetic — with won prices, the box words that matter and the "
                    "pharmacy phrases that get you served."),
        "image": "/assets/images/pharmacist-pharmacy-counter.jpg",
        "image_alt": "A pharmacist in a white coat and red scarf standing in front of shelves of medicine boxes in a pharmacy",
        "read": "11 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("categories", "Cosmetic, quasi-drug or medicine"),
            ("prices", "Why the price changes at every door"),
            ("picks", "Seven pharmacy picks, with won prices"),
            ("rejuall", "Rejuvenex vs Dr. Reju-All"),
            ("asking", "How to shop without Korean"),
            ("baskets", "Three baskets, three budgets"),
            ("refund", "The till: Tax Free and your passport"),
            ("packing", "What flies: tubes and the 100 ml rule"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "personal-color-skin-analysis-seoul",
        "file": "personal-color-skin-analysis-seoul.html",
        "category": "Shopping Guides",
        "filter": "shopping",
        "published": "2026-12-17",
        "title": "Personal Color Analysis, Skin Scans & Custom Foundation in Seoul: Prices, English Bookings & How to Shop Your Season",
        "short_title": "Personal color & skin scans",
        "h1": "Personal Color Analysis, Skin Scans & Custom Foundation in Seoul",
        "subtitle": "What is free at Olive Young, what ₩88,000 to ₩200,000 buys at a studio, and how to turn a season into an Olive Young shelf list",
        "desc": ("Personal color analysis and skin scans in Seoul: the free Olive Young "
                 "services in Seongsu, studio prices at COLORIZE, COCORY and Mood Collect, "
                 "HERA Custom Match at Amore Yongsan, what the 12 Korean tones mean and "
                 "how to shop them at Olive Young."),
        "excerpt": ("Five doors, five products: the free 30-minute color draping at Olive "
                    "Young Seongsu, the ₩88,000 studio session, the ₩200,000 hour with an "
                    "interpreter, and a foundation mixed to your measured tone — with the "
                    "words that carry a result onto the shelf."),
        "image": "/assets/images/hero-personal-color-swatching.jpg",
        "image_alt": "A smiling woman holding an open colour fan deck beside her face in a warmly lit room",
        "read": "12 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("four-doors", "Five doors, five products"),
            ("olive-young", "Olive Young Seongsu"),
            ("studios", "What ₩88,000 to ₩200,000 buys"),
            ("custom-base", "Custom foundation and scalp bars"),
            ("reading-result", "Reading the result"),
            ("prep", "Before you sit down"),
            ("bookings", "Booking as a foreigner"),
            ("route", "One Seongsu morning"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "seoul-hair-salon-head-spa-guide",
        "file": "seoul-hair-salon-head-spa-guide.html",
        "category": "Hair Care",
        "filter": "haircare",
        "published": "2026-12-17",
        "title": "Seoul Hair Salon & Korean Head Spa Guide: Cuts, Perms, 15-Step Scalp Treatments, Prices & English Booking",
        "short_title": "Seoul hair salons & head spa",
        "h1": "Seoul Hair Salon & Korean Head Spa Guide",
        "subtitle": "Cuts, perms and 15-step scalp treatments priced in won, with the Myeongdong and Gangnam branches that book in English",
        "desc": ("A practical guide to Seoul hair salons and Korean head spas: why the menu "
                 "price is not the final price, what a 15-step scalp treatment includes, "
                 "JUNO HAIR, Park Jun Beauty Lab, Eco Jardin, LEEKAJA and SOONSIKI prices "
                 "and hours, the Korean words for each cut and perm, and the three ways "
                 "to book as a foreigner."),
        "excerpt": ("The number on the wall is not the number you pay: length surcharges, "
                    "designer ranks and a legally required itemised total. Six salons and a "
                    "Seongsu scalp clinic priced in won, from ₩88,000 to ₩270,000, with the "
                    "Korean words that get you the cut you want."),
        "image": "/assets/images/hero-korean-head-spa.jpg",
        "image_alt": "A therapist's hands cradling a woman's head during a scalp massage in a warm-lit treatment room",
        "read": "12 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("price-menu", "How the menu is built"),
            ("head-spa", "What a 15-step head spa is"),
            ("salons", "Six salons, priced and checked"),
            ("vocabulary", "The words that get you the cut"),
            ("booking", "Three ways to book"),
            ("prep", "Before you sit down"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "korean-beauty-devices-seoul-guide",
        "file": "korean-beauty-devices-seoul-guide.html",
        "category": "Skin Care",
        "filter": "skincare",
        "published": "2026-12-18",
        "title": "Korean At-Home Beauty Devices Buying Guide in Seoul: Medicube AGE-R Prices, Olive Young vs Duty Free, Tax Refund & Flight Rules",
        "short_title": "Korean beauty devices buying guide",
        "h1": "Korean At-Home Beauty Devices Buying Guide in Seoul",
        "subtitle": "Medicube AGE-R priced five ways, where to try them in Seongsu, and the tax-refund and lithium-battery rules that decide what flies home",
        "desc": ("Korean at-home beauty devices in Seoul: Medicube AGE-R Booster Pro X2, "
                 "Booster Glow, Mini Plus, High Focus Shot Plus and Ultra Tune 40.68 "
                 "priced at Olive Young, Medicube flagships and duty free, where to try "
                 "them, USB-C charging and voltage, the 1,000,000 won tax refund cap "
                 "and the lithium-battery flight rules."),
        "excerpt": ("The souvenir of the moment is a wand: five Medicube AGE-R devices "
                    "priced five different ways, two Seongsu showrooms where you can try "
                    "them first, the 1,000,000 won refund cliff, and why every battery "
                    "in them flies in the cabin."),
        "image": "/assets/images/hero-korean-beauty-device.jpg",
        "image_alt": "A woman holding a white hand-held facial skincare device against her cheek in warm indoor light",
        "read": "12 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("lineup", "The AGE-R lineup, decoded"),
            ("tech", "What the technologies actually do"),
            ("try", "Where to try before you buy"),
            ("channels", "Four ways to buy, priced side by side"),
            ("refund", "Tax refund on a ₩369,000 device"),
            ("battery", "USB-C, voltage and the flight home"),
            ("phrases", "What to say at the counter"),
            ("warranty", "Not a medical device — and the warranty question"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "korean-inner-beauty-collagen-supplements-seoul",
        "file": "korean-inner-beauty-collagen-supplements-seoul.html",
        "category": "Shopping Guides",
        "filter": "shopping",
        "published": "2026-12-18",
        "title": "Korean Inner Beauty, Collagen & Wellness Supplements Guide in Seoul: Olive Young Awards, Prices, Daiso & Flight Rules",
        "short_title": "Korean inner beauty & supplements guide",
        "h1": "Korean Inner Beauty, Collagen & Wellness Supplements Guide in Seoul",
        "subtitle": "Olive Young's award-winning multivitamins, probiotics, collagen and slimming jellies priced in won, with Daiso's 5,000-won shelf and the carry-on rules that decide what flies home",
        "desc": ("Korean inner beauty and wellness supplements in Seoul: health functional "
                 "food versus general food, the 2026 Olive Young Awards winners "
                 "(Orthomol Immun, Lacto-Fit Gold, Melamate gummies, Ownist collagen, "
                 "BB Lab collagen, Coleology Cutting Jelly, Meta Green Slim Up) priced "
                 "on 18 December 2026, Daiso's 5,000-won shelf, tax refunds and "
                 "the liquid carry-on rules."),
        "excerpt": ("Two labels, one shelf: what Korea's health functional food mark really "
                    "covers, what the 2026 Olive Young Awards winners cost per day, why "
                    "melatonin gummies are candy here, and how many collagen sticks fit "
                    "in the 1-litre airport bag."),
        "image": "/assets/images/hero-inner-beauty-supplements.jpg",
        "image_alt": "A blank white supplement bottle lying on a beige surface with pink capsules and spilled powder beside it",
        "read": "12 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("labels", "Health functional food vs general food"),
            ("awards", "2026 Olive Young Awards winners & prices"),
            ("collagen", "Collagen: powder or liquid"),
            ("slimming", "The slimming shelf, decoded"),
            ("where", "Olive Young vs Daiso vs pharmacy"),
            ("baskets", "Three baskets at three budgets"),
            ("flight", "Carry-on rules & customs"),
            ("phrases", "What to say at the counter"),
            ("safety", "Not medicine: who should ask first"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "seoul-nail-salon-gel-nails-guide",
        "file": "seoul-nail-salon-gel-nails-guide.html",
        "category": "Makeup",
        "filter": "makeup",
        "published": "2026-12-19",
        "title": "Seoul Nail Salon & Korean Gel Nails Guide: Prices, Removal Fees, English Booking & Olive Young Press-Ons",
        "short_title": "Seoul nail salons & gel nails",
        "h1": "Seoul Nail Salon & Korean Gel Nails Guide",
        "subtitle": "One-colour gel by neighbourhood, the removal fee nobody quotes, the words for syrup and cat-eye, and the Olive Young press-ons that skip the salon",
        "desc": ("Seoul nail salons and Korean gel nails: one-colour gel prices by "
                 "neighbourhood (Hongdae, Myeongdong, Seongsu, Sinsa, Apgujeong), "
                 "same-salon versus other-salon removal fees, monthly art and "
                 "extension prices, Korean gel vocabulary, English booking through "
                 "Creatrip and Trazy, Olive Young press-on prices and flight rules."),
        "excerpt": ("A ₩40,000 gel set becomes ₩60,000 the moment another salon has "
                    "to take it off. One-colour prices by neighbourhood, the removal "
                    "fee nobody quotes, the Korean words for syrup and cat-eye, and "
                    "the Olive Young press-ons that skip the chair entirely."),
        "image": "/assets/images/hero-gel-nail-uv-lamp.jpg",
        "image_alt": "A hand resting inside a blue-lit UV/LED nail lamp while gel polish cures",
        "read": "12 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("price-map", "What gel nails cost by neighbourhood"),
            ("final-bill", "Why the menu price is not the final bill"),
            ("styles", "The Korean gel vocabulary"),
            ("booking", "English booking: Creatrip, Trazy, Naver"),
            ("press-ons", "Olive Young press-ons compared"),
            ("visit", "In the chair, and on the flight home"),
            ("phrases", "What to say at the desk"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "olive-young-sale-calendar-savings-guide",
        "file": "olive-young-sale-calendar-savings-guide.html",
        "category": "Shopping Guides",
        "filter": "shopping",
        "published": "2026-12-20",
        "title": "Olive Young Sale Calendar & Savings Guide (2027): Big Sales, Today's Specials, Coupons & Tax Refund Tips",
        "short_title": "Olive Young sale calendar & savings guide",
        "h1": "Olive Young Sale Calendar & Savings Guide (2027)",
        "subtitle": "The four big sale weeks, the deals between them, how to read a 1+1 tag, and the tax refund that stacks on top",
        "desc": ("Olive Young sale calendar for 2027: the four O.Y SALE weeks in "
                 "March, June, September and December, confirmed 2025-2026 dates, "
                 "Black Friday, Today's Special, Olive Day and Olive Young Pick, "
                 "how to read 1+1 and set tags per 100 ml, which deals tourists can "
                 "use without a Korean phone number, and instant tax refund examples."),
        "excerpt": ("The sale calendar is steadier than it looks: four seven-day O.Y "
                    "SALE weeks, a November Black Friday and an Awards month in December. "
                    "Here are the real 2026 dates, what 2027 should look like, and "
                    "which discounts a visitor can actually use."),
        "image": "/assets/images/hero-olive-young-sale-bags.jpg",
        "image_alt": "Red and black paper shopping bags arranged around a black tag reading SALE 50% on a dark background",
        "read": "12 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("calendar", "The O.Y SALE calendar, 2025–2027"),
            ("other-deals", "The other sales between the big four"),
            ("sale-week", "What a sale week actually does"),
            ("tags", "Reading the tag and the unit price"),
            ("tourist-savings", "What a visitor can actually use"),
            ("tax-refund", "Stacking the tax refund"),
            ("seoul-vs-global", "Seoul shelf vs Olive Young Global"),
            ("sale-tips", "Sale-week playbook and mistakes"),
            ("phrases", "What to say at the counter"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "best-korean-acne-pimple-patches-spot-treatments-seoul",
        "file": "best-korean-acne-pimple-patches-spot-treatments-seoul.html",
        "category": "Skin Care",
        "filter": "skincare",
        "published": "2026-12-21",
        "title": "Korean Pimple Patches & Acne Spot Treatments Guide in Seoul: Olive Young vs Daiso vs Pharmacy (Prices & Patch Types)",
        "short_title": "Korean pimple patches & spot treatments",
        "h1": "Korean Pimple Patches & Acne Spot Treatments in Seoul",
        "subtitle": "Four patch types matched to the spot, real won prices per patch at Olive Young and Daiso, and the pharmacy creams that need no prescription",
        "desc": ("Korean pimple patches and acne spot treatments in Seoul: hydrocolloid, "
                 "ultra-thin, tea-tree and microneedle patches priced per patch at Olive Young "
                 "and Daiso, the pharmacy counter's OTC creams (Acnon, Aclean and others), the "
                 "quasi-drug versus cosmetic label, and the tax refund and carry-on rules."),
        "excerpt": ("A patch costs less than a coffee and does one job: cover a spot while it "
                    "heals. Four patch types, the real won price per patch at Olive Young and "
                    "Daiso, and the pharmacy creams that need no prescription — plus the rules "
                    "for makeup, microneedles and the flight home."),
        "image": "/assets/images/hero-korean-pimple-patch.jpg",
        "image_alt": "Close-up of a cheek with a round beige spot patch printed with the words I'm not my skin",
        "read": "12 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("patch-types", "Four patch types, matched to the spot"),
            ("box-labels", "Cosmetic, quasi-drug or medicine"),
            ("olive-young", "Olive Young: the shelf behind the award"),
            ("daiso", "Daiso: the ₩1,000–₩3,000 shelf"),
            ("price-per-patch", "Price per patch, compared"),
            ("pharmacy", "The pharmacy counter: OTC spot creams"),
            ("channels", "Olive Young vs Daiso vs pharmacy"),
            ("method", "Wearing it: makeup, microneedles, removal"),
            ("refund-flight", "Tax refund and the flight home"),
            ("phrases", "What to say at the counter"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "best-korean-pore-care-exfoliants-blackheads-seoul",
        "file": "best-korean-pore-care-exfoliants-blackheads-seoul.html",
        "category": "Skin Care",
        "filter": "skincare",
        "published": "2026-12-22",
        "title": "Korean Pore Care, Exfoliants & Blackhead Treatments Guide in Seoul: Olive Young Best-Sellers, Prices, AHA/BHA/PHA & Daiso Finds",
        "short_title": "Korean pore care & exfoliants",
        "h1": "Korean Pore Care, Exfoliants & Blackhead Treatments in Seoul",
        "subtitle": "Sebum softeners, AHA/BHA/PHA, clay masks and pads — what each one does, what Olive Young and Daiso charge on 22 December 2026, and how to use them without stripping your skin",
        "desc": ("Korean pore care and exfoliants in Seoul: sebum softeners, AHA, BHA, "
                 "PHA and LHA exfoliants, enzyme powders, peeling gels, clay masks and pore "
                 "pads priced at Olive Young and Daiso on 22 December 2026, how to build a "
                 "routine without over-exfoliating, the 100 ml carry-on rule and tax refunds."),
        "excerpt": ("Blackheads, sebum filaments and a shiny T-zone are the top complaints on "
                    "the Korean shelf. Eight kinds of pore product, what Olive Young and "
                    "Daiso actually charge, and how to use them without irritating your skin."),
        "image": "/assets/images/hero-korean-pore-clay-mask.jpg",
        "image_alt": "A woman with a headband brushing a white clay mask onto her cheek and nose",
        "read": "12 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("pore-facts", "What pores do — and what no product can change"),
            ("exfoliant-types", "Eight pore products, compared"),
            ("olive-young", "Olive Young: pore best-sellers and prices"),
            ("daiso", "Daiso: the ₩500–₩5,000 pore shelf"),
            ("price-table", "Price and value, compared"),
            ("routine", "A safe routine without over-exfoliating"),
            ("blackheads", "Blackheads, nose strips and extraction"),
            ("refund-flight", "Tax refund and the 100 ml carry-on rule"),
            ("phrases", "What to say at the counter"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "best-korean-makeup-brushes-puffs-tools-seoul",
        "file": "best-korean-makeup-brushes-puffs-tools-seoul.html",
        "category": "Makeup",
        "filter": "makeup",
        "published": "2026-12-23",
        "title": "Korean Makeup Brushes, Puffs & Beauty Tools Guide in Seoul: Olive Young (Fillimilli), Daiso vs. Piccasso (Prices & Carry-On Tips)",
        "short_title": "Korean makeup brushes, puffs & beauty tools",
        "h1": "Korean Makeup Brushes, Puffs & Beauty Tools in Seoul",
        "subtitle": "Foundation spatulas, cushion puffs, eye brushes and lash curlers — what the 2026 Olive Young Awards winners cost at Olive Young, Daiso and Piccasso, and how to carry them home",
        "desc": ("Korean makeup brushes, puffs and beauty tools in Seoul: Fillimilli, "
                 "The Tool Lab and Piccasso foundation spatulas, cushion puffs, eye brushes "
                 "and eyelash curlers priced at Olive Young and Daiso on 23 December 2026, "
                 "brush cleansers, the hygiene and replacement schedule, tax refunds and "
                 "carry-on rules for sharp tools and liquids."),
        "excerpt": ("A foundation spatula, a five-piece eye set, a wet puff and a heated "
                    "curler — Korea's whole makeup-tool shelf costs less than a bottle of "
                    "serum. Real won prices at Olive Young, Daiso and Piccasso, how to clean "
                    "it all, and what airport security will and will not accept."),
        "image": "/assets/images/hero-korean-makeup-brushes.jpg",
        "image_alt": "Four pink-handled makeup brushes and a pink lip applicator arranged flat on a pale neutral surface",
        "read": "12 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("tool-types", "The five tools worth buying in Seoul"),
            ("awards", "The 2026 Olive Young Awards: beauty tools"),
            ("spatulas", "Foundation spatulas and flat base brushes"),
            ("puffs", "Cushion puffs, sponges and blenders"),
            ("eye-brushes", "Eye, brow and lip brushes"),
            ("curlers", "Eyelash curlers: heated or manual"),
            ("cleansing", "Brush cleansers and quick-dry sponges"),
            ("price-table", "Prices compared"),
            ("channels", "Olive Young vs Daiso vs Piccasso"),
            ("hygiene", "Cleaning, hygiene and replacement schedule"),
            ("refund-flight", "Tax refund, sharp tools and the flight home"),
            ("phrases", "What to say at the counter"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "korean-hair-styling-tools-curling-irons-seoul",
        "file": "korean-hair-styling-tools-curling-irons-seoul.html",
        "category": "Hair Care",
        "filter": "haircare",
        "published": "2026-12-24",
        "title": "Korean Hair Styling Tools & Curling Irons Guide in Seoul: Vodana, Hair Rollers, Voltage & Flight Rules",
        "short_title": "Korean hair styling tools & curling irons",
        "h1": "Korean Hair Styling Tools & Curling Irons in Seoul",
        "subtitle": "Vodana curling irons, Unix flat irons, wave stylers and ₩1,000 Daiso rollers priced in won — with the 100–240 V labels, the styling fixers that hold it all, and the cordless-battery rule that decides what flies home",
        "desc": ("Korean hair styling tools in Seoul: Vodana Glam Wave curling irons, "
                 "Glow Wave and Air Volume stylers, Unix free-voltage flat irons, "
                 "Daiso heat-conductive rollers and USB rollers, Fillimilli and Chahong "
                 "rollers, 2026 Olive Young hair-styling award fixers and no-sebum "
                 "powders priced on 24 December 2026, with 220 V plugs, 100–240 V "
                 "checking, warranty, tax refund and the lithium-battery flight ban."),
        "excerpt": ("Korea styles hair with a Vodana curling iron, a ₩1,000 heat roller and a "
                    "spray the salon uses. Real won prices for the irons, wave stylers and rollers, "
                    "the 100–240 V label to look for, and the cordless battery that security will "
                    "not let you board."),
        "image": "/assets/images/hero-korean-hair-styling-curling-iron.jpg",
        "image_alt": "A woman winding a section of long copper-red hair around a black curling iron against a muted green background",
        "read": "13 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("tool-types", "The styling tools worth buying in Seoul"),
            ("awards", "The 2026 Olive Young Awards: hair styling"),
            ("curling-irons", "Curling irons and flat irons: Vodana and Unix"),
            ("wave-and-volume", "Wave irons, air stylers and root tools"),
            ("rollers", "Hair rollers, bangs rollers and the Daiso shelf"),
            ("fixers", "Sprays, curl essences, hair sticks and no-sebum powder"),
            ("price-table", "Prices compared"),
            ("channels", "Olive Young vs Daiso vs duty free and the brand mall"),
            ("voltage", "Voltage, plugs, warranty and the KC mark"),
            ("refund-flight", "Tax refund, lithium batteries and the flight home"),
            ("phrases", "What to say at the counter"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "best-korean-lip-balms-masks-oils-seoul",
        "file": "best-korean-lip-balms-masks-oils-seoul.html",
        "category": "Skin Care",
        "filter": "skincare",
        "published": "2026-12-25",
        "title": "Best Korean Lip Balms, Lip Masks & Lip Oils to Buy in Seoul: Olive Young, Daiso & Winter Prices",
        "short_title": "Korean lip balms, lip masks & lip oils",
        "h1": "Best Korean Lip Balms, Lip Masks & Lip Oils to Buy in Seoul",
        "subtitle": "Torriden, Bringgreen and Laneige from the 2026 Olive Young Awards, dermatology-house sticks, ₩1,000 Daiso balms and pharmacy lip cream — priced in won, with the winter routine and the 100 ml carry-on rule",
        "desc": ("Korean lip care in Seoul: the 2026 Olive Young Awards lip-care winners "
                 "(Torriden, Bringgreen, Laneige, Uriage), lip balms, lip essences, "
                 "overnight lip masks, lip oils and scrubs priced at Olive Young, Daiso "
                 "and pharmacies on 25 December 2026, fragrance-free picks, a winter "
                 "routine for chapped lips, tax refunds and the 100 ml carry-on rule."),
        "excerpt": ("Winter in Seoul strips lips faster than any other season: the Korean "
                    "kit is a night jar, a tube essence and an oil, and most of it costs "
                    "₩1,000 to ₩15,000. The 2026 awards winners, ₩3,000 Daiso masks, "
                    "pharmacy lip cream and what actually heals flakes."),
        "image": "/assets/images/hero-korean-lip-balm.jpg",
        "image_alt": "Close-up of a woman about to apply a plain pink lip balm stick to her lips",
        "read": "13 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("types", "Five lip-care formats, matched to the problem"),
            ("awards", "The 2026 Olive Young Awards: lip care"),
            ("olive-young", "Olive Young: what to buy and what it costs"),
            ("oils", "Lip oils and glosses that still condition"),
            ("daiso", "Daiso: the ₩1,000–₩3,000 lip shelf"),
            ("pharmacy", "The pharmacy counter: balms that behave like treatment"),
            ("routine", "A winter lip routine that actually heals flakes"),
            ("price-table", "Prices compared"),
            ("channels", "Olive Young vs Daiso vs pharmacy vs duty free"),
            ("refund-flight", "Tax refund and the 100 ml carry-on rule"),
            ("phrases", "What to say at the counter"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "best-korean-toners-essences-seoul",
        "file": "best-korean-toners-essences-seoul.html",
        "category": "Skin Care",
        "filter": "skincare",
        "published": "2026-12-26",
        "title": "Best Korean Toners & First Essences to Buy in Seoul: Hydrating, Milky & Soothing Picks (Olive Young, Daiso & Winter Prices)",
        "short_title": "Korean toners, milky toners & first essences",
        "h1": "Best Korean Toners & First Essences to Buy in Seoul",
        "subtitle": "Round Lab Dokdo, Torriden Dive-In and Anua Heartleaf from the 2026 Olive Young Awards, Laneige's milky Cream Skin, fermented first essences and ₩5,000 Daiso toners — priced in won, with the winter layering routine and the 100 ml carry-on rule",
        "desc": ("Korean toners and first essences in Seoul: the 2026 Olive Young Awards "
                 "toner and mist winners (d'Alba, Round Lab Dokdo, Bioheal BOH, Anua PDRN), "
                 "hydrating, milky, soothing and mist toners plus fermented first essences "
                 "from IOPE, Su:m37, Hera, Missha and COSRX, ₩5,000 Daiso toners, "
                 "prices checked on 26 December 2026, tax refunds and the 100 ml carry-on rule."),
        "excerpt": ("Seoul winter starts with one layer: a watery wipe-off toner, a milky cream "
                    "toner or a fermented first essence. The 2026 award winners, what Olive Young "
                    "and Daiso charge in won per 10ml, and how to layer toner without stripping your skin."),
        "image": "/assets/images/hero-korean-toner-cotton-pad.jpg",
        "image_alt": "A woman in a white headband pressing a round cotton pad to her cheek in a bright bathroom",
        "read": "13 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("types", "Five toner families, matched to your skin"),
            ("awards", "The 2026 Olive Young Awards: toner and mist"),
            ("olive-young", "Olive Young: hydrating and soothing toners"),
            ("milky", "Milky toners and cream toners"),
            ("first-essence", "First essences: the ferment step before toner"),
            ("mist", "Mists and spray toners"),
            ("daiso", "Daiso: the ₩5,000 toner shelf"),
            ("routine", "How to layer toner in a Seoul winter routine"),
            ("price-table", "Prices compared"),
            ("channels", "Olive Young vs Daiso vs Global vs duty free"),
            ("refund-flight", "Tax refund and the 100 ml carry-on rule"),
            ("phrases", "What to say at the counter"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "best-korean-eye-creams-patches-seoul",
        "file": "best-korean-eye-creams-patches-seoul.html",
        "category": "Skin Care",
        "filter": "skincare",
        "published": "2026-12-27",
        "title": "Best Korean Eye Creams, Retinal Eye Serums & Hydrogel Eye Patches to Buy in Seoul: Olive Young, Daiso & Winter Prices",
        "short_title": "Korean eye creams, retinal serums & eye patches",
        "h1": "Best Korean Eye Creams, Retinal Eye Serums & Hydrogel Eye Patches to Buy in Seoul",
        "subtitle": "Beauty of Joseon's retinal serum, AHC's full-face eye cream, Eucerin, Aestura and Goodal at Olive Young, hydrogel patches from ₩187 a pair and a ₩1,000–₩5,000 Daiso eye shelf — priced in won, with the winter routine and the 100 ml carry-on rule",
        "desc": ("Korean eye creams, retinal eye serums and hydrogel eye patches in Seoul: "
                 "the 2026 Olive Young Awards eye-care picture, retinal picks (Beauty of Joseon, "
                 "Some By Mi, Aestura, SKIN1004, VT), daily and full-face creams (AHC Ten Revolution, "
                 "Eucerin Hyaluron 3X, Bioheal BOH, CNP, Centellian24), brightening creams (Goodal, "
                 "isoi, AHC Gluta Bright), hydrogel patches from Mediheal, Abib and Biodance, "
                 "a ₩1,000–₩5,000 Daiso eye shelf, prices checked on 27 December 2026, "
                 "tax refunds and the 100 ml carry-on rule."),
        "excerpt": ("Seoul winter shows around the eyes first. The K-beauty answer is a small tube: "
                    "Beauty of Joseon's 0.02% retinal serum, AHC's full-face eye cream, Eucerin and "
                    "Aestura, or a ₩3,000 Daiso retinol cream — plus a jar of hydrogel patches at "
                    "₩187–₩475 a pair. What Olive Young, Daiso and duty free charge in won."),
        "image": "/assets/images/hero-korean-eye-cream.jpg",
        "image_alt": "A woman in a white bathrobe dabbing cream under her eye with black-polished fingertips at a mirror on a blue background",
        "read": "13 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("types", "Five eye-care formats, matched to your problem"),
            ("awards", "The 2026 Olive Young Awards: where eye care sits"),
            ("retinal", "Retinal and retinol eye creams: the actives shelf"),
            ("daily", "Daily moisture, peptides and full-face eye creams"),
            ("dark-circle", "Vitamin C, dark circles and brightening eye creams"),
            ("patches", "Hydrogel eye patches: what a jar actually does"),
            ("daiso", "Daiso: the ₩1,000–₩5,000 eye shelf"),
            ("routine", "A Seoul winter eye routine"),
            ("price-table", "Prices compared"),
            ("channels", "Olive Young vs Daiso vs Global vs duty free"),
            ("refund-flight", "Tax refund and the 100 ml carry-on rule"),
            ("phrases", "What to say at the counter"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "best-korean-primers-setting-sprays-powders-seoul",
        "file": "best-korean-primers-setting-sprays-powders-seoul.html",
        "category": "Makeup",
        "filter": "makeup",
        "published": "2026-12-28",
        "title": "Best Korean Primers, Setting Sprays & Finishing Powders to Buy in Seoul: Olive Young, Daiso & Winter Prices",
        "short_title": "Korean primers, setting sprays & finishing powders",
        "h1": "Best Korean Primers, Setting Sprays & Finishing Powders to Buy in Seoul",
        "subtitle": "So Natural's award-winning fixer, Yunjac's base prep and About Tone's blur pact — plus pore primers, Urban Decay All Nighter, Innisfree Pore Blur, Laneige Neo and a ₩3,000–₩5,000 Daiso shelf, priced in won with the winter routine and the 100 ml carry-on rule",
        "desc": ("Korean primers, setting sprays, setting fixers and finishing powders in Seoul: "
                 "the 2026 Olive Young Awards base podium (So Natural All Day Tight Makeup Setting "
                 "Fixer, Yunjac Skin Perfecting Protective Base Prep, About Tone Blur Powder Pact), "
                 "pore primers from Banila Co, VDL, Hince and Benefit, hydrating preps, Urban Decay "
                 "All Nighter, 3CE, Hera and Too Cool for School fixers, Innisfree Pore Blur, Laneige "
                 "Neo Powder, Espoir Fresh Setting Powder, a ₩3,000–₩5,000 Daiso base shelf, "
                 "Olive Young Global and duty-free comparisons, prices checked on 28 December 2026, "
                 "tax refunds and the 100 ml carry-on rule for sprays."),
        "excerpt": ("Seoul winter tests base makeup: dry heat inside, cold wind out. The 2026 Olive Young "
                    "Awards handed the base crown to a setting fixer — So Natural's 120ml at ₩18,000. "
                    "Here are the primers, fixers and powders worth packing: Yunjac's Base Prep, "
                    "About Tone's Blur Pact, Banila Co's pore primer, Urban Decay All Nighter, "
                    "Innisfree Pore Blur, Laneige Neo and the ₩3,000–₩5,000 Daiso shelf."),
        "image": "/assets/images/hero-korean-setting-spray.jpg",
        "image_alt": "A woman with closed eyes spraying an unlabelled amber mist bottle toward her face",
        "read": "13 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("types", "Primer, spray, powder: what each one does"),
            ("awards", "The 2026 Olive Young Awards: the base podium"),
            ("primers", "Primers and base preps: from pore-filling to hydration"),
            ("sprays", "Setting sprays and fixers: mist, hold and finish"),
            ("powders", "Finishing powders and pacts: loose, pressed, sebum"),
            ("daiso", "Daiso: the ₩3,000–₩5,000 base shelf"),
            ("routine", "Skin-type pairings and a Seoul winter routine"),
            ("price-table", "Prices compared"),
            ("channels", "Olive Young vs Daiso vs Global vs duty free"),
            ("refund-flight", "Tax refund and the 100 ml carry-on rule"),
            ("phrases", "What to say at the counter"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "best-korean-concealers-color-correctors-seoul",
        "file": "best-korean-concealers-color-correctors-seoul.html",
        "category": "Makeup",
        "filter": "makeup",
        "published": "2026-12-29",
        "title": "Best Korean Concealers, Color Correctors & Pot Concealers to Buy in Seoul: Olive Young, Daiso & Winter Prices",
        "short_title": "Korean concealers & colour correctors",
        "h1": "Best Korean Concealers, Color Correctors & Pot Concealers to Buy in Seoul",
        "subtitle": "The 2026 Hwahae concealer podium — Bona Medusa, Luna Cover Fit EX and The SAEM Triple Pot — plus TFIT Cover Up Pro, Dasique and Jung Saem Mool palettes, colour correctors, a ₩1,000–₩5,000 Daiso shelf, shade codes and the 100 ml carry-on rule",
        "desc": ("Korean concealers, colour correctors and pot concealers in Seoul: The SAEM Cover "
                 "Perfection Tip Concealer, Luna Long Lasting Tip Concealer EX, TFIT Cover Up Pro, "
                 "Clio Kill Cover Founwear, Wakemake, Dasique Pro Concealer Palette, Jung Saem Mool "
                 "Artist Concealer Palette, Bona Medusa Fantasy Concealer, Dinto and Luna colour "
                 "correctors, Daiso Drop Be Colors, concealer brushes, Olive Young Global and "
                 "duty-free comparisons, prices checked on 29 December 2026, tax refunds and the "
                 "100 ml carry-on rule."),
        "excerpt": ("The smallest bottle on the Olive Young makeup floor decides how a base looks by "
                    "4 p.m. The SAEM's ₩7,700 tip concealer, Luna's 21-shade EX, TFIT's 12-hour pot, "
                    "Dasique and Jung Saem Mool palettes, colour correctors — and a Daiso Drop Be "
                    "Colors shelf from ₩3,000, priced in won."),
        "image": "/assets/images/hero-korean-concealer.jpg",
        "image_alt": "A woman smiling while tapping liquid concealer under her eye with a small brush",
        "read": "13 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("types", "Tip, pot, stick or corrector: what each one does"),
            ("awards", "The 2026 awards: no concealer category at Olive Young"),
            ("liquids", "Liquid and tip concealers: from ₩7,700 to ₩51,000"),
            ("pots", "Pot and palette concealers: mixing your own shade"),
            ("correctors", "Colour correctors: green, peach, lavender and yellow"),
            ("daiso", "Daiso: the ₩1,000–₩5,000 concealer shelf"),
            ("howto", "Dark circles, blemishes, redness and winter flaking"),
            ("shades", "Reading Korean shade codes and finding your match"),
            ("price-table", "Prices compared"),
            ("channels", "Olive Young vs Daiso vs Global vs duty free"),
            ("refund-flight", "Tax refund and the 100 ml carry-on rule"),
            ("phrases", "What to say at the counter"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "best-korean-bb-creams-tone-up-foundations-seoul",
        "file": "best-korean-bb-creams-tone-up-foundations-seoul.html",
        "category": "Makeup",
        "filter": "makeup",
        "published": "2026-12-30",
        "title": "Best Korean BB Creams, Tone-Up Creams & Liquid Foundations to Buy in Seoul: Olive Young, Daiso & Winter Prices",
        "short_title": "Korean BB creams, tone-up creams & foundations",
        "h1": "Best Korean BB Creams, Tone-Up Creams & Liquid Foundations to Buy in Seoul",
        "subtitle": "Espoir's award-winning Derma Cover Blemish Balm, Numbuzin's beige tone-up and Vanilla Co's serum foundation — plus Cell Fusion C, Goodal, Anua, About Tone, Espoir Be Glow, Hera and a ₩3,000–₩5,000 Daiso BB shelf, priced in won with shade codes, the winter routine and the 100 ml carry-on rule",
        "desc": ("Korean BB creams, tone-up creams and liquid foundations in Seoul: the 2026 "
                 "Hwahae Beauty Awards podiums (Espoir Derma Cover Blemish Balm, Cell Fusion C Skin "
                 "Blemish Balm Intensive, Anua Matt But Glow Cover Beige; I.Lo:ve and It's Skin tone-up; "
                 "Finv and About Tone foundations), Olive Young's base MD's Pick, Numbuzin No.3 Tone Up "
                 "Beige, Vanilla Co serum foundation, Espoir Be Glow and Be Velvet, Hera, Giverny, Clio, "
                 "Daiso Dermablock, shade codes, Olive Young Global and duty-free comparisons, prices "
                 "checked on 30 December 2026, tax refunds and the 100 ml carry-on rule."),
        "excerpt": ("Seoul's winter base is a three-way choice: a BB cream, a tone-up cream or a "
                    "serum foundation. The 2026 Hwahae award winners, Espoir's Olive Young MD's Pick, "
                    "Numbuzin's beige tone-up, About Tone and Vanilla Co priced in won — plus a "
                    "₩3,000–₩5,000 Daiso BB shelf and the shade codes to match."),
        "image": "/assets/images/hero-korean-bb-cream.jpg",
        "image_alt": "A woman pressing a black makeup brush to her cheek in window light",
        "read": "13 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("types", "BB cream, tone-up, cover lotion or foundation?"),
            ("awards", "The 2026 awards: BB cream finally has a podium"),
            ("bb-creams", "Best Korean BB creams and blemish balms"),
            ("tone-up", "Best tone-up creams and no-foundation skin tints"),
            ("foundations", "Best liquid and serum foundations for a Seoul winter"),
            ("daiso", "Daiso: the ₩3,000–₩5,000 BB and tone-up shelf"),
            ("shades", "Reading Korean shade codes and finding your match"),
            ("winter", "A Seoul winter base routine"),
            ("price-table", "Prices compared"),
            ("channels", "Olive Young vs Daiso vs Global vs duty free"),
            ("refund-flight", "Tax refund and the 100 ml carry-on rule"),
            ("phrases", "What to say at the counter"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "best-korean-contour-shading-highlighter-seoul",
        "file": "best-korean-contour-shading-highlighter-seoul.html",
        "category": "Makeup",
        "filter": "makeup",
        "published": "2026-12-31",
        "title": "Best Korean Contour, Shading, Bronzer & Highlighter to Buy in Seoul: Olive Young, Daiso & Winter Prices",
        "short_title": "Korean contour, shading, bronzer & highlighter",
        "h1": "Best Korean Contour, Shading, Bronzer & Highlighter to Buy in Seoul",
        "subtitle": "Peripera's V-Shading, Too Cool For School's By Rodin and Veiled Contour, Rom&nd's contour palette, Clio's Glass & Highlighter and Hince's Radiance Balm — plus Etude, TAG, Glint, 2aN, Laura Mercier and a ₩3,000–₩5,000 Daiso shelf, priced in won with undertone and deep-skin notes and the carry-on rule",
        "desc": ("Korean contour, shading, bronzer and highlighters in Seoul: the 2026 Olive Young Awards "
                 "Contouring podium (Lilybyred, Hince Radiance Balm, Too Cool For School By Rodin Shading, "
                 "Freshian) and Hwahae's 2026 contouring and highlighter winners (Peripera V-Shading, TAG "
                 "Dual Multi Shading, Clio Glass & Highlighter), TCFS Veiled Contour, Etude Shadow Shading, "
                 "Rom&nd Better Than Contour, I'M MEME and Colorgram sticks, Glint EX, 2aN, Laura Mercier, "
                 "Benefit Hoola, Daiso TAG, Two Edit and Milktouch, undertone and deeper-skin advice, Olive "
                 "Young Global, US and duty-free comparisons, prices checked on 31 December 2026, tax refunds "
                 "and the 100 ml carry-on rule."),
        "excerpt": ("Seoul's 2026 contouring podium is mostly glow: a blush balm, a highlighter balm and one "
                    "powder shading. Peripera's V-Shading, Too Cool For School's By Rodin and Veiled Contour, "
                    "Rom&nd's palette, Clio's Glass & Highlighter and Hince's Radiance Balm priced in won — plus "
                    "a ₩3,000–₩5,000 Daiso shelf, the rare bronzer and what works on deeper skin."),
        "image": "/assets/images/hero-korean-contour-makeup.jpg",
        "image_alt": "A makeup artist brushes powder onto the cheek of a woman sitting at a lit vanity mirror",
        "read": "13 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("types", "Shading, contour, bronzer and highlighter: what each one does"),
            ("awards", "The 2026 awards: contouring on the Olive Young podium"),
            ("powders", "Best Korean powder shading and contour palettes"),
            ("sticks", "Best stick, balm and cream contour"),
            ("highlighters", "Best Korean highlighters: powder, balm and liquid"),
            ("bronzer", "Where to find bronzer in Seoul"),
            ("daiso", "Daiso: the ₩3,000–₩5,000 contour and highlighter shelf"),
            ("undertone", "Cool, warm, neutral and deep: choosing your shading shade"),
            ("winter", "A Seoul winter contour and highlighter routine"),
            ("price-table", "Prices compared"),
            ("channels", "Olive Young vs Daiso vs Global vs duty free"),
            ("refund-flight", "Tax refund and the 100 ml carry-on rule"),
            ("phrases", "What to say at the counter"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "chicor-department-store-kbeauty-seoul-guide",
        "file": "chicor-department-store-kbeauty-seoul-guide.html",
        "category": "Shopping Guides",
        "filter": "shopping",
        "published": "2027-01-01",
        "title": "Chicor, The Hyundai Seoul & Department Store Beauty Halls vs. Olive Young: Where to Shop Luxury & Niche K-Beauty in Seoul (2027)",
        "short_title": "Chicor & department store beauty halls vs Olive Young",
        "h1": "Chicor, Department Store Beauty Halls & Olive Young: Where to Buy Luxury K-Beauty in Seoul",
        "subtitle": "Chicor's Seoul stores, The Hyundai Seoul's first floor, the Myeongdong, Gangnam and Jamsil beauty halls, and what Sulwhasoo, Hera, Whoo and Dior actually cost in 2027 — with the tax-refund desks and the cabin-bag rule",
        "desc": ("Chicor and department store beauty halls versus Olive Young: CHICOR Myeongdong, "
                 "Hongdae, Gangnam Station and COEX, The Hyundai Seoul's 1F beauty floor, Shinsegae "
                 "Main and Gangnam, Lotte Main and Lotte World Mall, Amore Yongsan HERA Custom Match, "
                 "Sulwhasoo, Hera and Whoo prices, tax-refund desks and the 100 ml carry-on rule."),
        "excerpt": ("Chicor's Seoul stores, The Hyundai Seoul's first floor and the Myeongdong, Gangnam "
                    "and Jamsil beauty halls — what Sulwhasoo, Hera, Whoo and Dior cost in 2027, and "
                    "where to claim the refund."),
        "image": "/assets/images/hero-hyundai-department-store-seoul.jpg",
        "image_alt": "The white curving atrium of a Korean department store with a tall tree in the centre and shoppers on the balconies above",
        "read": "13 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("three-tiers", "Three tiers of Seoul beauty shop"),
            ("chicor", "CHICOR, branch by branch"),
            ("hyundai", "The Hyundai Seoul"),
            ("shinsegae", "Shinsegae Main and Gangnam"),
            ("lotte", "Lotte Main and Lotte World Mall"),
            ("seongsu", "Seongsu and Yongsan in 2027"),
            ("luxury", "What department stores have"),
            ("olive-young", "Where Olive Young still wins"),
            ("price-table", "Prices compared"),
            ("stores-compared", "Stores compared"),
            ("refund-flight", "Tax refund and the 100 ml rule"),
            ("phrases", "What to say at the counter"),
            ("faq", "FAQ"),
        ],
    },
    {
        "slug": "korean-mens-skincare-grooming-seoul-guide",
        "file": "korean-mens-skincare-grooming-seoul-guide.html",
        "category": "Shopping Guides",
        "filter": "shopping",
        "published": "2027-01-02",
        "title": "Korean Men's Skincare & Grooming Guide in Seoul: Olive Young Awards, All-in-Ones, Cover Lotions & Daiso (2027)",
        "short_title": "Korean men's grooming: Olive Young, Daiso & duty free",
        "h1": "Korean Men's Skincare & Grooming in Seoul: What to Buy in 2027",
        "subtitle": "The 2026 Olive Young Awards men's winners, all-in-ones, cover lotions and sun sticks, shaving and hair styling, Daiso's men's corner, and the honest shade limits — with prices checked on 2 January 2027",
        "desc": ("Korean men's skincare and grooming in Seoul: the 2026 Olive Young Awards men's winners, "
                 "all-in-ones, OBgE cover lotion and B.READY shades, sun sticks, Gillette Labs, Dasu hair, "
                 "Daiso men's finds, tax refund and the 100 ml carry-on rule."),
        "excerpt": ("The 2026 Olive Young Awards men's shelf: an all-in-one first, a cover lotion second, "
                    "a sun stick third. Prices for every winner and alternative at Olive Young, Daiso and "
                    "duty free, and what really flies home."),
        "image": "/assets/images/hero-korean-mens-grooming.jpg",
        "image_alt": "A young man with white cleansing foam on his face in a tiled bathroom, washing his face in the morning",
        "read": "13 min read",
        "toc": [
            ("quick-answer", "The 30-second answer"),
            ("awards", "The 2026 Olive Young Awards men's winners"),
            ("market", "Why Korean men buy these three things"),
            ("allinone", "All-in-one essences and lotions"),
            ("cover", "Cover lotions and the shade ceiling"),
            ("sun", "Sun sticks and oil control"),
            ("shave", "Shaving, after-shave and eyebrows"),
            ("bodyhair", "Body, scalp and hair styling"),
            ("daiso", "Daiso men's corner"),
            ("price-table", "Prices compared"),
            ("channels", "Olive Young vs Daiso vs Global vs duty free"),
            ("phrases", "What to say at the counter"),
            ("refund-flight", "Tax refund and the 100 ml rule"),
            ("faq", "FAQ"),
        ],
    },
]

PAGES = [
    {
        "file": "about.html",
        "nav": "about",
        "title": "About Seoul Beauty Note — An Independent Seoul Shopping Guide",
        "desc": ("Who writes Seoul Beauty Note, how we check prices and policies, "
                 "our editorial standards, photo credits and how to get in touch."),
        "h1": "About Seoul Beauty Note",
        "body": "about.body.html",
    },
    {
        "file": "contact.html",
        "nav": "contact",
        "title": "Contact Seoul Beauty Note",
        "desc": ("Corrections, questions, partnership enquiries and reader mail. "
                 "Here is how to reach the Seoul Beauty Note desk."),
        "h1": "Contact",
        "body": "contact.body.html",
    },
    {
        "file": "privacy-policy.html",
        "nav": "privacy",
        "title": "Privacy Policy — Seoul Beauty Note",
        "desc": ("How Seoul Beauty Note handles data: Google Analytics, AdSense and DART "
                 "cookies, the visitor counter, your rights and how to opt out of "
                 "personalised ads."),
        "h1": "Privacy Policy",
        "body": "privacy-policy.body.html",
    },
    {
        "file": "terms.html",
        "nav": "terms",
        "title": "Terms of Use & Editorial Disclaimer — Seoul Beauty Note",
        "desc": ("Terms of use, editorial policy, affiliate disclosure and "
                 "disclaimers for Seoul Beauty Note."),
        "h1": "Terms of Use",
        "body": "terms.body.html",
    },
]

# --------------------------------------------------------------------------
# Templates
# --------------------------------------------------------------------------
HEAD = Template("""<!DOCTYPE html>
<html lang="en" data-ga-id="$ga_id">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>$title</title>
  <meta name="description" content="$description">
  <link rel="canonical" href="$canonical">
  <meta name="robots" content="$robots">
  <meta name="theme-color" content="#faf5ec">
  <meta name="author" content="Seoul Beauty Note">

  <!-- Open Graph -->
  <meta property="og:type" content="$og_type">
  <meta property="og:site_name" content="$site_name">
  <meta property="og:locale" content="en_US">
  <meta property="og:title" content="$og_title">
  <meta property="og:description" content="$description">
  <meta property="og:url" content="$canonical">
  <meta property="og:image" content="$og_image">
  <meta property="og:image:alt" content="$og_image_alt">

  <!-- Twitter -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="$og_title">
  <meta name="twitter:description" content="$description">
  <meta name="twitter:image" content="$og_image">

  <link rel="icon" href="$prefix/assets/img/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="$prefix/assets/img/logo.svg">
$extra_head

  <!-- Fonts are self-hosted for speed and privacy (SIL Open Font License). -->
  <link rel="preload" href="$prefix/assets/fonts/fraunces-600.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="$prefix/assets/fonts/inter-400.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="$prefix/assets/css/fonts.css">
  <link rel="stylesheet" href="$prefix/assets/css/style.css">

  <!-- Google Analytics 4 ----------------------------------------------------
       Paste your Measurement ID (G-XXXXXXXXXX) into data-ga-id on the <html>
       tag above; assets/js/site.js loads gtag.js only when an ID is present.
       Standard snippet, for reference:

       <script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXXXXX"></script>
       <script>
         window.dataLayer = window.dataLayer || [];
         function gtag(){dataLayer.push(arguments);}
         gtag('js', new Date());
         gtag('config', 'G-XXXXXXXXXX');
       </script>
  ------------------------------------------------------------------------- -->

  <!-- Google AdSense -------------------------------------------------------
       Paste the AdSense loader here after your site is approved:

       <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-XXXXXXXXXXXXXXXX" crossorigin="anonymous"></script>

       Ad units go inside the .ad-slot placeholders marked "AdSense Slot".
       Empty slots collapse to nothing, so there is no grey box before ads run.
  ------------------------------------------------------------------------- -->

$jsonld
$adsense_loader
  <script src="$prefix/assets/js/site.js" defer></script>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
""")

HEADER = Template("""  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="$prefix/index.html" aria-label="Seoul Beauty Note — home">
        <img class="brand__mark" src="$prefix/assets/img/logo.svg" width="34" height="34" alt="">
        <span class="brand__text">
          <span class="brand__name">Seoul Beauty Note</span>
          <span class="brand__tag">K-beauty · Seoul · Shopping</span>
        </span>
      </a>

      <nav class="site-nav" aria-label="Primary">
$nav_links
      </nav>

      <div class="header-cta">
        <a class="btn" href="$prefix/posts/olive-young-korea-shopping-guide.html">Start here</a>
      </div>

      <button class="menu-toggle" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mobile-nav" data-menu-toggle>
        <span></span><span></span><span></span>
      </button>
    </div>

    <nav class="mobile-nav" id="mobile-nav" aria-label="Mobile" data-mobile-nav>
      <div class="wrap">
$mobile_links
      </div>
    </nav>
  </header>
""")

FOOTER = Template("""  <footer class="site-footer">
    <div class="wrap">
      <div class="footer-grid">
        <div class="footer-brand">
          <a class="brand" href="$prefix/index.html" aria-label="Seoul Beauty Note — home">
            <img class="brand__mark" src="$prefix/assets/img/logo.svg" width="34" height="34" alt="">
            <span class="brand__text">
              <span class="brand__name">Seoul Beauty Note</span>
              <span class="brand__tag">K-beauty · Seoul · Shopping</span>
            </span>
          </a>
          <p>An independent editorial guide to buying K-beauty and shopping Seoul well — written for visitors, checked against official sources, and free of paid rankings.</p>
        </div>

        <div class="footer-col">
          <h2>Guides</h2>
          <ul>
$footer_guides
          </ul>
        </div>

        <div class="footer-col">
          <h2>The edit</h2>
          <ul>
            <li><a href="$prefix/about.html">About us</a></li>
            <li><a href="$prefix/about.html#standards">Editorial standards</a></li>
            <li><a href="$prefix/contact.html">Contact</a></li>
            <li><a href="$prefix/terms.html#affiliate">Affiliate policy</a></li>
          </ul>
        </div>

        <div class="footer-col">
          <h2>Legal</h2>
          <ul>
            <li><a href="$prefix/privacy-policy.html">Privacy policy</a></li>
            <li><a href="$prefix/terms.html">Terms of use</a></li>
            <li><a href="$prefix/sitemap.xml">Sitemap</a></li>
          </ul>
        </div>
      </div>

      <div class="footer-bottom">
        <p>&copy; <span data-year>2026</span> Seoul Beauty Note. All rights reserved. Prices and policies change — check before you travel.</p>
        <div class="footer-legal">
          <a href="$prefix/privacy-policy.html">Privacy</a>
          <a href="$prefix/terms.html">Terms</a>
          <a href="$prefix/contact.html">Contact</a>
          <span class="visitors" data-visitor-counter data-site="$site_host" hidden></span>
        </div>
      </div>
    </div>
  </footer>
""")

# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def absolute(path: str) -> str:
    if path == "/":
        return SITE_URL + "/"
    return SITE_URL + path


def page_jsonld(*items: dict) -> str:
    if not items:
        return ""
    data = items[0] if len(items) == 1 else {"@context": "https://schema.org", "@graph": items}
    if len(items) == 1:
        data = dict(data)
        data["@context"] = "https://schema.org"
    payload = json.dumps(data, ensure_ascii=False, indent=2)
    return '  <script type="application/ld+json">\n' + payload + "\n  </script>"


def website_schema() -> dict:
    return {
        "@type": "WebSite",
        "@id": SITE_URL + "/#website",
        "url": SITE_URL + "/",
        "name": SITE_NAME,
        "description": SITE_DESC,
        "inLanguage": "en",
        "publisher": {"@id": SITE_URL + "/#organization"},
    }


def organization_schema() -> dict:
    return {
        "@type": "Organization",
        "@id": SITE_URL + "/#organization",
        "name": SITE_NAME,
        "url": SITE_URL + "/",
        "logo": absolute("/assets/img/logo.svg"),
        "description": "An independent K-beauty and Seoul shopping magazine.",
    }


def article_schema(post: dict) -> dict:
    url = absolute("/posts/" + post["file"])
    return {
        "@type": "Article",
        "@id": url + "#article",
        "headline": post["title"],
        "description": post["desc"],
        "image": [absolute(post["image"])],
        "datePublished": post.get("published", PUBLISHED),
        "dateModified": UPDATED,
        "inLanguage": "en",
        "articleSection": post["category"],
        "author": {"@type": "Organization", "name": SITE_NAME, "url": SITE_URL + "/about.html"},
        "publisher": {"@id": SITE_URL + "/#organization"},
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "isAccessibleForFree": True,
    }


def faq_schema(body_html: str) -> dict | None:
    """Build FAQPage data from the <details> blocks already in the article."""
    fragment = LH.fromstring("<div>" + body_html + "</div>")
    entries = []
    for details in fragment.xpath('//div[contains(@class, "faq")]//details'):
        question = " ".join(t.strip() for t in details.xpath("./summary//text()") if t.strip())
        answer = " ".join(t.strip() for t in details.xpath("./p//text()") if t.strip())
        if question and answer:
            entries.append({
                "@type": "Question",
                "name": question,
                "acceptedAnswer": {"@type": "Answer", "text": answer},
            })
    if not entries:
        return None
    return {"@type": "FAQPage", "mainEntity": entries}


def breadcrumb_schema(items: list[tuple[str, str]]) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": name, "item": absolute(path)}
            for i, (name, path) in enumerate(items, start=1)
        ],
    }


def nav_markup(prefix: str, active: str, mobile: bool = False) -> str:
    lines = []
    for label, path, key in NAV:
        current = ' aria-current="page"' if key == active else ""
        cls = "" if mobile else ""
        lines.append(f'        <a href="{prefix}{path}"{current}>{label}</a>')
    return "\n".join(lines)


def render_shell(prefix: str, active: str, head_values: dict, body: str, footer: str | None = None, robots: str = "index, follow, max-image-preview:large", extra_head: str = "") -> str:
    adsense_loader = (
        '  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client='
        + ADSENSE_CLIENT + '" crossorigin="anonymous"></script>'
        if ADSENSE_CLIENT else
        '  <!-- AdSense loader: set ADSENSE_CLIENT in tools/build.py after approval. -->'
    )
    head = HEAD.substitute(prefix=prefix, site_name=SITE_NAME, robots=robots,
                           ga_id=GA_ID, adsense_loader=adsense_loader,
                           extra_head=extra_head, **head_values)
    header = HEADER.substitute(
        prefix=prefix,
        nav_links=nav_markup(prefix, active),
        mobile_links=nav_markup(prefix, active, mobile=True),
    )
    foot = footer if footer is not None else FOOTER.substitute(
        prefix=prefix,
        site_host=SITE_HOST,
        footer_guides="\n".join(
            f'            <li><a href="{prefix}/posts/{p["file"]}">{html.escape(p["short_title"])}</a></li>'
            for p in POSTS
        ),
    )
    return head + header + body + foot + "\n</body>\n</html>\n"


def read_src(name: str) -> str:
    return (SRC / name).read_text(encoding="utf-8")


# --------------------------------------------------------------------------
# Page builders
# --------------------------------------------------------------------------
def build_home() -> str:
    canonical = SITE_URL + "/"
    jsonld = page_jsonld(
        website_schema(),
        organization_schema(),
        breadcrumb_schema([("Home", "/")]),
    )
    body = read_src("home.body.html")
    body = '<main id="main">\n' + body + "\n</main>"
    latest = []
    for p in POSTS:
        latest.append(f"""          <article class="card" data-category="{p['filter']}">
            <a class="card__media" href="posts/{p['file']}">
              <img src="assets/images/{Path(p['image']).name}" alt="{html.escape(p['image_alt'])}" width="1200" height="800" loading="lazy" decoding="async">
            </a>
            <p class="card__cat">{p['category']}</p>
            <h3 class="card__title"><a href="posts/{p['file']}">{html.escape(p['short_title'])}</a></h3>
            <p class="card__excerpt">{html.escape(p['excerpt'])}</p>
            <p class="card__meta"><span>{p['read']}</span><span>Updated {short_date(UPDATED)}</span></p>
          </article>""")
    body = body.replace("<!-- LATEST_CARDS -->", "\n".join(latest))
    head_values = dict(
        title="Seoul Beauty Note — K-Beauty & Seoul Shopping Guide",
        description=SITE_DESC,
        canonical=canonical,
        og_type="website",
        og_title="Seoul Beauty Note — K-Beauty & Seoul Shopping Guide",
        og_image=absolute(OG_IMAGE),
        og_image_alt="Seoul Beauty Note — the K-beauty and Seoul shopping edit",
        jsonld=jsonld,
    )
    return render_shell(".", "home", head_values, body,
                        extra_head='  <link rel="preload" as="image" href="./assets/images/hero-myeongdong.jpg" fetchpriority="high">')


def build_post(post: dict) -> str:
    canonical = absolute("/posts/" + post["file"])
    body_file = "posts/" + post["file"].replace(".html", ".body.html")
    prose = read_src(body_file)

    toc_items = "\n".join(
        f'            <li><a href="#{anchor}">{html.escape(label)}</a></li>'
        for anchor, label in post["toc"]
    )
    inline_toc = f"""        <nav class="toc toc--inline" aria-label="In this guide">
          <h2>In this guide</h2>
          <ol>
{toc_items}
          </ol>
        </nav>"""

    related = [p for p in POSTS if p["file"] != post["file"]]
    related_cards = "\n".join(
        f"""          <article class="card">
            <a class="card__media" href="{p['file']}">
              <img src="../assets/images/{Path(p['image']).name}" alt="{html.escape(p['image_alt'])}" width="1200" height="800" loading="lazy" decoding="async">
            </a>
            <p class="card__cat">{p['category']}</p>
            <h3 class="card__title"><a href="{p['file']}">{html.escape(p['short_title'])}</a></h3>
            <p class="card__meta"><span>{p['read']}</span></p>
          </article>"""
        for p in related[:2]
    )

    body = f"""<main id="main">
  <div class="wrap">
    <nav aria-label="Breadcrumb">
      <ol class="breadcrumb">
        <li><a href="../index.html">Home</a></li>
        <li>{post['category']}</li>
      </ol>
    </nav>

    <header class="article-head">
      <p class="eyebrow">{post['category']} · Seoul shopping guide</p>
      <h1>{html.escape(post['h1'])}</h1>
      <p class="dek">{html.escape(post['subtitle'])}</p>
      <div class="article-meta">
        <span>By <strong>Seoul Beauty Note</strong></span>
        <span class="dot">·</span>
        <span>Updated <time datetime="{UPDATED}">{human_date(UPDATED)}</time></span>
        <span class="dot">·</span>
        <span>{post['read']}</span>
        <span class="dot">·</span>
        <span>Independent guide. No paid placements.</span>
      </div>
    </header>

    <figure class="article-figure">
      <img src="../assets/images/{Path(post['image']).name}" alt="{html.escape(post['image_alt'])}" width="1600" height="900">
      <figcaption>{html.escape(post['image_alt'])}. Photo: Pexels.</figcaption>
    </figure>
  </div>

  <div class="wrap article-layout">
    <div>
{inline_toc}

      <div class="ad-slot ad-slot--leaderboard"><!-- AdSense Slot: article-top (responsive display) --></div>

      <div class="prose">
{prose}
      </div>

      <div class="ad-slot ad-slot--leaderboard"><!-- AdSense Slot: article-bottom (responsive display) --></div>

      <div class="author-box">
        <img class="author-box__mark" src="../assets/img/logo.svg" width="44" height="44" alt="">
        <div>
          <h2>Seoul Beauty Note</h2>
          <p>An independent Seoul shopping desk. We check store details, prices and refund rules against official sources, and we tell you when something is an opinion rather than a fact. <a href="../about.html#standards">Read our editorial standards</a>.</p>
        </div>
      </div>

      <section class="related" aria-labelledby="related-title">
        <h2 id="related-title">Keep reading</h2>
        <div class="card-grid">
{related_cards}
        </div>
      </section>
    </div>

    <aside class="sidebar" aria-label="Guide sidebar">
      <nav class="toc" aria-label="In this guide">
        <h2>In this guide</h2>
        <ol>
{toc_items}
        </ol>
      </nav>

      <div class="ad-slot ad-slot--sidebar"><!-- AdSense Slot: article-sidebar (300x250) --></div>

      <div class="sidebar-card sidebar-card--accent">
        <h2>First trip to Seoul?</h2>
        <p>Start with the Olive Young guide. It covers the stores, the refund and the shelves worth your luggage space.</p>
        <a class="btn" href="olive-young-korea-shopping-guide.html">Read the guide</a>
      </div>

      <div class="sidebar-card">
        <h2>The short version</h2>
        <ul class="sidebar-list">
          <li><a href="korea-tax-refund-guide-tourists.html">Tax refund: 15,000 won minimum</a></li>
          <li><a href="daiso-korea-beauty-travel-finds.html">Daiso: nothing over 5,000 won</a></li>
          <li><a href="myeongdong-vs-seongsu-kbeauty-shopping.html">Myeongdong or Seongsu?</a></li>
        </ul>
      </div>
    </aside>
  </div>
</main>"""

    schemas = [
        article_schema(post),
        organization_schema(),
        breadcrumb_schema([("Home", "/"), (post["category"], "/posts/" + post["file"])]),
    ]
    faq = faq_schema(prose)
    if faq:
        schemas.append(faq)
    jsonld = page_jsonld(*schemas)
    head_values = dict(
        title=post["title"],
        description=post["desc"],
        canonical=canonical,
        og_type="article",
        og_title=post["title"],
        og_image=absolute(post["image"]),
        og_image_alt=post["image_alt"],
        jsonld=jsonld,
    )
    return render_shell("..", post["filter"], head_values, body)


def build_page(page: dict) -> str:
    canonical = absolute("/" + page["file"])
    body = read_src(page["body"])
    body = '<main id="main">\n' + body + "\n</main>"
    jsonld = page_jsonld(
        {"@type": "WebPage", "name": page["title"], "url": canonical,
         "description": page["desc"], "inLanguage": "en",
         "publisher": {"@id": SITE_URL + "/#organization"}},
        organization_schema(),
        breadcrumb_schema([("Home", "/"), (page["h1"], "/" + page["file"])]),
    )
    head_values = dict(
        title=page["title"],
        description=page["desc"],
        canonical=canonical,
        og_type="website",
        og_title=page["title"],
        og_image=absolute(OG_IMAGE),
        og_image_alt="Seoul Beauty Note",
        jsonld=jsonld,
    )
    return render_shell(".", page["nav"], head_values, body)


def build_404() -> str:
    body = read_src("404.body.html")
    body = '<main id="main">\n' + body + "\n</main>"
    head_values = dict(
        title="Page not found — Seoul Beauty Note",
        description="That page has moved or never existed.",
        canonical=SITE_URL + "/404.html",
        og_type="website",
        og_title="Page not found — Seoul Beauty Note",
        og_image=absolute(OG_IMAGE),
        og_image_alt="Seoul Beauty Note",
        jsonld="",
    )
    return render_shell(".", "", head_values, body, robots="noindex, follow")


def build_sitemap() -> str:
    urls = [("/", "1.0")]
    urls += [("/posts/" + p["file"], "0.9") for p in POSTS]
    urls += [(f"/{p['file']}", "0.5") for p in PAGES]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, priority in urls:
        lines += [
            "  <url>",
            f"    <loc>{absolute(path)}</loc>",
            f"    <lastmod>{UPDATED}</lastmod>",
            "    <changefreq>monthly</changefreq>",
            f"    <priority>{priority}</priority>",
            "  </url>",
        ]
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def build_robots() -> str:
    return f"""# Seoul Beauty Note
User-agent: *
Allow: /

# Ad crawlers
User-agent: Mediapartners-Google
Allow: /

Sitemap: {SITE_URL}/sitemap.xml
"""


def main() -> None:
    (ROOT / "index.html").write_text(build_home(), encoding="utf-8")
    for post in POSTS:
        (ROOT / "posts").mkdir(exist_ok=True)
        (ROOT / "posts" / post["file"]).write_text(build_post(post), encoding="utf-8")
    for page in PAGES:
        (ROOT / page["file"]).write_text(build_page(page), encoding="utf-8")
    (ROOT / "404.html").write_text(build_404(), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(build_sitemap(), encoding="utf-8")
    (ROOT / "robots.txt").write_text(build_robots(), encoding="utf-8")
    print("Built:", 1 + len(POSTS) + len(PAGES) + 1, "HTML pages, sitemap.xml, robots.txt")


if __name__ == "__main__":
    main()
