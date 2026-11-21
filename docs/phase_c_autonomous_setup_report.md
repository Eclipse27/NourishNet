# NourishNet: Phase C Autonomous Resource Discovery & Technical Setup Report

**Phase:** Phase C — Autonomous Setup & Dependency Configuration  
**Date:** 21 November 2026  
**Author / Engineer:** Autonomous Agent System Architect  
**Institution:** SRM Institute of Science and Technology  
**Project Budget Consumed:** ₹0 (Zero-Cost / Strictly Free & Open-Source Tools Only)  

---

## 1. Executive Summary

In compliance with Phase C instructions, all technical resources, software dependencies, geographic road-network datasets, and optimization libraries required for vehicle routing were autonomously discovered, installed, validated, and cached locally.
- **User Intervention Required:** **ZERO (0).** No manual API key generation, credit card registration, or technical configuration was requested from the user.
- **Financial Expenditure:** **₹0.** No paid APIs, cloud subscriptions, or commercial solver licenses were activated.
- **Execution Platform:** Windows 11, local Python 3.13 virtual environment (`.venv`), CPU execution.

---

## 2. Autonomous Service & API Discovery Evaluation

| Service / Tool Investigated | Type | Source & Licence | Auth / Key Required? | Cost | Decision / Status | Reason for Decision |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **OpenStreetMap Public OSRM** | Road Routing Engine | OpenStreetMap Foundation (ODbL) | None (Public API) | ₹0 | **Selected & Downloaded** | Provides exact driving network distances and travel times for Chennai nodes without authentication. |
| **NetworkX** | Graph Operations | BSD 3-Clause | None (Local library) | ₹0 | **Installed (v3.7)** | Lightweight, standard Python graph engine for shortest paths, cycle checks, and topological operations. |
| **Google OR-Tools** | Operations Research Solver | Apache 2.0 | None (Open-source) | ₹0 | **Installed (v9.15.6755)** | Production-grade routing constraint programming library for benchmarking and comparison. |
| **OSMnx / GeoPandas** | Road Network Extraction | MIT / BSD | None | ₹0 | **Evaluated / Substituted** | Requires complex C-extension binaries (GDAL, GEOS, Fiona) on Windows. Substituted with OSRM Table extraction + NetworkX graph to prevent binary compilation failures. |
| **Google Maps Distance Matrix API** | Commercial Routing API | Google Cloud Platform | API Key & Billing | Paid ($5/1k calls) | **REJECTED** | Violates strict ₹0 budget constraint and requirement to avoid paid cloud services. |
| **Mapbox Directions API** | Commercial Routing API | Mapbox Inc. | Account & API Key | Paid / Tiered | **REJECTED** | Requires credit card verification; rejected in favor of free OpenStreetMap. |

---

## 3. Installed Dependencies Inventory

All dependencies were installed autonomously inside the local virtual environment (`d:\COLLEGE\MAJOR PROJECT\NourishNet 1\.venv`):

| Package Name | Installed Version | Primary Capability Provided | Verification Command Output |
| :--- | :---: | :--- | :--- |
| `networkx` | 3.7 | Graph representations, edge weights, shortest-path algorithms | `NetworkX version: 3.7` (Import OK) |
| `ortools` | 9.15.6755 | Constraint programming, integer linear programming, routing constraints | `ortools: 9.15.6755` (Import OK) |
| `scipy` | 1.18.1 | Distance matrix calculations, optimization subroutines | Pre-installed in `.venv` (Import OK) |
| `numpy` | 2.5.5 | High-performance matrix and vector manipulation | Pre-installed in `.venv` (Import OK) |
| `pandas` | 3.1.1 | Tabular data manipulation and serialization | Pre-installed in `.venv` (Import OK) |
| `matplotlib` | 3.11.2 | Publication-quality 300 DPI visualizations | Pre-installed in `.venv` (Import OK) |

---

## 4. Geographic Road Network Data Acquisition & Validation

### 4.1 Data Extraction Workflow
1. Identified geographic bounding box covering the 17 Chennai nodes:
   - Latitude: $12.7001^\circ\text{N}$ to $13.0038^\circ\text{N}$
   - Longitude: $79.9864^\circ\text{E}$ to $80.1942^\circ\text{E}$
2. Executed autonomous OSRM Table API query using standard urban driving profile.
3. Extracted $17 \times 17 = 289$ pairwise road network segments.
4. Converted raw meters to kilometers and durations to minutes.
5. Cached output locally so future experiments run offline without repeated network requests:
   - `results/phase_c/matrices/chennai_road_distance_matrix_km.csv`
   - `results/phase_c/matrices/chennai_road_duration_matrix_min.csv`
   - `results/phase_c/matrices/chennai_pairwise_road_network_metrics.csv`
   - `results/phase_c/data/chennai_osrm_table_raw.json`

### 4.2 Network Validation Results
- **Connectivity:** $100\%$ connected. All 17 nodes are reachable from the SRM Logistics Depot (`DEPOT_01`) and from each other.
- **Unreachable Nodes:** $0$ unreachable locations.
- **Circuity Factor Validation:**
  - Mean road circuity factor = **$1.366$** (Median: **$1.166$**).
  - Confirms that actual road paths are $16.6\%$ to $36.6\%$ longer than straight-line Haversine distances, verifying that a real road network representation was acquired rather than synthetic Euclidean lines.

---

## 5. Confirmation of Compliance

- [x] Zero user intervention requested.
- [x] Zero financial expenditure incurred.
- [x] No paid APIs, trial credits, or subscriptions activated.
- [x] Fully reproducible setup on Windows 11.
- [x] Autonomous discovery, installation, and data acquisition completed successfully.

