# IHS Vessel Dashboard

A Streamlit dashboard for vessel information lookup, combining IHS exported data with aisstream.io API.

## Features

- 🔍 Search vessels by name or IMO number
- 📋 View vessel details (Owner, Type, Built Year, Shipyard, etc.)
- 📅 Past port calls (last 30 days)
- 🗓️ Scheduled port calls (next 30 days)

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the dashboard
streamlit run app.py
```

## Data Import

Place your IHS exported CSV files in the `data/` folder:

- `vessel_data.csv` - Vessel information
- `port_calls.csv` - Port call records

### CSV Format

**vessel_data.csv**
```csv
IMO,VesselName,Owner,VesselType,BuiltYear,Shipyard,Flag,GrossTonnage
```

**port_calls.csv**
```csv
IMO,PortName,Country,ArrivalDate,DepartureDate,Type
```

## Configuration

Set your aisstream.io API key in `.env`:
```
AISSTREAM_API_KEY=your_api_key_here
```

## Deployment

This app is deployed on Streamlit Cloud:
https://ihs-vessel-dashboard.streamlit.app

## License

MIT
