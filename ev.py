import streamlit as st
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from shapely.geometry import Point
from sklearn.preprocessing import MinMaxScaler
import numpy as np
from matplotlib.lines import Line2D

class EVDashboard:
    @staticmethod
    @st.cache_data
    def load_data():
        # Load EV station data
        car_data = pd.read_csv('ev_stations_v1.csv')
        
        # Load EV registration data
        ev_registration_data = pd.DataFrame({
            'State': ["AK", "AL", "AR", "CA", "CO", "CT", "DE", "FL", "GA", "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD", "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY"],
            'Registration Count': [2697, 13047, 7108, 1256646, 90083, 31557, 8435, 254878, 92368, 25565, 8501, 99573, 26101, 9031, 11271, 11617, 8150, 7377, 72139, 73768, 50284, 37050, 3590, 26861, 4608, 6920, 47361, 9861, 134753, 10276, 131250, 70164, 959, 50393, 22843, 64361, 70154, 6396, 20873, 1675, 33221, 230125, 39998, 7816, 84936, 152101, 2758, 24943, 1139]
        })
        
        # Load US states shapefile
        url = "https://www2.census.gov/geo/tiger/GENZ2018/shp/cb_2018_us_state_20m.zip"
        states = gpd.read_file(url)
        
        # Convert projection for better centroid calculation
        states = states.to_crs(epsg=2163)
        
        return car_data, ev_registration_data, states

    @staticmethod
    def setup_plot_style():
        # Simplified plot setup with larger figure size
        fig = plt.figure(figsize=(20, 12))  # Adjust this value to increase map size
        ax = fig.add_subplot(1, 1, 1)
        return fig, ax

    @staticmethod
    def create_pricing_map(car_data, states):
        # Clean pricing data
        car_data['EV Pricing'] = car_data['EV Pricing'].replace({'\$': '', ' per kWh': ''}, regex=True)
        car_data['EV Pricing'] = pd.to_numeric(car_data['EV Pricing'], errors='coerce')
        car_data_clean = car_data.dropna(subset=['Longitude', 'Latitude', 'EV Pricing'])
        
        # MinMax Scaling for EV Pricing
        min_price = car_data_clean['EV Pricing'].min()
        max_price = car_data_clean['EV Pricing'].max()

        scaler = MinMaxScaler(feature_range=(0, 1))
        car_data_clean['scaled_price'] = scaler.fit_transform(car_data_clean[['EV Pricing']])

        cmap = plt.cm.viridis
        colors = car_data_clean['scaled_price'].apply(lambda x: cmap(x))
        
        geometry = [Point(xy) for xy in zip(car_data_clean['Longitude'], car_data_clean['Latitude'])]
        ev_gdf = gpd.GeoDataFrame(car_data_clean, geometry=geometry, crs="EPSG:4326")
        
        # Load the US states map zip file
        url = "https://www2.census.gov/geo/tiger/GENZ2018/shp/cb_2018_us_state_20m.zip"
        states = gpd.read_file(url)

        fig, ax = EVDashboard.setup_plot_style()
        states.plot(ax=ax, color='white', edgecolor='black')
        # Plot the EV stations with adjusted sizes and colors
        sc = ax.scatter(ev_gdf.geometry.x, ev_gdf.geometry.y,
                s=car_data_clean['scaled_price'] * 100, c=colors, cmap=cmap, alpha=0.7, edgecolors="k", zorder=5)

        # Add a color bar that shows the EV Pricing range
        cbar = fig.colorbar(sc, ax=ax, orientation='vertical', pad=0.01)
        cbar.set_label('EV Pricing ($/kWh)', fontsize=14)

        x_min, x_max = car_data_clean['Longitude'].min(), car_data_clean['Longitude'].max()
        y_min, y_max = car_data_clean['Latitude'].min(), car_data_clean['Latitude'].max()

        ax.set_xlim(x_min - 15, x_max + 15)
        ax.set_ylim(y_min - 15, y_max + 15)

        plt.title('EV Charging Stations Across the United States (Colored and Sized by Pricing)', fontsize=20, pad=20)
        plt.axis('off')

        # Add state abbreviations as labels
        for idx, row in states.iterrows():
            ax.annotate(
            row['STUSPS'], 
            xy=(row.geometry.centroid.x, row.geometry.centroid.y),
            xytext=(3, 3), textcoords="offset points",
            fontsize=12, ha='center', va='center', 
            color='black', fontweight='bold',
            zorder=10  # Ensure labels appear above other elements
        )

        return fig

    @staticmethod
    def create_ratio_map(car_data, ev_registration_data, states):
        # Calculate ratios
        state_counts = car_data.groupby('State').size().reset_index(name='station_count')
        merged_data = state_counts.merge(ev_registration_data, on='State', how='left')
        merged_data['ratio'] = merged_data['Registration Count'] / merged_data['station_count']
        
        # Create visualization
        fig, ax = EVDashboard.setup_plot_style()
        merged = states.merge(merged_data, left_on='STUSPS', right_on='State', how='left')
        
        merged.plot(column='ratio', 
                   cmap='YlOrRd',
                   legend=True,
                   ax=ax,
                   legend_kwds={'label': 'EVs per Station'})
        
        plt.title('Ratio of EVs to Charging Stations')
        plt.axis('off')

        # Add state abbreviations as labels
        for idx, row in states.iterrows():
            ax.annotate(row['STUSPS'], 
                        xy=(row.geometry.centroid.x, row.geometry.centroid.y),
                        xytext=(3, 3), textcoords="offset points",
                        fontsize=10, ha='center', va='center')

        return fig

    @staticmethod
    def create_charging_level_map(car_data, states):
        # Calculate most common charging level by state
        level_counts = car_data.groupby("State")[
            ["EV Level1 EVSE Num", "EV Level2 EVSE Num", "EV DC Fast Count"]
        ].sum().reset_index()
        
        def most_common_level(row):
            levels = {
                'Level 1': row['EV Level1 EVSE Num'],
                'Level 2': row['EV Level2 EVSE Num'],
                'DC Fast': row['EV DC Fast Count']
            }
            return max(levels, key=levels.get)
        
        level_counts['Most Common'] = level_counts.apply(most_common_level, axis=1)
        
        # Create visualization
        fig, ax = EVDashboard.setup_plot_style()
        merged = states.merge(level_counts, left_on='STUSPS', right_on='State', how='left')
        
        color_map = {'Level 1': 'blue', 'Level 2': 'green', 'DC Fast': 'red'}
        merged['Color'] = merged['Most Common'].map(color_map)
        
        merged.plot(color=merged['Color'], ax=ax)
        
        legend_elements = [Line2D([0], [0], marker='o', color='w', markerfacecolor=c, 
                                markersize=15, label=l)
                         for l, c in color_map.items()]
        ax.legend(handles=legend_elements, loc='upper right')
        
        plt.title('Most Common Charging Level by State')
        plt.axis('off')

        # Add state abbreviations as labels
        for idx, row in states.iterrows():
            ax.annotate(row['STUSPS'], 
                        xy=(row.geometry.centroid.x, row.geometry.centroid.y),
                        xytext=(3, 3), textcoords="offset points",
                        fontsize=10, ha='center', va='center')

        return fig

    @staticmethod
    def create_distribution_map(car_data, states):
        # Calculate station counts
        state_counts = car_data.groupby('State').size().reset_index(name='station_count')
        
        # Create visualization
        fig, ax = EVDashboard.setup_plot_style()
        merged = states.merge(state_counts, left_on='STUSPS', right_on='State', how='left')
        
        merged.plot(column='station_count',
                   cmap='YlOrRd',
                   legend=True,
                   ax=ax,
                   legend_kwds={'label': 'Number of Stations'})
        
        plt.title('Distribution of EV Charging Stations')
        plt.axis('off')
        
        # Add state abbreviations as labels
        for idx, row in states.iterrows():
            ax.annotate(row['STUSPS'], 
                        xy=(row.geometry.centroid.x, row.geometry.centroid.y),
                        xytext=(3, 3), textcoords="offset points",
                        fontsize=10, ha='center', va='center')

        return fig

    @staticmethod
    def show_overview_stats(car_data, ev_registration_data):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Charging Stations", f"{len(car_data):,}")
        with col2:
            st.metric("Total Registered EVs", f"{ev_registration_data['Registration Count'].sum():,}")
        with col3:
            st.metric("States Covered", len(car_data['State'].unique()))

