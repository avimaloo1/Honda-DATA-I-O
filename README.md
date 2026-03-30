# Honda-DATA-I-O

# ⚡ EV Charging Stations Dashboard

An interactive data visualization dashboard built with Streamlit that analyzes electric vehicle (EV) charging infrastructure across the United States, including pricing, distribution, and demand gaps.

---

## 🚀 Overview

This project provides a comprehensive analysis of EV charging stations across the U.S. using geospatial data and interactive visualizations.

The dashboard allows users to explore:

* Charging station pricing
* EV demand vs infrastructure availability
* Geographic distribution of stations
* Charging level trends by state

---

## ✨ Features

* 📊 **Interactive Dashboard (Streamlit)**

  * Sidebar navigation between multiple analytical views
  * Responsive, full-width visualizations

* 🗺️ **Geospatial Mapping**

  * U.S. map visualizations using GeoPandas
  * State-level analysis with labeled regions

* 💰 **Pricing Analysis**

  * Stations plotted by price per kWh
  * Color + size encoding for intuitive comparison

* ⚖️ **EV-to-Station Ratio**

  * Identifies infrastructure shortages
  * Highlights high-demand, low-supply regions

* 🔌 **Charging Level Insights**

  * Compares Level 1, Level 2, and DC Fast chargers
  * Displays dominant charging type per state

* 📍 **Station Distribution**

  * Heatmap-style visualization of station density

* 📈 **Summary Metrics**

  * Total stations
  * Total registered EVs
  * States covered

---

## 🛠️ Tech Stack

* **Language:** Python
* **Framework:** Streamlit
* **Libraries:**

  * `pandas` – data manipulation
  * `geopandas` – geospatial analysis
  * `matplotlib` – plotting
  * `shapely` – geometry handling
  * `scikit-learn` – data scaling (MinMaxScaler)
  * `numpy` – numerical operations

---

## 🧩 How It Works

### 1. Data Loading

* EV charging station data loaded from CSV
* EV registration data manually defined per state
* U.S. state boundaries loaded via Census shapefile

---

### 2. Data Processing

* Cleans pricing data (`$/kWh`)
* Aggregates:

  * Stations per state
  * Charging levels
* Computes:

  * EV-to-station ratios

---

### 3. Visualization Modules

#### 💰 Pricing Map

* Stations plotted as points
* Color + size represent charging price
* Uses MinMax scaling for normalization

#### ⚖️ EV-to-Station Ratio Map

* Choropleth map showing demand vs infrastructure
* Higher ratio = more EVs per station (potential shortage)

#### 🔌 Charging Level Map

* States colored by most common charger type:

  * Level 1 (blue)
  * Level 2 (green)
  * DC Fast (red)

#### 📍 Distribution Map

* Heatmap-style choropleth of station counts by state

---

### 4. User Interface

* Sidebar navigation for switching views
* Dynamic charts rendered with `st.pyplot`
* Built-in statistics and rankings (top states, distributions)

---

## ▶️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/ev-dashboard.git
cd ev-dashboard
```

### 2. Install Dependencies

```bash
pip install streamlit pandas geopandas matplotlib shapely scikit-learn numpy
```

### 3. Add Dataset

Place your dataset file in the project directory:

```
ev_stations_v1.csv
```

### 4. Run the App

```bash
streamlit run app.py
```

---

## 📊 Example Insights

* States with high EV adoption but limited infrastructure
* Regional pricing differences for EV charging
* Dominance of Level 2 chargers nationwide
* Uneven distribution of fast-charging stations

---

## ⚠️ Limitations

* Static EV registration dataset (not dynamically updated)
* Pricing data may contain missing or inconsistent values
* Visualization performance depends on dataset size

---

## 🔮 Future Improvements

* Real-time data integration (live APIs)
* Interactive filtering (price range, state selection)
* Time-series analysis of EV growth
* Deployment (Streamlit Cloud / AWS)
* Improved UI with Plotly or Mapbox

---

## 🧠 Key Learning Outcomes

* Building full-stack data dashboards with Streamlit
* Geospatial analysis using GeoPandas
* Data cleaning and transformation
* Visual encoding (color, size, choropleths)
* Combining multiple datasets for insights

---

## 📄 License

This project is open-source and available under the MIT License.

---
