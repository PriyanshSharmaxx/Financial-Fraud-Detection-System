"""
Exploratory Data Analysis Notebook
Analyze credit card fraud dataset and generate insights
"""

# This is a template for an EDA notebook
# To create actual Jupyter notebook, use Jupyter/VS Code

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Load data
data_path = Path("data/creditcard.csv")
df = pd.read_csv(data_path)

# Basic statistics
print("Dataset Shape:", df.shape)
print("\nFirst rows:")
print(df.head())

print("\nData types:")
print(df.dtypes)

print("\nMissing values:")
print(df.isnull().sum())

print("\nBasic statistics:")
print(df.describe())

# Class distribution
print("\nClass Distribution:")
print(df['Class'].value_counts())
print(f"Fraud Rate: {df['Class'].mean()*100:.2f}%")

# Visualizations
fig, axes = plt.subplots(2, 2, figsize=(12, 10))

# Transaction amount distribution
axes[0, 0].hist(df['Amount'], bins=50)
axes[0, 0].set_title('Transaction Amount Distribution')
axes[0, 0].set_xlabel('Amount')
axes[0, 0].set_ylabel('Frequency')

# Class distribution
df['Class'].value_counts().plot(kind='bar', ax=axes[0, 1])
axes[0, 1].set_title('Class Distribution')
axes[0, 1].set_ylabel('Count')

# Amount by class
df.boxplot(column='Amount', by='Class', ax=axes[1, 0])
axes[1, 0].set_title('Amount Distribution by Class')

# Feature correlation heatmap (sample)
sample_features = df[['V1', 'V2', 'V3', 'V4', 'V5', 'Class']].corr()
sns.heatmap(sample_features, annot=True, ax=axes[1, 1], cmap='coolwarm')
axes[1, 1].set_title('Feature Correlation (Sample)')

plt.tight_layout()
plt.savefig('assets/eda_overview.png')
print("\nVisualization saved to assets/eda_overview.png")
