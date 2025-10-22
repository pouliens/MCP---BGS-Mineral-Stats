# BGS Mineral Statistics MCP Server

A Model Context Protocol (MCP) server that provides access to the British Geological Survey's World Mineral Statistics dataset via their WFS 2.0 service.

## Overview

This MCP server enables LLMs to query global mineral production, import, and export data from 1970 to present for all countries and major commodities.

**Data Source**: [British Geological Survey World Mineral Statistics](https://www.bgs.ac.uk/technologies/web-services/)  
**License**: Open Government Licence  
**Coverage**: 1970-present, all countries, major mineral commodities

## Features

### Tools Available

1. **`get_commodity_data`** - Query production, imports, and exports for a mineral
   - Get data for any year range from 1970 to present
   - Returns aggregated statistics with top producers/importers/exporters
   - Supports both concise (summary) and detailed (year-by-year) formats

2. **`search_commodities`** - Discover available commodities
   - List all available mineral commodities
   - Search by keyword (e.g., "rare", "earth")
   - Find correct commodity names for queries

3. **`get_capabilities`** - Get WFS service metadata
   - Service information and documentation
   - Available stored queries
   - Troubleshooting guidance

## Installation

### Prerequisites

- Python 3.8 or higher
- Internet connection (to access BGS WFS service)

### Install Dependencies

```bash
pip install -r requirements.txt
```

Dependencies:
- `fastmcp>=0.2.0` - MCP server framework
- `httpx>=0.27.0` - HTTP client for async requests
- `pydantic>=2.0.0` - Input validation

## Usage

### Running the Server

```bash
python server.py
```

The server runs as a long-running process and communicates via stdin/stdout using the MCP protocol.

### Configuring with Claude Desktop

Add to your Claude Desktop configuration file:

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`  
**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`  
**Linux**: `~/.config/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "bgs-minerals": {
      "command": "python",
      "args": ["D:\\path\\to\\bgs-mineral-stats\\server.py"]
    }
  }
}
```

Replace the path with your actual installation directory.

## Example Queries

Once configured, you can ask Claude questions like:

- "What was global copper production from 2020-2022?"
- "Which countries exported the most lithium between 2015-2020?"
- "Show me detailed gold import data for the last 5 years"
- "What commodities are available in the database?"
- "Compare nickel production across the top 5 producing countries from 2018-2023"

## Available Commodities

The server currently supports these commodities:

- Antimony
- Bauxite
- Chromium
- Cobalt
- Copper
- Gold
- Graphite
- Iron ore
- Lead
- Lithium
- Manganese
- Nickel
- Platinum
- Rare earth elements
- Silver
- Tin
- Tungsten
- Zinc

Use the `search_commodities` tool to discover all available commodities.

## Data Format

### Response Formats

**Concise Format** (default):
- Aggregated totals across all years
- Top 5 producers/importers/exporters
- Percentages and trends
- Best for quick summaries

**Detailed Format**:
- Year-by-year breakdown
- Top 3 countries per year
- Suitable for trend analysis
- More comprehensive but longer output

### Units

Data units vary by commodity type:
- `t(mc)` - Tonnes (metal content)
- `t` - Tonnes (gross weight)
- `kg` - Kilograms
- Other units as specified in the data

## Technical Details

### Architecture

- **Single-file implementation** for simplicity
- **Async/await** for all HTTP requests
- **Pydantic v2** for input validation
- **Character limit**: 25,000 characters per response
- **Request timeout**: 30 seconds

### WFS Service

- **Endpoint**: `http://ogc2.bgs.ac.uk/cgi-bin/UKWM/ows`
- **Protocol**: OGC WFS 2.0.0
- **Format**: GeoJSON
- **Stored Query**: `CommodityURIByYearRangeStoredQuery`

### Error Handling

The server provides actionable error messages:
- Invalid commodity names → suggests similar commodities
- Service timeouts → suggests retry or smaller year range
- Network errors → provides BGS service status URL
- Invalid year ranges → explains valid range (1970-present)

## Development

### Code Structure

```
server.py
├── Configuration (constants, commodity URIs)
├── Shared Utilities
│   ├── fetch_wfs() - WFS API requests
│   ├── find_commodity_uri() - Commodity name matching
│   ├── format_mineral_data() - Response formatting
│   ├── _format_concise() - Concise output
│   └── _format_detailed() - Detailed output
├── Pydantic Models (input validation)
├── Tools (3 MCP tools)
└── Main entry point
```

### Testing

To verify syntax:
```bash
python -m py_compile server.py
```

To test a query manually:
```python
# In a Python script or interactive session
import asyncio
from server import get_commodity_data, CommodityDataInput

async def test():
    result = await get_commodity_data(
        CommodityDataInput(
            commodity="copper",
            year_from=2020,
            year_to=2022,
            response_format="concise"
        )
    )
    print(result)

asyncio.run(test())
```

## Troubleshooting

### Server Won't Start

1. Check Python version: `python --version` (must be 3.8+)
2. Verify dependencies: `pip list | grep -E "fastmcp|httpx|pydantic"`
3. Test imports: `python -c "from fastmcp import FastMCP; print('OK')"`

### No Data Returned

1. Verify BGS service is operational using `get_capabilities` tool
2. Check commodity name spelling with `search_commodities`
3. Try a smaller year range (e.g., 2020-2022)
4. Check internet connection

### Timeout Errors

- BGS WFS service may be under heavy load
- Try again in a few moments
- Reduce year range for faster response
- Service typically responds in 2-10 seconds for normal queries

## Contributing

To add more commodities:

1. Find the CGI commodity code URI at: http://resource.geosciml.org/classifier/cgi/commodity-code/
2. Add to `COMMODITY_URIS` dictionary in `server.py`
3. Format: `"commodity-name": "http://resource.geosciml.org/classifier/cgi/commodity-code/code"`

## Resources

- [BGS World Mineral Statistics](https://www.bgs.ac.uk/datasets/world-mineral-statistics/)
- [BGS Web Services Documentation](https://www.bgs.ac.uk/technologies/web-services/)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [FastMCP Documentation](https://github.com/modelcontextprotocol/python-sdk)

## License

This MCP server implementation is provided as-is. The underlying data is licensed under the Open Government Licence by the British Geological Survey.

## Acknowledgments

Data provided by the British Geological Survey (BGS) © UKRI.
