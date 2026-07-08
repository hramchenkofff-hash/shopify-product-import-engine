import csv
import json
import random
import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "catalog_config.json"
JSON_OUTPUT_PATH = BASE_DIR / "generated_products.json"
CSV_OUTPUT_PATH = BASE_DIR / "generated_products.csv"
PRODUCT_COUNT = 300
RANDOM_SEED = 42

ECO_MATERIALS = {
    "Bagasse",
    "Bamboo",
    "Kraft Paper",
    "Molded Fiber",
    "Palm Leaf",
    "Paper",
    "PLA",
    "Recycled Paper",
    "Sugarcane",
    "Wood",
}

COMPOSTABLE_MATERIALS = {
    "Bagasse",
    "Bamboo",
    "Compostable Paper",
    "Kraft Paper",
    "Molded Fiber",
    "Palm Leaf",
    "Paper",
    "PLA",
    "Recycled Paper",
    "Sugarcane",
}

MATERIAL_COLORS = {
    "Aluminum": ["Silver"],
    "Bamboo": ["Natural", "Brown"],
    "Bagasse": ["White", "Natural"],
    "Butcher Paper": ["White", "Natural"],
    "Cellulose": ["White", "Natural"],
    "Compostable Film": ["Clear", "Green"],
    "Compostable Paper": ["White", "Kraft", "Natural"],
    "Corrugated Cardboard": ["Kraft", "Natural", "White"],
    "Embossed PE": ["Clear"],
    "Glassine Paper": ["White", "Clear"],
    "HDPE": ["Clear", "Black", "White"],
    "Kraft Paper": ["Kraft", "Natural"],
    "Latex": ["White", "Blue", "Black"],
    "LDPE": ["Clear", "Black", "White"],
    "Microfiber": ["White", "Blue", "Green"],
    "Molded Fiber": ["Natural", "Kraft"],
    "Nonwoven Fabric": ["White", "Blue", "Green"],
    "Nitrile": ["Blue", "Black", "White"],
    "Nylon": ["White", "Blue", "Black"],
    "Nylon PE": ["Clear"],
    "Palm Leaf": ["Natural", "Brown"],
    "Paper": ["White", "Kraft", "Natural", "Black"],
    "Parchment Paper": ["White", "Natural"],
    "PE": ["Clear", "White", "Blue"],
    "PET": ["Clear", "White", "Black"],
    "PLA": ["Clear", "White", "Black"],
    "PLA-Lined Paper": ["White", "Kraft"],
    "Polypropylene": ["White", "Blue", "Black"],
    "PP": ["Clear", "White", "Black"],
    "PVC": ["Clear"],
    "Recycled Paper": ["Kraft", "Natural", "White"],
    "Stainless Steel": ["Silver"],
    "Sugarcane": ["White", "Natural"],
    "Vinyl": ["Clear", "White", "Blue", "Black"],
    "Wax Paper": ["White", "Natural"],
    "White Cardboard": ["White"],
    "White Paper": ["White"],
    "Wood": ["Natural", "Brown"],
}

BASE_COLLECTION_BY_CATEGORY = {
    "Cups & Drinkware": "Coffee Shop Favorites",
    "Food Containers": "Food Delivery",
    "Plates, Bowls & Trays": "Restaurant Favorites",
    "Cutlery & Napkins": "Restaurant Favorites",
    "Bags & Packaging": "Food Delivery",
    "Bakery Packaging": "Bakery Favorites",
    "Pizza Packaging": "Restaurant Favorites",
    "Catering Supplies": "Catering Favorites",
    "Restaurant Essentials": "Restaurant Favorites",
}

BEVERAGE_SUBCATEGORIES = {
    "Hot Cups",
    "Cold Cups",
    "Lids",
    "Cup Sleeves",
    "Cup Carriers",
    "Straws",
    "Stirrers",
}

BAKERY_SUBCATEGORIES = {
    "Cake Boxes",
    "Pastry Boxes",
    "Donut Boxes",
    "Cookie Boxes",
    "Bread Bags",
    "Cupcake Containers",
    "Muffin Containers",
}

DELIVERY_SUBCATEGORIES = {
    "Take Out Containers",
    "Clamshell Containers",
    "Meal Prep Containers",
    "Deli Containers",
    "Soup Containers",
    "Salad Containers",
    "Bento Boxes",
    "Sushi Containers",
    "Paper Bags",
    "Plastic Bags",
    "Delivery Bags",
}

PROFILE_DEFAULTS = {
    "colors": ["White", "Black", "Clear", "Kraft", "Natural"],
    "features": ["Food Safe"],
    "pack_sizes": [50, 100, 250, 500],
    "price_range": (8, 60),
}

