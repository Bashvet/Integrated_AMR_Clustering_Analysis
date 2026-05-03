# Import necessary libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, calinski_harabasz_score, adjusted_rand_score
from scipy.cluster.hierarchy import dendrogram, linkage, fcluster
from sklearn.manifold import TSNE
from sklearn.preprocessing import OneHotEncoder
import os
import warnings
warnings.filterwarnings('ignore')
# Create directory for saving results
output_dir = "Clustering_Results"
os.makedirs(output_dir, exist_ok=True)
# Set style for better plots
plt.style.use('default')
sns.set_palette("husl")
# Load the data
df = pd.read_csv('MLAMR.csv')
# CLASSIFY SAMPLE TYPES (10 GROUPS AS SPECIFIED
# Convert to lowercase for consistent matching
df["Sample_Type"] = df["Sample_Type"].str.lower().str.strip()
# Define keywords and corresponding groups
def classify_sample(x):
    x = str(x).lower()
    if "milk" in x or "yoghurt" in x or "nono" in x:
        return "Milk and Dairy"
    elif "meat" in x or "suya" in x or "offal" in x or "carcass" in x:
        return "Meat and Offal"
    elif "fish" in x or "crayfish" in x or "tilapia" in x or "catfish" in x:
        return "Fish and Seafood"
    elif "swab" in x:
        return "Swabs (Animal/Human/Environmental)"
    elif "faec" in x or "rectal" in x or "caecal" in x:
        return "Faecal Samples"
    elif "vegetable" in x or "gabbage" in x or "lettuce" in x or "carrot" in x:
        return "Vegetables"
    elif "water" in x:
        return "Water"
    elif "bread" in x or "gurasa" in x:
        return "Local Food (Bakery)"
    elif "atm" in x or "surface" in x or "contact" in x:return "Environmental Surfaces
 elif "egg" in x: return "Eggs and Poultry Products"
 else:return "Other"
