# NourishNet: Chennai Geospatial Road Network & Distance Matrix Analysis

**Phase:** Phase C — Geospatial Analysis & Network Characterization  
**Date:** 21 November 2026  
**Author / System Architect:** Senior Machine Learning Researcher & Geospatial Systems Analyst  
**Institution:** SRM Institute of Science and Technology – BTech CSE Major Project  
**Target Publication:** IEEE Conference Proceedings (< 5 Pages)  
**Data Sources:** OpenStreetMap (OSM) via OSRM Public Driving Table Service; UTM Zone 44N Metric Projection  
**Artifact References:**  
- [chennai_road_distance_matrix_km.csv](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/phase_c/matrices/chennai_road_distance_matrix_km.csv)
- [chennai_road_duration_matrix_min.csv](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/phase_c/matrices/chennai_road_duration_matrix_min.csv)
- [chennai_pairwise_road_network_metrics.csv](file:///d:/COLLEGE/MAJOR%20PROJECT/NourishNet%201/results/phase_c/matrices/chennai_pairwise_road_network_metrics.csv)

---

## 1. Network Geography: The Chennai GST Road Food Rescue Corridor

Project NourishNet models the primary peri-urban and suburban logistics corridor of South Chennai along National Highway 45 (the Grand Southern Trunk / GST Road), connecting the southern industrial rim of Chengalpattu to the inner transit hub of St. Thomas Mount:
- **Central Logistics Depot:** SRM Kattankulathur (`DEPOT_01`, $12.8230^\circ\text{N}, 80.0442^\circ\text{E}$), serving as the fleet staging depot.
- **8 Food Donors:** Tech park cafeterias, highway diners, wedding banquet pavilions, and industrial canteens generating surplus meals.
- **8 Recipient NGOs:** Rehabilitation centers, child missions, senior citizen homes, migrant worker shelters, and community kitchens.

### Master Geospatial Node Directory

| Node ID | Node Name | Entity Type | Latitude (°N) | Longitude (°E) | Intake Capacity (kg) | Regional Zone |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `DEPOT_01` | SRM Kattankulathur Logistics Depot | Logistics Hub | 12.8230 | 80.0442 | 2,500 kg | SRM Campus Central |
| `DON_01` | SRM Tech Park Food Court | Donor | 12.8242 | 80.0458 | 250 kg | SRM Campus |
| `DON_02` | SRM Java Green & Campus Diners | Donor | 12.8215 | 80.0429 | 180 kg | SRM Campus |
| `DON_03` | Potheri Grand Banquet & Buffet Hall | Donor | 12.8278 | 80.0490 | 350 kg | Potheri Commercial |
| `DON_04` | Guduvanchery Highway Diner | Donor | 12.8435 | 80.0612 | 220 kg | Guduvanchery Junction |
| `DON_05` | Tambaram Convention Center | Donor | 12.9249 | 80.1280 | 450 kg | Tambaram South |
| `DON_06` | Maraimalai Nagar Industrial Canteen A| Donor | 12.7938 | 80.0210 | 300 kg | Maraimalai Nagar SIPCOT |
| `DON_07` | Vandalur Restaurant Cluster Hub | Donor | 12.8912 | 80.0815 | 190 kg | Vandalur Outer Ring |
| `DON_08` | Chromepet Event Banquet Pavilion | Donor | 12.9516 | 80.1408 | 400 kg | Chromepet Commercial |
| `REC_01` | Anbagam Rehabilitation & Care Home | Recipient | 12.7001 | 79.9864 | 150 kg | Chengalpattu Rural |
| `REC_02` | Guduvanchery Child Welfare Mission | Recipient | 12.8470 | 80.0650 | 120 kg | Guduvanchery Town |
| `REC_03` | Udavum Karangal Community Center | Recipient | 12.9150 | 80.1120 | 220 kg | Tambaram West |
| `REC_04` | Tambaram Senior Citizens Home | Recipient | 12.9310 | 80.1340 | 110 kg | Tambaram East |
| `REC_05` | Pallavaram Urban Migrant Shelter | Recipient | 12.9675 | 80.1500 | 260 kg | Pallavaram Suburb |
| `REC_06` | Singaperumal Koil Rural Slum Board | Recipient | 12.7632 | 80.0035 | 180 kg | Singaperumal Koil |
| `REC_07` | Kattankulathur Village Relief Society| Recipient | 12.8180 | 80.0380 | 140 kg | Kattankulathur Local |
| `REC_08` | St. Thomas Mount Community Free Kitchen| Recipient | 13.0038 | 80.1942 | 320 kg | St. Thomas Mount Urban |

---

## 2. Comparison: Haversine Straight-Line vs. Real Road Network Distances

In naive routing formulations, algorithms assume straight-line (Euclidean/Haversine) travel. In real urban operations, rivers, railway lines, median barriers, one-way streets, and flyovers create substantial detour penalties:

### The Circuity Factor
$$\text{Circuity Factor} = \frac{\text{Actual Road-Network Shortest Path Distance (km)}}{\text{Haversine Straight-Line Distance (km)}}$$

From the empirical analysis of all $17 \times 17 = 289$ pairwise routes in `results/phase_c/matrices/chennai_pairwise_road_network_metrics.csv`:
- **Minimum Circuity:** $1.000$ (on identical nodes).
- **25th Percentile:** $1.089$ ($8.9\%$ road detour).
- **Median Circuity:** **$1.166$** ($16.6\%$ road detour).
- **Mean Circuity:** **$1.366$** ($36.6\%$ road detour across the regional network).
- **75th Percentile:** $1.290$ ($29.0\%$ road detour).
- **Maximum Circuity:** $12.903$ (observed on adjacent campus nodes separated by railway line/median barrier requiring a multi-kilometer U-turn).

### Illustrative Comparison from Central Depot (`DEPOT_01`):

| Destination Node | Destination Name | Haversine Distance (km) | Real Road Distance (km) | Road Travel Time (min) | Circuity Factor | Logistical Impact |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `DON_01` | SRM Tech Park Food Court | 0.219 km | **0.339 km** | **1.44 min** | 1.548 | Immediate campus neighbor |
| `DON_03` | Potheri Banquet Hall | 0.745 km | **6.938 km** | **8.93 min** | **9.313** | Requires highway U-turn crossing |
| `DON_04` | Guduvanchery Highway Diner | 2.931 km | **7.498 km** | **8.64 min** | 2.558 | GST Road northbound transit |
| `DON_05` | Tambaram Convention Center | 14.523 km | **18.212 km** | **19.47 min** | 1.254 | Suburban arterial corridor |
| `DON_08` | Chromepet Banquet Pavilion | 17.723 km | **22.811 km** | **29.02 min** | 1.287 | Extended northern transit |
| `REC_01` | Anbagam Rehab (Chengalpattu) | 15.035 km | **17.333 km** | **16.08 min** | 1.153 | Southbound highway transit |
| `REC_02` | Guduvanchery Child Mission | 3.494 km | **6.894 km** | **8.39 min** | 1.973 | Town center access detour |
| `REC_08` | St. Thomas Mount Kitchen | 25.855 km | **29.933 km** | **36.54 min** | 1.158 | Extreme northern terminus |

**Key Finding:** Assuming straight-line distances underestimates transit times by $15\%$ to $35\%$ on arterial highways and by over $200\%$ on short local trips with median crossings. Using real OpenStreetMap road metrics is essential for preventing premature food expiration in transit.

---

## 3. Network Connectivity & Directed Graph Properties

- **Number of Nodes ($V$):** 17 nodes.
- **Number of Directed Edges ($E$):** $17 \times 16 = 272$ active directed edges.
- **Graph Strongly Connected:** Yes. Every node $a$ can reach every node $b$ via public paved roadways.
- **Asymmetry:** Road distances are slightly asymmetric ($dist_{ab} \ne dist_{ba}$) due to one-way service lanes and median flyover loops along NH-45.
- **Network Source:** OpenStreetMap driving network, processed via OSRM table engine (urban driving car profile, obeying local turn restrictions and highway speed limits).

