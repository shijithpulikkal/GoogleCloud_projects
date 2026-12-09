# Kerala Livability Score

> BigQuery GIS project that scores Kerala towns based on access to healthcare, education, and transit using OpenStreetMap data and serves the results through an interactive Streamlit + Folium application on Cloud Run.

## Live Application

**Cloud Run App:** https://kerala-livability-287110466625.us-central1.run.app/

> ⚠️ **The live demo is currently offline.** The app needs to be redeployed on Cloud Run, so the link above won't load for now. The app source is in [`app/`](app/) and the exported town scores are in [`data_sample/`](data_sample/).

## Why Kerala?

Kerala was selected because it is personally relevant and allows a locally grounded analysis rather than a generic city-ranking project. The goal is not to determine the “best” town, but to measure accessibility to essential services using a transparent methodology.

## Problem

Residents often evaluate towns based on access to:

- Healthcare
- Education
- Public transport

This project creates an accessibility-based livability score using BigQuery GIS and OpenStreetMap data.

## Architecture

OpenStreetMap Public Dataset
→ BigQuery GIS
→ Kerala Town Boundaries
→ Amenities Extraction
→ Spatial Accessibility Analysis (3 km radius)
→ Livability Scoring
→ Python Export (CSV + GeoJSON)
→ Streamlit + Folium
→ Cloud Run

## Methodology

### Towns
Extracted OSM places tagged as:
- city
- town
- suburb

### Amenities
Included:
- Hospitals
- Clinics
- Schools
- Colleges
- Bus Stations
- Pharmacies

### Accessibility Radius
A 3 km radius was chosen using ST_DWITHIN().

Reason:
- Represents practical local accessibility.
- Large enough to capture nearby services.
- Simple and explainable.

### Accessibility Metrics
For each town:
- Healthcare count
- Education count
- Transit count
- Pharmacy count
- Nearest healthcare distance

### Normalization
Min-max scaling was applied to:
- healthcare_count
- education_count
- transit_count

### Balanced Score (Default)
Healthcare = 40%
Education = 35%
Transit = 25%

### Alternative Profiles
Equal Weight:
- Healthcare 33.3%
- Education 33.3%
- Transit 33.3%

Commuter:
- Healthcare 25%
- Education 25%
- Transit 50%

This demonstrates that livability is a modeling choice rather than an absolute truth.

## Results

### Top 10 Places (Balanced Model)
1. Thycaud (0.866)
2. Kunnukuzhy (0.865)
3. Pulimoodu (0.830)
4. Vellayambalam (0.827)
5. Pattoor (0.805)
6. Thekkumood (0.795)
7. Mankulam (0.785)
8. Vazhuthacaud (0.782)
9. Thampanoor (0.778)
10. Vanchiyoor (0.776)

### Bottom 10 Places (Balanced Model)
- Mangalamdam Town (0.000)
- Velathussery (0.006)
- Mundakai (0.009)
- Aythumchal (0.009)
- Perikkalloor (0.010)
- Attamala (0.012)
- Edamon (0.012)
- Chakkittapara (0.015)
- Kattimoola (0.015)

## Validation Against Reality

### Thrissur
Score: 0.583
Healthcare: 63
Education: 59
Transit: 7

Observation:
Thrissur scored strongly under multiple weighting profiles, supported by high healthcare and education accessibility.

### Kochi / Ernakulam
Score: 0.184
Healthcare: 15
Education: 27
Transit: 2

Observation:
The score appears lower than expected for a major urban area. This likely reflects the town-centroid methodology and the selected OSM amenity definitions rather than the full infrastructure of Kochi.

### Kozhikode
Score: 0.591
Healthcare: 49
Education: 94
Transit: 5

Observation:
Kozhikode performed strongly because of very high education accessibility and strong healthcare access.

### Thiruvananthapuram
Score: 0.607
Healthcare: 65
Education: 70
Transit: 6

Observation:
The score is consistent with Thiruvananthapuram's role as a major healthcare and education center.

## Interactive Application

Features:
- Interactive Kerala map
- Marker popups
- Balanced profile
- Equal-weight profile
- Commuter profile
- Ranking table
- Data gap indicators

## Data Exports

Generated:
- data_sample/kerala_town_scores.csv
- data_sample/kerala_town_scores.geojson

## Known Data Gaps

OpenStreetMap coverage varies by location.

Towns with zero nearby mapped amenities are flagged as potential data gaps rather than being automatically interpreted as low-livability places.

The ranking should be interpreted as an accessibility ranking of mapped OSM places and not as a definitive ranking of Kerala municipalities.

## How to Reproduce

1. Create BigQuery dataset `livability`.
2. Extract Kerala boundary, towns and amenities.
3. Run GIS accessibility analysis using ST_DWITHIN().
4. Generate normalized accessibility metrics.
5. Create weighted livability scores.
6. Export CSV and GeoJSON.
7. Run Streamlit application.
8. Deploy to Cloud Run.

## Technologies

- BigQuery GIS
- OpenStreetMap
- SQL
- Python
- pandas
- Streamlit
- Folium
- Cloud Run
- GeoJSON

## Lessons Learned

1. BigQuery GIS enables powerful spatial analysis using SQL.
2. Livability scores are highly dependent on methodology and weighting choices.
3. Data quality and OSM coverage must be treated carefully.
4. Accessibility indicators are useful but not a complete representation of quality of life.
5. Interactive maps communicate geographic analytics more effectively than static tables.

---

Built as a geospatial analytics portfolio project using BigQuery GIS and Cloud Run.