def main():
    # Page config
    st.set_page_config(layout="wide", page_title="EV Charging Stations Dashboard")
    
    # Load data
    car_data, ev_registration_data, states = EVDashboard.load_data()
    
    # Sidebar navigation
    st.sidebar.title('Navigation')
    page = st.sidebar.radio('Select a View', 
        ['Overview',
         'Pricing Analysis',
         'EV to Station Ratio',
         'Charging Levels',
         'Station Distribution'])
    
    # Main content
    st.title('EV Charging Stations Dashboard')
    
    # Add custom CSS to control figure size
    st.markdown("""
        <style>
            .stPlotly, .stMarkdown {
                max-width: 100% !important;
            }
            iframe {
                width: 100% !important;
                height: 1000px !important;  /* Increased height for better visibility */
            }
        </style>
        """, unsafe_allow_html=True)
    
    if page == 'Overview':
        st.write("""
        This dashboard provides comprehensive analysis of EV charging stations across the United States.
        Use the sidebar to navigate between different views:
        
        - **Pricing Analysis**: View charging station prices across the country
        - **EV to Station Ratio**: Compare the number of EVs to available charging stations
        - **Charging Levels**: Analyze the distribution of charging levels
        - **Station Distribution**: See how stations are distributed across states
        """)
        
        EVDashboard.show_overview_stats(car_data, ev_registration_data)
    
    elif page == 'Pricing Analysis':
        st.header('EV Charging Station Pricing')
        fig = EVDashboard.create_pricing_map(car_data, states)
        st.pyplot(fig, use_container_width=True)
        
        st.subheader('Price Statistics')
        price_stats = car_data['EV Pricing'].describe()
        st.write(price_stats)
    
    elif page == 'EV to Station Ratio':
        st.header('EV to Charging Station Ratio')
        fig = EVDashboard.create_ratio_map(car_data, ev_registration_data, states)
        st.pyplot(fig, use_container_width=True)
        
        st.subheader('Top 5 States by EV/Station Ratio')
        ratio_stats = car_data.groupby('State').size().reset_index(name='station_count')
        ratio_stats = ratio_stats.merge(ev_registration_data, on='State')
        ratio_stats['ratio'] = ratio_stats['Registration Count'] / ratio_stats['station_count']
        st.write(ratio_stats.nlargest(5, 'ratio'))
    
    elif page == 'Charging Levels':
        st.header('Charging Levels Analysis')
        fig = EVDashboard.create_charging_level_map(car_data, states)
        st.pyplot(fig, use_container_width=True)
        
        st.subheader('Charging Level Distribution')
        level_counts = car_data[['EV Level1 EVSE Num', 'EV Level2 EVSE Num', 'EV DC Fast Count']].sum()
        st.bar_chart(level_counts)
    
    elif page == 'Station Distribution':
        st.header('Charging Station Distribution')
        fig = EVDashboard.create_distribution_map(car_data, states)
        st.pyplot(fig, use_container_width=True)
        
        st.subheader('Top 10 States by Number of Stations')
        state_stats = car_data.groupby('State').size().sort_values(ascending=False).head(10)
        st.bar_chart(state_stats)

# Run the app
if __name__ == '__main__':
    main()