# BGS Mineral Statistics MCP Server

Access global mineral production, import, and export data (1970-present) from the British Geological Survey via Model Context Protocol.

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Claude Desktop

Add to your Claude Desktop config file:

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`  
**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`  
**Linux**: `~/.config/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "bgs-minerals": {
      "command": "fastmcp",
      "args": ["run", "D:\\path\\to\\bgs-mineral-stats\\server.py"]
    }
  }
}
```

**Important**: Replace `D:\\path\\to\\bgs-mineral-stats` with your actual installation directory.

### 3. Restart Claude Desktop

After saving the config, restart Claude Desktop. The BGS Minerals tools will be available.

## What You Can Ask

Once configured, ask Claude questions like:

- "What was global copper production from 2020-2022?"
- "Which countries exported the most lithium between 2015-2020?"
- "Show me detailed gold import data for the last 5 years"
- "What mineral commodities are available?"
- "Compare nickel production across top 5 producing countries 2018-2023"

## Available Tools

### 1. `get_commodity_data`
Query production, imports, and exports for any mineral commodity.

**Parameters**:
- `commodity` - Mineral name (e.g., "copper", "lithium", "gold")
- `year_from` - Start year (1970-present)
- `year_to` - End year (1970-present)
- `response_format` - "concise" (summary) or "detailed" (year-by-year)

**Returns**: Aggregated statistics with top producers/importers/exporters

### 2. `search_commodities`
Find available commodities or search by keyword.

**Parameters**:
- `search_term` - Optional keyword filter

**Returns**: List of available commodity names

### 3. `get_capabilities`
Get WFS service information and troubleshooting help.

**Returns**: Service metadata and documentation links

## Available Commodities

Currently supported (18 minerals):

- Antimony, Bauxite, Chromium, Cobalt, Copper
- Gold, Graphite, Iron ore, Lead, Lithium
- Manganese, Nickel, Platinum, Rare earth elements
- Silver, Tin, Tungsten, Zinc

Use `search_commodities` tool to explore all options.

## Data Source

**Provider**: British Geological Survey (BGS)  
**Dataset**: World Mineral Statistics  
**License**: Open Government Licence  
**Coverage**: 1970-present, all countries, major minerals  
**Documentation**: https://www.bgs.ac.uk/technologies/web-services/

## Troubleshooting

### Server won't start
```bash
# Check Python version (requires 3.8+)
python --version

# Verify dependencies installed
pip list | grep -E "fastmcp|httpx|pydantic"

# Test imports
python -c "from fastmcp import FastMCP; print('OK')"
```

### No data returned
1. Use `get_capabilities` to check service status
2. Use `search_commodities` to verify commodity name
3. Try smaller year range (e.g., 2020-2022)
4. Check internet connection

### Timeout errors
- BGS service may be under heavy load
- Try again in a few moments
- Reduce year range for faster response

## Technical Details

- **Protocol**: OGC WFS 2.0.0
- **Format**: GeoJSON
- **Timeout**: 30 seconds
- **Character Limit**: 25,000 per response
- **Architecture**: Single-file async Python server

## Development

### Project Structure
```
bgs-mineral-stats/
├── server.py          # MCP server (clean, production-ready)
├── requirements.txt   # Python dependencies
└── README.md         # Documentation
```

### Adding Commodities

Edit `COMMODITY_URIS` dictionary in `server.py`:

```python
COMMODITY_URIS = {
    "commodity-name": "http://resource.geosciml.org/classifier/cgi/commodity-code/code",
    # Add more here
}
```

Find CGI codes at: http://resource.geosciml.org/classifier/cgi/commodity-code/

## License

Server implementation: MIT (or your choice)  
Data: Open Government Licence (British Geological Survey © UKRI)

## Support

- BGS Web Services: https://www.bgs.ac.uk/technologies/web-services/
- MCP Documentation: https://modelcontextprotocol.io/
- FastMCP: https://github.com/modelcontextprotocol/python-sdk