PRODUCT_PROFILES = {
    "Hot Cups": {
        "materials": ["Paper", "Compostable Paper", "PLA-Lined Paper"],
        "colors": ["White", "Kraft", "Black"],
        "capacities": ["8 oz", "10 oz", "12 oz", "16 oz", "20 oz"],
        "features": ["Double Wall", "Compostable", "Recyclable", "Hot Beverage Safe"],
        "pack_sizes": [50, 100, 250, 500, 1000],
        "price_range": (7, 75),
    },
    "Cold Cups": {
        "materials": ["Paper", "PET", "PP", "PLA"],
        "colors": ["White", "Clear", "Kraft"],
        "capacities": ["8 oz", "12 oz", "16 oz", "20 oz", "24 oz", "32 oz"],
        "features": ["Compostable", "Recyclable", "Freezer Safe"],
        "pack_sizes": [50, 100, 250, 500, 1000],
        "price_range": (5, 60),
    },
    "Lids": {
        "materials": ["PET", "PP", "PLA", "Paper"],
        "colors": ["Clear", "White", "Black"],
        "lid_fit": ["Fits 8 oz cup", "Fits 12 oz cup", "Fits 16 oz cup", "Fits 20 oz cup", "Fits 24 oz cup", "Fits 32 oz cup"],
        "features": ["Sip Through", "Leak Resistant", "Recyclable", "Compostable"],
        "pack_sizes": [100, 500, 1000],
        "price_range": (4, 45),
    },
    "Cup Sleeves": {
        "materials": ["Kraft Paper", "Recycled Paper", "Corrugated Cardboard"],
        "colors": ["Kraft", "White", "Natural"],
        "features": ["Recyclable", "Insulated", "Compostable"],
        "pack_sizes": [100, 500, 1000],
        "price_range": (5, 40),
    },
    "Cup Carriers": {
        "materials": ["Molded Fiber", "Recycled Paper", "Kraft Paper"],
        "colors": ["Kraft", "Natural"],
        "features": ["Compostable", "Recyclable", "Stackable"],
        "pack_sizes": [50, 100, 250],
        "price_range": (12, 80),
    },
    "Straws": {
        "materials": ["Paper", "PLA", "PP", "Bamboo"],
        "colors": ["White", "Black", "Kraft", "Clear"],
        "dimensions": ["7.75 in", "8.5 in", "10.25 in"],
        "features": ["Compostable", "Wrapped", "Food Safe"],
        "pack_sizes": [250, 500, 1000, 2000],
        "price_range": (4, 35),
    },
    "Stirrers": {
        "materials": ["Wood", "Bamboo", "PP"],
        "colors": ["Natural", "Black", "White"],
        "dimensions": ["5 in", "7 in"],
        "features": ["Food Safe", "Compostable"],
        "pack_sizes": [500, 1000, 5000],
        "price_range": (3, 30),
    },
    "Take Out Containers": {
        "materials": ["Kraft Paper", "PP", "Bagasse", "Aluminum"],
        "colors": ["Kraft", "White", "Black", "Natural"],
        "capacities": ["16 oz", "24 oz", "32 oz", "48 oz", "64 oz"],
        "features": ["Leak Resistant", "Microwave Safe", "Stackable", "Recyclable"],
        "pack_sizes": [50, 100, 250, 500],
        "price_range": (15, 130),
    },
    "Clamshell Containers": {
        "materials": ["Bagasse", "Sugarcane", "PP", "PET"],
        "colors": ["White", "Natural", "Clear", "Black"],
        "dimensions": ["6 x 6 in", "8 x 8 in", "9 x 9 in"],
        "features": ["Hinged", "Leak Resistant", "Microwave Safe", "Compostable"],
        "pack_sizes": [50, 100, 200, 500],
        "price_range": (18, 140),
    },
    "Meal Prep Containers": {
        "materials": ["PP", "PET", "Kraft Paper", "Bagasse"],
        "colors": ["Black", "Clear", "White", "Kraft"],
        "capacities": ["24 oz", "28 oz", "32 oz", "38 oz"],
        "features": ["Microwave Safe", "Freezer Safe", "Leak Resistant", "Stackable"],
        "pack_sizes": [50, 100, 150, 300],
        "price_range": (18, 115),
    },
    "Deli Containers": {
        "materials": ["PET", "PP"],
        "colors": ["Clear"],
        "capacities": ["8 oz", "12 oz", "16 oz", "24 oz", "32 oz"],
        "features": ["Leak Resistant", "Freezer Safe", "Stackable"],
        "pack_sizes": [50, 100, 250, 500],
        "price_range": (8, 75),
    },
    "Soup Containers": {
        "materials": ["Paper", "PP", "PLA-Lined Paper"],
        "colors": ["White", "Kraft", "Black"],
        "capacities": ["8 oz", "12 oz", "16 oz", "24 oz", "32 oz"],
        "features": ["Hot Food Safe", "Leak Resistant", "Microwave Safe"],
        "pack_sizes": [50, 100, 250, 500],
        "price_range": (10, 90),
    },
    "Salad Containers": {
        "materials": ["PET", "PLA", "Kraft Paper"],
        "colors": ["Clear", "Kraft"],
        "capacities": ["24 oz", "32 oz", "48 oz", "64 oz"],
        "features": ["Freezer Safe", "Leak Resistant", "Recyclable", "Compostable"],
        "pack_sizes": [50, 100, 250],
        "price_range": (14, 95),
    },
    "Portion Cups": {
        "materials": ["PP", "PET", "PLA"],
        "colors": ["Clear", "Black"],
        "capacities": ["1 oz", "2 oz", "3.25 oz", "4 oz", "5.5 oz"],
        "features": ["Leak Resistant", "Stackable", "Recyclable"],
        "pack_sizes": [100, 250, 500, 1000, 2500],
        "price_range": (4, 55),
    },
    "Sauce Cups": {
        "materials": ["PP", "PET", "PLA", "Paper"],
        "colors": ["Clear", "White", "Kraft"],
        "capacities": ["1 oz", "2 oz", "3 oz", "4 oz"],
        "features": ["Leak Resistant", "Food Safe", "Compostable"],
        "pack_sizes": [100, 250, 500, 1000],
        "price_range": (4, 50),
    },
    "Bento Boxes": {
        "materials": ["PP", "Kraft Paper", "Bagasse"],
        "colors": ["Black", "Kraft", "White"],
        "dimensions": ["7 x 5 in", "8.5 x 6 in", "9 x 7 in"],
        "features": ["Compartmented", "Microwave Safe", "Leak Resistant"],
        "pack_sizes": [50, 100, 200],
        "price_range": (22, 160),
    },
    "Sushi Containers": {
        "materials": ["PET", "PP"],
        "colors": ["Clear", "Black"],
        "dimensions": ["6.5 x 4.5 in", "8.5 x 5.5 in", "10 x 7 in"],
        "features": ["Clear Lid", "Stackable", "Food Safe"],
        "pack_sizes": [50, 100, 200],
        "price_range": (18, 120),
    },
    "Plates": {
        "materials": ["Paper", "Bagasse", "Sugarcane", "Palm Leaf", "PP"],
        "colors": ["White", "Natural", "Black"],
        "dimensions": ["6 in", "7 in", "9 in", "10 in"],
        "features": ["Heavy Duty", "Compostable", "Microwave Safe", "Recyclable"],
        "pack_sizes": [50, 100, 250, 500],
        "price_range": (6, 70),
    },
    "Bowls": {
        "materials": ["Paper", "Bagasse", "PP", "PLA"],
        "colors": ["White", "Kraft", "Black", "Natural"],
        "capacities": ["8 oz", "12 oz", "16 oz", "24 oz", "32 oz"],
        "features": ["Microwave Safe", "Compostable", "Stackable"],
        "pack_sizes": [50, 100, 250, 500],
        "price_range": (7, 80),
    },
    "Serving Trays": {
        "materials": ["Aluminum", "PET", "Bagasse", "Palm Leaf"],
        "colors": ["Silver", "Black", "Clear", "Natural"],
        "dimensions": ["12 in", "16 in", "18 in", "21 in"],
        "features": ["Heavy Duty", "Stackable", "Catering Grade"],
        "pack_sizes": [25, 50, 100],
        "price_range": (25, 180),
    },
    "Platters": {
        "materials": ["PET", "Palm Leaf", "Bagasse", "Aluminum"],
        "colors": ["Black", "Clear", "Natural", "Silver"],
        "dimensions": ["12 in", "16 in", "18 in"],
        "features": ["Catering Grade", "Stackable", "Heavy Duty"],
        "pack_sizes": [25, 50, 100],
        "price_range": (25, 170),
    },
    "Food Boats": {
        "materials": ["Paper", "Kraft Paper", "Sugarcane"],
        "colors": ["Kraft", "White", "Natural"],
        "capacities": ["1 lb", "2 lb", "3 lb", "5 lb"],
        "features": ["Grease Resistant", "Compostable", "Food Safe"],
        "pack_sizes": [100, 250, 500],
        "price_range": (8, 65),
    },
    "Food Cones": {
        "materials": ["Paper", "Kraft Paper", "Bamboo"],
        "colors": ["Kraft", "White", "Natural"],
        "dimensions": ["5 oz", "7 oz", "9 oz"],
        "features": ["Grease Resistant", "Food Safe", "Compostable"],
        "pack_sizes": [100, 250, 500],
        "price_range": (7, 55),
    },
    "Forks": {
        "materials": ["PP", "PLA", "Wood", "Bamboo"],
        "colors": ["White", "Black", "Natural", "Clear"],
        "features": ["Food Safe", "Disposable", "Heavy Duty", "Compostable"],
        "pack_sizes": [250, 500, 1000, 2000],
        "price_range": (2, 15),
    },
    "Knives": {
        "materials": ["PP", "PLA", "Wood", "Bamboo"],
        "colors": ["White", "Black", "Natural", "Clear"],
        "features": ["Food Safe", "Disposable", "Heavy Duty", "Compostable"],
        "pack_sizes": [250, 500, 1000, 2000],
        "price_range": (2, 15),
    },
    "Spoons": {
        "materials": ["PP", "PLA", "Wood", "Bamboo"],
        "colors": ["White", "Black", "Natural", "Clear"],
        "features": ["Food Safe", "Disposable", "Heavy Duty", "Compostable"],
        "pack_sizes": [250, 500, 1000, 2000],
        "price_range": (2, 15),
    },
    "Cutlery Sets": {
        "materials": ["PP", "PLA", "Wood", "Bamboo"],
        "colors": ["White", "Black", "Natural"],
        "features": ["Wrapped", "Food Safe", "Disposable", "Heavy Duty"],
        "pack_sizes": [100, 250, 500, 1000],
        "price_range": (8, 60),
    },
    "Chopsticks": {
        "materials": ["Bamboo", "Wood"],
        "colors": ["Natural"],
        "dimensions": ["8 in", "9 in"],
        "features": ["Wrapped", "Food Safe", "Disposable"],
        "pack_sizes": [100, 500, 1000],
        "price_range": (5, 35),
    },
    "Napkins": {
        "materials": ["Paper", "Recycled Paper"],
        "colors": ["White", "Kraft", "Black"],
        "dimensions": ["1-ply", "2-ply", "3-ply"],
        "features": ["Compostable", "Recyclable", "Food Service"],
        "pack_sizes": [500, 1000, 3000, 6000],
        "price_range": (6, 55),
    },
    "Wet Wipes": {
        "materials": ["Nonwoven Fabric"],
        "colors": ["White"],
        "dimensions": ["6 x 7 in", "7 x 8 in"],
        "features": ["Individually Wrapped", "Food Safe", "Disposable"],
        "pack_sizes": [100, 500, 1000],
        "price_range": (8, 45),
    },
    "Paper Bags": {
        "materials": ["Kraft Paper", "Recycled Paper", "White Paper"],
        "colors": ["Kraft", "White"],
        "dimensions": ["6 lb", "8 lb", "12 lb", "16 lb"],
        "features": ["Recyclable", "Compostable", "Flat Bottom"],
        "pack_sizes": [100, 250, 500],
        "price_range": (10, 90),
    },
    "Plastic Bags": {
        "materials": ["HDPE", "LDPE"],
        "colors": ["White", "Clear"],
        "dimensions": ["8 x 4 x 15 in", "10 x 5 x 19 in", "12 x 7 x 23 in"],
        "features": ["Food Safe", "Reusable", "Heavy Duty"],
        "pack_sizes": [250, 500, 1000],
        "price_range": (8, 75),
    },
    "Delivery Bags": {
        "materials": ["Kraft Paper", "Recycled Paper", "LDPE"],
        "colors": ["Kraft", "White", "Black"],
        "dimensions": ["Small", "Medium", "Large"],
        "features": ["Tamper Evident", "Heavy Duty", "Flat Bottom"],
        "pack_sizes": [100, 250, 500],
        "price_range": (18, 130),
    },
    "Bakery Bags": {
        "materials": ["Kraft Paper", "Glassine Paper", "White Paper"],
        "colors": ["Kraft", "White"],
        "dimensions": ["4 x 2 x 8 in", "6 x 3 x 10 in", "8 x 4 x 12 in"],
        "features": ["Grease Resistant", "Food Safe", "Recyclable"],
        "pack_sizes": [250, 500, 1000],
        "price_range": (8, 70),
    },
    "Produce Bags": {
        "materials": ["HDPE", "Compostable Film", "LDPE"],
        "colors": ["Clear", "Green"],
        "dimensions": ["10 x 15 in", "12 x 20 in", "15 x 20 in"],
        "features": ["Food Safe", "Ventilated", "Compostable"],
        "pack_sizes": [500, 1000, 2000],
        "price_range": (10, 65),
    },
    "Vacuum Bags": {
        "materials": ["Nylon PE", "Embossed PE"],
        "colors": ["Clear"],
        "dimensions": ["6 x 10 in", "8 x 12 in", "10 x 14 in", "12 x 16 in"],
        "features": ["Freezer Safe", "Food Safe", "Heavy Duty"],
        "pack_sizes": [100, 250, 500],
        "price_range": (12, 95),
    },
    "Wrapping Paper": {
        "materials": ["Wax Paper", "Kraft Paper", "Butcher Paper"],
        "colors": ["White", "Kraft", "Natural"],
        "dimensions": ["12 x 12 in", "15 x 15 in", "18 x 18 in"],
        "features": ["Grease Resistant", "Food Safe", "Recyclable"],
        "pack_sizes": [500, 1000],
        "price_range": (10, 70),
    },
    "Foil": {
        "materials": ["Aluminum"],
        "colors": ["Silver"],
        "dimensions": ["12 in x 500 ft", "18 in x 500 ft", "18 in x 1000 ft"],
        "features": ["Oven Safe", "Food Safe", "Heavy Duty"],
        "pack_sizes": [1, 6, 12],
        "price_range": (12, 110),
    },
    "Plastic Wrap": {
        "materials": ["PVC", "PE"],
        "colors": ["Clear"],
        "dimensions": ["12 in x 2000 ft", "18 in x 2000 ft"],
        "features": ["Food Safe", "Freezer Safe"],
        "pack_sizes": [1, 6, 12],
        "price_range": (15, 95),
    },
    "Cake Boxes": {
        "materials": ["White Cardboard", "Kraft Paper", "Corrugated Cardboard"],
        "colors": ["White", "Kraft"],
        "dimensions": ["8 x 8 x 4 in", "10 x 10 x 5 in", "12 x 12 x 6 in"],
        "features": ["Bakery Grade", "Recyclable", "Stackable"],
        "pack_sizes": [25, 50, 100],
        "price_range": (18, 120),
    },
    "Pastry Boxes": {
        "materials": ["White Cardboard", "Kraft Paper"],
        "colors": ["White", "Kraft"],
        "dimensions": ["6 x 6 x 2.5 in", "8 x 8 x 2.5 in", "10 x 10 x 2.5 in"],
        "features": ["Bakery Grade", "Recyclable"],
        "pack_sizes": [50, 100, 250],
        "price_range": (14, 90),
    },
    "Donut Boxes": {
        "materials": ["White Cardboard", "Kraft Paper"],
        "colors": ["White", "Kraft"],
        "dimensions": ["10 x 6 x 3 in", "14 x 10 x 3 in", "19 x 14 x 4 in"],
        "features": ["Bakery Grade", "Stackable", "Recyclable"],
        "pack_sizes": [50, 100],
        "price_range": (16, 105),
    },
    "Cookie Boxes": {
        "materials": ["White Cardboard", "Kraft Paper"],
        "colors": ["White", "Kraft"],
        "dimensions": ["6 x 4 x 2 in", "8 x 6 x 2 in", "10 x 7 x 2 in"],
        "features": ["Bakery Grade", "Food Safe", "Recyclable"],
        "pack_sizes": [50, 100, 250],
        "price_range": (12, 85),
    },
    "Bread Bags": {
        "materials": ["Kraft Paper", "Glassine Paper", "LDPE"],
        "colors": ["Kraft", "White", "Clear"],
        "dimensions": ["4 x 2 x 12 in", "5 x 3 x 15 in", "6 x 4 x 18 in"],
        "features": ["Food Safe", "Grease Resistant", "Recyclable"],
        "pack_sizes": [250, 500, 1000],
        "price_range": (10, 70),
    },
    "Cupcake Containers": {
        "materials": ["PET", "PP"],
        "colors": ["Clear"],
        "dimensions": ["1-count", "6-count", "12-count"],
        "features": ["Hinged", "Stackable", "Food Safe"],
        "pack_sizes": [50, 100, 200],
        "price_range": (18, 110),
    },
    "Muffin Containers": {
        "materials": ["PET", "PP"],
        "colors": ["Clear"],
        "dimensions": ["2-count", "4-count", "6-count"],
        "features": ["Hinged", "Stackable", "Food Safe"],
        "pack_sizes": [50, 100, 200],
        "price_range": (18, 105),
    },
    "Pizza Boxes": {
        "materials": ["Corrugated Cardboard", "Kraft Paper", "White Cardboard"],
        "colors": ["Kraft", "White"],
        "dimensions": ["10 in", "12 in", "14 in", "16 in", "18 in"],
        "features": ["Grease Resistant", "Stackable", "Recyclable"],
        "pack_sizes": [25, 50, 100],
        "price_range": (20, 150),
    },
    "Pizza Trays": {
        "materials": ["Aluminum", "Corrugated Cardboard"],
        "colors": ["Silver", "Kraft"],
        "dimensions": ["10 in", "12 in", "14 in", "16 in"],
        "features": ["Grease Resistant", "Oven Safe", "Food Safe"],
        "pack_sizes": [25, 50, 100],
        "price_range": (18, 120),
    },
    "Pizza Liners": {
        "materials": ["Parchment Paper", "Wax Paper"],
        "colors": ["White", "Natural"],
        "dimensions": ["10 in", "12 in", "14 in", "16 in"],
        "features": ["Grease Resistant", "Food Safe"],
        "pack_sizes": [250, 500, 1000],
        "price_range": (8, 55),
    },
    "Pizza Savers": {
        "materials": ["PP"],
        "colors": ["White"],
        "dimensions": ["1.5 in"],
        "features": ["Food Safe", "Disposable"],
        "pack_sizes": [500, 1000, 2000],
        "price_range": (5, 35),
    },
    "Catering Trays": {
        "materials": ["Aluminum", "PET", "Palm Leaf"],
        "colors": ["Silver", "Black", "Clear", "Natural"],
        "dimensions": ["Half Size", "Full Size", "12 in", "18 in"],
        "features": ["Catering Grade", "Heavy Duty", "Stackable"],
        "pack_sizes": [25, 50, 100],
        "price_range": (50, 400),
    },
    "Catering Boxes": {
        "materials": ["Corrugated Cardboard", "Kraft Paper"],
        "colors": ["Kraft", "White"],
        "dimensions": ["Small", "Medium", "Large"],
        "features": ["Heavy Duty", "Food Delivery", "Stackable"],
        "pack_sizes": [25, 50, 100],
        "price_range": (40, 250),
    },
    "Steam Table Pans": {
        "materials": ["Aluminum"],
        "colors": ["Silver"],
        "dimensions": ["Half Size Shallow", "Half Size Deep", "Full Size Shallow", "Full Size Deep"],
        "features": ["Oven Safe", "Heavy Duty", "Catering Grade"],
        "pack_sizes": [25, 50, 100],
        "price_range": (20, 300),
    },
    "Serving Utensils": {
        "materials": ["PP", "Stainless Steel", "Bamboo"],
        "colors": ["Black", "Clear", "Natural", "Silver"],
        "dimensions": ["9 in", "10 in", "12 in"],
        "features": ["Food Safe", "Reusable", "Heavy Duty"],
        "pack_sizes": [12, 24, 48, 100],
        "price_range": (8, 85),
    },
    "Buffet Supplies": {
        "materials": ["Aluminum", "Stainless Steel", "PP"],
        "colors": ["Silver", "Black"],
        "dimensions": ["Small", "Medium", "Large"],
        "features": ["Catering Grade", "Heavy Duty", "Reusable"],
        "pack_sizes": [6, 12, 24, 48],
        "price_range": (20, 180),
    },
    "Gloves": {
        "materials": ["Nitrile", "Vinyl", "Latex", "PE"],
        "colors": ["Blue", "Black", "Clear", "White"],
        "sizes": ["S", "M", "L", "XL", "XXL"],
        "features": ["Powder Free", "Food Safe", "Disposable", "Heavy Duty"],
        "pack_sizes": [100, 200, 1000],
        "price_range": (6, 85),
    },
    "Hair Nets": {
        "materials": ["Polypropylene", "Nylon"],
        "colors": ["White", "Blue", "Black"],
        "sizes": ["Universal"],
        "features": ["Latex Free", "Food Safe", "Disposable"],
        "pack_sizes": [100, 500, 1000],
        "price_range": (5, 45),
    },
    "Aprons": {
        "materials": ["PE", "Polypropylene", "Vinyl"],
        "colors": ["White", "Blue", "Black"],
        "sizes": ["One Size", "XL"],
        "features": ["Disposable", "Water Resistant", "Food Safe"],
        "pack_sizes": [50, 100, 500],
        "price_range": (8, 70),
    },
    "Cleaning": {
        "materials": ["Microfiber", "Nonwoven Fabric", "Cellulose"],
        "colors": ["White", "Blue", "Green"],
        "dimensions": ["12 x 12 in", "16 x 16 in", "Wipes Canister"],
        "features": ["Food Service", "Disposable", "Reusable"],
        "pack_sizes": [50, 100, 500],
        "price_range": (6, 65),
    },
    "Trash Bags": {
        "materials": ["HDPE", "LDPE"],
        "colors": ["Black", "Clear"],
        "capacities": ["13 gal", "33 gal", "45 gal", "55 gal"],
        "features": ["Heavy Duty", "Leak Resistant"],
        "pack_sizes": [50, 100, 250],
        "price_range": (12, 90),
    },
    "Paper Towels": {
        "materials": ["Paper", "Recycled Paper"],
        "colors": ["White", "Natural"],
        "dimensions": ["Multifold", "Center Pull", "Hardwound Roll"],
        "features": ["Absorbent", "Food Service", "Recyclable"],
        "pack_sizes": [6, 12, 24, 4000],
        "price_range": (15, 120),
    },
}

