"""Database seed data: 12 beauty brands x 22 products (264 products total), demo users, reviews, and orders."""

from __future__ import annotations

import random
from werkzeug.security import generate_password_hash

from backend.database import get_connection

# Tuple format per product:
# (name, category, subcategory, shade_or_size, original_price, discount_percent, skin_type, concerns, ingredients)
BRAND_CATALOG: dict[str, dict] = {
    "Fenty Beauty": {
        "code": "FEN",
        "accent": "#9E3B52",
        "items": [
            ("Pro Filt'r Soft Matte Longwear Foundation", "Makeup", "Foundation", "32 ml • 240 Medium", 40.0, 15, "Oily, Combination", "Shine Control, Pore Blur", "Climate-Adaptive Polymer, Hyaluronic Acid"),
            ("Gloss Bomb Universal Lip Luminizer", "Makeup", "Lip Gloss", "9 ml • Fenty Glow", 22.0, 0, "All", "Plumping Shine, Hydration", "Shea Butter, Vitamin E"),
            ("Killawatt Freestyle Highlighter", "Makeup", "Highlighter", "7 g • Trophy Wife", 38.0, 10, "All", "Luminous Glow, Radiance", "Mica, Mineral Pearls, Jojoba Esters"),
            ("Cheeks Out Freestyle Cream Blush", "Makeup", "Blush", "3 g • Petal Poppin", 26.0, 0, "Dry, Combination", "Natural Flush, Dewy Finish", "Vitamin E, Candelilla Wax"),
            ("Eaze Drop Blurring Skin Tint", "Makeup", "Foundation", "32 ml • Shade 7", 36.0, 12, "All", "Sheer Coverage, Smoothing", "QuickBlur Complex, Sodium Hyaluronate"),
            ("Sun Stalk'r Instant Warmth Bronzer", "Makeup", "Bronzer", "6.2 g • Inda Sun", 35.0, 0, "All", "Sun-Kissed Glow, Matte Warmth", "Mango Seed Butter, Papaya Extract"),
            ("Stunna Lip Paint Longwear Fluid", "Makeup", "Lipstick", "4 ml • Uncensored", 28.0, 20, "All", "12-Hour Wear, Velvet Matte", "Soybean Oil, Soft-Focus Pigments"),
            ("Hella Thicc Volumizing Mascara", "Makeup", "Mascara", "10 ml • Cuz I'm Black", 20.0, 0, "Sensitive", "Volume, Lift, Curl", "Rice Bran Wax, Conditioning Panthenol"),
            ("Invisimatte Instant Setting Powder", "Makeup", "Powder", "8.5 g • Universal", 36.0, 10, "Oily, Combination", "Oil Control, Flashback-Free", "Chia Seed Extract, Silica"),
            ("We're Even Hydrating Longwear Concealer", "Makeup", "Concealer", "9 ml • 220W", 30.0, 0, "Dry, Sensitive", "Under-Eye Brightening, Crease-Proof", "Persian Silk Tree, Prickly Pear"),
            ("Fenty Icon Velvet Liquid Lipstick", "Makeup", "Lipstick", "5.5 g • The MVP", 29.0, 15, "All", "Plush Matte, Rich Pigment", "Rosehip Oil, Shea Esters"),
            ("Hydra Vizor Invisible Moisturizer SPF 30", "Skincare", "Sunscreen", "50 ml", 36.0, 0, "All", "Sun Protection, Hydration", "Kalahari Melon, Niacinamide, Hyaluronic Acid"),
            ("Fat Water Niacinamide Pore-Refining Toner", "Skincare", "Toner", "150 ml", 34.0, 10, "Oily, Acne-Prone", "Pore Minimizing, Brightening", "Niacinamide 5%, Barbados Cherry, Witch Hazel"),
            ("Total Cleans'r Remove-It-All Cleanser", "Skincare", "Cleanser", "145 ml", 28.0, 0, "All", "Makeup Removal, Purifying", "Barbados Cherry, Ginkgo Biloba, Green Tea"),
            ("Instant Reset Overnight Recovery Gel-Cream", "Skincare", "Moisturizer", "50 ml", 42.0, 15, "Dry, Combination", "Overnight Repair, Dark Spots", "Kalahari Melon Oil, Niacinamide, Baobab"),
            ("Butta Drop Whipped Oil Body Cream", "Hair & Body", "Body Cream", "200 ml", 44.0, 0, "Dry", "Deep Moisture, Satin Sheen", "7 Tropical Oils, Shea Butter, Glycerin"),
            ("Cherry Dub Superfine Daily Scrub", "Skincare", "Exfoliant", "100 ml", 32.0, 10, "Oily, Combination", "Smoothing, Texture Refinement", "Barbados Cherry Enzyme, BHA, Jojoba Beads"),
            ("Plush Puddin' Intensive Recovery Lip Mask", "Hair & Body", "Lip Mask", "15 g • Barbados Cherry", 23.0, 0, "Dry", "Lip Repair, Barrier Hydration", "Castor Oil, Pomegranate Sterols, Vitamin E"),
            ("Flash Nap Instant Revival Eye Gel-Cream", "Skincare", "Eye Cream", "15 ml", 34.0, 15, "All", "De-Puffing, Dark Circles", "Horse Chestnut, Hyaluronic Acid, Persian Silk"),
            ("Fenty Eau de Parfum", "Fragrance", "Eau de Parfum", "75 ml", 140.0, 10, "All", "Warm Floral Signature Scent", "Magnolia, Musk, Tangerine, Bulgarian Rose"),
            ("Pro Kiss'r Luscious Lip Balm", "Hair & Body", "Lip Balm", "12 ml • Hint Hint", 21.0, 0, "Dry, Sensitive", "Softening, Non-Sticky Gloss", "Shea Butter, Mango Butter"),
            ("Watch Ya Tone Niacinamide Dark Spot Serum", "Skincare", "Serum", "30 ml", 42.0, 20, "All", "Dark Spots, Even Tone", "5% Niacinamide, Vitamin C, Licorice Root"),
        ],
    },
    "Charlotte Tilbury": {
        "code": "CTB",
        "accent": "#8F2D46",
        "items": [
            ("Magic Cream Instant Turnaround Moisturizer", "Skincare", "Moisturizer", "50 ml", 100.0, 10, "Dry, Combination", "Plumping, Barrier Glow", "Bionymph Peptide, Hyaluronic Acid, Vitamins C & E"),
            ("Pillow Talk Matte Revolution Lipstick", "Makeup", "Lipstick", "3.5 g • Pillow Talk Original", 35.0, 0, "All", "Velvet Matte, Longwear", "Lipstick Tree Extract, Orchid Extract"),
            ("Hollywood Flawless Filter", "Makeup", "Highlighter", "30 ml • 3 Fair/Medium", 49.0, 12, "All", "Glass Skin Glow, Soft Focus", "Porcelain Flower Extract, Glossy Oil"),
            ("Airbrush Flawless Finish Setting Powder", "Makeup", "Powder", "8 g • 2 Medium", 48.0, 0, "Combination, Oily", "Blurred Pores, Silky Matte", "Rose Wax, Almond Oil"),
            ("Beautiful Skin Foundation", "Makeup", "Foundation", "30 ml • 5 Neutral", 49.0, 15, "Dry, Sensitive", "Hydrating Radiance, Medium Coverage", "Rose Complex, Hyaluronic Acid, Coconut Extract"),
            ("Beauty Light Wand Liquid Highlighter", "Makeup", "Highlighter", "12 ml • Spotlight", 42.0, 0, "All", "Dewy Cheekbones, Luminous Finish", "Lindera Extract, Silky Polymers"),
            ("Pillow Talk Lip Cheat Lip Liner", "Makeup", "Lipstick", "1.2 g • Pillow Talk", 25.0, 0, "All", "Precision Shaping, 6-Hour Wear", "Jojoba Oil, Beeswax"),
            ("Airbrush Flawless Setting Spray", "Makeup", "Setting Spray", "100 ml", 38.0, 10, "All", "16-Hour Lock, Pore Blur", "Aloe Vera, Japanese Green Tea, Aromatic Resin"),
            ("Luxury Eyeshadow Palette Pillow Talk", "Makeup", "Eyeshadow", "5.2 g • Quad", 55.0, 15, "All", "Buildable Shimmer, Everyday Glam", "Coated Pigments, Glossy Esters"),
            ("Pillow Talk Push Up Lashes Mascara", "Makeup", "Mascara", "10 ml • Super Black", 29.0, 0, "Sensitive", "24-Hour Lift, Separation", "Kerestore 2.0, Carnauba Wax"),
            ("Cheek to Chic Swish & Pop Blush", "Makeup", "Blush", "8 g • Ecstasy", 42.0, 10, "All", "Luminous Flush, Silky Blend", "Crushed Pearl Pigments, Light-Flex Tech"),
            ("Magic Serum Crystal Elixir", "Skincare", "Serum", "30 ml", 85.0, 15, "Dry, Combination", "Firming, Brightening, Hydration", "Replexium, Golden Vitamin C, Niacinamide"),
            ("Cryo-Recovery Eye Serum", "Skincare", "Eye Cream", "15 ml", 70.0, 0, "All", "De-Puffing, Cooling Lift", "Iceawake, Caffeine, Swiss Alpine Rose"),
            ("Magic Eye Rescue Cream", "Skincare", "Eye Cream", "15 ml", 65.0, 10, "Dry", "Fine Lines, Nourishing", "Winter Daphne Stem Cell, Retinol"),
            ("Goddess Skin Clay Mask", "Skincare", "Moisturizer", "75 ml", 55.0, 15, "Oily, Combination", "Pore Tightening, Radiance", "Spanish Clay, Sweet Almond Oil, Rosehip"),
            ("Magic Hydration Revival Cleanser", "Skincare", "Cleanser", "120 ml", 32.0, 0, "Sensitive, Dry", "Gentle Cleanse, Glow Prep", "Peptide Complex, Hyaluronic Acid"),
            ("Glow Toner Acid-Free Resurfacing Solution", "Skincare", "Toner", "150 ml", 55.0, 10, "Sensitive, Combination", "Pore Refining, Gentle Exfoliation", "Niacinamide, Prickly Pear Extract"),
            ("Filmstar Bronze & Glow Contour Duo", "Makeup", "Bronzer", "16 g • Fair/Medium", 68.0, 0, "All", "Sculpted Warmth, Highlight", "Pearl Pigments, Elastomer Powders"),
            ("Invisible UV Flawless Poreless Primer SPF 50", "Skincare", "Sunscreen", "30 ml", 55.0, 12, "All", "UV Defense, Makeup Grip", "Hyaluronic Acid, Citystem"),
            ("Collagen Superfusion Facial Oil", "Skincare", "Serum", "30 ml", 85.0, 0, "Dry", "Barrier Plump, Elasticity", "Collagen Matrix, Avocado Oil, Neroli"),
            ("Love Frequency Eau de Parfum", "Fragrance", "Eau de Parfum", "100 ml", 150.0, 10, "All", "Woody Floral Mood-Boosting Scent", "Pink Pepper, Saffron, Rose Ultimate, Cashmere Wood"),
            ("Charlotte's Magic Body Cream", "Hair & Body", "Body Cream", "200 ml", 65.0, 15, "Dry", "Firming, Silky Hydration", "Algaktiv Uplift, Caffeine, Hyaluronic Acid"),
        ],
    },
    "Rare Beauty": {
        "code": "RAR",
        "accent": "#B34B67",
        "items": [
            ("Soft Pinch Liquid Blush", "Makeup", "Blush", "7.5 ml • Joy", 23.0, 0, "All", "Weightless Pigment, 12-Hour Flush", "Lotus, Gardenia, White Water Lily"),
            ("Positive Light Liquid Luminizer", "Makeup", "Highlighter", "15 ml • Mesmerize", 25.0, 10, "All", "Second-Skin Glow, Silky Sheen", "Botanical Blend, Ultra-Fine Pearls"),
            ("Warm Wishes Effortless Bronzer Stick", "Makeup", "Bronzer", "7 g • Happy Sol", 26.0, 0, "Dry, Combination", "Creamy Warmth, Blendable", "Sunflower Seed Oil, Lotus Extract"),
            ("Liquid Touch Weightless Foundation", "Makeup", "Foundation", "30 ml • 210N", 30.0, 15, "Combination, Sensitive", "Breathable Medium Coverage", "Botanical Complex, Micro-Pigments"),
            ("Positive Light Tinted Moisturizer SPF 20", "Makeup", "Foundation", "30 ml • 24W", 32.0, 0, "Dry, Sensitive", "Hydrating Veil, Sun Protection", "Vitamin E, Botanical Extracts"),
            ("Lip Soufflé Matte Lip Cream", "Makeup", "Lipstick", "3.9 ml • Inspire", 20.0, 10, "All", "Whipped Cushion Matte", "Lotus, Gardenia, Vitamin E"),
            ("Soft Pinch Tinted Lip Oil", "Makeup", "Lip Gloss", "3 ml • Hope", 20.0, 0, "Dry, All", "Gel-to-Oil Stain, Hydration", "Jojoba Seed Oil, Sunflower Oil"),
            ("Kind Words Matte Lipstick", "Makeup", "Lipstick", "3.5 g • Worthy", 20.0, 15, "All", "Buttery Matte, Rich Color", "Shea Butter, Botanical Blend"),
            ("Perfect Strokes Universal Volumizing Mascara", "Makeup", "Mascara", "13.5 ml • Black", 20.0, 0, "Sensitive", "Fluttery Volume, All Lash Types", "Castor Oil, Conditioning Polymers"),
            ("Perfect Strokes Matte Liquid Liner", "Makeup", "Eyeshadow", "0.9 ml • Black", 21.0, 10, "All", "Waterproof Precision Wing", "Ultra-Black Carbon-Free Pigments"),
            ("Always an Optimist Illuminating Primer", "Makeup", "Primer", "28 ml", 28.0, 0, "Dry, Combination", "Smoothing Dew, Makeup Longevity", "Lotus Extract, Water-Based Cooling Gel"),
            ("Always an Optimist 4-in-1 Mist", "Makeup", "Setting Spray", "85 ml", 27.0, 12, "All", "Hydrating Refresh, Dewy Set", "Niacinamide, Sodium Hyaluronate"),
            ("Liquid Touch Brightening Concealer", "Makeup", "Concealer", "7.5 ml • 190W", 22.0, 0, "All", "Crease-Resistant Brightening", "Botanical Extracts, Light-Diffusing Spheres"),
            ("Brow Harmony Precision Pencil", "Makeup", "Brow", "0.2 g • Soft Brown", 19.0, 10, "All", "Hair-Like Strokes, Waterproof", "Vitamin E, Mineral Pigments"),
            ("Positive Light Silky Touch Highlighter", "Makeup", "Highlighter", "2.8 g • Exhilarate", 25.0, 0, "All", "Glass-Like Shimmer", "Micro-Shimmer Pearls"),
            ("Soft Pinch Luminous Powder Blush", "Makeup", "Blush", "2.8 g • Cheer", 26.0, 10, "All", "Airy Radiance, Seamless Glow", "Silky Mica, Botanical Blend"),
            ("Discovery Eyeshadow Palette", "Makeup", "Eyeshadow", "6.2 g • True to Myself", 29.0, 15, "All", "Crease-Resistant Everyday Shades", "Velvet Mineral Powders"),
            ("Find Comfort Hydrating Body Lotion", "Hair & Body", "Body Cream", "250 ml", 28.0, 0, "Dry, Sensitive", "24-Hour Moisture, Calming", "Niacinamide, Peach Flower, Ashwagandha"),
            ("Find Comfort Hydrating Hand Cream", "Hair & Body", "Body Cream", "53 ml", 18.0, 0, "Dry", "Fast-Absorbing Softness", "Niacinamide, Shea Butter"),
            ("Find Comfort Body & Hair Fragrance Mist", "Fragrance", "Body Mist", "100 ml", 28.0, 10, "All", "Uplifting Lemon & Cashmere Wood", "Biotin, Niacinamide, Botanical Notes"),
            ("Stay Vulnerable Melting Blush", "Makeup", "Blush", "5 g • Nearly Rose", 22.0, 15, "Dry, Sensitive", "Cream-to-Powder Satin", "Spherical Powders, Non-Greasy Oils"),
            ("Always an Optimist Soft Radiance Powder", "Makeup", "Powder", "9.5 g • Light", 25.0, 0, "Combination", "Natural Velvet Set", "Plant-Derived Squalane, Mineral Silica"),
        ],
    },
    "MAC Cosmetics": {
        "code": "MAC",
        "accent": "#2B2125",
        "items": [
            ("MACximal Silky Matte Lipstick", "Makeup", "Lipstick", "3.5 g • Ruby Woo", 25.0, 10, "All", "Iconic Full-Pigment Matte", "Coconut Oil, Organic Shea Butter, Cocoa Butter"),
            ("Studio Fix Fluid SPF 15 Foundation", "Makeup", "Foundation", "30 ml • NC25", 44.0, 15, "Oily, Combination", "24-Hour Matte Control", "Sugar Kelp Extract, Red Algae, Hyaluronic Acid"),
            ("Fix+ Stay Over Alcohol-Free Setting Spray", "Makeup", "Setting Spray", "100 ml", 34.0, 0, "All", "16-Hour Transfer-Proof Hold", "Antioxidant Complex, Glycerin"),
            ("Pro Longwear Paint Pot Eyeshadow", "Makeup", "Eyeshadow", "5 g • Painterly", 26.0, 10, "Oily, Combination", "24-Hour Crease-Proof Base", "Silicone Resins, Velvet Pigments"),
            ("Hyper Real Serumizer Skin Balancing Serum", "Skincare", "Serum", "30 ml", 62.0, 15, "All", "Barrier Support, Glass Skin Prep", "Japanese Peony Extract, Niacinamide, Ceramides"),
            ("Hyper Real Skincanvas Balm Cream", "Skincare", "Moisturizer", "50 ml", 54.0, 0, "Dry, Sensitive", "Deep Hydration, Smooth Canvas", "Mango Butter, Avocado Butter, Peony Extract"),
            ("Mineralize Skinfinish Natural Powder", "Makeup", "Powder", "10 g • Medium", 44.0, 10, "Dry, Combination", "Soft Satin Dimensional Set", "77-Mineral Complex, Vitamin E"),
            ("MACStack Mascara Mega Brush", "Makeup", "Mascara", "12 ml • Black Stack", 28.0, 0, "Sensitive", "Clump-Free Buildable Volume", "Precision Micro-Fibers"),
            ("Studio Radiance 24HR Luminous Lift Concealer", "Makeup", "Concealer", "11 ml • NC20", 30.0, 10, "Dry, All", "Brightening, 31 Skincare Actives", "Niacinamide, Vitamin C, Hyaluronic Acid"),
            ("Glow Play Cushiony Blush", "Makeup", "Blush", "7.3 g • So Natural", 33.0, 15, "All", "Bouncy Blendable Flush", "Jojoba Seed Oil, Vitamin E"),
            ("Lipglass Clear High-Shine Gloss", "Makeup", "Lip Gloss", "15 ml • Clear", 23.0, 0, "All", "Glass-Like Mirror Shine", "Jojoba Oil"),
            ("Squirt Plumping Gloss Stick", "Makeup", "Lip Gloss", "2.3 g • Heat Sensor", 24.0, 10, "All", "Tinted Cooling Shine", "Ginger Root Oil, Capsicum, Coconut Oil"),
            ("Lustreglass Sheer-Shine Lipstick", "Makeup", "Lipstick", "3 g • Syrup", 25.0, 0, "Dry, All", "Sheer Glossy Color, Moisture", "Raspberry Seed Oil, Jojoba, Olive Oil"),
            ("Studio Fix Powder Plus Foundation", "Makeup", "Powder", "15 g • NC30", 44.0, 15, "Oily, Combination", "12-Hour Matte One-Step Base", "Silica, Talc-Free Micro Powders"),
            ("Strobe Cream Hydratant Lumineux", "Skincare", "Primer", "50 ml • Pinklite", 40.0, 10, "Dry, Combination", "Instant Radiance Boost", "Green Tea, Vitamins, Iridescent Particles"),
            ("Prep + Prime Lip Primer", "Makeup", "Primer", "1.7 g", 23.0, 0, "Dry", "Smooths Lip Lines, Prevents Feathering", "Vitamin E, Conditioning Emollients"),
            ("Hyper Real Fresh Canvas Cleansing Oil", "Skincare", "Cleanser", "200 ml", 49.0, 12, "All", "Waterproof Makeup Melt", "Japanese Peony, Tsubaki, Sunflower Oils"),
            ("Connect In Colour Eye Shadow Palette x6", "Makeup", "Eyeshadow", "6.2 g • Rose Lens", 36.0, 15, "All", "One-Swipe High Pigment", "Silky Matte & Metallic Minerals"),
            ("Eye Brows Styler Micro Pencil", "Makeup", "Brow", "0.09 g • Lingering", 24.0, 0, "All", "Humidity-Proof Definition", "Carnauba Wax, Vitamin E"),
            ("Extra Dimension Skinfinish", "Makeup", "Highlighter", "9 g • Double-Gleam", 42.0, 10, "All", "Liquid-Powder Metallic Glow", "Prismatic Reflectors"),
            ("Skinfinish Sunstruck Matte Bronzer", "Makeup", "Bronzer", "8 g • Radiant Light Golden", 36.0, 0, "All", "12-Hour Natural Warmth", "Polyphenol-Rich Marshmallow Root"),
            ("Prep + Prime Fix+ Rose Mist", "Makeup", "Setting Spray", "100 ml", 34.0, 10, "Sensitive, Dry", "Soothing Hydration, Refresh", "Rosewater, Chamomile, Cucumber"),
        ],
    },
    "The Ordinary": {
        "code": "ORD",
        "accent": "#4F4A4C",
        "items": [
            ("Niacinamide 10% + Zinc 1% Oil Control Serum", "Skincare", "Serum", "30 ml", 6.0, 0, "Oily, Acne-Prone", "Blemishes, Pores, Excess Sebum", "Niacinamide 10%, Zinc PCA 1%"),
            ("Hyaluronic Acid 2% + B5 Hydrating Serum", "Skincare", "Serum", "30 ml", 9.9, 10, "Dry, All", "Multi-Depth Hydration, Plumping", "5 Forms of Hyaluronic Acid, Pro-Vitamin B5, Ceramides"),
            ("Glycolic Acid 7% Exfoliating Toner", "Skincare", "Toner", "240 ml", 13.0, 0, "Combination, Oily", "Texture, Radiance, Even Tone", "7% Glycolic Acid, Tasmanian Pepperberry, Aloe"),
            ("AHA 30% + BHA 2% Peeling Solution", "Skincare", "Exfoliant", "30 ml", 9.5, 0, "Oily, Combination", "Congestion, Dullness, Pore Clarity", "Glycolic, Lactic, Salicylic Acid 2%"),
            ("Salicylic Acid 2% Solution", "Skincare", "Serum", "30 ml", 6.7, 0, "Acne-Prone, Oily", "Blemishes, Blackheads", "2% Salicylic Acid, Witch Hazel"),
            ("Azelaic Acid Suspension 10%", "Skincare", "Moisturizer", "30 ml", 12.2, 10, "Sensitive, Acne-Prone", "Redness, Uneven Tone, Blemishes", "10% Azelaic Acid"),
            ("Caffeine Solution 5% + EGCG Eye Serum", "Skincare", "Eye Cream", "30 ml", 9.2, 0, "All", "Under-Eye Puffiness, Dark Circles", "5% Caffeine, Green Tea EGCG"),
            ("Natural Moisturizing Factors + HA", "Skincare", "Moisturizer", "100 ml", 14.0, 10, "Dry, Sensitive", "Barrier Protection, Non-Greasy Hydration", "Amino Acids, Ceramides, Hyaluronic Acid"),
            ("Natural Moisturizing Factors + PhytoCeramides", "Skincare", "Moisturizer", "100 ml", 22.5, 0, "Dry", "Rich Lipid Replenishment", "Plant Ceramides, Shea Butter, Fatty Acids"),
            ("Squalane Cleanser Makeup Remover", "Skincare", "Cleanser", "150 ml", 21.0, 10, "Dry, Sensitive", "Gentle Emulsifying Cleanse", "Plant-Derived Squalane, Lipophilic Esters"),
            ("Glucoside Foaming Cleanser", "Skincare", "Cleanser", "150 ml", 12.5, 0, "Sensitive, Combination", "Mild Gel-to-Foam Cleanse", "Decyl Glucoside, Coco-Glucoside"),
            ("Retinol 0.5% in Squalane", "Skincare", "Serum", "30 ml", 8.8, 0, "Combination, Dry", "Fine Lines, Photo-Aging, Texture", "0.5% Pure Retinol, Squalane"),
            ("Multi-Peptide + Copper Peptides 1% Serum", "Skincare", "Serum", "30 ml", 32.0, 15, "All", "Anti-Aging, Elasticity, Firmness", "Copper Tripeptide-1, Matrixyl 3000, Argireline"),
            ("Soothing & Barrier Support Serum", "Skincare", "Serum", "30 ml", 17.0, 10, "Sensitive, Dry", "Redness Relief, Barrier Repair", "Vitamin B12, Bisabolol, Centella Asiatica, Ceramides"),
            ("Ascorbyl Glucoside Solution 12%", "Skincare", "Serum", "30 ml", 14.8, 0, "All", "Brightening, Antioxidant Glow", "12% Water-Soluble Vitamin C Derivative"),
            ("Alpha Arbutin 2% + HA", "Skincare", "Serum", "30 ml", 11.5, 10, "All", "Hyperpigmentation, Dark Spots", "2% Alpha Arbutin, Hyaluronic Acid"),
            ("100% Organic Cold-Pressed Rose Hip Seed Oil", "Skincare", "Serum", "30 ml", 10.9, 0, "Dry, Sensitive", "Tone, Supple Nourishment", "100% Rosa Canina Seed Oil"),
            ("Multi-Peptide Lash and Brow Serum", "Hair & Body", "Brow", "5 ml", 14.5, 10, "All", "Thicker, Fuller Lashes & Brows", "4 Peptide Complexes, Caffeine, Red Clover"),
            ("Multi-Peptide Serum for Hair Density", "Hair & Body", "Hair Oil", "60 ml", 22.8, 15, "All", "Scalp Health, Hair Fullness", "REDENSYL, Procapil, Baicapil, Caffeine"),
            ("Squalane + Amino Acids Lip Balm", "Hair & Body", "Lip Balm", "15 ml", 9.5, 0, "Dry", "Softening Moisture", "Squalane, Essential Amino Acids"),
            ("UV Filters SPF 45 Serum", "Skincare", "Sunscreen", "60 ml", 19.0, 10, "All", "Lightweight Daily UVA/UVB", "Broad-Spectrum UV Filters, Phospholipids"),
            ("Natural Moisturizing Factors + Inulin Body Lotion", "Hair & Body", "Body Cream", "240 ml", 15.0, 0, "Dry, Sensitive", "Daily Microbiome Hydration", "Inulin Prebiotic, Urea, Squalane"),
        ],
    },
    "Glossier": {
        "code": "GLO",
        "accent": "#D47A8F",
        "items": [
            ("Cloud Paint Seamless Cheek Color", "Makeup", "Blush", "10 ml • Puff", 22.0, 0, "All", "Pillow-Soft Pinch of Color", "Soluble Collagen, Smooth-Gel Pigments"),
            ("Boy Brow Grooming Pomade", "Makeup", "Brow", "3.8 g • Brown", 20.0, 10, "All", "Fluffy Hold, Thickening", "Beeswax, Oleic Acid, Lecithin"),
            ("Balm Dotcom Universal Lip Salve", "Hair & Body", "Lip Balm", "15 ml • Rose", 16.0, 0, "Dry, Sensitive", "Nourishing Cushion Balm", "Castor Oil, Lanolin, Beeswax, Cupuaçu"),
            ("Futuredew Oil-Serum Hybrid", "Skincare", "Highlighter", "30 ml", 30.0, 12, "Dry, Combination", "12-Hour Gleam, Skincare Dew", "Jojoba, Grape Seed, Rosehip, Squalane"),
            ("Stretch Fluid Foundation", "Makeup", "Foundation", "30 ml • Light 4", 34.0, 10, "Dry, Sensitive", "Skin-First Flexible Coverage", "Plant Squalane, Wild Rose Berry"),
            ("Stretch Balm Concealer", "Makeup", "Concealer", "4.8 g • Light 3", 22.0, 0, "Dry, Sensitive", "Dewy Crease-Free Conceal", "Avocado Oil, Jojoba Oil, Cocoa Butter"),
            ("Lash Slick Lift & Lengthening Mascara", "Makeup", "Mascara", "8.5 g • Black", 20.0, 0, "Sensitive", "Natural Extensions Look", "Japanese Fiber Tech, Biotin, Panthenol"),
            ("Ultralip High Shine Lipstick", "Makeup", "Lipstick", "3 g • Villa", 22.0, 10, "Dry, All", "Balm + Gloss + Tint", "4 Molecular Hyaluronic Acids, Meadowfoam Oil"),
            ("Generation G Sheer Matte Lipstick", "Makeup", "Lipstick", "3 g • Cake", 20.0, 0, "All", "Blotted Diffused Lip", "Blue Agave, Safflower Oil"),
            ("Milky Jelly Cleanser Conditioning Wash", "Skincare", "Cleanser", "177 ml", 22.0, 10, "Sensitive, Dry", "pH-Balanced Non-Stripping", "Rosewater, Pro-Vitamin B5, Poloxamer"),
            ("Priming Moisturizer Rich", "Skincare", "Moisturizer", "50 ml", 35.0, 15, "Dry", "Buttery Barrier Cream", "Ceramides, Shea Butter, Murumuru Butter"),
            ("After Baume Moisture Barrier Recovery Cream", "Skincare", "Moisturizer", "50 ml", 28.0, 0, "Very Dry, Sensitive", "Overnight Cocoon Moisture", "Cupuaçu Butter, Green Algae, Linoleic Acid"),
            ("Super Bounce Hyaluronic Acid + B5 Serum", "Skincare", "Serum", "30 ml", 30.0, 10, "Dry, Combination", "Soft Suppleness, Hydration", "2% Hyaluronic Acid, Pro-Vitamin B5"),
            ("Super Pure Niacinamide + Zinc Serum", "Skincare", "Serum", "30 ml", 30.0, 15, "Oily, Acne-Prone", "Clarity, Calming Pores", "5% Niacinamide, Zinc PCA"),
            ("Super Glow Vitamin C + Magnesium Serum", "Skincare", "Serum", "30 ml", 30.0, 0, "All", "Morning Brightening, Tone", "5% MAP Vitamin C, Magnesium PCA"),
            ("Solution Exfoliating Skin Perfector", "Skincare", "Toner", "130 ml", 26.0, 10, "Oily, Combination", "Smooth Texture, Clear Pores", "10% AHA/BHA/PHA Blend, Niacinamide"),
            ("Invisible Shield Daily Sunscreen SPF 50", "Skincare", "Sunscreen", "50 ml", 32.0, 0, "All", "Zero White Cast Water-Gel", "Avobenzone, Vitamin E, Sweet Almond"),
            ("Glossier You Eau de Parfum", "Fragrance", "Eau de Parfum", "50 ml", 78.0, 10, "All", "Skin-Enhancer Musk & Iris", "Pink Pepper, Iris Root, Ambrox, Ambrette"),
            ("Glossier You Doux Eau de Parfum", "Fragrance", "Eau de Parfum", "50 ml", 78.0, 0, "All", "Soft Woody Violet Scent", "Sweet Violet, Palo Santo, Frankincense"),
            ("Body Hero Daily Oil Wash", "Hair & Body", "Body Cream", "250 ml", 22.0, 10, "Dry, Sensitive", "Silk-Lather Cleansing Oil", "7 Conditioning Plant Oils, Orange Blossom"),
            ("Wowder Weightless Finishing Powder", "Makeup", "Powder", "7.2 g • G11-G12", 24.0, 0, "Combination, Oily", "Shine Blur without Chalkiness", "Kaolin Clay, Vitamin E"),
            ("Monochromes Essential Eyeshadow Trio", "Makeup", "Eyeshadow", "4.5 g • Almond", 24.0, 15, "All", "Matte, Satin & Metallic Trio", "Clean Talc-Free Mineral Powders"),
        ],
    },
    "La Roche-Posay": {
        "code": "LRP",
        "accent": "#2E6F9E",
        "items": [
            ("Anthelios Melt-In Milk Sunscreen SPF 60", "Skincare", "Sunscreen", "150 ml", 37.0, 10, "Sensitive, All", "Broad-Spectrum UV, Cell-Ox Shield", "Avobenzone, Homosalate, Senna Alata"),
            ("Anthelios UVmune 400 Invisible Fluid SPF 50+", "Skincare", "Sunscreen", "50 ml", 34.0, 0, "Sensitive, Oily", "Ultra-Long UVA Protection", "Mexoryl 400, Thermal Spring Water"),
            ("Cicaplast Balm B5 Soothing Repair Balm", "Skincare", "Moisturizer", "100 ml", 19.0, 0, "Dry, Sensitive", "Irritated Skin, Barrier Repair", "5% Panthenol, Madecassoside, Shea Butter"),
            ("Toleriane Double Repair Face Moisturizer", "Skincare", "Moisturizer", "100 ml", 24.0, 10, "Sensitive, Combination", "48-Hour Barrier Restore", "Ceramide-3, Niacinamide, Prebiotic Thermal Water"),
            ("Toleriane Hydrating Gentle Cleanser", "Skincare", "Cleanser", "400 ml", 19.0, 0, "Dry, Sensitive", "Soap-Free Daily Cleanse", "Ceramide-3, Niacinamide, Glycerin"),
            ("Effaclar Medicated Gel Cleanser", "Skincare", "Cleanser", "200 ml", 18.0, 10, "Acne-Prone, Oily", "Unclogs Pores, Acne Control", "2% Salicylic Acid, Lipo-Hydroxy Acid"),
            ("Effaclar Duo (+) Dual Action Acne Treatment", "Skincare", "Moisturizer", "40 ml", 36.0, 15, "Acne-Prone, Oily", "Blemishes, Post-Acne Marks", "Benzoyl Peroxide 5.5%, LHA"),
            ("Hyalu B5 Pure Hyaluronic Acid Serum", "Skincare", "Serum", "30 ml", 40.0, 10, "Dry, Sensitive", "Plumping, Fine Lines", "Dual Hyaluronic Acid, Vitamin B5, Madecassoside"),
            ("Pure Vitamin C10 Anti-Wrinkle Serum", "Skincare", "Serum", "30 ml", 45.0, 15, "Sensitive, All", "Radiance, Tone, Wrinkles", "10% Pure Vitamin C, Salicylic Acid, Neurosensine"),
            ("Mela B3 Dark Spot Serum with Melasyl", "Skincare", "Serum", "30 ml", 45.0, 10, "All", "Stubborn Dark Spots, Melasma", "Melasyl, 10% Niacinamide"),
            ("Retinol B3 Anti-Aging Serum", "Skincare", "Serum", "30 ml", 45.0, 0, "Sensitive, Combination", "Deep Wrinkles, Photo-Damage", "Pure + Gradual Retinol, Vitamin B3"),
            ("Niacinamide 10 Pure Serum", "Skincare", "Serum", "30 ml", 40.0, 12, "All", "Discoloration, Barrier Glow", "10% Niacinamide, Phe-Resorcinol, HA"),
            ("Effaclar Clarifying Solution Acne Toner", "Skincare", "Toner", "200 ml", 17.0, 0, "Oily, Acne-Prone", "Pore Refining, Exfoliation", "0.5% Salicylic Acid, 2% Glycolic Acid"),
            ("Lipikar AP+M Triple Repair Body Cream", "Hair & Body", "Body Cream", "400 ml", 21.0, 10, "Dry, Eczema-Prone", "48-Hour Soothing Moisture", "20% Shea Butter, Niacinamide, Aqua Posae"),
            ("Lipikar Wash AP+ Gentle Foaming Oil", "Hair & Body", "Cleanser", "400 ml", 20.0, 0, "Dry, Sensitive", "Body & Face Soothing Wash", "Shea Butter, Niacinamide, Glycerin"),
            ("Toleriane Dermallergo Eye Cream", "Skincare", "Eye Cream", "20 ml", 32.0, 10, "Sensitive", "Allergy-Prone Eye Soothing", "Sphingobioma, Neurosensine, Niacinamide"),
            ("Pigmentclar Eyes Anti-Dark Circle Cream", "Skincare", "Eye Cream", "15 ml", 44.0, 15, "All", "Blue & Brown Dark Circles", "Phe-Resorcinol, Caffeine, Niacinamide"),
            ("Serozinc Zinc Sulfate Mist", "Skincare", "Toner", "150 ml", 16.0, 0, "Oily, Sensitive", "Mattifying, Razor Burn Relief", "Zinc Sulfate, Purified Thermal Water"),
            ("Anthelios Mineral Tinted Sunscreen SPF 50", "Skincare", "Sunscreen", "50 ml", 38.0, 10, "Sensitive, All", "100% Mineral Sheer Tint", "Titanium Dioxide, Iron Oxides, Antioxidants"),
            ("Cicaplast Lip Barrier Repair Balm", "Hair & Body", "Lip Balm", "7.5 ml", 11.0, 0, "Dry, Sensitive", "Chapped Lip Relief", "5% Panthenol, MP-Lipids, Shea Butter"),
            ("Effaclar Adapalene Gel 0.1%", "Skincare", "Exfoliant", "45 g", 36.0, 10, "Acne-Prone", "Retinoid Acne Clearing", "0.1% Adapalene"),
            ("Thermal Spring Water Soothing Mist", "Skincare", "Toner", "300 ml", 19.0, 0, "Sensitive, All", "Calming Mineral Antioxidant", "Selenium-Rich La Roche-Posay Thermal Water"),
        ],
    },
    "NARS": {
        "code": "NRS",
        "accent": "#9E2A3B",
        "items": [
            ("Radiant Creamy Concealer", "Makeup", "Concealer", "6 ml • Custard", 32.0, 0, "All", "16-Hour Crease-Resistant Glow", "Magnolia Bark, Grape Seed, Vitamin E"),
            ("Blush Iconic Powder Blush", "Makeup", "Blush", "4.8 g • Orgasm", 34.0, 10, "All", "Buildable Peachy-Pink Sheen", "Micronized Mineral Pigments"),
            ("Light Reflecting Advanced Skincare Foundation", "Makeup", "Foundation", "30 ml • Punjab", 52.0, 15, "Sensitive, Combination", "70% Skincare Photo-Ready Finish", "Biomimetic Oat, Japanese Lilyturf, Cacao Peptides"),
            ("Natural Radiant Longwear Foundation", "Makeup", "Foundation", "30 ml • Fiji", 52.0, 0, "Combination, Oily", "16-Hour Fade-Resistant Base", "Raspberry, Apple, Watermelon Extracts"),
            ("Soft Matte Complete Concealer", "Makeup", "Concealer", "6.2 g • Vanilla", 32.0, 10, "Oily, Acne-Prone", "High-Coverage Blurred Matte", "Collagen-Boosting Peptides, HA, Vitamins A/C/E"),
            ("Afterglow Liquid Blush", "Makeup", "Blush", "7 ml • Dolce Vita", 32.0, 0, "Dry, Combination", "8-Hour Dewy Skincare Flush", "Sodium Hyaluronate, Vegan Collagen"),
            ("Afterglow Sensual Shine Lipstick", "Makeup", "Lipstick", "1.5 g • Orgasm", 32.0, 10, "Dry, All", "8-Hour Glossy Color", "Mango Butter, Shea Butter"),
            ("Explicit Lipstick Satin Finish", "Makeup", "Lipstick", "3.8 g • Unauthorized", 40.0, 0, "All", "Dimensional Satin Couture", "Rosehip Seed Oil, Hyaluronic Acid"),
            ("Powermatte Lip Pigment", "Makeup", "Lipstick", "5.5 ml • American Woman", 30.0, 15, "All", "Zero-Gravity Smudge-Proof Matte", "Fluid Pigment Complex"),
            ("Laguna Bronzing Powder", "Makeup", "Bronzer", "8 g • Laguna 02", 40.0, 10, "All", "Talc-Free Warm Sun Glow", "Silky Translucent Microspheres"),
            ("Light Reflecting Setting Powder Pressed", "Makeup", "Powder", "10 g • Crystal", 40.0, 0, "All", "No-Flashback Photochromic Blur", "Glycerin, Vitamin E, Sea Water"),
            ("Climax Extreme Mascara", "Makeup", "Mascara", "7 g • Explicit Black", 26.0, 10, "All", "One-Coat Latex-Black Volume", "Loaded Pigment Complex"),
            ("Smudge Proof Eyeshadow Base", "Makeup", "Primer", "8 g • Original", 28.0, 0, "Oily", "24-Hour Shadow Lock", "Deep Sea Extract, Rice Extract"),
            ("Quad Eyeshadow Palette", "Makeup", "Eyeshadow", "4.8 g • Taj Mahal", 52.0, 15, "All", "Liquid-Binding Rich Pigment", "Mica, Silky Emollients"),
            ("Pure Radiant Tinted Moisturizer SPF 30", "Makeup", "Foundation", "50 ml • Alaska", 46.0, 10, "Dry, Sensitive", "Oil-Free Luminous Veil", "Kopara, Vitamin C, Sea Water"),
            ("Powermatte High-Intensity Lip Pencil", "Makeup", "Lipstick", "2.4 g • Cruella", 30.0, 0, "All", "12-Hour Matte Precision", "Power Pigment Complex"),
            ("Soft Matte Tinted Lip Balm", "Hair & Body", "Lip Balm", "3 g • Touch Me", 28.0, 10, "Dry", "Blurred Soft-Focus Moisture", "Shea Butter, Hyaluronic Acid"),
            ("Radiant Creamy Color Corrector", "Makeup", "Concealer", "6 ml • Light", 32.0, 0, "All", "Neutralizes Blue/Purple Tone", "Red-Toned Neutralizing Pigments, HA"),
            ("Light Reflecting Hydrating Primer", "Makeup", "Primer", "30 ml", 40.0, 12, "Dry, Combination", "Cooling Radiance Grip", "93% Skincare Ingredients, HA"),
            ("Brow Perfector Precision Pencil", "Makeup", "Brow", "0.1 g • Kalamata", 26.0, 0, "All", "Velvety Natural Definition", "Candelilla Wax, Vitamin E"),
            ("Afterglow Lip Balm", "Hair & Body", "Lip Balm", "3 g • Clean Cut", 28.0, 10, "Dry", "Sheer Hydrating Sheen", "Monoï Hydrating Complex, Antioxidants"),
            ("NARSskin Light Reflecting Firming Serum", "Skincare", "Serum", "30 ml", 76.0, 15, "All", "Plumpness, Luminosity", "Peptides, Golden Sphere Encapsulated Baobab"),
        ],
    },
    "Dior Beauty": {
        "code": "DIO",
        "accent": "#7A3B52",
        "items": [
            ("Dior Addict Lip Glow Oil", "Makeup", "Lip Gloss", "6 ml • 001 Pink", 40.0, 0, "Dry, All", "Nourishing Mirror Shine", "Cherry Oil"),
            ("Dior Addict Lip Maximizer Plumping Gloss", "Makeup", "Lip Gloss", "6 ml • 009 Intense Rosewood", 40.0, 10, "All", "24-Hour Hydration, Instant Volume", "Cherry Oil, Hyaluronic Acid"),
            ("Backstage Rosy Glow Blush", "Makeup", "Blush", "4.4 g • 001 Pink", 40.0, 0, "All", "pH-Adaptive Custom Flush", "Color Reviver Technology"),
            ("Forever Skin Glow 24H Foundation", "Makeup", "Foundation", "30 ml • 2N Neutral", 57.0, 10, "Dry, Combination", "86% Floral Skincare Base", "Iris, Wild Pansy, Rose, Nasturtium Extracts"),
            ("Forever Skin Correct Full-Coverage Concealer", "Makeup", "Concealer", "11 ml • 2N", 40.0, 0, "All", "24-Hour Transfer-Proof Hydration", "Wild Pansy, Yarrow, Iris Extracts"),
            ("Rouge Dior Velvet Couture Lipstick", "Makeup", "Lipstick", "3.5 g • 999 Velvet", 49.0, 10, "All", "Longwear Floral Lip Care", "Red Peony, Pomegranate Flower, Shea Butter"),
            ("Backstage Glow Face Palette", "Makeup", "Highlighter", "10 g • 001 Universal", 48.0, 0, "All", "Multi-Use Pro Luminizer", "Ultra-Fine Shimmer Pigments"),
            ("Diorshow Iconic Overcurl Mascara", "Makeup", "Mascara", "6 g • 090 Black", 33.0, 10, "Sensitive", "24-Hour Curl & Lash Care", "Cornflower Floral Water"),
            ("Miss Dior Blooming Bouquet Eau de Toilette", "Fragrance", "Eau de Parfum", "100 ml", 145.0, 10, "All", "Fresh Tender Peony & Rose", "Calabrian Bergamot, Damascus Rose, White Musk"),
            ("J'adore Eau de Parfum", "Fragrance", "Eau de Parfum", "100 ml", 172.0, 12, "All", "Iconic Luminous Floral Bouquet", "Ylang-Ylang, Damascus Rose, Jasmine Sambac"),
            ("Sauvage Eau de Parfum", "Fragrance", "Eau de Parfum", "100 ml", 155.0, 0, "All", "Fresh Spicy Woody Signature", "Reggio Bergamot, Sichuan Pepper, Ambroxan"),
            ("Capture Totale Le Sérum Anti-Aging", "Skincare", "Serum", "50 ml", 175.0, 15, "Dry, Combination", "Firmness, Radiance, Wrinkles", "Fermented Longoza, Tuscan Iris, HA"),
            ("Capture Totale Hyalushot Wrinkle Corrector", "Skincare", "Eye Cream", "15 ml", 95.0, 10, "All", "Targeted Expression Lines", "Duo Hyaluronic Acid, Longoza"),
            ("Dior Prestige La Crème Texture Essentielle", "Skincare", "Moisturizer", "50 ml", 420.0, 10, "Dry", "Intensive Revitalizing Barrier", "Rosapeptide, Rose de Granville"),
            ("Dior Addict Lip Glow Balm", "Hair & Body", "Lip Balm", "3.2 g • 004 Coral", 40.0, 0, "Dry, All", "97% Natural-Origin Tinted Balm", "Cherry Oil, Shea Butter, Sunflower Wax"),
            ("Forever Velvet Veil Matte Primer", "Makeup", "Primer", "30 ml", 54.0, 10, "Oily, Combination", "24-Hour Pore Blur", "Iris, Pansy, Rose Extracts"),
            ("Diorshow 5 Couleurs Eyeshadow Palette", "Makeup", "Eyeshadow", "7 g • 669 Soft Cashmere", 68.0, 15, "All", "Creamy Couture Pigments", "Cornflower Extract, Pine Oil"),
            ("Forever Natural Bronze Powder", "Makeup", "Bronzer", "9 g • 04 Tan Bronze", 52.0, 0, "All", "95% Mineral-Origin Sun Glow", "Wild Pansy Extract"),
            ("La Mousse OFF/ON Foaming Cleanser", "Skincare", "Cleanser", "150 ml", 49.0, 10, "All", "Anti-Pollution Purifying Foam", "Purifying Water Lily, Cornflower Water"),
            ("Dior Solar The Protective Creme SPF 50", "Skincare", "Sunscreen", "50 ml", 47.0, 0, "All", "Satin UV Defense & Tan Glow", "Monoï de Tahiti, Tan Beautifier Complex"),
            ("Miss Dior Comforting Body Milk", "Hair & Body", "Body Cream", "175 ml", 68.0, 10, "Dry", "Velvety Rose-Scented Hydration", "Centifolia Rose Wax"),
            ("Dior Backstage Face & Body Foundation", "Makeup", "Foundation", "50 ml • 2W Warm", 45.0, 0, "Combination, Oily", "Waterproof Second-Skin Finish", "Hyaluronic Acid, Squalane"),
        ],
    },
    "CeraVe": {
        "code": "CRV",
        "accent": "#1E5F8A",
        "items": [
            ("Hydrating Facial Cleanser", "Skincare", "Cleanser", "473 ml", 17.99, 10, "Dry, Sensitive", "Non-Foaming Moisture Cleanse", "3 Essential Ceramides, Hyaluronic Acid"),
            ("Foaming Facial Cleanser", "Skincare", "Cleanser", "473 ml", 17.99, 0, "Oily, Combination", "Removes Excess Oil without Tightness", "Ceramides 1/3/6-II, Niacinamide, HA"),
            ("SA Smoothing Cleanser", "Skincare", "Cleanser", "237 ml", 16.49, 10, "Acne-Prone, Rough Skin", "Gentle BHA Texture Smoothing", "Salicylic Acid, Ceramides, Vitamin D"),
            ("Moisturizing Cream Tub", "Skincare", "Moisturizer", "454 g", 19.99, 15, "Very Dry, Sensitive", "24-Hour MVE Barrier Restoration", "3 Essential Ceramides, Hyaluronic Acid"),
            ("PM Facial Moisturizing Lotion", "Skincare", "Moisturizer", "89 ml", 16.99, 0, "All", "Oil-Free Calming Night Lotion", "Niacinamide, Ceramides, Hyaluronic Acid"),
            ("AM Facial Moisturizing Lotion SPF 30", "Skincare", "Sunscreen", "89 ml", 17.99, 10, "All", "Daily Moisture + Broad Spectrum SPF", "Ceramides, Niacinamide, Zinc Oxide"),
            ("Hydrating Hyaluronic Acid Serum", "Skincare", "Serum", "30 ml", 21.99, 10, "Dry, Sensitive", "24-Hour Plumping Moisture", "Hyaluronic Acid, Vitamin B5, 3 Ceramides"),
            ("Skin Renewing Vitamin C Serum", "Skincare", "Serum", "30 ml", 28.99, 15, "All", "Brightening, Fine Lines", "10% Pure L-Ascorbic Acid, Ceramides, HA"),
            ("Resurfacing Retinol Serum", "Skincare", "Serum", "30 ml", 21.99, 10, "Acne-Prone, Combination", "Post-Acne Marks, Pore Refinement", "Encapsulated Retinol, Licorice Root, Niacinamide"),
            ("Skin Renewing Retinol Serum", "Skincare", "Serum", "30 ml", 23.99, 0, "Dry, Combination", "Fine Lines, Firmness", "Encapsulated Retinol, Ceramides, Hyaluronic Acid"),
            ("Eye Repair Cream", "Skincare", "Eye Cream", "14.2 g", 17.99, 10, "Sensitive, All", "Dark Circles, Puffiness", "Marine & Botanical Complex, Ceramides, Niacinamide"),
            ("Healing Ointment Skin Protectant", "Skincare", "Moisturizer", "144 g", 18.49, 0, "Very Dry, Chapped", "Seals Cracked & Compromised Skin", "Petrolatum 46.5%, Ceramides, Hyaluronic Acid"),
            ("Acne Control Cleanser 2% Salicylic Acid", "Skincare", "Cleanser", "237 ml", 17.99, 10, "Acne-Prone, Oily", "Blackhead & Breakout Clearing", "2% Salicylic Acid, Hectorite Clay, Niacinamide"),
            ("Acne Control Gel BHA & AHA", "Skincare", "Exfoliant", "40 ml", 21.99, 15, "Acne-Prone", "Clears Blemishes, Prevents Breakouts", "2% Salicylic Acid, Glycolic & Lactic Acids"),
            ("Daily Moisturizing Lotion", "Hair & Body", "Body Cream", "355 ml", 15.99, 0, "Dry, Sensitive", "Lightweight Face & Body Moisture", "3 Essential Ceramides, Hyaluronic Acid"),
            ("SA Lotion for Rough & Bumpy Skin", "Hair & Body", "Body Cream", "237 ml", 20.99, 10, "Rough, Keratosis Pilaris", "Exfoliates & Softens Texture", "Salicylic Acid, Lactic Acid, Ceramides"),
            ("Hydrating Mineral Sunscreen SPF 50 Face", "Skincare", "Sunscreen", "75 ml", 16.99, 0, "Sensitive", "100% Mineral Reef-Friendly UV Shield", "Zinc Oxide, Titanium Dioxide, Niacinamide"),
            ("Hydrating Cream-to-Foam Cleanser", "Skincare", "Cleanser", "355 ml", 17.99, 10, "Combination, Dry", "Removes Longwear Makeup & Oil", "Amino Acids, Ceramides, Hyaluronic Acid"),
            ("Skin Renewing Night Cream", "Skincare", "Moisturizer", "48 g", 21.99, 0, "Dry, Mature", "Peptide Overnight Renewal", "Biomimetic Peptides, Hyaluronic Acid, Shea Butter"),
            ("Hydrating Toner with Niacinamide", "Skincare", "Toner", "200 ml", 14.99, 10, "Sensitive, Dry", "Alcohol-Free Soothing Prep", "3 Ceramides, Hyaluronic Acid, Niacinamide"),
            ("Oil Control Moisturizing Gel-Cream", "Skincare", "Moisturizer", "52 ml", 18.99, 0, "Oily, Combination", "Matte All-Day Hydration", "Oil-Absorbing Silica, Niacinamide, Ceramides"),
            ("Diabetic Dry Skin Relief Hand & Body Cream", "Hair & Body", "Body Cream", "237 ml", 16.49, 10, "Very Dry", "48-Hour Soothing Urea Cream", "Urea, Bilberry, 3 Ceramides"),
        ],
    },
    "Sol de Janeiro": {
        "code": "SDJ",
        "accent": "#D4882A",
        "items": [
            ("Brazilian Bum Bum Cream", "Hair & Body", "Body Cream", "240 ml", 48.0, 10, "All", "Visibly Tightening Pistachio & Salted Caramel", "Guaraná Caffeine, Cupuaçu Butter, Açaí Oil"),
            ("Cheirosa 62 Perfume Mist", "Fragrance", "Body Mist", "240 ml", 38.0, 0, "All", "Pistachio, Salted Caramel & Vanilla", "Brazilian Botanical Scent Notes"),
            ("Cheirosa 68 Beija Flor Perfume Mist", "Fragrance", "Body Mist", "240 ml", 38.0, 10, "All", "Brazilian Jasmine & Pink Dragonfruit", "Fruity Floral Perfume Mist"),
            ("Cheirosa 40 Bom Dia Bright Mist", "Fragrance", "Body Mist", "240 ml", 38.0, 0, "All", "Black Amber Plum & Vanilla Woods", "Warm Sultry Floral Mist"),
            ("Cheirosa 71 Caramelized Vanilla Mist", "Fragrance", "Body Mist", "240 ml", 38.0, 15, "All", "Caramelized Vanilla & Macadamia", "Cozy Gourmand Body Mist"),
            ("Cheirosa 59 Delícia Drench Mist", "Fragrance", "Body Mist", "240 ml", 38.0, 0, "All", "Velvet Plum & Sugared Violet", "Mood-Lifting Woody Gourmand"),
            ("Beija Flor Elasti-Cream", "Hair & Body", "Body Cream", "240 ml", 48.0, 10, "Dry, Mature", "Collagen-Boosting Elasticity", "Cacay Oil Bio-Retinol, Vegan Collagen"),
            ("Bom Dia Bright Clarifying Body Cream", "Hair & Body", "Body Cream", "240 ml", 48.0, 15, "Combination, Ingrown-Prone", "Resurfacing Vitamin C & Fruit AHAs", "Fruit AHAs, Vitamin C, Cupuaçu Butter"),
            ("Delícia Drench Body Butter", "Hair & Body", "Body Cream", "240 ml", 48.0, 0, "Very Dry", "24-Hour Microbiome Barrier Butter", "Bacuri Butter, Brazilian Hibiscus, Prebiotic"),
            ("Brazilian 4 Play Moisturizing Shower Cream-Gel", "Hair & Body", "Cleanser", "385 ml", 26.0, 10, "Dry, All", "Sulfate-Free Creamy Wash", "Cupuaçu Butter, Coconut Oil, Açaí"),
            ("Bom Dia Bright Clarifying Body Wash", "Hair & Body", "Cleanser", "385 ml", 26.0, 0, "Acne-Prone, Rough", "BHA & Fruit AHA Body Clarifier", "Salicylic Acid, Mango & Banana AHAs"),
            ("Brazilian Kiss Cupuaçu Lip Butter", "Hair & Body", "Lip Balm", "6.2 g", 18.0, 0, "Dry", "Nourishing Sweet Caramel Shine", "Cupuaçu Butter, Açaí Oil, Coconut Oil"),
            ("Bum Bum Body Scrub", "Hair & Body", "Exfoliant", "220 g", 42.0, 15, "All", "Ultra-Fine Sugar & Cupuaçu Buff", "Crushed Cupuaçu Seeds, Sugar Crystals, Guaraná"),
            ("Rio Deo Aluminum-Free Deodorant", "Hair & Body", "Body Cream", "57 g • Cheirosa 62", 16.0, 0, "Sensitive", "Papaya Enzyme Odor Neutralizer", "Papaya Enzyme, Coconut Oil, Tapioca"),
            ("Brazilian Glossy Nourishing Hair Oil", "Hair & Body", "Hair Oil", "60 ml", 34.0, 10, "Dry, Frizzy Hair", "72-Hour Frizz Control & Shine", "Patauá Oil, Pequi Oil"),
            ("Triple Brazilian Butter Hair Repair Mask", "Hair & Body", "Hair Oil", "238 ml", 38.0, 15, "Damaged Hair", "Deep Moisture & Split-End Mend", "Cupuaçu, Murumuru, Tucumã Butters"),
            ("Brazilian Joia Strengthening Shampoo", "Hair & Body", "Hair Oil", "295 ml", 26.0, 0, "All Hair", "SOL Seal Damage Repair", "Plant Keratin Beads, Brazil Nut Selenium"),
            ("Brazilian Joia Milky Leave-In Conditioner", "Hair & Body", "Hair Oil", "210 ml", 28.0, 10, "All Hair", "Heat Protection up to 450°F", "Babassu Oil, Brazil Nut, Cupuaçu"),
            ("SOL Cheirosa '62 Eau de Parfum", "Fragrance", "Eau de Parfum", "50 ml", 78.0, 10, "All", "Concentrated Iconic Summer EDP", "Pistachio, Jasmine Petals, Salted Caramel, Sandalwood"),
            ("Rio Radiance SPF 50 Body Oil", "Skincare", "Sunscreen", "90 ml", 36.0, 0, "All", "Illuminating Mineral-Free UV Oil", "Patauá Oil, Golden Mica, Niacinamide"),
            ("Rio Radiance SPF 50 Body Lotion", "Skincare", "Sunscreen", "200 ml", 40.0, 10, "Sensitive, All", "Cooling Niacinamide Sun Milk", "Coconut Water, Cupuaçu, Niacinamide"),
            ("Bum Bum Body Firmeza Oil", "Hair & Body", "Body Cream", "100 ml", 52.0, 15, "Dry, All", "Visibly Firming Guaraná Oil", "Microalgae Extract, Olive Oil, Guaraná"),
        ],
    },
    "Laneige": {
        "code": "LNG",
        "accent": "#4D7EA8",
        "items": [
            ("Lip Sleeping Mask Intense Hydration", "Hair & Body", "Lip Mask", "20 g • Berry", 24.0, 0, "Dry, All", "Overnight Berry Antioxidant Melt", "Berry Fruit Complex, Vitamin C, Murumuru Butter"),
            ("Lip Sleeping Mask Sweet Candy", "Hair & Body", "Lip Mask", "20 g • Sweet Candy", 24.0, 10, "Dry, All", "8-Hour Overnight Moisture Lock", "Shea Butter, Coconut Oil, Vitamin C"),
            ("Lip Glowy Balm Berry", "Hair & Body", "Lip Balm", "10 g • Berry", 19.0, 0, "Dry", "Daytime Cushion Gloss Tint", "Shea & Murumuru Seed Butters"),
            ("Water Bank Blue Hyaluronic Cream Moisturizer", "Skincare", "Moisturizer", "50 ml", 40.0, 15, "Dry, Combination", "100-Hour Deep Barrier Moisture", "Micro Blue Hyaluronic Acid, Ceramides, Peptides"),
            ("Water Bank Blue Hyaluronic Gel Moisturizer", "Skincare", "Moisturizer", "50 ml", 40.0, 10, "Oily, Combination", "Cooling Weightless Hydration", "Blue Hyaluronic Acid, Mint Leaf Extract"),
            ("Water Bank Blue Hyaluronic Serum", "Skincare", "Serum", "50 ml", 45.0, 10, "Dry, Sensitive", "Instant Plumping Elasticity", "Blue Hyaluronic Acid, Peptides"),
            ("Cream Skin Cerapeptide Toner & Moisturizer", "Skincare", "Toner", "170 ml", 36.0, 15, "Dry, Sensitive", "2-in-1 Milky Barrier Hydration", "Cerapeptide Complex, White Leaf Tea"),
            ("Water Sleeping Mask EX", "Skincare", "Moisturizer", "70 ml", 32.0, 10, "All", "Overnight Probiotic Glow Mask", "Probiotic Complex, Squalane"),
            ("Cica Sleeping Mask", "Skincare", "Moisturizer", "60 ml", 34.0, 0, "Sensitive, Acne-Prone", "Redness Soothing Barrier Mask", "Forest Yeast Cica, Panthenol, Shea Butter"),
            ("Bouncy & Firm Sleeping Mask", "Skincare", "Moisturizer", "60 ml", 36.0, 15, "Dry, Mature", "Peony & Collagen Plumpness", "Peony & Collagen Complex, Hydro-Melt Capsules"),
            ("Bouncy & Firm Eye Sleeping Mask", "Skincare", "Eye Cream", "20 g", 32.0, 0, "All", "Cooling Firming Eye Mask", "Caffeine, Peony Complex, Peptides"),
            ("Radian-C Cream Vitamin C Moisturizer", "Skincare", "Moisturizer", "30 ml", 35.0, 10, "All", "Brightening Blue-Light Defense", "8.5% Vitamin C Derivative, Vitamin E, Melasolv"),
            ("Radian-C Advanced Effector", "Skincare", "Toner", "150 ml", 42.0, 15, "All", "Boosting Antioxidant Essence", "92% Super Berry Complex, Vitamin C, Niacinamide"),
            ("Hydro UV Defense EX Sunscreen SPF 50+", "Skincare", "Sunscreen", "50 ml", 30.0, 0, "All", "Soothing Centella Hydrating SPF", "Centella Asiatica, Hydro Ionized Mineral Water"),
            ("Water Bank Blue Hyaluronic Cleansing Foam", "Skincare", "Cleanser", "150 g", 25.0, 10, "Combination, All", "Micro-Bubble Cellulose Scrub", "Blue HA, Papain Enzyme"),
            ("Water Bank Blue Hyaluronic Cleansing Oil", "Skincare", "Cleanser", "250 ml", 34.0, 0, "Oily, Combination", "Lightweight Pore-Melting Oil", "Cornmint Extract, Centella, Jojoba Oil"),
            ("Water Bank Blue Hyaluronic Eye Cream", "Skincare", "Eye Cream", "25 ml", 43.0, 15, "Dry, Sensitive", "Dark Circles & Fine Line Cushion", "Blue HA, Glutathione, Coconut Oil"),
            ("Neo Cushion Matte SPF 46", "Makeup", "Foundation", "15 g • 23N Sand", 42.0, 10, "Oily, Combination", "50-Hour Sweat-Proof Cushion", "Blue Hyaluronic Acid, Lotus Flower"),
            ("Neo Cushion Glow SPF 46", "Makeup", "Foundation", "15 g • 21N Beige", 42.0, 0, "Dry, Combination", "360-Degree Diamond Radiance", "Niacinamide, Diamond Powder, Panthenol"),
            ("Neo Essential Blurring Finish Powder", "Makeup", "Powder", "7 g • Translucent", 30.0, 10, "Oily, Combination", "Blue HA Hydrating Matte Powder", "Pine Needle, Blue Hyaluronic Acid"),
            ("Perfect Renew 3X Signature Serum", "Skincare", "Serum", "40 ml", 79.0, 15, "Mature, Dry", "Triple-Chamber Anti-Aging Firming", "Retinol, Peptides, RE.D Flavonoid"),
            ("Bouncy & Firm Lip Treatment", "Hair & Body", "Lip Mask", "12 g", 26.0, 0, "Dry", "Plumping Ceramide Lip Balm", "Peony & Collagen Complex, Ceramides"),
        ],
    },
}


