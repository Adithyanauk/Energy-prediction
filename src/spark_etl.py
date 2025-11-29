"""
================================================================================
Energy Consumption Forecasting - PySpark ETL Pipeline
================================================================================

This module handles the complete ETL (Extract, Transform, Load) pipeline for
processing large-scale energy consumption data using Apache PySpark.

Features:
- Spark Session initialization with optimized configurations
- Large dataset loading (CSV/JSON/Parquet)
- Data cleaning and validation
- Timestamp parsing and feature engineering
- Lag features and rolling statistics computation

Author: Energy Forecasting Team
Date: November 2025
================================================================================
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, hour, dayofweek, dayofmonth, month, year, 
    lag, avg, when, isnan, isnull, count, lit,
    to_timestamp, unix_timestamp, from_unixtime,
    weekofyear, quarter, sin, cos, radians
)
from pyspark.sql.window import Window
from pyspark.sql.types import (
    StructType, StructField, StringType, DoubleType, 
    TimestampType, IntegerType
)
import os


class SparkETLPipeline:
    """
    A comprehensive ETL pipeline for energy consumption data processing.
    
    This class provides methods for:
    1. Initializing Spark with optimized configurations for big data
    2. Loading datasets from various formats (CSV, JSON, Parquet)
    3. Cleaning and validating data quality
    4. Engineering temporal and statistical features
    5. Preparing data for ML model training
    """
    
    def __init__(self, app_name="EnergyConsumptionForecasting"):
        """
        Initialize the Spark ETL Pipeline.
        
        Args:
            app_name (str): Name of the Spark application
        """
        self.app_name = app_name
        self.spark = None
        self.raw_df = None
        self.cleaned_df = None
        self.featured_df = None
        
    def initialize_spark(self, memory="4g", cores="*"):
        """
        Initialize SparkSession with optimized configurations for big data processing.
        
        This method sets up Spark with:
        - Adaptive query execution for performance optimization
        - Broadcast join thresholds for efficient joins
        - Memory configurations for large datasets
        
        Args:
            memory (str): Driver memory allocation (default: "4g")
            cores (str): Number of cores to use ("*" for all available)
            
        Returns:
            SparkSession: Configured Spark session
        """
        print("=" * 60)
        print("INITIALIZING SPARK SESSION")
        print("=" * 60)
        
        self.spark = SparkSession.builder \
            .appName(self.app_name) \
            .master(f"local[{cores}]") \
            .config("spark.driver.memory", memory) \
            .config("spark.sql.adaptive.enabled", "true") \
            .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
            .config("spark.sql.shuffle.partitions", "200") \
            .config("spark.sql.broadcastTimeout", "600") \
            .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
            .config("spark.sql.execution.arrow.pyspark.enabled", "true") \
            .getOrCreate()
        
        # Set log level to reduce verbosity
        self.spark.sparkContext.setLogLevel("WARN")
        
        print(f"✓ Spark Version: {self.spark.version}")
        print(f"✓ App Name: {self.app_name}")
        print(f"✓ Master: local[{cores}]")
        print(f"✓ Driver Memory: {memory}")
        print("=" * 60)
        
        return self.spark
    
    def define_schema(self):
        """
        Define the expected schema for energy consumption data.
        
        This explicit schema definition improves:
        - Data loading performance (no schema inference)
        - Type safety and validation
        - Memory efficiency
        
        Returns:
            StructType: PySpark schema definition
        """
        schema = StructType([
            StructField("datetime", StringType(), True),
            StructField("consumption_kwh", DoubleType(), True),
            StructField("temperature_c", DoubleType(), True),
            StructField("humidity_percent", DoubleType(), True),
            StructField("day_of_week", IntegerType(), True),
            StructField("is_holiday", IntegerType(), True),
            StructField("building_id", StringType(), True)
        ])
        return schema
    
    def load_dataset(self, file_path, file_format="csv", use_schema=True):
        """
        Load dataset from various file formats with optimized settings.
        
        Supports:
        - CSV: Comma-separated values with header
        - JSON: JavaScript Object Notation
        - Parquet: Columnar storage format (most efficient)
        
        Args:
            file_path (str): Path to the data file or directory
            file_format (str): Format of the file (csv, json, parquet)
            use_schema (bool): Whether to use predefined schema
            
        Returns:
            DataFrame: Loaded PySpark DataFrame
        """
        print("\n" + "=" * 60)
        print("LOADING DATASET")
        print("=" * 60)
        print(f"File Path: {file_path}")
        print(f"Format: {file_format.upper()}")
        
        if file_format.lower() == "csv":
            if use_schema:
                self.raw_df = self.spark.read \
                    .option("header", "true") \
                    .option("inferSchema", "false") \
                    .schema(self.define_schema()) \
                    .csv(file_path)
            else:
                self.raw_df = self.spark.read \
                    .option("header", "true") \
                    .option("inferSchema", "true") \
                    .csv(file_path)
                    
        elif file_format.lower() == "json":
            self.raw_df = self.spark.read.json(file_path)
            
        elif file_format.lower() == "parquet":
            self.raw_df = self.spark.read.parquet(file_path)
            
        else:
            raise ValueError(f"Unsupported format: {file_format}")
        
        # Cache for performance if dataset is not too large
        row_count = self.raw_df.count()
        col_count = len(self.raw_df.columns)
        
        print(f"✓ Rows Loaded: {row_count:,}")
        print(f"✓ Columns: {col_count}")
        print(f"✓ Schema:")
        self.raw_df.printSchema()
        print("=" * 60)
        
        return self.raw_df
    
    def load_with_flexible_schema(self, file_path, file_format="csv"):
        """
        Load dataset with flexible schema detection for real-world datasets.
        
        This method is designed to handle various dataset formats from
        sources like Kaggle or UCI ML Repository.
        
        Args:
            file_path (str): Path to the data file
            file_format (str): Format of the file
            
        Returns:
            DataFrame: Loaded PySpark DataFrame
        """
        print("\n" + "=" * 60)
        print("LOADING DATASET WITH FLEXIBLE SCHEMA")
        print("=" * 60)
        
        if file_format.lower() == "csv":
            self.raw_df = self.spark.read \
                .option("header", "true") \
                .option("inferSchema", "true") \
                .option("multiLine", "true") \
                .option("escape", '"') \
                .csv(file_path)
        else:
            self.raw_df = self.load_dataset(file_path, file_format, use_schema=False)
        
        row_count = self.raw_df.count()
        print(f"✓ Rows Loaded: {row_count:,}")
        print(f"✓ Columns: {self.raw_df.columns}")
        self.raw_df.printSchema()
        
        return self.raw_df
    
    def analyze_data_quality(self, df=None):
        """
        Perform comprehensive data quality analysis.
        
        Analyzes:
        - Missing values per column
        - Data type consistency
        - Value distributions
        - Potential outliers
        
        Args:
            df (DataFrame): DataFrame to analyze (uses raw_df if not provided)
            
        Returns:
            dict: Data quality metrics
        """
        if df is None:
            df = self.raw_df
            
        print("\n" + "=" * 60)
        print("DATA QUALITY ANALYSIS")
        print("=" * 60)
        
        total_rows = df.count()
        quality_metrics = {}
        
        for column in df.columns:
            # Count nulls and NaNs
            null_count = df.filter(
                col(column).isNull() | isnan(col(column))
            ).count() if df.schema[column].dataType in [DoubleType()] else \
                df.filter(col(column).isNull()).count()
            
            null_percent = (null_count / total_rows) * 100
            
            quality_metrics[column] = {
                'null_count': null_count,
                'null_percent': round(null_percent, 2),
                'data_type': str(df.schema[column].dataType)
            }
            
            print(f"  {column}:")
            print(f"    - Nulls: {null_count:,} ({null_percent:.2f}%)")
            print(f"    - Type: {df.schema[column].dataType}")
        
        print("=" * 60)
        return quality_metrics
    
    def clean_data(self, df=None, datetime_col="datetime", target_col="consumption_kwh"):
        """
        Clean the dataset by handling missing values and outliers.
        
        Cleaning steps:
        1. Remove rows with null target values
        2. Fill numeric nulls with column median
        3. Parse datetime column
        4. Remove statistical outliers (beyond 3 std deviations)
        5. Sort by datetime
        
        Args:
            df (DataFrame): DataFrame to clean
            datetime_col (str): Name of the datetime column
            target_col (str): Name of the target variable column
            
        Returns:
            DataFrame: Cleaned DataFrame
        """
        if df is None:
            df = self.raw_df
            
        print("\n" + "=" * 60)
        print("DATA CLEANING")
        print("=" * 60)
        
        initial_count = df.count()
        print(f"Initial row count: {initial_count:,}")
        
        # Step 1: Remove rows with null target values
        print("\n[Step 1] Removing null target values...")
        df = df.filter(col(target_col).isNotNull())
        after_null_removal = df.count()
        print(f"  Removed {initial_count - after_null_removal:,} rows with null targets")
        
        # Step 2: Parse datetime column
        print("\n[Step 2] Parsing datetime column...")
        # Try multiple datetime formats
        df = df.withColumn(
            "timestamp",
            to_timestamp(col(datetime_col), "yyyy-MM-dd HH:mm:ss")
        )
        
        # If first format failed, try alternatives
        null_timestamps = df.filter(col("timestamp").isNull()).count()
        if null_timestamps > 0:
            # Try ISO format
            df = df.withColumn(
                "timestamp",
                when(col("timestamp").isNull(),
                     to_timestamp(col(datetime_col), "yyyy-MM-dd'T'HH:mm:ss"))
                .otherwise(col("timestamp"))
            )
        
        # Filter out unparseable timestamps
        df = df.filter(col("timestamp").isNotNull())
        after_timestamp = df.count()
        print(f"  Parsed {after_timestamp:,} valid timestamps")
        
        # Step 3: Handle numeric nulls with forward fill / median
        print("\n[Step 3] Handling missing numeric values...")
        numeric_cols = [f.name for f in df.schema.fields 
                       if str(f.dataType) in ['DoubleType()', 'IntegerType()', 'FloatType()']
                       and f.name != target_col]
        
        for num_col in numeric_cols:
            if num_col in df.columns:
                # Calculate median for filling
                median_val = df.approxQuantile(num_col, [0.5], 0.01)
                if median_val:
                    df = df.fillna({num_col: median_val[0]})
                    print(f"  Filled nulls in '{num_col}' with median: {median_val[0]:.2f}")
        
        # Step 4: Remove outliers using IQR method
        print("\n[Step 4] Removing outliers...")
        quantiles = df.approxQuantile(target_col, [0.01, 0.99], 0.01)
        if len(quantiles) == 2:
            lower_bound, upper_bound = quantiles
            df = df.filter(
                (col(target_col) >= lower_bound) & 
                (col(target_col) <= upper_bound)
            )
            after_outliers = df.count()
            print(f"  Removed {after_timestamp - after_outliers:,} outlier rows")
            print(f"  Valid range: [{lower_bound:.2f}, {upper_bound:.2f}]")
        
        # Step 5: Sort by timestamp
        print("\n[Step 5] Sorting by timestamp...")
        df = df.orderBy("timestamp")
        
        final_count = df.count()
        print(f"\n✓ Final row count: {final_count:,}")
        print(f"✓ Data retention: {(final_count/initial_count)*100:.1f}%")
        print("=" * 60)
        
        self.cleaned_df = df
        return df
    
    def engineer_features(self, df=None, target_col="consumption_kwh"):
        """
        Engineer features for energy consumption forecasting.
        
        Features created:
        
        Temporal Features:
        - hour: Hour of day (0-23)
        - day_of_week: Day of week (1-7)
        - day_of_month: Day of month (1-31)
        - month: Month of year (1-12)
        - quarter: Quarter of year (1-4)
        - week_of_year: Week number (1-52)
        - is_weekend: Binary weekend indicator
        
        Cyclical Features (for capturing periodicity):
        - hour_sin, hour_cos: Cyclical hour encoding
        - month_sin, month_cos: Cyclical month encoding
        
        Lag Features:
        - lag_1h, lag_24h, lag_168h: Historical consumption
        
        Rolling Statistics:
        - rolling_mean_24h: 24-hour rolling average
        - rolling_std_24h: 24-hour rolling standard deviation
        
        Args:
            df (DataFrame): Input DataFrame
            target_col (str): Name of the target column
            
        Returns:
            DataFrame: DataFrame with engineered features
        """
        if df is None:
            df = self.cleaned_df
            
        print("\n" + "=" * 60)
        print("FEATURE ENGINEERING")
        print("=" * 60)
        
        # -----------------------------
        # TEMPORAL FEATURES
        # -----------------------------
        print("\n[1] Creating temporal features...")
        
        df = df.withColumn("hour", hour(col("timestamp")))
        df = df.withColumn("day_of_week", dayofweek(col("timestamp")))
        df = df.withColumn("day_of_month", dayofmonth(col("timestamp")))
        df = df.withColumn("month", month(col("timestamp")))
        df = df.withColumn("year", year(col("timestamp")))
        df = df.withColumn("quarter", quarter(col("timestamp")))
        df = df.withColumn("week_of_year", weekofyear(col("timestamp")))
        
        # Weekend indicator (Saturday=7, Sunday=1 in Spark)
        df = df.withColumn(
            "is_weekend",
            when((col("day_of_week") == 1) | (col("day_of_week") == 7), 1).otherwise(0)
        )
        
        print("  ✓ hour, day_of_week, day_of_month, month, year")
        print("  ✓ quarter, week_of_year, is_weekend")
        
        # -----------------------------
        # CYCLICAL FEATURES
        # -----------------------------
        print("\n[2] Creating cyclical features...")
        
        # Hour encoding (24-hour cycle)
        df = df.withColumn("hour_sin", sin(2 * 3.14159 * col("hour") / 24))
        df = df.withColumn("hour_cos", cos(2 * 3.14159 * col("hour") / 24))
        
        # Month encoding (12-month cycle)
        df = df.withColumn("month_sin", sin(2 * 3.14159 * col("month") / 12))
        df = df.withColumn("month_cos", cos(2 * 3.14159 * col("month") / 12))
        
        # Day of week encoding (7-day cycle)
        df = df.withColumn("dow_sin", sin(2 * 3.14159 * col("day_of_week") / 7))
        df = df.withColumn("dow_cos", cos(2 * 3.14159 * col("day_of_week") / 7))
        
        print("  ✓ hour_sin, hour_cos (24-hour cycle)")
        print("  ✓ month_sin, month_cos (12-month cycle)")
        print("  ✓ dow_sin, dow_cos (7-day cycle)")
        
        # -----------------------------
        # LAG FEATURES
        # -----------------------------
        print("\n[3] Creating lag features...")
        
        # Define window for lag calculations
        window_spec = Window.orderBy("timestamp")
        
        # Lag features: 1 hour, 24 hours, 1 week
        df = df.withColumn("lag_1h", lag(col(target_col), 1).over(window_spec))
        df = df.withColumn("lag_24h", lag(col(target_col), 24).over(window_spec))
        df = df.withColumn("lag_168h", lag(col(target_col), 168).over(window_spec))  # 1 week
        
        print("  ✓ lag_1h (1 hour ago)")
        print("  ✓ lag_24h (24 hours ago)")
        print("  ✓ lag_168h (1 week ago)")
        
        # -----------------------------
        # ROLLING STATISTICS
        # -----------------------------
        print("\n[4] Creating rolling statistics...")
        
        # 24-hour rolling window
        rolling_window_24h = Window.orderBy("timestamp").rowsBetween(-24, -1)
        
        df = df.withColumn(
            "rolling_mean_24h", 
            avg(col(target_col)).over(rolling_window_24h)
        )
        
        # 7-day rolling window  
        rolling_window_7d = Window.orderBy("timestamp").rowsBetween(-168, -1)
        
        df = df.withColumn(
            "rolling_mean_7d",
            avg(col(target_col)).over(rolling_window_7d)
        )
        
        print("  ✓ rolling_mean_24h (24-hour moving average)")
        print("  ✓ rolling_mean_7d (7-day moving average)")
        
        # -----------------------------
        # HANDLE NULLS FROM LAG/ROLLING
        # -----------------------------
        print("\n[5] Handling null values from lag operations...")
        
        # Fill lag nulls with the first available value
        lag_cols = ["lag_1h", "lag_24h", "lag_168h", "rolling_mean_24h", "rolling_mean_7d"]
        
        for lag_col in lag_cols:
            # Fill with column mean as fallback
            mean_val = df.filter(col(lag_col).isNotNull()) \
                        .agg(avg(lag_col)).collect()[0][0]
            if mean_val:
                df = df.fillna({lag_col: mean_val})
        
        # Remove any remaining nulls
        initial_count = df.count()
        df = df.dropna()
        final_count = df.count()
        
        print(f"  Removed {initial_count - final_count:,} rows with null features")
        
        # -----------------------------
        # SUMMARY
        # -----------------------------
        print("\n" + "-" * 40)
        print("FEATURE ENGINEERING COMPLETE")
        print("-" * 40)
        print(f"Total features created: {len(df.columns)}")
        print(f"Final dataset size: {final_count:,} rows")
        print("\nFeature columns:")
        for i, col_name in enumerate(df.columns, 1):
            print(f"  {i:2d}. {col_name}")
        print("=" * 60)
        
        self.featured_df = df
        return df
    
    def get_feature_columns(self):
        """
        Get the list of feature columns for model training.
        
        Returns:
            list: List of feature column names
        """
        feature_cols = [
            "hour", "day_of_week", "day_of_month", "month", "quarter",
            "week_of_year", "is_weekend",
            "hour_sin", "hour_cos", "month_sin", "month_cos",
            "dow_sin", "dow_cos",
            "lag_1h", "lag_24h", "lag_168h",
            "rolling_mean_24h", "rolling_mean_7d"
        ]
        
        # Add temperature if available
        if self.featured_df is not None and "temperature_c" in self.featured_df.columns:
            feature_cols.append("temperature_c")
            
        if self.featured_df is not None and "humidity_percent" in self.featured_df.columns:
            feature_cols.append("humidity_percent")
            
        return feature_cols
    
    def save_processed_data(self, output_path, format="parquet"):
        """
        Save the processed data for later use.
        
        Args:
            output_path (str): Path to save the data
            format (str): Output format (parquet, csv)
        """
        if self.featured_df is None:
            raise ValueError("No processed data available. Run the pipeline first.")
        
        print(f"\nSaving processed data to: {output_path}")
        
        if format == "parquet":
            self.featured_df.write.mode("overwrite").parquet(output_path)
        elif format == "csv":
            self.featured_df.write.mode("overwrite").option("header", "true").csv(output_path)
        
        print("✓ Data saved successfully!")
    
    def stop_spark(self):
        """Stop the Spark session."""
        if self.spark:
            self.spark.stop()
            print("\n✓ Spark session stopped.")


# =============================================================================
# MAIN EXECUTION
# =============================================================================

if __name__ == "__main__":
    """
    Example usage of the ETL pipeline.
    
    This demonstrates the complete workflow for processing energy consumption data.
    """
    
    # Initialize the pipeline
    pipeline = SparkETLPipeline("EnergyConsumptionETL")
    
    try:
        # Step 1: Initialize Spark
        spark = pipeline.initialize_spark(memory="4g", cores="*")
        
        # Step 2: Load the dataset
        # For demo, we'll create sample data if no file exists
        data_path = "../data/energy_consumption.csv"
        
        if os.path.exists(data_path):
            df = pipeline.load_with_flexible_schema(data_path, "csv")
        else:
            print("\n[INFO] No data file found. Please run data_generator.py first.")
            print("Or download a dataset from the recommended sources in README.md")
            
        # Step 3: Analyze data quality
        # quality_metrics = pipeline.analyze_data_quality()
        
        # Step 4: Clean the data
        # cleaned_df = pipeline.clean_data(datetime_col="datetime", target_col="consumption_kwh")
        
        # Step 5: Engineer features
        # featured_df = pipeline.engineer_features(target_col="consumption_kwh")
        
        # Step 6: Save processed data
        # pipeline.save_processed_data("../data/processed", format="parquet")
        
    except Exception as e:
        print(f"\n[ERROR] {str(e)}")
        
    finally:
        # Always stop Spark
        pipeline.stop_spark()
