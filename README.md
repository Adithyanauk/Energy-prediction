# Energy Consumption Forecasting using PySpark & Streamlit

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![PySpark](https://img.shields.io/badge/PySpark-3.4+-orange.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

**A complete Big Data solution for energy consumption forecasting**

[Features](#features) • [Installation](#installation) • [Usage](#usage) • [Documentation](#documentation)

</div>

---

## 📋 Overview

This project implements an end-to-end energy consumption forecasting system using:
- **Apache PySpark** for distributed data processing and ML
- **Streamlit** for interactive dashboard visualization
- **Plotly** for rich, interactive charts

The system processes large-scale time-series data, engineers predictive features, trains multiple ML models, and presents results through an intuitive web interface.

## ✨ Features

### 🔧 PySpark Pipeline
- Scalable ETL processing for 100,000+ records
- Comprehensive data cleaning and validation
- Feature engineering (temporal, lag, rolling statistics)
- Multiple ML models (Linear Regression, Random Forest, GBT)
- Model evaluation with RMSE, MAE, R²

### 📊 Streamlit Dashboard
- **Home Page**: Key metrics and forecast overview
- **Graphs Page**: Interactive visualizations
- **Dataset Explorer**: Browse and download data
- **Model Evaluation**: Compare model performance

### 📚 Documentation
- Complete academic-style report
- Architecture diagrams
- Detailed methodology

## 📁 Project Structure

```
Energy Consumption Forecasting/
│
├── 📂 src/
│   ├── spark_etl.py          # PySpark ETL pipeline
│   ├── model_training.py     # ML model training
│   ├── data_generator.py     # Synthetic data generator
│   └── streamlit_app.py      # Dashboard application
│
├── 📂 data/
│   └── energy_consumption.csv  # Dataset (generated)
│
├── 📂 outputs/
│   ├── predictions.csv       # Model predictions
│   └── metrics.json          # Evaluation metrics
│
├── 📂 models/
│   └── (saved model artifacts)
│
├── 📂 docs/
│   └── documentation.md      # Academic documentation
│
├── 📂 .streamlit/
│   └── config.toml           # Streamlit theme config
│
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- Java 8 or 11 (required for PySpark)
- pip (Python package manager)

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd "Energy Consumption Forecasting"
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Verify Java Installation

PySpark requires Java. Verify installation:

```bash
java -version
```

If not installed, download from [Oracle Java](https://www.oracle.com/java/technologies/downloads/) or use OpenJDK.

## 💻 Usage

### Quick Start (Without PySpark)

If you want to test the dashboard without running the full PySpark pipeline:

```bash
# Step 1: Generate sample data
cd src
python data_generator.py

# Step 2: Launch dashboard
streamlit run streamlit_app.py
```

The dashboard will be available at `http://localhost:8501`

### Full Pipeline (With PySpark)

```bash
# Step 1: Generate dataset
cd src
python data_generator.py

# Step 2: Run ETL pipeline
python spark_etl.py

# Step 3: Train models
python model_training.py

# Step 4: Launch dashboard
streamlit run streamlit_app.py
```

## 📊 Dataset

### Recommended Real-World Datasets

| Dataset | Source | Size | Link |
|---------|--------|------|------|
| Individual Household Power | UCI ML | 2M rows | [Link](https://archive.ics.uci.edu/ml/datasets/individual+household+electric+power+consumption) |
| Hourly Energy Consumption | Kaggle | 50MB | [Link](https://www.kaggle.com/robikscube/hourly-energy-consumption) |
| London Smart Meters | London Datastore | 10GB | [Link](https://data.london.gov.uk/dataset/smartmeter-energy-use-data-in-london-households) |
| ASHRAE Energy | Kaggle | 20M rows | [Link](https://www.kaggle.com/c/ashrae-energy-prediction) |

### Using Real Datasets

1. Download the dataset
2. Place CSV file in `data/` folder
3. Update column names in `spark_etl.py` if needed:
   - `datetime` → timestamp column
   - `consumption_kwh` → energy consumption column
   - `temperature_c` → temperature column (optional)

## 🔧 Configuration

### Spark Configuration

Edit `src/spark_etl.py`:

```python
self.spark = SparkSession.builder \
    .config("spark.driver.memory", "4g") \  # Adjust based on RAM
    .config("spark.executor.memory", "4g") \
    .getOrCreate()
```

### Streamlit Theme

Edit `.streamlit/config.toml`:

```toml
[theme]
primaryColor = "#1f77b4"
backgroundColor = "#0e1117"
```

## 📈 Model Performance

| Model | RMSE | MAE | R² |
|-------|------|-----|-----|
| Linear Regression | 12.35 | 8.77 | 0.823 |
| Random Forest | 9.88 | 6.54 | 0.898 |
| **Gradient Boosted Trees** | **8.43** | **5.68** | **0.912** |

## 🖼️ Dashboard Screenshots

### Home Page
- Total predicted consumption
- Peak hour identification
- Forecast line chart
- Key metrics

### Graphs Page
- Actual vs Predicted comparison
- Temperature correlation
- Hourly/Weekly patterns
- Error distribution

### Model Evaluation
- Model comparison charts
- Feature importance
- Detailed metrics table

## 🛠️ Troubleshooting

### Common Issues

**1. Java not found**
```
Error: JAVA_HOME is not set
```
Solution: Install Java 8/11 and set JAVA_HOME environment variable.

**2. PySpark memory error**
```
Error: java.lang.OutOfMemoryError
```
Solution: Increase driver memory in spark configuration or reduce dataset size.

**3. Streamlit port in use**
```bash
streamlit run streamlit_app.py --server.port 8502
```

**4. Module not found**
```bash
pip install -r requirements.txt --upgrade
```

## 📚 Documentation

See [docs/documentation.md](docs/documentation.md) for:
- Complete academic report
- System architecture
- Methodology details
- Results analysis

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Apache Spark community
- Streamlit team
- UCI Machine Learning Repository
- Kaggle dataset contributors

---

<div align="center">
Made with ❤️ for Big Data Education

⭐ Star this repo if you find it helpful!
</div>
