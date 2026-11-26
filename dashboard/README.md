# KGLOG Dashboard

This is a Streamlit-based dashboard for visualizing and editing body
measurements and body composition data for users in the KGLOG system.

## Features
- View the first user's details
- View the last body measurements for the first user
- View the last body composition for the first user
- Edit the last body measurements for the first user

## Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/kg_log.git
   cd kg_log/dashboard
   ```
2. Install the required dependencies:
   ```bash
   uv sync
   ```

## Running the Dashboard with uv
Run the Streamlit dashboard:
```bash
uv run streamlit run main.py --server.runOnSave true
```

