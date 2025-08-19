# Interactive Excel Dashboard

A flexible, interactive dashboard that automatically creates visualizations from Excel files with a "Data" tab.

## Features

- 📊 **Automatic Visualization**: Detects column types and creates appropriate charts
- 🔧 **Interactive Filters**: Filter data by any categorical column
- 📈 **Multiple Chart Types**: Bar charts, line charts, heatmaps, distributions
- 📱 **Responsive Design**: Works on desktop and mobile devices
- 📁 **File Upload**: Upload new Excel files or use default data
- 🎯 **Top Performers**: Automatically identifies and displays top performers

## Supported Visualizations

### Automatic Chart Selection
- **Bar Charts**: For categorical vs numeric data
- **Line Charts**: For time series and trend analysis
- **Heatmaps**: For cross-tabulation of two categorical variables
- **Histograms**: For numeric data distribution
- **Top Performers**: Ranked lists of highest values

### Interactive Features
- Multi-select filters for all categorical columns
- Real-time chart updates based on filter selection
- Data preview with sortable columns
- Summary statistics and metrics
- Reset filters functionality

## Usage

### Running Locally
```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

### Excel File Requirements
Your Excel file should have:
- A sheet named "Data" (case-sensitive)
- Column headers in the first row
- Clean data without merged cells
- At least one categorical and one numeric column for best results

### Example Data Structure
```
Component | Month | Reviewer | MR Count
----------|-------|----------|----------
RIW       | Feb   | john.doe | 3
TEPS      | Mar   | jane.smith | 5
```

## Automatic Features

### Column Type Detection
- **Categorical**: Text columns with ≤50 unique values
- **Numeric**: Integer and float columns
- **DateTime**: Date/time columns (auto-detected)

### Smart Visualizations
- Automatically selects appropriate chart types based on data
- Orders months chronologically when detected
- Creates meaningful color schemes
- Handles missing data gracefully

## Deployment

The dashboard can be deployed to any platform that supports Streamlit:
- Streamlit Cloud
- Heroku
- AWS/GCP/Azure
- Local servers

## Default Data

The dashboard comes with sample data from an ACM merge request review report containing:
- 347 records across 4 columns
- 10 software components
- 7 months of data
- 115 unique reviewers
- Merge request counts from 1-12

## Browser Compatibility

Works with all modern browsers:
- Chrome/Chromium
- Firefox
- Safari
- Edge

## Technical Details

Built with:
- **Streamlit**: Web framework
- **Plotly**: Interactive visualizations
- **Pandas**: Data manipulation
- **OpenPyXL**: Excel file reading

## Future Enhancements

- Support for multiple sheets
- Export functionality
- Advanced analytics
- Custom chart configurations
- Data validation and cleaning