TYPE_CODES = {
    "Hot Cups": "HCUP",
    "Cold Cups": "CCUP",
    "Lids": "LID",
    "Pizza Boxes": "PBOX",
    "Gloves": "GLV",
    "Hair Nets": "HNET",
    "Plastic Wrap": "WRAP",
}


def load_config():
    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def slugify(value):
    slug = value.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    slug = re.sub(r"-+", "-", slug)
    return slug.strip("-")


def choose_some(values, min_count=1, max_count=3):
    count = random.randint(min_count, min(max_count, len(values)))
    return sorted(random.sample(values, count))


def get_profile(subcategory):
    profile = PROFILE_DEFAULTS.copy()
    profile.update(PRODUCT_PROFILES[subcategory])
    return profile


def choose_color(material, profile_colors):
    material_colors = MATERIAL_COLORS.get(material)
    if not material_colors:
        return random.choice(profile_colors)

    allowed_colors = [color for color in profile_colors if color in material_colors]
    if not allowed_colors:
        allowed_colors = material_colors

    return random.choice(allowed_colors)


def clean_features(material, features):
    cleaned = []
    for feature in features:
        if feature == "Compostable" and material not in COMPOSTABLE_MATERIALS:
            continue
        if feature == "Biodegradable" and material not in ECO_MATERIALS:
            continue
        if feature == "Microwave Safe" and material == "Aluminum":
            continue
        cleaned.append(feature)

    if not cleaned:
        cleaned.append("Food Safe")

    return sorted(set(cleaned))