# Apply the function
df["Sample_Group"] = df["Sample_Type"].apply(classify_sample)rint("Sample GrouDistribution:")
sample_dist = df['Sample_Group'].value_counts()
print(sample_di
# GROUP ORGANISMS
def group_organisms(organism):
    """Group organisms into broader categories"""
    organism = str(organism).lower()
    if 'escherichia' in organism:
        return 'Escherichia_coli'
    elif 'salmonella' in organism:
        return 'Salmonella_sp'
    elif 'staphylococcus' in organism or 'staphilococcus' in organism:
        return 'Staphylococcus_sp'
    elif 'listeria' in organism:
        return 'Listeria_sp'
    elif 'klebsiella' in organism:
        return 'Klebsiella_sp'
    elif 'enterobacter' in organism:
        return 'Enterobacter_sp'
    elif 'citrobacter' in organism:
        return 'Citrobacter_sp'
    else:return 'Other_Organisms'
df['Organism_Grouped'] = df['Org_Isolated'].apply(group_organisms
print("\nOrganism Distribution:")
org_dist = df['Organism_Grouped'].value_counts()
print(org_dist)
# DEFINE ANTIBIOTIC COLUMNS
antibiotic_columns = [
    'TET', 'E', 'SXT', 'CN', 'CIP', 'AM', 'B', 'AMC', 'DA', 'VA', 'P', 'IMP', 
    'F', 'ENR', 'AK', 'C', 'CRO', 'OX', 'KF', 'NA', 'FOX', 'AU', 'CAZ', 'TGC', 
    'DOX', 'S', 'CFM', 'PEF', 'MET', 'MY', 'NORFLO', 'LINEZOLIDLINEZOLID', 
    'MOXIL', 'CEPTA', 'CEFTOB', 'DAP', 'MUPIROCIN', 'RIFAMP', 'TEC', 'AZM', 
    'RL', 'S3', 'CLI', 'N', 'K', 'CXM', 'CT', 'CTX', 'TOB', 'TIM', 'O', 'OFX', 
    'KZ', 'FOS', 'LE', 'PRL', 'SX', 'SP', 'ATM', 'NET', 'CTN', 'OB']
# Verify which columns actually exist
existing_abx = [col for col in antibiotic_columns if col in df.columns]
print(f"\nAnalyzing {len(existing_abx)} antibiotic resistance patterns"
# CREATE INTEGRATED FEATURE SET: AMR + SAMPLE TYPE + ORGANISM
print("\n" + "="*70)
print("CREATING INTEGRATED FEATURE SET")
print("="*70)

# 1. Extract AMR patterns (numeric)
amr_data = df[existing_abx].copy()
# 2. Encode categorical variables (Sample Group and Organism)
# One-hot encoding for sample groups
sample_encoder = OneHotEncoder(sparse_output=False, drop='first')
sample_encoded = sample_encoder.fit_transform(df[['Sample_Group']])
sample_columns = [f"Sample_{cat}" for cat in sample_encoder.categories_[0][1:]]
sample_df = pd.DataFrame(sample_encoded, columns=sample_columns, index=df.index)
# One-hot encoding for organisms
org_encoder = OneHotEncoder(sparse_output=False, drop='first')
org_encoded = org_encoder.fit_transform(df[['Organism_Grouped']])
org_columns = [f"Org_{cat}" for cat in org_encoder.categories_[0][1:]]
org_df = pd.DataFrame(org_encoded, columns=org_columns, index=df.index)
# 3. Combine all features
integrated_features = pd.concat([amr_data, sample_df, org_df], axis=1)
print(f"Integrated feature set shape: {integrated_features.shape}")
print(f"Features: {len(existing_abx)} AMR patterns + {len(sample_columns)} sample types + {len(org_columns)} organisms
# Standardize the integrated feature set
scaler = StandardScaler()
features_scaled = scaler.fit_transform(integrated_features)
# DETERMINE OPTIMAL NUMBER OF CLUSTERS
print("\n" + "="*70)
print("DETERMINING OPTIMAL NUMBER OF CLUSTERS")
print("="*70)
# Calculate metrics for different k values
k_range = range(2, 11)
wcss = []
silhouette_scores = []
calinski_scores = []
for k in k_range:
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=20)
    cluster_labels = kmeans.fit_predict(features_scaled)
    wcss.append(kmeans.inertia_
    if k > 1:
        silhouette_scores.append(silhouette_score(features_scaled, cluster_labels))
        calinski_scores.append(calinski_harabasz_score(features_scaled, cluster_labels)
# Plot cluster evaluation
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(18, 5))
# Elbow plot
ax1.plot(k_range, wcss, 'bo-', linewidth=2, markersize=8)
ax1.set_xlabel('Number of Clusters', fontsize=12)
ax1.set_ylabel('Within-Cluster Sum of Squares', fontsize=12)
ax1.set_title('Elbow Method', fontsize=14, fontweight='bold')
ax1.grid(True, alpha=0.3)

# Silhouette score plot
ax2.plot(range(2, 11), silhouette_scores, 'ro-', linewidth=2, markersize=8)
ax2.set_xlabel('Number of Clusters', fontsize=12)
ax2.set_ylabel('Silhouette Score', fontsize=12)
ax2.set_title('Silhouette Analysis', fontsize=14, fontweight='bold')
ax2.grid(True, alpha=0.3)
# Calinski-Harabasz score plot
ax3.plot(range(2, 11), calinski_scores, 'go-', linewidth=2, markersize=8)
ax3.set_xlabel('Number of Clusters', fontsize=12)
ax3.set_ylabel('Calinski-Harabasz Score', fontsize=12)
ax3.set_title('Calinski-Harabasz Index', fontsize=14, fontweight='bold')
ax3.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(f'{output_dir}/01_Optimal_Cluster_Determination.png', dpi=300, bbox_inches='tight')
plt.show()
# Choose optimal k based on multiple metrics
optimal_k_silhouette = range(2, 11)[np.argmax(silhouette_scores)]
optimal_k_calinski = range(2, 11)[np.argmax(calinski_scores)]

print(f"Optimal clusters by Silhouette: {optimal_k_silhouette}")
print(f"Optimal clusters by Calinski-Harabasz: {optimal_k_calinski}")

# Use the one with higher silhouette score (more robust for clustering quality)
optimal_k = optimal_k_silhouette
print(f"Selected optimal clusters: {optimal_k}")
# K-MEANS CLUSTERING ON INTEGRATED FEATUR
print("\n" + "="*70)
print("K-MEANS CLUSTERING ON INTEGRATED FEATURES")
print("="*70)
# Perform K-means clustering
kmeans = KMeans(n_clusters=optimal_k, random_state=42, n_init=20)
kmeans_labels = kmeans.fit_predict(features_scaled)
df['Integrated_Cluster'] = kmeans_labels
print(f"K-means clustering completed with {optimal_k} clusters")
print("\nCluster distribution:")
cluster_dist = df['Integrated_Cluster'].value_counts().sort_index()
for cluster, count in cluster_dist.items():
    print(f"Cluster {cluster}: {count} samples ({count/len(df)*100:.1f}
# HIERARCHICAL CLUSTERING ON INTEGRATED FEATURES
print("\n" + "="*70)
print("HIERARCHICAL CLUSTERING ON INTEGRATED FEATURES")
print("="*70)
# Perform hierarchical clustering
linked = linkage(features_scaled, method='ward')
# Plot compact dendrogram
plt.figure(figsize=(12, 6))
dendrogram(linked, 
          orientation='top',
          distance_sort='descending',
          show_leaf_counts=True,
          truncate_mode='lastp',
          p=15)  # Show only the last 15 merged clusters
plt.title('Hierarchical Clustering Dendrogram (Integrated Features)', fontsize=14, fontweight='bold')
plt.xlabel('Cluster Size')
plt.ylabel('Distance')
plt.grid(True, alpha=0.3)
plt.savefig(f'{output_dir}/02_Hierarchical_Clustering_Dendrogram.png', dpi=300, bbox_inches='tight')
plt.show()
# Get hierarchical cluster labels
hierarchical_labels = fcluster(linked, optimal_k, criterion='maxclust') - 1
df['Hierarchical_Cluster'] = hierarchical_labels
print(f"Hierarchical clustering completed with {optimal_k} clusters")
#VISUALIZE CLUSTERING RESULTS
print("\n" + "="*70)
print("CLUSTER VISUALIZATION AND ANALYSIS")
print("="*70
# Use t-SNE for visualization
tsne = TSNE(n_components=2, random_state=42, perplexity=30)
features_tsne = tsne.fit_transform(features_scaled)
# Create visualization dataframe
viz_df = pd.DataFrame({
    'X': features_tsne[:, 0],
    'Y': features_tsne[:, 1],
    'KMeans_Cluster': kmeans_labels,
    'Hierarchical_Cluster': hierarchical_labels,
    'Sample_Group': df['Sample_Group'],
    'Organism': df['Organism_Grouped'],
    'MAR_index': df['MAR_index'],
    'MDR': df['MDR']
# Create comprehensive visualization
fig = plt.figure(figsize=(20, 15))
# 1. K-means clusters
ax1 = plt.subplot2grid((3, 3), (0, 0))
scatter1 = ax1.scatter(viz_df['X'], viz_df['Y'], c=viz_df['KMeans_Cluster'], 
                     cmap='tab10', alpha=0.7, s=50)
ax1.set_title('K-means Clustering\n(Integrated Features)', fontsize=12, fontweight='bold')
ax1.set_xlabel('t-SNE 1')
ax1.set_ylabel('t-SNE 2')
plt.colorbar(scatter1, ax=ax
# 2. Hierarchical clusters
ax2 = plt.subplot2grid((3, 3), (0, 1))
scatter2 = ax2.scatter(viz_df['X'], viz_df['Y'], c=viz_df['Hierarchical_Cluster'], 
                     cmap='Set3', alpha=0.7, s=50)
ax2.set_title('Hierarchical Clustering\n(Integrated Features)', fontsize=12, fontweight='bold')
ax2.set_xlabel('t-SNE 1')
ax2.set_ylabel('t-SNE 2')
plt.colorbar(scatter2, ax=ax2)
# 3. Sample Groups
ax3 = plt.subplot2grid((3, 3), (0, 2))
sample_groups = viz_df['Sample_Group'].unique()
colors = plt.cm.Set3(np.linspace(0, 1, len(sample_groups)))
for i, group in enumerate(sample_groups):
    mask = viz_df['Sample_Group'] == group
    ax3.scatter(viz_df.loc[mask, 'X'], viz_df.loc[mask, 'Y'], 
               color=colors[i], label=group, alpha=0.7, s=50)
ax3.set_title('Sample Groups', fontsize=12, fontweight='bold')
ax3.set_xlabel('t-SNE 1')
ax3.set_ylabel('t-SNE 2')
ax3.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
# 4. Organisms
ax4 = plt.subplot2grid((3, 3), (1, 0))
organisms = viz_df['Organism'].unique()
colors = plt.cm.Set2(np.linspace(0, 1, len(organisms)))
for i, org in enumerate(organisms):
    mask = viz_df['Organism'] == org
    ax4.scatter(viz_df.loc[mask, 'X'], viz_df.loc[mask, 'Y'], 
               color=colors[i], label=org, alpha=0.7, s=50)
ax4.set_title('Organisms', fontsize=12, fontweight='bold')
ax4.set_xlabel('t-SNE 1')
ax4.set_ylabel('t-SNE 2')
ax4.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
# 5. K-means Clusters vs Sample Groups
ax5 = plt.subplot2grid((3, 3), (1, 1))
cluster_sample_heatmap = pd.crosstab(df['Integrated_Cluster'], df['Sample_Group'], normalize='index')
sns.heatmap(cluster_sample_heatmap, annot=True, fmt='.2f', cmap='YlOrRd', ax=ax5)
ax5.set_title('K-means Clusters vs Sample Groups\n(Normalized by Row)', fontsize=12, fontweight='bold')
ax5.set_ylabel('Cluster')
# 6. K-means Clusters vs Organisms
ax6 = plt.subplot2grid((3, 3), (1, 2))
cluster_org_heatmap = pd.crosstab(df['Integrated_Cluster'], df['Organism_Grouped'], normalize='index')
sns.heatmap(cluster_org_heatmap, annot=True, fmt='.2f', cmap='Blues', ax=ax6)
ax6.set_title('K-means Clusters vs Organisms\n(Normalized by Row)', fontsize=12, fontweight='bold')
ax6.set_ylabel('Cluster'
# 7. MAR Index by Cluster
ax7 = plt.subplot2grid((3, 3), (2, 0))
box_data = []
cluster_labels_list = []
for cluster in sorted(df['Integrated_Cluster'].unique()):
    box_data.append(df[df['Integrated_Cluster'] == cluster]['MAR_index'].values)
    cluster_labels_list.append(f'Cluster {cluster}')
ax7.boxplot(box_data, labels=cluster_labels_list)
ax7.set_title('MAR Index Distribution by Cluster', fontsize=12, fontweight='bold')
ax7.set_ylabel('MAR Index')
ax7.tick_params(axis='x', rotation=45)
# 8. MDR Status by Cluster
ax8 = plt.subplot2grid((3, 3), (2, 1))
mdr_by_cluster = pd.crosstab(df['Integrated_Cluster'], df['MDR'], normalize='index')
mdr_by_cluster.plot(kind='bar', stacked=True, ax=ax8, colormap='RdYlGn_r')
ax8.set_title('MDR Status by Cluster', fontsize=12, fontweight='bold')
ax8.set_xlabel('Cluster')
ax8.set_ylabel('Proportion')
ax8.legend(title='MDR Status', bbox_to_anchor=(1.05, 1), loc='upper left')
ax8.tick_params(axis='x', rotation=0)
# 9. Cluster Agreement
ax9 = plt.subplot2grid((3, 3), (2, 2))
ari = adjusted_rand_score(kmeans_labels, hierarchical_labels)
ax9.text(0.5, 0.6, 'Adjusted Rand Index\nBetween Methods:', 
         ha='center', va='center', fontsize=14, fontweight='bold')
ax9.text(0.5, 0.4, f'{ari:.3f}', 
         ha='center', va='center', fontsize=20, fontweight='bold', color='green')
ax9.text(0.5, 0.2, f'{"High Agreement" if ari > 0.6 else "Moderate Agreement" if ari > 0.3 else "Low Agreement"}', 
         ha='center', va='center', fontsize=12)
ax9.set_xlim(0, 1)
ax9.set_ylim(0, 1)
ax9.axis('off')
ax9.set_title('Cluster Method Agreement', fontsize=12, fontweight='bold'
plt.tight_layout()
plt.savefig(f'{output_dir}/03_Comprehensive_Cluster_Analysis.png', dpi=300, bbox_inches='tight')
plt.show
# CREATE SUMMARY TABL
print("\n" + "="*70)
print("CREATING SUMMARY TABLES")
print("="*70)
# 1. Cluster Distribution Summary
cluster_summary = df['Integrated_Cluster'].value_counts().sort_index().reset_index()
cluster_summary.columns = ['Cluster', 'Count']
cluster_summary['Percentage'] = (cluster_summary['Count'] / len(df) * 100).round(2)
print("Cluster Distribution Summary:")
print(cluster_summary)
# 2. Sample Type by Cluster Summary
sample_cluster_summary = pd.crosstab(df['Sample_Group'], df['Integrated_Cluster'])
sample_cluster_percentage = pd.crosstab(df['Sample_Group'], df['Integrated_Cluster'], normalize='columns') * 100
sample_cluster_summary = sample_cluster_summary.astype(str) + " (" + sample_cluster_percentage.round(1).astype(str) + "%)"
print("\nSample Type Distribution by Cluster (Count and Percentage):")
print(sample_cluster_summary
# 3. Organism by Cluster Summary
org_cluster_summary = pd.crosstab(df['Organism_Grouped'], df['Integrated_Cluster'])
org_cluster_percentage = pd.crosstab(df['Organism_Grouped'], df['Integrated_Cluster'], normalize='columns') * 100
org_cluster_summary = org_cluster_summary.astype(str) + " (" + org_cluster_percentage.round(1).astype(str) + "%)"
print("\nOrganism Distribution by Cluster (Count and Percentage):")
print(org_cluster_summary)
# 4. MAR Index Summary by Cluster
mar_summary = df.groupby('Integrated_Cluster')['MAR_index'].agg(['mean', 'std', 'min', 'max']).round(3)
print("\nMAR Index Statistics by Cluster:")
print(mar_summary
# 5. MDR Prevalence by Cluster
mdr_summary = df.groupby('Integrated_Cluster')['MDR'].apply(lambda x: (x == 'YES').mean()).round(3)
mdr_summary = mdr_summary.reset_index()
mdr_summary.columns = ['Cluster', 'MDR_Prevalence']
print("\nMDR Prevalence by Cluster:")
print(mdr_summary)
# 6. Top Antibiotics by Cluster
top_abx_summary = []
for cluster in sorted(df['Integrated_Cluster'].unique()):
    cluster_data = df[df['Integrated_Cluster'] == cluster]
    resistance_rates = cluster_data[existing_abx].mean().sort_values(ascending=False).head(5)
    for i, (abx, rate) in enumerate(resistance_rates.items()):
        top_abx_summary.append({
            'Cluster': cluster,
            'Rank': i+1,
            'Antibiotic': abx,
            'Resistance_Rate': round(rate, 3})
top_abx_df = pd.DataFrame(top_abx_summary)
print("\nTop 5 Most Resistant Antibiotics by Cluster:")
print(top_abx_df
# CLUSTER PROFILING AND INTERPRETATION
print("\n" + "="*70)
print("CLUSTER PROFILES AND INTERPRETATION")
print("="*70
# Create comprehensive cluster profiles
cluster_profiles = []
for cluster in sorted(df['Integrated_Cluster'].unique()):
    cluster_data = df[df['Integrated_Cluster'] == cluster]
    # Calculate resistance statistics
    resistance_rates = cluster_data[existing_abx].mean(axis=
    profile = {
        'Cluster': cluster,
        'N_Samples': len(cluster_data),
        'Dominant_Sample_Group': cluster_data['Sample_Group'].mode()[0] if len(cluster_data['Sample_Group'].mode()) > 0 else 'Mixed',
        'Dominant_Organism': cluster_data['Organism_Grouped'].mode()[0] if len(cluster_data['Organism_Grouped'].mode()) > 0 else 'Mixed',
        'Mean_MAR_Index': round(cluster_data['MAR_index'].mean(), 3),
        'MDR_Prevalence': round((cluster_data['MDR'] == 'YES').mean(), 3),
        'Mean_Resistance_Rate': round(resistance_rates.mean(), 3),
        'Max_Resistance_Antibiotic': resistance_rates.idxmax(),
        'Max_Resistance_Value': round(resistance_rates.max(), 3),
        'Sample_Group_Diversity': cluster_data['Sample_Group'].nunique(),
        'Organism_Diversity': cluster_data['Organism_Grouped'].nunique()}
    # Sample group composition (top 3)
    sample_composition = cluster_data['Sample_Group'].value_counts(normalize=True).head(3)
    profile['Top_Sample_Groups'] = ', '.join([f"{k}({v:.2f})" for k, v in sample_composition.items()])
    # Organism composition (top 3)
    org_composition = cluster_data['Organism_Grouped'].value_counts(normalize=True).head(3)
    profile['Top_Organisms'] = ', '.join([f"{k}({v:.2f})" for k, v in org_composition.items()])
    # Top resistant antibiotics
    top_abx = resistance_rates.nlargest(3)
    profile['Top_Resistant_ABX'] = ', '.join([f"{abx}({rate:.2f})" for abx, rate in top_abx.items()])
    cluster_profiles.append(profile)
# Create profile dataframe
profile_df = pd.DataFrame(cluster_profiles)
print("Integrated Cluster Profiles:")
print(profile_df)
# SAVE ALL RESULTS
print("\n" + "="*70)
print("SAVING ALL RESULTS")
print("="*70)

# Save main results CSV
results_df = df[['Sample_Type', 'Sample_Group', 'Org_Isolated', 'Organism_Grouped',
                'MAR_index', 'MDR', 'Integrated_Cluster', 'Hierarchical_Cluster']].copy()
# Add resistance summary
results_df['Total_Resistance'] = amr_data.sum(axis=1)
results_df['Resistance_Rate'] = (amr_data.sum(axis=1) / len(existing_abx)).round(3)
results_df.to_csv(f'{output_dir}/Integrated_Clustering_Results.csv', index=False)
# Save all summary tables
cluster_summary.to_csv(f'{output_dir}/01_Cluster_Distribution_Summary.csv', index=False)
sample_cluster_summary.to_csv(f'{output_dir}/02_SampleType_by_Cluster_Summary.csv')
org_cluster_summary.to_csv(f'{output_dir}/03_Organism_by_Cluster_Summary.csv')
mar_summary.to_csv(f'{output_dir}/04_MAR_Index_Summary.csv')
mdr_summary.to_csv(f'{output_dir}/05_MDR_Prevalence_Summary.csv', index=False)
top_abx_df.to_csv(f'{output_dir}/06_Top_Antibiotics_by_Cluster.csv', index=False)
profile_df.to_csv(f'{output_dir}/07_Cluster_Profiles_Summary.csv', index=False
# Create a comprehensive summary report
with open(f'{output_dir}/08_Comprehensive_Summary_Report.txt', 'w') as f:
    f.write("INTEGRATED CLUSTERING ANALYSIS SUMMARY REPORT\n")
    f.write("="*50 + "\n\n")
    f.write("DATASET OVERVIEW:\n")
    f.write(f"Total samples: {len(df)}\n")
    f.write(f"Antibiotics analyzed: {len(existing_abx)}\n")
    f.write(f"Sample types: {df['Sample_Group'].nunique()}\n")
    f.write(f"Organisms: {df['Organism_Grouped'].nunique()}\n\n")
        f.write("CLUSTERING RESULTS:\n")
    f.write(f"Optimal clusters: {optimal_k}\n")
    f.write(f"Cluster method agreement (ARI): {ari:.3f}\n\n")
    f.write("CLUSTER DISTRIBUTION:\n")
    for _, row in cluster_summary.iterrows():
        f.write(f"Cluster {row['Cluster']}: {row['Count']} samples ({row['Percentage']}%)\n")
    f.write("\nKEY FINDINGS:\n")
    for profile in cluster_profiles:
        f.write(f"\nCluster {profile['Cluster']}:\n")
        f.write(f"  - Samples: {profile['N_Samples']}\n")
        f.write(f"  - Dominant: {profile['Dominant_Sample_Group']} + {profile['Dominant_Organism']}\n")
        f.write(f"  - MAR Index: {profile['Mean_MAR_Index']}\n")
        f.write(f"  - MDR Prevalence: {profile['MDR_Prevalence']}\n")
        f.write(f"  - Top Sample Groups: {profile['Top_Sample_Groups']}\n")
        f.write(f"  - Top Organisms: {profile['Top_Organisms']}\n")
        f.write(f"  - Top Resistant Antibiotics: {profile['Top_Resistant_ABX']}\n")
print("All results saved to the 'Clustering_Results' folder:")
print("✓ 01_Optimal_Cluster_Determination.png")
print("✓ 02_Hierarchical_Clustering_Dendrogram.png")
print("✓ 03_Comprehensive_Cluster_Analysis.png")
print("✓ Integrated_Clustering_Results.csv")
print("✓ 01_Cluster_Distribution_Summary.csv")
print("✓ 02_SampleType_by_Cluster_Summary.csv")
print("✓ 03_Organism_by_Cluster_Summary.csv")
print("✓ 04_MAR_Index_Summary.csv")
print("✓ 05_MDR_Prevalence_Summary.csv")
print("✓ 06_Top_Antibiotics_by_Cluster.csv")
print("✓ 07_Cluster_Profiles_Summary.csv")
print("✓ 08_Comprehensive_Summary_Report.txt")
print(f"\nSUMMARY:")
print(f"Total samples: {len(df)}")
print(f"Features used: {len(existing_abx)} AMR patterns + {len(sample_columns)} sample types + {len(org_columns)} organisms")
print(f"Optimal clusters: {optimal_k}")
print(f"Cluster method agreement: {ari:.3f}")
print("\n" + "="*70)
print("INTEGRATED CLUSTERING ANALYSIS COMPLETE")

