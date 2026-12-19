"""Create reproducible synthetic RoadSense sample assets; coordinates are illustrative only."""
import csv, json, math
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]/"data"
OUT.mkdir(exist_ok=True)
base_lat,base_lon=54.88,-2.12
names=["North Ridge Approach","Heather Vale","Old Quarry Road","West Fell Link","Moorland Crossing","Riverside Bend","Pine Hollow","Cairn Pass","East Farm Track","Reservoir Road","Birchwood Rise","Stonebridge Lane","High Fell Route","Mill Creek Road","Greystone Way","South Moor Spur","Windmill Straight","Beacon Hill Road","Granite Cut","Valley Return"]
curves=["straight","gentle","moderate","sharp"]
surfaces=["dry","damp","wet","gravel","damaged"]
segments=[]
for i in range(20):
    lat=base_lat+i*.00145; lon=base_lon+math.sin(i/3)*.0038
    segments.append({"id":f"S{i+1:02}","road_name":names[i],"official_speed_limit":60 if i%4 else 80,"road_type":["rural road","minor highway","mountain pass"][i%3],"curvature":curves[(i*3)%4],"surface":surfaces[(i*2)%5],"visibility_m":[1200,900,650,450,250][i%5],"weather":["clear","cloudy","light rain","heavy rain","fog"][i%5],"construction":i in [6,14],"lat":round(lat,6),"lon":round(lon,6),"route_ids":[f"R{1+i%5}"]})

hazard_types=["Sharp curve","Road construction","Slippery road","Speed limit change","Pothole","Poor visibility","Flooded shoulder","Loose gravel","Animal crossing","Accident-prone area"]
hazards=[]
for i in range(30):
    route_num=1+i%5; seg=segments[(i*3)%20]
    hazards.append({"id":f"H{i+1:02}","type":hazard_types[i%len(hazard_types)],"severity":[2,3,4,5,3,4][i%6],"distance_km":round(.22+(i//5)*.29+(i%3)*.04,2),"route_ids":[f"R{route_num}"],"lat":seg["lat"],"lon":seg["lon"],"road_name":seg["road_name"],"verified":i%4!=0,"confidence_label":"Predefined demo record","curvature":"sharp" if i%10==0 else seg["curvature"],"surface":"wet" if i%6==2 else seg["surface"],"weather":"heavy rain" if i%8==2 else seg["weather"],"visibility_m":seg["visibility_m"],"construction":i%10==1,"road_type":seg["road_type"]})
route_names=["North Ridge · Direct","Heather Vale · Clearer","Quarry Loop · Shortest","Riverside · Fewer works","High Fell · Scenic"]
routes=[]
for i in range(5):
    r=f"R{i+1}"
    rh=[h for h in hazards if r in h["route_ids"]]
    routes.append({"id":r,"name":route_names[i],"distance_km":round(16.4+i*2.1,1),"estimated_minutes":round(19+i*2.7),"hazard_count":len(rh),"high_severity_count":sum(h["severity"]>=4 for h in rh),"visibility_score":round(94-i*7),"construction_zones":sum(h["type"]=="Road construction" for h in rh),"road_surface":"Mostly dry" if i%2==1 else "Mixed · damp sections","safety_score":max(42,round(94-sum(h["severity"]*2.1 for h in rh)-i*3)),"route_label":["Fastest","Best visibility","Fewest hazards","Fewer works","Alternate route"][i],"segment_ids":[s["id"] for s in segments if r in s["route_ids"]],"path":[[s["lat"],s["lon"]] for s in segments if r in s["route_ids"]]})
weather=[{"id":f"W{i+1:02}","condition":c,"rain_intensity":r,"visibility_m":v,"description":d} for i,(c,r,v,d) in enumerate([("Clear",0,15000,"Bright, unobstructed demo conditions"),("Cloudy",0,10000,"Overcast demo scenario"),("Light rain",2,6000,"Intermittent rain, damp surface"),("Heavy rain",5,1800,"Heavy rain, reduced grip"),("Fog",0,260,"Dense fog; very limited sightline"),("Drizzle",1,4200,"Fine drizzle, wet patches"),("Snow",3,900,"Snowfall; low visibility"),("Strong wind",0,5000,"Crosswind on exposed road"),("Mist",0,750, "Low cloud and mist"),("Freezing rain",4,1100,"Icy surface risk")])]
surface=[{"id":f"C{i+1:02}","condition":c,"grip_label":g,"curvature":curves[i%4],"construction":i in (3,8),"description":d} for i,(c,g,d) in enumerate([("Dry tarmac","Baseline","Good demo surface"),("Damp tarmac","Reduced","Light dampness"),("Wet tarmac","Cautious","Rainfall accumulation"),("Loose gravel","Reduced","Unsealed section"),("Pothole damage","Cautious","Irregular road edge"),("Flooded shoulder","High caution","Water over road edge"),("Icy patch","Very high caution","Localized freeze"),("Packed snow","Very high caution","Snow-covered road"),("Construction surface","Cautious","Temporary road treatment"),("Rough pavement","Reduced","Uneven paved section")])]
journeys=[{"id":f"J{i+1:02}","route_id":f"R{i%5+1}","score":88-(i*7%31),"warnings":1+i%4,"adjustments":1+i%3,"condition":["Clear","Light rain","Fog","Wet surface","Construction","Mixed conditions"][i%6],"duration_min":18+i*3} for i in range(10)]
for filename,data in [("road_segments.json",segments),("hazards.json",hazards),("routes.json",routes),("weather_scenarios.json",weather),("surface_scenarios.json",surface),("journeys.json",journeys)]:
    (OUT/filename).write_text(json.dumps(data,indent=2)+"\n")
for filename,data in [("road_segments.csv",segments),("hazards.csv",hazards)]:
    with (OUT/filename).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=data[0].keys()); w.writeheader()
        for row in data:
            w.writerow({k:json.dumps(v) if isinstance(v,(dict,list)) else v for k,v in row.items()})
print(f"Generated {len(segments)} segments, {len(hazards)} hazards, {len(routes)} routes, {len(weather)} weather, {len(surface)} surface, {len(journeys)} journeys")
