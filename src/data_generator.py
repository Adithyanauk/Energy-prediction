"""
================================================================================
Energy Consumption Dataset Generator
================================================================================

This script generates a realistic synthetic energy consumption dataset for
testing and demonstration purposes.

The generated data simulates:
- Hourly energy consumption patterns
- Temperature variations
- Day/night patterns
- Weekend effects
- Seasonal variations
- Random noise

Dataset Size: 100,000+ rows (configurable)
Time Range: 2 years of hourly data

Author: Energy Forecasting Team
Date: November 2025
================================================================================
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os


def generate_energy_dataset(
    start_date="2022-01-01",
    num_days=730,  # 2 years
    num_buildings=3,
    output_path="../data/energy_consumption.csv",
    seed=42
):
    """
    Generate a realistic synthetic energy consumption dataset.
    
    The dataset incorporates multiple realistic patterns:
    
    1. Daily Pattern:
       - Low consumption at night (00:00-06:00)
       - Peak during business hours (09:00-17:00)
       - Evening decline (18:00-23:00)
    
    2. Weekly Pattern:
       - Reduced consumption on weekends
    
    3. Seasonal Pattern:
       - Higher consumption in summer (cooling) and winter (heating)
       - Lower in spring and autumn
    
    4. Temperature Correlation:
       - Energy consumption increases with extreme temperatures
    
    Args:
        start_date (str): Start date for the dataset
        num_days (int): Number of days to generate
        num_buildings (int): Number of building IDs to include
        output_path (str): Path to save the CSV file
        seed (int): Random seed for reproducibility
        
    Returns:
        pd.DataFrame: Generated dataset
    """
    np.random.seed(seed)
    
    print("=" * 60)
    print("GENERATING ENERGY CONSUMPTION DATASET")
    print("=" * 60)
    
    # Create date range with hourly frequency
    start = pd.to_datetime(start_date)
    end = start + timedelta(days=num_days)
    date_range = pd.date_range(start=start, end=end, freq='H')[:-1]
    
    print(f"Date Range: {start_date} to {end.strftime('%Y-%m-%d')}")
    print(f"Total Hours: {len(date_range):,}")
    print(f"Buildings: {num_buildings}")
    
    records = []
    
    for building_id in range(1, num_buildings + 1):
        building_name = f"BLDG_{building_id:03d}"
        
        # Base consumption varies by building
        base_consumption = 50 + building_id * 20  # kWh
        
        for dt in date_range:
            # Extract time components
            hour = dt.hour
            day_of_week = dt.dayofweek  # 0=Monday, 6=Sunday
            month = dt.month
            day_of_year = dt.dayofyear
            
            # ==========================================
            # 1. DAILY PATTERN (Hour of Day)
            # ==========================================
            if 0 <= hour < 6:
                # Night: low consumption
                hourly_factor = 0.4 + np.random.uniform(-0.05, 0.05)
            elif 6 <= hour < 9:
                # Morning ramp-up
                hourly_factor = 0.6 + (hour - 6) * 0.1 + np.random.uniform(-0.05, 0.05)
            elif 9 <= hour < 17:
                # Business hours: peak
                hourly_factor = 1.0 + np.random.uniform(-0.1, 0.1)
            elif 17 <= hour < 21:
                # Evening decline
                hourly_factor = 0.8 - (hour - 17) * 0.05 + np.random.uniform(-0.05, 0.05)
            else:
                # Late evening
                hourly_factor = 0.5 + np.random.uniform(-0.05, 0.05)
            
            # ==========================================
            # 2. WEEKLY PATTERN (Day of Week)
            # ==========================================
            if day_of_week >= 5:  # Weekend
                weekly_factor = 0.6 + np.random.uniform(-0.1, 0.1)
            else:  # Weekday
                weekly_factor = 1.0 + np.random.uniform(-0.05, 0.05)
            
            # ==========================================
            # 3. SEASONAL PATTERN (Month)
            # ==========================================
            # Use sine wave for seasonal variation
            seasonal_factor = 1.0 + 0.3 * np.sin(2 * np.pi * (month - 1) / 12 - np.pi/2)
            
            # ==========================================
            # 4. TEMPERATURE SIMULATION
            # ==========================================
            # Base temperature varies by season
            base_temp = 15 + 15 * np.sin(2 * np.pi * (day_of_year - 80) / 365)
            
            # Daily variation
            daily_temp_var = 5 * np.sin(2 * np.pi * (hour - 6) / 24)
            
            # Random variation
            random_temp = np.random.normal(0, 3)
            
            temperature = base_temp + daily_temp_var + random_temp
            temperature = round(temperature, 1)
            
            # ==========================================
            # 5. TEMPERATURE IMPACT ON CONSUMPTION
            # ==========================================
            # Consumption increases when temperature deviates from comfort zone (18-22°C)
            comfort_zone_low = 18
            comfort_zone_high = 22
            
            if temperature < comfort_zone_low:
                # Heating needed
                temp_factor = 1.0 + 0.03 * (comfort_zone_low - temperature)
            elif temperature > comfort_zone_high:
                # Cooling needed
                temp_factor = 1.0 + 0.05 * (temperature - comfort_zone_high)
            else:
                # Comfort zone
                temp_factor = 1.0
            
            # ==========================================
            # 6. HUMIDITY SIMULATION
            # ==========================================
            # Humidity inversely related to temperature
            humidity = 70 - 0.5 * temperature + np.random.normal(0, 10)
            humidity = max(20, min(100, humidity))
            humidity = round(humidity, 1)
            
            # ==========================================
            # 7. HOLIDAY SIMULATION
            # ==========================================
            # Major holidays (simplified)
            is_holiday = 0
            if (month == 1 and dt.day == 1) or \
               (month == 12 and dt.day in [24, 25, 26, 31]) or \
               (month == 7 and dt.day == 4):
                is_holiday = 1
            
            holiday_factor = 0.5 if is_holiday else 1.0
            
            # ==========================================
            # 8. CALCULATE FINAL CONSUMPTION
            # ==========================================
            consumption = (
                base_consumption *
                hourly_factor *
                weekly_factor *
                seasonal_factor *
                temp_factor *
                holiday_factor
            )
            
            # Add random noise
            noise = np.random.normal(0, base_consumption * 0.05)
            consumption = max(10, consumption + noise)
            consumption = round(consumption, 2)
            
            # Create record
            record = {
                'datetime': dt.strftime('%Y-%m-%d %H:%M:%S'),
                'consumption_kwh': consumption,
                'temperature_c': temperature,
                'humidity_percent': humidity,
                'day_of_week': day_of_week + 1,  # 1-7 format
                'is_holiday': is_holiday,
                'building_id': building_name
            }
            
            records.append(record)
    
    # Create DataFrame
    df = pd.DataFrame(records)
    
    # Shuffle to simulate real-world data collection
    # (Comment out if you want chronological order)
    # df = df.sample(frac=1, random_state=seed).reset_index(drop=True)
    
    print(f"\n✓ Generated {len(df):,} records")
    
    # Show statistics
    print("\nDataset Statistics:")
    print("-" * 40)
    print(f"Consumption (kWh):")
    print(f"  Min:    {df['consumption_kwh'].min():.2f}")
    print(f"  Max:    {df['consumption_kwh'].max():.2f}")
    print(f"  Mean:   {df['consumption_kwh'].mean():.2f}")
    print(f"  Std:    {df['consumption_kwh'].std():.2f}")
    print(f"\nTemperature (°C):")
    print(f"  Min:    {df['temperature_c'].min():.1f}")
    print(f"  Max:    {df['temperature_c'].max():.1f}")
    print(f"  Mean:   {df['temperature_c'].mean():.1f}")
    print(f"\nDate Range:")
    print(f"  Start:  {df['datetime'].min()}")
    print(f"  End:    {df['datetime'].max()}")
    
    # Save to CSV
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    
    print(f"\n✓ Dataset saved to: {output_path}")
    print(f"✓ File size: {os.path.getsize(output_path) / (1024*1024):.2f} MB")
    print("=" * 60)
    
    return df


def generate_sample_predictions(df, output_path="../outputs/predictions.csv"):
    """
    Generate sample predictions for testing Streamlit dashboard.
    
    This function creates mock predictions that can be used to test
    the visualization dashboard before running the full ML pipeline.
    
    Args:
        df (pd.DataFrame): Original dataset
        output_path (str): Path to save predictions
        
    Returns:
        pd.DataFrame: Predictions DataFrame
    """
    print("\n" + "=" * 60)
    print("GENERATING SAMPLE PREDICTIONS")
    print("=" * 60)
    
    # Take last 20% as "test" data
    split_idx = int(len(df) * 0.8)
    test_df = df.iloc[split_idx:].copy()
    
    # Generate predictions with some noise
    np.random.seed(42)
    noise = np.random.normal(0, test_df['consumption_kwh'].std() * 0.1, len(test_df))
    test_df['prediction'] = test_df['consumption_kwh'] + noise
    test_df['prediction'] = test_df['prediction'].clip(lower=0)
    test_df['actual'] = test_df['consumption_kwh']
    
    # Add hour, day_of_week, month columns
    test_df['datetime'] = pd.to_datetime(test_df['datetime'])
    test_df['hour'] = test_df['datetime'].dt.hour
    test_df['day_of_week'] = test_df['datetime'].dt.dayofweek + 1
    test_df['month'] = test_df['datetime'].dt.month
    test_df['timestamp'] = test_df['datetime'].dt.strftime('%Y-%m-%d %H:%M:%S')
    
    # Select output columns
    output_df = test_df[['timestamp', 'actual', 'prediction', 'hour', 
                         'day_of_week', 'month', 'temperature_c']].copy()
    
    # Save
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    output_df.to_csv(output_path, index=False)
    
    print(f"✓ Predictions saved: {len(output_df):,} rows")
    print(f"✓ Path: {output_path}")
    print("=" * 60)
    
    return output_df


def generate_sample_metrics(output_path="../outputs/metrics.json"):
    """
    Generate sample model metrics for testing.
    
    Args:
        output_path (str): Path to save metrics JSON
    """
    import json
    
    metrics = {
        "models": {
            "linear_regression": {
                "model_name": "linear_regression",
                "rmse": 12.3456,
                "mae": 8.7654,
                "r2": 0.8234
            },
            "random_forest": {
                "model_name": "random_forest",
                "rmse": 9.8765,
                "mae": 6.5432,
                "r2": 0.8976
            },
            "gradient_boosted_trees": {
                "model_name": "gradient_boosted_trees",
                "rmse": 8.4321,
                "mae": 5.6789,
                "r2": 0.9123
            }
        },
        "feature_importance": {
            "random_forest": [
                {"feature": "lag_1h", "importance": 0.2534},
                {"feature": "rolling_mean_24h", "importance": 0.1876},
                {"feature": "hour", "importance": 0.1543},
                {"feature": "temperature_c", "importance": 0.1234},
                {"feature": "lag_24h", "importance": 0.0987},
                {"feature": "day_of_week", "importance": 0.0765},
                {"feature": "rolling_mean_7d", "importance": 0.0543},
                {"feature": "month", "importance": 0.0432},
                {"feature": "is_weekend", "importance": 0.0321},
                {"feature": "humidity_percent", "importance": 0.0234}
            ],
            "gradient_boosted_trees": [
                {"feature": "lag_1h", "importance": 0.2876},
                {"feature": "rolling_mean_24h", "importance": 0.2012},
                {"feature": "hour", "importance": 0.1654},
                {"feature": "temperature_c", "importance": 0.1123},
                {"feature": "lag_24h", "importance": 0.0876},
                {"feature": "day_of_week", "importance": 0.0654},
                {"feature": "rolling_mean_7d", "importance": 0.0432},
                {"feature": "month", "importance": 0.0321},
                {"feature": "is_weekend", "importance": 0.0234},
                {"feature": "humidity_percent", "importance": 0.0187}
            ]
        }
    }
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(metrics, f, indent=2)
    
    print(f"✓ Metrics saved to: {output_path}")


# =============================================================================
# MAIN EXECUTION
# =============================================================================

if __name__ == "__main__":
    # Generate the main dataset
    df = generate_energy_dataset(
        start_date="2022-01-01",
        num_days=730,  # 2 years
        num_buildings=3,  # Creates ~52,560 * 3 = ~157,000 rows
        output_path="../data/energy_consumption.csv"
    )
    
    # Generate sample predictions for Streamlit testing
    generate_sample_predictions(df, "../outputs/predictions.csv")
    
    # Generate sample metrics
    generate_sample_metrics("../outputs/metrics.json")
    
    print("\n" + "=" * 60)
    print("DATA GENERATION COMPLETE!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Run the PySpark ETL pipeline: python spark_etl.py")
    print("2. Run the ML training: python model_training.py")
    print("3. Launch Streamlit dashboard: streamlit run streamlit_app.py")
    print("=" * 60)