def format_descriptor(color, material):
    material_words = material.lower().split()
    if material_words and material_words[0] == color.lower():
        return material

    if color.lower() in material_words:
        return material

    return format_title([color, material])


def format_product_name(descriptor, subcategory):
    descriptor_words = descriptor.split()
    subcategory_words = subcategory.split()
    if (
        descriptor_words
        and subcategory_words
        and descriptor_words[-1].lower() == subcategory_words[0].lower()
    ):
        subcategory = " ".join(subcategory_words[1:])

    return format_title([descriptor, subcategory])


def build_collections(category, subcategory, material, features, pack_size):
    collections = []

    if subcategory in BEVERAGE_SUBCATEGORIES:
        collections.append("Coffee Shop Favorites")
    if subcategory in BAKERY_SUBCATEGORIES:
        collections.append("Bakery Favorites")
    if subcategory in DELIVERY_SUBCATEGORIES:
        collections.append("Food Delivery")
    if subcategory in {"Meal Prep Containers", "Bento Boxes"}:
        collections.append("Meal Prep")
    if subcategory in DELIVERY_SUBCATEGORIES or subcategory in BEVERAGE_SUBCATEGORIES:
        collections.append("Grab & Go")
    if category == "Catering Supplies":
        collections.append("Catering Favorites")
    if material in ECO_MATERIALS:
        collections.append("Eco Friendly")
    if "Compostable" in features:
        collections.append("Compostable")
    if "Recyclable" in features:
        collections.append("Recyclable")
    if "Microwave Safe" in features and material != "Aluminum":
        collections.append("Microwave Safe")
    if "Freezer Safe" in features:
        collections.append("Freezer Safe")
    if "Leak Resistant" in features:
        collections.append("Leak Resistant")
    if "Tamper Evident" in features:
        collections.append("Tamper Evident")
    if pack_size >= 500:
        collections.append("Bulk Discounts")
    if random.random() < 0.1:
        collections.append("Best Sellers")
    if random.random() < 0.08:
        collections.append("New Arrivals")
    if random.random() < 0.16:
        collections.append("Sale")

    if not collections:
        collections.append(BASE_COLLECTION_BY_CATEGORY[category])

    return sorted(set(collections))


