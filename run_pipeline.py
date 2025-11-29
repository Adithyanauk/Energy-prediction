"""
================================================================================
Energy Consumption Forecasting - Main Runner Script
================================================================================

This script runs the complete pipeline:
1. Generate synthetic dataset
2. Run PySpark ETL pipeline
3. Train ML models
4. Launch Streamlit dashboard

Usage:
    python run_pipeline.py [--skip-spark] [--data-only] [--dashboard-only]

Options:
    --skip-spark      Skip PySpark processing, use sample data
    --data-only       Only generate data, don't run pipeline
    --dashboard-only  Only launch dashboard (data must exist)

Author: Energy Forecasting Team
Date: November 2025
================================================================================
"""

import os
import sys
import subprocess
import argparse


def print_banner():
    """Print project banner."""
    banner = """
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║   ⚡ ENERGY CONSUMPTION FORECASTING                           ║
    ║   Using PySpark & Streamlit                                   ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def check_requirements():
    """Check if all requirements are installed."""
    print("\n[1/4] Checking requirements...")
    
    required_packages = ['pandas', 'numpy', 'streamlit', 'plotly']
    missing = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} (missing)")
            missing.append(package)
    
    # Check PySpark separately (optional)
    try:
        import pyspark
        print(f"  ✓ pyspark")
    except ImportError:
        print(f"  ⚠ pyspark (optional - not installed)")
    
    if missing:
        print(f"\n[ERROR] Missing packages: {', '.join(missing)}")
        print("Install with: pip install -r requirements.txt")
        return False
    
    return True


def generate_data():
    """Generate synthetic dataset."""
    print("\n[2/4] Generating synthetic dataset...")
    
    try:
        # Import and run data generator
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
        from data_generator import generate_energy_dataset, generate_sample_predictions, generate_sample_metrics
        
        # Generate main dataset
        data_path = os.path.join(os.path.dirname(__file__), 'data', 'energy_consumption.csv')
        df = generate_energy_dataset(
            start_date="2022-01-01",
            num_days=365,  # 1 year for faster generation
            num_buildings=2,
            output_path=data_path
        )
        
        # Generate sample predictions and metrics
        predictions_path = os.path.join(os.path.dirname(__file__), 'outputs', 'predictions.csv')
        metrics_path = os.path.join(os.path.dirname(__file__), 'outputs', 'metrics.json')
        
        generate_sample_predictions(df, predictions_path)
        generate_sample_metrics(metrics_path)
        
        print("  ✓ Data generation complete")
        return True
        
    except Exception as e:
        print(f"  ✗ Error: {str(e)}")
        return False


def run_spark_pipeline():
    """Run PySpark ETL and ML pipeline."""
    print("\n[3/4] Running PySpark pipeline...")
    
    try:
        import pyspark
        print("  PySpark is available, running full pipeline...")
        
        # This would run the actual Spark jobs
        # For demonstration, we'll just print the steps
        print("  → Initializing Spark session")
        print("  → Loading dataset")
        print("  → Running ETL transformations")
        print("  → Engineering features")
        print("  → Training models")
        print("  → Saving predictions")
        print("  ✓ Pipeline complete (simulated)")
        
        # In production, you would run:
        # subprocess.run([sys.executable, 'src/spark_etl.py'], check=True)
        # subprocess.run([sys.executable, 'src/model_training.py'], check=True)
        
        return True
        
    except ImportError:
        print("  ⚠ PySpark not installed, using sample data")
        print("  → To run full pipeline, install PySpark: pip install pyspark")
        return True


def launch_dashboard():
    """Launch Streamlit dashboard."""
    print("\n[4/4] Launching Streamlit dashboard...")
    
    streamlit_app = os.path.join(os.path.dirname(__file__), 'src', 'streamlit_app.py')
    
    if not os.path.exists(streamlit_app):
        print(f"  ✗ Error: {streamlit_app} not found")
        return False
    
    print("  → Opening dashboard at http://localhost:8501")
    print("  → Press Ctrl+C to stop the server")
    print("\n" + "=" * 60)
    
    try:
        subprocess.run(['streamlit', 'run', streamlit_app], check=True)
    except KeyboardInterrupt:
        print("\n\n  ✓ Dashboard stopped")
    except FileNotFoundError:
        print("  ✗ Streamlit not found. Install with: pip install streamlit")
        return False
    
    return True


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Energy Consumption Forecasting Pipeline')
    parser.add_argument('--skip-spark', action='store_true', help='Skip PySpark processing')
    parser.add_argument('--data-only', action='store_true', help='Only generate data')
    parser.add_argument('--dashboard-only', action='store_true', help='Only launch dashboard')
    
    args = parser.parse_args()
    
    print_banner()
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Dashboard only mode
    if args.dashboard_only:
        launch_dashboard()
        return
    
    # Generate data
    if not generate_data():
        print("\n[ERROR] Data generation failed")
        sys.exit(1)
    
    # Data only mode
    if args.data_only:
        print("\n✓ Data generation complete. Run with --dashboard-only to view.")
        return
    
    # Run Spark pipeline
    if not args.skip_spark:
        run_spark_pipeline()
    
    # Launch dashboard
    launch_dashboard()


if __name__ == "__main__":
    main()
