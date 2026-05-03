## Integrated AMR Clustering Analysis

A comprehensive unsupervised machine learning pipeline for clustering antimicrobial resistance (AMR) data integrated with sample types and bacterial organisms from One Health surveillance studies.

### Overview
This tool performs integrated clustering analysis by combining three distinct feature types:
- **AMR patterns** (40+ antibiotic susceptibility profiles)
- **Sample groups** (10 categories including meat, dairy, water, swabs, etc.)
- **Bacterial organisms** (E. coli, Salmonella, Staphylococcus, etc.)

### Key Functionality

**1. Data Integration**
- Automatically classifies 10 sample types from raw descriptors
- Groups bacterial isolates into taxonomic categories  
- One-hot encodes categorical variables for numerical analysis
- Standardizes all features for unbiased clustering

**2. Optimal Cluster Determination**
- Elbow method (WCSS)
- Silhouette score analysis  
- Calinski-Harabasz index
- Automatically selects optimal K based on multiple metrics

**3. Dual Clustering Approaches**
- **K-means clustering** with multiple initializations
- **Hierarchical clustering** (Ward's method with dendrogram visualization)
- Adjusted Rand Index to measure agreement between methods

**4. Advanced Visualization**
- t-SNE dimensionality reduction (perplexity=30)
- 9-panel comprehensive visualization including:
  - Cluster distributions in 2D space
  - Sample group and organism overlays
  - Heatmaps of cluster-category relationships
  - MAR index distributions by cluster
  - MDR status proportions

**5. Cluster Profiling & Output**
Generates 8+ summary files including:
- Cluster distribution with percentages
- Sample type × cluster cross-tabulation  
- Organism × cluster cross-tabulation
- MAR index statistics (mean, std, min, max) by cluster
- MDR prevalence by cluster
- Top 5 resistant antibiotics per cluster
- Comprehensive cluster profiles with dominant features

### Input Requirements
- CSV file named `MLAMR.csv` with columns:
  - `Sample_Type` (text descriptions of sample sources)
  - `Org_Isolated` (bacterial organism names)
  - `MAR_index` (numeric)
  - `MDR` (YES/NO)
  - Antibiotic columns (resistance indicators, typically 0/1)

### Output Structure
