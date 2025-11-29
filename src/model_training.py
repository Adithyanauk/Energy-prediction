"""
================================================================================
Energy Consumption Forecasting - ML Model Training Pipeline
================================================================================

This module implements machine learning models for energy consumption forecasting
using PySpark MLlib. It includes:

- Linear Regression
- Random Forest Regressor
- Gradient Boosted Trees Regressor

Each model is trained, evaluated, and compared using standard metrics:
- RMSE (Root Mean Square Error)
- MAE (Mean Absolute Error)
- R² (Coefficient of Determination)

Author: Energy Forecasting Team
Date: November 2025
================================================================================
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, avg, abs as spark_abs, sqrt as spark_sqrt, lit
from pyspark.ml import Pipeline
from pyspark.ml.feature import VectorAssembler, StandardScaler
from pyspark.ml.regression import (
    LinearRegression,
    RandomForestRegressor,
    GBTRegressor
)
from pyspark.ml.evaluation import RegressionEvaluator
from pyspark.ml.tuning import CrossValidator, ParamGridBuilder
import os
import json


class ModelTrainingPipeline:
    """
    A comprehensive ML training pipeline for energy consumption forecasting.
    
    This class provides methods for:
    1. Preparing features using VectorAssembler
    2. Training multiple regression models
    3. Evaluating model performance
    4. Saving predictions and model artifacts
    """
    
    def __init__(self, spark_session):
        """
        Initialize the Model Training Pipeline.
        
        Args:
            spark_session: Active SparkSession
        """
        self.spark = spark_session
        self.models = {}
        self.predictions = {}
        self.metrics = {}
        self.feature_cols = None
        self.target_col = None
        self.train_df = None
        self.test_df = None
        
    def prepare_features(self, df, feature_cols, target_col="consumption_kwh"):
        """
        Prepare features for ML training using VectorAssembler.
        
        VectorAssembler combines multiple feature columns into a single
        vector column, which is required by Spark MLlib models.
        
        Args:
            df (DataFrame): Input DataFrame with features
            feature_cols (list): List of feature column names
            target_col (str): Name of the target column
            
        Returns:
            DataFrame: DataFrame with 'features' vector column
        """
        print("\n" + "=" * 60)
        print("PREPARING FEATURES FOR ML")
        print("=" * 60)
        
        self.feature_cols = feature_cols
        self.target_col = target_col
        
        # Verify all feature columns exist
        missing_cols = [c for c in feature_cols if c not in df.columns]
        if missing_cols:
            print(f"[WARNING] Missing columns: {missing_cols}")
            feature_cols = [c for c in feature_cols if c in df.columns]
        
        print(f"Feature columns ({len(feature_cols)}):")
        for i, col_name in enumerate(feature_cols, 1):
            print(f"  {i:2d}. {col_name}")
        print(f"Target column: {target_col}")
        
        # Create VectorAssembler
        assembler = VectorAssembler(
            inputCols=feature_cols,
            outputCol="features_raw",
            handleInvalid="skip"  # Skip rows with invalid values
        )
        
        # Apply VectorAssembler
        df = assembler.transform(df)
        
        # Scale features for better model performance
        scaler = StandardScaler(
            inputCol="features_raw",
            outputCol="features",
            withStd=True,
            withMean=True
        )
        
        scaler_model = scaler.fit(df)
        df = scaler_model.transform(df)
        
        # Rename target column for consistency
        df = df.withColumn("label", col(target_col))
        
        print(f"\n✓ Features assembled and scaled")
        print(f"✓ Total samples: {df.count():,}")
        print("=" * 60)
        
        return df
    
    def train_test_split(self, df, train_ratio=0.8, seed=42):
        """
        Split data into training and testing sets.
        
        For time series data, we use a chronological split to avoid
        data leakage (future data shouldn't train past predictions).
        
        Args:
            df (DataFrame): Input DataFrame
            train_ratio (float): Proportion of data for training
            seed (int): Random seed for reproducibility
            
        Returns:
            tuple: (train_df, test_df)
        """
        print("\n" + "=" * 60)
        print("TRAIN-TEST SPLIT")
        print("=" * 60)
        
        total_count = df.count()
        train_count = int(total_count * train_ratio)
        
        # For time series, we want chronological split
        # Add row number for ordering
        from pyspark.sql.window import Window
        from pyspark.sql.functions import row_number
        
        window = Window.orderBy("timestamp")
        df = df.withColumn("row_num", row_number().over(window))
        
        # Split based on row number
        self.train_df = df.filter(col("row_num") <= train_count).drop("row_num")
        self.test_df = df.filter(col("row_num") > train_count).drop("row_num")
        
        # Cache for faster access
        self.train_df.cache()
        self.test_df.cache()
        
        train_actual = self.train_df.count()
        test_actual = self.test_df.count()
        
        print(f"Total samples: {total_count:,}")
        print(f"Train samples: {train_actual:,} ({train_actual/total_count*100:.1f}%)")
        print(f"Test samples: {test_actual:,} ({test_actual/total_count*100:.1f}%)")
        print("=" * 60)
        
        return self.train_df, self.test_df
    
    def train_linear_regression(self, max_iter=100, reg_param=0.1, elastic_net=0.5):
        """
        Train a Linear Regression model.
        
        Linear Regression assumes a linear relationship between features
        and target. It's fast, interpretable, and serves as a good baseline.
        
        Formula: y = β₀ + β₁x₁ + β₂x₂ + ... + βₙxₙ
        
        Args:
            max_iter (int): Maximum iterations for optimization
            reg_param (float): Regularization parameter (L2)
            elastic_net (float): ElasticNet mixing parameter (0=L2, 1=L1)
            
        Returns:
            Model: Trained Linear Regression model
        """
        print("\n" + "=" * 60)
        print("TRAINING: LINEAR REGRESSION")
        print("=" * 60)
        
        lr = LinearRegression(
            featuresCol="features",
            labelCol="label",
            maxIter=max_iter,
            regParam=reg_param,
            elasticNetParam=elastic_net
        )
        
        print(f"Parameters:")
        print(f"  - Max Iterations: {max_iter}")
        print(f"  - Regularization: {reg_param}")
        print(f"  - ElasticNet Mix: {elastic_net}")
        
        model = lr.fit(self.train_df)
        
        # Get model summary
        print(f"\nModel Coefficients (top 10):")
        coefficients = list(zip(self.feature_cols, model.coefficients.toArray()))
        coefficients_sorted = sorted(coefficients, key=lambda x: abs(x[1]), reverse=True)
        
        for name, coef in coefficients_sorted[:10]:
            print(f"  {name}: {coef:.4f}")
        
        print(f"\nIntercept: {model.intercept:.4f}")
        
        self.models['linear_regression'] = model
        print("✓ Linear Regression model trained")
        print("=" * 60)
        
        return model
    
    def train_random_forest(self, num_trees=100, max_depth=10, seed=42):
        """
        Train a Random Forest Regressor model.
        
        Random Forest is an ensemble of decision trees. It:
        - Handles non-linear relationships
        - Is robust to outliers
        - Provides feature importance
        - Reduces overfitting through bagging
        
        Args:
            num_trees (int): Number of trees in the forest
            max_depth (int): Maximum depth of each tree
            seed (int): Random seed for reproducibility
            
        Returns:
            Model: Trained Random Forest model
        """
        print("\n" + "=" * 60)
        print("TRAINING: RANDOM FOREST REGRESSOR")
        print("=" * 60)
        
        rf = RandomForestRegressor(
            featuresCol="features",
            labelCol="label",
            numTrees=num_trees,
            maxDepth=max_depth,
            seed=seed,
            featureSubsetStrategy="auto"
        )
        
        print(f"Parameters:")
        print(f"  - Number of Trees: {num_trees}")
        print(f"  - Max Depth: {max_depth}")
        print(f"  - Feature Subset Strategy: auto")
        
        model = rf.fit(self.train_df)
        
        # Feature importance
        print(f"\nFeature Importance (top 10):")
        importances = list(zip(self.feature_cols, model.featureImportances.toArray()))
        importances_sorted = sorted(importances, key=lambda x: x[1], reverse=True)
        
        for name, importance in importances_sorted[:10]:
            bar = "█" * int(importance * 50)
            print(f"  {name:20s}: {importance:.4f} {bar}")
        
        self.models['random_forest'] = model
        print("\n✓ Random Forest model trained")
        print("=" * 60)
        
        return model
    
    def train_gradient_boosted_trees(self, max_iter=50, max_depth=5, step_size=0.1, seed=42):
        """
        Train a Gradient Boosted Trees (GBT) Regressor model.
        
        GBT builds trees sequentially, where each tree corrects the
        errors of the previous ones. It typically achieves:
        - High accuracy
        - Good handling of complex patterns
        - Effective feature interactions
        
        Args:
            max_iter (int): Number of boosting iterations
            max_depth (int): Maximum depth of each tree
            step_size (float): Learning rate (shrinkage)
            seed (int): Random seed for reproducibility
            
        Returns:
            Model: Trained GBT model
        """
        print("\n" + "=" * 60)
        print("TRAINING: GRADIENT BOOSTED TREES")
        print("=" * 60)
        
        gbt = GBTRegressor(
            featuresCol="features",
            labelCol="label",
            maxIter=max_iter,
            maxDepth=max_depth,
            stepSize=step_size,
            seed=seed
        )
        
        print(f"Parameters:")
        print(f"  - Max Iterations: {max_iter}")
        print(f"  - Max Depth: {max_depth}")
        print(f"  - Learning Rate: {step_size}")
        
        model = gbt.fit(self.train_df)
        
        # Feature importance
        print(f"\nFeature Importance (top 10):")
        importances = list(zip(self.feature_cols, model.featureImportances.toArray()))
        importances_sorted = sorted(importances, key=lambda x: x[1], reverse=True)
        
        for name, importance in importances_sorted[:10]:
            bar = "█" * int(importance * 50)
            print(f"  {name:20s}: {importance:.4f} {bar}")
        
        self.models['gradient_boosted_trees'] = model
        print("\n✓ Gradient Boosted Trees model trained")
        print("=" * 60)
        
        return model
    
    def evaluate_model(self, model, model_name, test_df=None):
        """
        Evaluate a trained model using multiple metrics.
        
        Metrics computed:
        - RMSE: Root Mean Square Error (penalizes large errors)
        - MAE: Mean Absolute Error (average magnitude of errors)
        - R²: Coefficient of Determination (explained variance)
        
        Args:
            model: Trained ML model
            model_name (str): Name identifier for the model
            test_df (DataFrame): Test data (uses self.test_df if not provided)
            
        Returns:
            dict: Dictionary of evaluation metrics
        """
        if test_df is None:
            test_df = self.test_df
            
        print(f"\n" + "-" * 40)
        print(f"EVALUATING: {model_name.upper()}")
        print("-" * 40)
        
        # Make predictions
        predictions = model.transform(test_df)
        self.predictions[model_name] = predictions
        
        # Calculate metrics
        evaluator_rmse = RegressionEvaluator(
            labelCol="label",
            predictionCol="prediction",
            metricName="rmse"
        )
        
        evaluator_mae = RegressionEvaluator(
            labelCol="label",
            predictionCol="prediction",
            metricName="mae"
        )
        
        evaluator_r2 = RegressionEvaluator(
            labelCol="label",
            predictionCol="prediction",
            metricName="r2"
        )
        
        rmse = evaluator_rmse.evaluate(predictions)
        mae = evaluator_mae.evaluate(predictions)
        r2 = evaluator_r2.evaluate(predictions)
        
        metrics = {
            'model_name': model_name,
            'rmse': round(rmse, 4),
            'mae': round(mae, 4),
            'r2': round(r2, 4)
        }
        
        self.metrics[model_name] = metrics
        
        print(f"  RMSE: {rmse:.4f}")
        print(f"  MAE:  {mae:.4f}")
        print(f"  R²:   {r2:.4f}")
        print("-" * 40)
        
        return metrics
    
    def compare_models(self):
        """
        Compare all trained models and display results.
        
        Returns:
            dict: Metrics for all models
        """
        print("\n" + "=" * 60)
        print("MODEL COMPARISON")
        print("=" * 60)
        
        # Header
        print(f"\n{'Model':<25} {'RMSE':>10} {'MAE':>10} {'R²':>10}")
        print("-" * 55)
        
        best_model = None
        best_r2 = -float('inf')
        
        for name, metrics in self.metrics.items():
            print(f"{name:<25} {metrics['rmse']:>10.4f} {metrics['mae']:>10.4f} {metrics['r2']:>10.4f}")
            
            if metrics['r2'] > best_r2:
                best_r2 = metrics['r2']
                best_model = name
        
        print("-" * 55)
        print(f"\n🏆 Best Model: {best_model} (R² = {best_r2:.4f})")
        print("=" * 60)
        
        return self.metrics
    
    def get_feature_importance(self, model_name="random_forest"):
        """
        Get feature importance from tree-based models.
        
        Args:
            model_name (str): Name of the model
            
        Returns:
            list: List of (feature_name, importance) tuples
        """
        if model_name not in self.models:
            print(f"Model '{model_name}' not found.")
            return []
        
        model = self.models[model_name]
        
        if hasattr(model, 'featureImportances'):
            importances = list(zip(self.feature_cols, model.featureImportances.toArray()))
            return sorted(importances, key=lambda x: x[1], reverse=True)
        else:
            print(f"Model '{model_name}' does not have feature importances.")
            return []
    
    def save_predictions(self, output_path, model_name="gradient_boosted_trees"):
        """
        Save predictions to CSV for Streamlit visualization.
        
        Args:
            output_path (str): Path to save predictions
            model_name (str): Name of the model to use for predictions
        """
        print(f"\nSaving predictions to: {output_path}")
        
        if model_name not in self.predictions:
            print(f"[ERROR] No predictions found for model: {model_name}")
            return
        
        predictions = self.predictions[model_name]
        
        # Select relevant columns
        output_df = predictions.select(
            "timestamp",
            "label",
            "prediction",
            "hour",
            "day_of_week",
            "month"
        ).withColumnRenamed("label", "actual")
        
        # Add temperature if available
        if "temperature_c" in predictions.columns:
            output_df = predictions.select(
                "timestamp",
                "label",
                "prediction",
                "hour",
                "day_of_week",
                "month",
                "temperature_c"
            ).withColumnRenamed("label", "actual")
        
        # Save as single CSV file
        output_df.coalesce(1).write \
            .mode("overwrite") \
            .option("header", "true") \
            .csv(output_path)
        
        print(f"✓ Predictions saved ({output_df.count():,} rows)")
    
    def save_metrics(self, output_path):
        """
        Save model metrics to JSON file.
        
        Args:
            output_path (str): Path to save metrics JSON
        """
        print(f"\nSaving metrics to: {output_path}")
        
        metrics_output = {
            'models': self.metrics,
            'feature_importance': {}
        }
        
        # Add feature importance for tree models
        for model_name in ['random_forest', 'gradient_boosted_trees']:
            if model_name in self.models:
                importance = self.get_feature_importance(model_name)
                metrics_output['feature_importance'][model_name] = [
                    {'feature': f, 'importance': round(i, 4)} 
                    for f, i in importance[:15]
                ]
        
        with open(output_path, 'w') as f:
            json.dump(metrics_output, f, indent=2)
        
        print("✓ Metrics saved")
    
    def save_model(self, model, output_path):
        """
        Save a trained model to disk.
        
        Args:
            model: Trained ML model
            output_path (str): Path to save the model
        """
        model.write().overwrite().save(output_path)
        print(f"✓ Model saved to: {output_path}")


# =============================================================================
# MAIN EXECUTION
# =============================================================================

if __name__ == "__main__":
    """
    Example usage of the Model Training Pipeline.
    """
    
    from spark_etl import SparkETLPipeline
    
    # Initialize ETL pipeline
    etl = SparkETLPipeline("EnergyForecastingML")
    
    try:
        # Initialize Spark
        spark = etl.initialize_spark(memory="4g")
        
        # Check if processed data exists
        data_path = "../data/energy_consumption.csv"
        
        if os.path.exists(data_path):
            # Load and process data
            df = etl.load_with_flexible_schema(data_path, "csv")
            etl.analyze_data_quality()
            cleaned_df = etl.clean_data(datetime_col="datetime", target_col="consumption_kwh")
            featured_df = etl.engineer_features(target_col="consumption_kwh")
            
            # Initialize model training pipeline
            ml_pipeline = ModelTrainingPipeline(spark)
            
            # Prepare features
            feature_cols = etl.get_feature_columns()
            prepared_df = ml_pipeline.prepare_features(
                featured_df, 
                feature_cols, 
                target_col="consumption_kwh"
            )
            
            # Split data
            train_df, test_df = ml_pipeline.train_test_split(prepared_df, train_ratio=0.8)
            
            # Train models
            ml_pipeline.train_linear_regression()
            ml_pipeline.train_random_forest(num_trees=100, max_depth=10)
            ml_pipeline.train_gradient_boosted_trees(max_iter=50, max_depth=5)
            
            # Evaluate models
            for model_name, model in ml_pipeline.models.items():
                ml_pipeline.evaluate_model(model, model_name)
            
            # Compare models
            ml_pipeline.compare_models()
            
            # Save predictions for best model
            ml_pipeline.save_predictions("../outputs/predictions", "gradient_boosted_trees")
            
            # Save metrics
            ml_pipeline.save_metrics("../outputs/metrics.json")
            
        else:
            print("\n[INFO] No data file found. Please run data_generator.py first.")
            
    except Exception as e:
        print(f"\n[ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
        
    finally:
        etl.stop_spark()
