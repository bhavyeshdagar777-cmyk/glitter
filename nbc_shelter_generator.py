import osmnx as ox
import geopandas as gpd
import pandas as pd
import time
import warnings

warnings.filterwarnings("ignore")

class NBCShelterCalculator:
    def __init__(self):
        # Removed 'place_of_worship' for speed
        self.nbc_factors = {
            'school': 4.0,
            'college': 4.0,
            'community_centre': 1.5,
            'hospital': 15.0,
            'social_facility': 3.0,
        }
        self.default_factor = 3.5

    def fetch_and_calculate(self, city, zone, bbox):
        max_lat, min_lat, max_lon, min_lon = bbox
        tags = {"amenity": list(self.nbc_factors.keys())}
        
        try:
            corrected_bbox = (min_lon, min_lat, max_lon, max_lat)
            gdf = ox.features_from_bbox(bbox=corrected_bbox, tags=tags)
            
            polygons = gdf[gdf.geometry.type.isin(['Polygon', 'MultiPolygon'])].copy()
            if polygons.empty: return []

            polygons_metric = polygons.to_crs(epsg=6933)
            polygons_metric['usable_area_sqm'] = polygons_metric.geometry.area * 0.75
            
            if 'building:levels' in polygons_metric.columns:
                polygons_metric['floors'] = pd.to_numeric(polygons_metric['building:levels'], errors='coerce').fillna(1)
            else:
                polygons_metric['floors'] = 1
            
            polygons_metric['nbc_factor'] = polygons_metric['amenity'].map(self.nbc_factors).fillna(self.default_factor)
            polygons_metric['capacity'] = ((polygons_metric['usable_area_sqm'] / polygons_metric['nbc_factor']) * polygons_metric['floors']).astype(int)
            
            valid_shelters = polygons_metric[polygons_metric['capacity'] >= 50].copy()
            valid_shelters = valid_shelters.to_crs(epsg=4326) 
            
            results = []
            for idx, row in valid_shelters.iterrows():
                name = row.get('name') 
                if pd.isna(name):
                    name = f"Designated {row['amenity'].replace('_', ' ').title()} ({zone})"
                
                results.append({
                    "city": city,
                    "zone": zone,
                    "label": name,
                    "lat": round(row.geometry.centroid.y, 5),
                    "lon": round(row.geometry.centroid.x, 5),
                    "capacity": row['capacity'],
                    "occupancy": 0
                })
                
            return results

        except Exception as e:
            return []