def seed_database_if_empty() -> None:
    """Populate initial 264 products (12 brands x 22 each), demo users, reviews, and sample orders."""
    conn = get_connection()
    try:
        count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count > 0:
            return

        rng = random.Random(2026)

        # 1. Seed demo users
        users = [
            (
                "Sophia Laurent",
                "sophia@smartcart.ai",
                generate_password_hash("Beauty@2026"),
                "customer",
                "Dry & Sensitive",
            ),
            (
                "Maya Chen",
                "maya@smartcart.ai",
                generate_password_hash("Glow@2026"),
                "customer",
                "Combination",
            ),
            (
                "Aria Vance (Admin)",
                "admin@smartcart.ai",
                generate_password_hash("Admin@2026"),
                "admin",
                "All",
            ),
        ]
        conn.executemany(
            """
            INSERT INTO users (name, email, password_hash, role, skin_profile)
            VALUES (?, ?, ?, ?, ?)
            """,
            users,
        )

        # 2. Seed 264 products (22 per brand x 12 brands)
        product_rows = []
        idx = 1
        for brand, meta in BRAND_CATALOG.items():
            code = meta["code"]
            accent = meta["accent"]
            for i, item in enumerate(meta["items"], start=1):
                (
                    name,
                    category,
                    subcategory,
                    shade_or_size,
                    original_price,
                    discount_percent,
                    skin_type,
                    concerns,
                    ingredients,
                ) = item

                sale_price = round(original_price * (1 - discount_percent / 100.0), 2)
                rating = round(rng.uniform(4.2, 4.9), 1)
                review_count = rng.randint(45, 980)
                stock = rng.randint(8, 85)
                if i == 22:
                    # Ensure a few low-stock alerts exist for the Admin Dashboard
                    stock = rng.randint(3, 7)

                is_bestseller = 1 if i <= 4 else 0
                is_featured = 1 if i <= 2 or discount_percent >= 15 else 0
                sku = f"SC-{code}-{i:03d}"
                description = (
                    f"{name} by {brand} is a {subcategory.lower()} crafted for {skin_type.lower()} skin types, "
                    f"targeting {concerns.lower()}. Powered by {ingredients} for visible, luxe daily results."
                )
                image_url = f"/api/products/{idx}/image.svg"

                product_rows.append(
                    (
                        sku,
                        name,
                        brand,
                        category,
                        subcategory,
                        description,
                        ingredients,
                        skin_type,
                        concerns,
                        shade_or_size,
                        round(original_price, 2),
                        discount_percent,
                        sale_price,
                        rating,
                        review_count,
                        stock,
                        image_url,
                        accent,
                        is_bestseller,
                        is_featured,
                    )
                )
                idx += 1

        conn.executemany(
            """
            INSERT INTO products (
                sku, name, brand, category, subcategory, description, ingredients,
                skin_type, concerns, shade_or_size, original_price, discount_percent,
                price, rating, review_count, stock, image_url, accent_color,
                is_bestseller, is_featured
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            product_rows,
        )

        # 3. Seed realistic initial reviews for top products
        sample_reviews = [
            (1, 1, "Sophia Laurent", 5, "Flawless satin-matte finish", "Lasts through a full 10-hour day without oxidizing or settling into pores."),
            (2, 2, "Maya Chen", 5, "Non-sticky mirror shine", "Smells like vanilla peach and leaves lips genuinely soft all afternoon."),
            (23, 1, "Sophia Laurent", 5, "Instant glass-skin prep", "Melts under foundation and keeps dry patches hydrated all winter."),
            (45, 2, "Maya Chen", 5, "One tiny dot is enough!", "The pigment on Soft Pinch Liquid Blush blends effortlessly and lasts all night."),
            (89, 1, "Sophia Laurent", 5, "Staple for redness & pores", "Cleared up T-zone congestion in two weeks without irritation."),
            (133, 1, "Sophia Laurent", 5, "Dermatologist favorite for a reason", "Gentle, zero fragrance, and layers cleanly under makeup."),
            (243, 2, "Maya Chen", 5, "Woke up with velvety lips", "The Berry Lip Sleeping Mask completely rescued my winter lips."),
        ]
        conn.executemany(
            """
            INSERT INTO reviews (product_id, user_id, author_name, rating, title, comment)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            sample_reviews,
        )

        # 4. Seed sample orders for Admin Dashboard analytics
        sample_orders = [
            (
                "SC-2026-1001",
                1,
                "Sophia Laurent",
                "sophia@smartcart.ai",
                "420 Madison Ave, Apt 8B",
                "New York",
                "10017",
                "United States",
                "Credit Card",
                "Express",
                "GLOW15",
                114.00,
                17.10,
                0.00,
                96.90,
                "Delivered",
            ),
            (
                "SC-2026-1002",
                2,
                "Maya Chen",
                "maya@smartcart.ai",
                "742 Valencia St",
                "San Francisco",
                "94110",
                "United States",
                "Digital Wallet",
                "Standard",
                "",
                73.00,
                0.00,
                0.00,
                73.00,
                "Shipped",
            ),
            (
                "SC-2026-1003",
                1,
                "Sophia Laurent",
                "sophia@smartcart.ai",
                "420 Madison Ave, Apt 8B",
                "New York",
                "10017",
                "United States",
                "Credit Card",
                "Standard",
                "WELCOME10",
                156.00,
                15.60,
                0.00,
                140.40,
                "Processing",
            ),
        ]
        conn.executemany(
            """
            INSERT INTO orders (
                order_number, user_id, customer_name, customer_email, shipping_address,
                city, postal_code, country, payment_method, shipping_method, promo_code,
                subtotal, discount_amount, shipping_cost, total, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            sample_orders,
        )

        sample_order_items = [
            (1, 23, "Magic Cream Instant Turnaround Moisturizer", "Charlotte Tilbury", 90.00, 1, "/api/products/23/image.svg"),
            (1, 243, "Lip Sleeping Mask Intense Hydration", "Laneige", 24.00, 1, "/api/products/243/image.svg"),
            (2, 45, "Soft Pinch Liquid Blush", "Rare Beauty", 23.00, 1, "/api/products/45/image.svg"),
            (2, 177, "Dior Addict Lip Glow Oil", "Dior Beauty", 40.00, 1, "/api/products/177/image.svg"),
            (2, 90, "Hyaluronic Acid 2% + B5 Hydrating Serum", "The Ordinary", 8.91, 1, "/api/products/90/image.svg"),
            (3, 185, "Miss Dior Blooming Bouquet Eau de Toilette", "Dior Beauty", 130.50, 1, "/api/products/185/image.svg"),
            (3, 67, "MACximal Silky Matte Lipstick", "MAC Cosmetics", 22.50, 1, "/api/products/67/image.svg"),
        ]
        conn.executemany(
            """
            INSERT INTO order_items (
                order_id, product_id, product_name, brand, price, quantity, image_url
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            sample_order_items,
        )

        conn.commit()
    finally:
        conn.close()