def format_title(parts):
    return " ".join(part for part in parts if part)


def calculate_price(profile, pack_size, material, features):
    low, high = profile["price_range"]
    pack_sizes = sorted(profile["pack_sizes"])
    pack_position = pack_sizes.index(pack_size) / max(len(pack_sizes) - 1, 1)
    base = low + ((high - low) * pack_position)
    price = base * random.uniform(0.9, 1.1)

    if material in ECO_MATERIALS:
        price *= random.uniform(1.06, 1.18)
    if "Heavy Duty" in features:
        price *= random.uniform(1.08, 1.22)
    if "Catering Grade" in features:
        price *= random.uniform(1.05, 1.15)

    return round(max(price, low), 2)


def generate_product(index, config):
    category = random.choice(list(config["categories"].keys()))
    subcategory = random.choice(config["categories"][category])
    profile = get_profile(subcategory)

    vendor = random.choice(config["vendors"])
    material = random.choice(profile["materials"])
    color = choose_color(material, profile["colors"])
    pack_size = random.choice(profile["pack_sizes"])
    features = clean_features(material, choose_some(profile["features"]))

    capacity = random.choice(profile.get("capacities", [""])) if "capacities" in profile else ""
    size = random.choice(profile.get("sizes", [""])) if "sizes" in profile else ""
    dimensions = random.choice(profile.get("dimensions", [""])) if "dimensions" in profile else ""
    lid_fit = random.choice(profile.get("lid_fit", [""])) if "lid_fit" in profile else ""

    collections = build_collections(category, subcategory, material, features, pack_size)
    price = calculate_price(profile, pack_size, material, features)
    cost = round(price * random.uniform(0.45, 0.65), 2)
    compare_at_price = ""
    if "Sale" in collections:
        compare_at_price = round(price * random.uniform(1.1, 1.3), 2)

    product_name = format_product_name(format_descriptor(color, material), subcategory)
    if subcategory == "Lids":
        title = f"{product_name} - {lid_fit}, Case of {pack_size}"
    elif capacity:
        title = f"{product_name} - {capacity}, Case of {pack_size}"
    elif size:
        title = f"{product_name} - {size}, Case of {pack_size}"
    elif dimensions:
        title = f"{product_name} - {dimensions}, Case of {pack_size}"
    else:
        title = f"{product_name} - Case of {pack_size}"

    handle = slugify(f"{title}-{index:04d}")
    type_code = TYPE_CODES.get(
        subcategory,
        "".join(word[0] for word in subcategory.split())[:4].upper(),
    )
    sku = f"PACK-{type_code}-{index:04d}"
    barcode = f"85{index:010d}"

    specs = []
    if capacity:
        specs.append(capacity)
    if size:
        specs.append(size)
    if dimensions:
        specs.append(dimensions)
    if lid_fit:
        specs.append(lid_fit)
    specs.append(f"case of {pack_size}")
    specs.append(material.lower())
    specs.append(color.lower())

    description = (
        f"{vendor} {subcategory.lower()} for restaurants, cafes, caterers, "
        f"food trucks, and delivery teams. Built for real HORECA operations with "
        f"{', '.join(specs)} and practical features: "
        f"{', '.join(feature.lower() for feature in features)}."
    )

    tags = sorted(
        set(
            [
                "packora",
                "horeca",
                "food packaging",
                category.lower(),
                subcategory.lower(),
                material.lower(),
                color.lower(),
            ]
            + [feature.lower() for feature in features]
            + [value.lower() for value in [capacity, size, dimensions, lid_fit] if value]
        )
    )

    return {
        "title": title,
        "handle": handle,
        "description": description,
        "vendor": vendor,
        "product_type": subcategory,
        "category": category,
        "subcategory": subcategory,
        "tags": tags,
        "price": price,
        "compare_at_price": compare_at_price,
        "cost": cost,
        "sku": sku,
        "barcode": barcode,
        "inventory_quantity": random.randint(0, 5000),
        "material": material,
        "color": color,
        "capacity": capacity,
        "size": size,
        "dimensions": dimensions,
        "lid_fit": lid_fit,
        "pack_size": pack_size,
        "features": features,
        "collections": collections,
        "status": random.choices(["active", "draft"], weights=[94, 6], k=1)[0],
    }