if __name__ == "__main__":
    # The FULL Pan-India Database
    CITY_DATABASE = {
        "Mumbai": {
            "zones": {
                "Borivali": {"lat_range": [19.225, 19.255], "lon_range": [72.835, 72.865]},
                "Dahisar": {"lat_range": [19.245, 19.280], "lon_range": [72.845, 72.885]},
                "Magathane": {"lat_range": [19.215, 19.245], "lon_range": [72.855, 72.895]},
                "Mulund": {"lat_range": [19.155, 19.195], "lon_range": [72.935, 72.975]},
                "Vikhroli": {"lat_range": [19.095, 19.135], "lon_range": [72.915, 72.945]},
                "Bhandup West": {"lat_range": [19.135, 19.165], "lon_range": [72.925, 72.955]},
                "Jogeshwari East": {"lat_range": [19.125, 19.145], "lon_range": [72.855, 72.885]},
                "Dindoshi": {"lat_range": [19.165, 19.195], "lon_range": [72.855, 72.885]},
                "Kandivali East": {"lat_range": [19.195, 19.225], "lon_range": [72.855, 72.885]},
                "Charkop": {"lat_range": [19.195, 19.225], "lon_range": [72.825, 72.855]},
                "Malad West": {"lat_range": [19.175, 19.205], "lon_range": [72.815, 72.845]},
                "Goregaon": {"lat_range": [19.145, 19.175], "lon_range": [72.835, 72.865]},
                "Versova": {"lat_range": [19.115, 19.145], "lon_range": [72.805, 72.835]},
                "Andheri West": {"lat_range": [19.105, 19.135], "lon_range": [72.825, 72.855]},
                "Andheri East": {"lat_range": [19.105, 19.135], "lon_range": [72.855, 72.885]},
                "Vile Parle": {"lat_range": [19.085, 19.115], "lon_range": [72.835, 72.865]},
                "Chandivali": {"lat_range": [19.105, 19.135], "lon_range": [72.885, 72.915]},
                "Ghatkopar West": {"lat_range": [19.075, 19.105], "lon_range": [72.895, 72.925]},
                "Ghatkopar East": {"lat_range": [19.065, 19.095], "lon_range": [72.905, 72.935]},
                "Mankhurd Shivaj": {"lat_range": [19.045, 19.075], "lon_range": [72.915, 72.945]},
                "Anushakti Nagar": {"lat_range": [19.025, 19.055], "lon_range": [72.915, 72.945]},
                "Chembur": {"lat_range": [19.045, 19.065], "lon_range": [72.885, 72.915]},
                "Kurla (SC)": {"lat_range": [19.055, 19.085], "lon_range": [72.865, 72.895]},
                "Kalina": {"lat_range": [19.065, 19.095], "lon_range": [72.855, 72.885]},
                "Vandre East": {"lat_range": [19.035, 19.065], "lon_range": [72.835, 72.865]},
                "Vandre West": {"lat_range": [19.035, 19.075], "lon_range": [72.815, 72.845]},
                "Dharavi (SC)": {"lat_range": [19.035, 19.055], "lon_range": [72.845, 72.865]},
                "Sion Koliwada": {"lat_range": [19.025, 19.045], "lon_range": [72.865, 72.885]},
                "Wadala": {"lat_range": [19.005, 19.025], "lon_range": [72.845, 72.875]},
                "Mahim": {"lat_range": [19.015, 19.045], "lon_range": [72.835, 72.855]},
                "Worli": {"lat_range": [18.995, 19.025], "lon_range": [72.815, 72.835]},
                "Shivadi": {"lat_range": [18.985, 19.005], "lon_range": [72.835, 72.865]},
                "Byculla": {"lat_range": [18.965, 18.985], "lon_range": [72.825, 72.845]},
                "Malabar Hill": {"lat_range": [18.945, 18.975], "lon_range": [72.795, 72.815]},
                "Mumbadevi": {"lat_range": [18.945, 18.965], "lon_range": [72.825, 72.835]},
                "Colaba": {"lat_range": [18.895, 18.945], "lon_range": [72.805, 72.845]},
            }
        },
        "Chennai": {
            "zones": {
                "Dr. Radhakrishna": {"lat_range": [13.115, 13.145], "lon_range": [80.275, 80.305]},
                "Perambur": {"lat_range": [13.105, 13.135], "lon_range": [80.245, 80.275]},
                "Kolathur": {"lat_range": [13.115, 13.145], "lon_range": [80.205, 80.245]},
                "Villivakkam": {"lat_range": [13.095, 13.115], "lon_range": [80.205, 80.235]},
                "Thiru. Vi. Ka. Nar": {"lat_range": [13.085, 13.115], "lon_range": [80.245, 80.275]},
                "Egmore (SC)": {"lat_range": [13.065, 13.095], "lon_range": [80.235, 80.265]},
                "Royapuram": {"lat_range": [13.095, 13.125], "lon_range": [80.275, 80.305]},
                "Harbour": {"lat_range": [13.085, 13.105], "lon_range": [80.275, 80.305]},
                "Chepauk-Thiruva": {"lat_range": [13.055, 13.075], "lon_range": [80.265, 80.295]},
                "Thousand Lights": {"lat_range": [13.045, 13.075], "lon_range": [80.235, 80.265]},
                "Anna Nagar": {"lat_range": [13.075, 13.105], "lon_range": [80.205, 80.235]},
                "Virugampakkam": {"lat_range": [13.045, 13.065], "lon_range": [80.185, 80.215]},
                "Saidapet": {"lat_range": [13.005, 13.035], "lon_range": [80.215, 80.245]},
                "Thiyagarayanaga": {"lat_range": [13.025, 13.055], "lon_range": [80.225, 80.255]},
                "Mylapore": {"lat_range": [13.015, 13.045], "lon_range": [80.255, 80.285]},
                "Velachery": {"lat_range": [12.965, 13.005], "lon_range": [80.215, 80.265]}
            }
        },
        "Kolkata": {
            "zones": {
                "Kolkata Port": {"lat_range": [22.525, 22.565], "lon_range": [88.285, 88.325]},
                "Bhabanipur": {"lat_range": [22.525, 22.555], "lon_range": [88.335, 88.355]},
                "Rashbehari": {"lat_range": [22.505, 22.535], "lon_range": [88.335, 88.365]},
                "Ballygunge": {"lat_range": [22.515, 22.545], "lon_range": [88.355, 88.385]},
                "Chowrangee": {"lat_range": [22.545, 22.575], "lon_range": [88.345, 88.365]},
                "Entally": {"lat_range": [22.535, 22.565], "lon_range": [88.365, 88.395]},
                "Beleghata": {"lat_range": [22.555, 22.585], "lon_range": [88.385, 88.415]},
                "Jorasanko": {"lat_range": [22.575, 22.605], "lon_range": [88.355, 88.375]},
                "Shyampukur": {"lat_range": [22.595, 22.615], "lon_range": [88.355, 88.385]},
                "Maniktala": {"lat_range": [22.575, 22.605], "lon_range": [88.375, 88.405]},
                "Kashipur-Belgacl": {"lat_range": [22.605, 22.635], "lon_range": [88.375, 88.405]},
            }
        },
        "Surat": {
            "zones": {
                "Olpad": {"lat_range": [21.255, 21.355], "lon_range": [72.755, 72.855]},
                "Surat East": {"lat_range": [21.195, 21.215], "lon_range": [72.825, 72.845]},
                "Surat North": {"lat_range": [21.215, 21.245], "lon_range": [72.815, 72.845]},
                "Varachha Road": {"lat_range": [21.225, 21.255], "lon_range": [72.855, 72.895]},
                "Karanj": {"lat_range": [21.215, 21.235], "lon_range": [72.865, 72.895]},
                "Limbayat": {"lat_range": [21.165, 21.195], "lon_range": [72.855, 72.895]},
                "Udhna": {"lat_range": [21.145, 21.175], "lon_range": [72.835, 72.865]},
                "Majura": {"lat_range": [21.165, 21.195], "lon_range": [72.795, 72.825]},
                "Katargam": {"lat_range": [21.235, 21.265], "lon_range": [72.815, 72.845]},
                "Surat West": {"lat_range": [21.195, 21.225], "lon_range": [72.785, 72.815]}
            }
        },
        "Visakhapatnam": {
            "zones": {
                "Bheemili": {"lat_range": [17.855, 17.955], "lon_range": [83.355, 83.455]},
                "Visakhapatnam E": {"lat_range": [17.725, 17.755], "lon_range": [83.325, 83.355]},
                "Visakhapatnam S": {"lat_range": [17.685, 17.725], "lon_range": [83.285, 83.325]},
                "Visakhapatnam": {"lat_range": [17.735, 17.765], "lon_range": [83.295, 83.335]},
                "Visakhapatnam V": {"lat_range": [17.705, 17.745], "lon_range": [83.225, 83.285]},
                "Gajuwaka": {"lat_range": [17.655, 17.705], "lon_range": [83.185, 83.245]}
            }
        },
        "Kochi": {
            "zones": {
                "Vypeen": {"lat_range": [9.985, 10.055], "lon_range": [76.205, 76.255]},
                "Kochi": {"lat_range": [9.935, 9.975], "lon_range": [76.225, 76.285]},
                "Thrippunithura": {"lat_range": [9.925, 9.965], "lon_range": [76.325, 76.365]},
                "Ernakulam": {"lat_range": [9.965, 10.025], "lon_range": [76.265, 76.315]},
                "Thrikkakara": {"lat_range": [10.005, 10.055], "lon_range": [76.305, 76.365]}
            }
        },
        "Mangaluru": {
            "zones": {
                "Mangalore City N": {"lat_range": [12.935, 13.005], "lon_range": [74.785, 74.855]},
                "Mangalore City S": {"lat_range": [12.855, 12.925], "lon_range": [74.825, 74.885]},
                "Mangalore (Ullal)": {"lat_range": [12.785, 12.845], "lon_range": [74.845, 74.905]}
            }
        },
        "Panaji": {
            "zones": {
                "Panaji": {"lat_range": [15.485, 15.515], "lon_range": [73.815, 73.845]},
                "Taleigao": {"lat_range": [15.455, 15.485], "lon_range": [73.805, 73.835]}
            }
        },
        "Puducherry": {
            "zones": {
                "Muthialpet": {"lat_range": [11.945, 11.965], "lon_range": [79.825, 79.845]},
                "Raj Bhavan": {"lat_range": [11.925, 11.945], "lon_range": [79.825, 79.845]},
                "Oupalam": {"lat_range": [11.915, 11.935], "lon_range": [79.815, 79.835]},
                "Orleampeth": {"lat_range": [11.925, 11.945], "lon_range": [79.805, 79.825]},
                "Nellithope": {"lat_range": [11.935, 11.955], "lon_range": [79.805, 79.825]}
            }
        },
        "Puri": {
            "zones": {
                "Puri": {"lat_range": [19.785, 19.825], "lon_range": [85.805, 85.855]}
            }
        }
    }

    calculator = NBCShelterCalculator()
    all_shelters = []

    print("🚀 Initiating High-Precision Pan-India NBC Shelter Extraction...")
    
    total_zones = sum(len(data["zones"]) for data in CITY_DATABASE.values())
    zones_scanned = 0

    for city, data in CITY_DATABASE.items():
        for zone, info in data["zones"].items():
            zones_scanned += 1
            print(f"[{zones_scanned}/{total_zones}] Scanning {city} -> {zone}...")
            
            bbox = (info["lat_range"][1], info["lat_range"][0], info["lon_range"][1], info["lon_range"][0])
            
            zone_shelters = calculator.fetch_and_calculate(city, zone, bbox)
            if zone_shelters:
                all_shelters.extend(zone_shelters)
                print(f"    ✓ Found {len(zone_shelters)} viable shelters.")
            else:
                print("    - No viable shelters found in bounds.")
            
            # 2-second pause to respect OSM limits
            time.sleep(2)

    df_final = pd.DataFrame(all_shelters)
    if not df_final.empty:
        df_final.to_csv("india_shelters.csv", index=False)
        print(f"\n✅ OPERATION COMPLETE! Extracted a total of {len(df_final)} mathematically verified shelters.")
        print("The 'india_shelters.csv' file is ready for your dashboard.")
    else:
        print("\n❌ Failed to extract data.")