def generate_products(config, count=PRODUCT_COUNT):
    random.seed(RANDOM_SEED)
    return [generate_product(index, config) for index in range(1, count + 1)]


def save_json(products, path=JSON_OUTPUT_PATH):
    with path.open("w", encoding="utf-8") as file:
        json.dump(products, file, indent=2, ensure_ascii=False)
        file.write("\n")


def save_csv(products, path=CSV_OUTPUT_PATH):
    fieldnames = [
        "title",
        "handle",
        "description",
        "vendor",
        "product_type",
        "category",
        "subcategory",
        "tags",
        "price",
        "compare_at_price",
        "cost",
        "sku",
        "barcode",
        "inventory_quantity",
        "material",
        "color",
        "capacity",
        "size",
        "dimensions",
        "lid_fit",
        "pack_size",
        "features",
        "collections",
        "status",
    ]
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for product in products:
            row = product.copy()
            row["tags"] = ", ".join(row["tags"])
            row["features"] = ", ".join(row["features"])
            row["collections"] = ", ".join(row["collections"])
            writer.writerow(row)


def main():
    config = load_config()
    products = generate_products(config)
    save_json(products)
    save_csv(products)
    print(f"Generated {len(products)} products")
    print(f"JSON: {JSON_OUTPUT_PATH}")
    print(f"CSV: {CSV_OUTPUT_PATH}")


if __name__ == "__main__":
    main()
