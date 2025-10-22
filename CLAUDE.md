# BGS World Mineral Statistics MCP Server

Access global mineral production, import, and export data from 1970 to present via the British Geological Survey's World Mineral Statistics dataset.

## About This Server

This MCP server provides three powerful tools for querying mineral commodity data:

1. **get_commodity_data** - Query production, imports, and exports for minerals
2. **search_commodities** - Find available commodities
3. **get_capabilities** - Get service information and troubleshooting help

## Data Coverage

- **Years**: 1970 to present
- **Geographic Coverage**: All countries worldwide
- **Data Types**: Production, Imports, Exports
- **Commodities**: 18+ major minerals and metals
- **License**: Open Government Licence (BGS)

## Example Queries

### Getting Started

Start by discovering what commodities are available:

```
What commodities are available in the BGS dataset?
```

```
Search for commodities related to "rare"
```

### Basic Queries

#### Production Data

```
What was global copper production from 2020 to 2022?
```

```
Show me lithium production data from 2015 to 2023
```

```
Get detailed gold production by year from 2018 to 2023
```

#### Import Data

```
Which countries imported the most cobalt between 2019 and 2023?
```

```
Show me rare earth elements import data for the last 5 years
```

```
What are the top nickel importing countries from 2020-2022?
```

#### Export Data

```
Which countries exported the most graphite from 2015 to 2020?
```

```
Show me platinum export trends from 2018 to 2023
```

```
Get silver export data with year-by-year breakdown for 2019-2023
```

### Advanced Analysis Queries

#### Comparative Analysis

```
Compare copper production between China, Chile, and Peru from 2018 to 2023
```

```
Show me the top 5 lithium producing countries from 2020-2023 and their market share
```

```
Compare imports and exports of zinc for the United States from 2015-2023
```

#### Trend Analysis

```
How has global lithium production changed from 2010 to 2023?
```

```
Show me the trend in rare earth elements production over the last decade
```

```
What's the growth rate of cobalt production from 2015 to 2023?
```

#### Market Dynamics

```
Which countries are net exporters of tungsten from 2020-2023?
```

```
Show me the supply-demand dynamics for manganese from 2018-2023
```

```
What's the trade balance for chromium across major producing countries 2020-2023?
```

### Detailed Format Queries

When you need year-by-year breakdown instead of summary:

```
Give me detailed year-by-year gold production data from 2018 to 2023
```

```
Show iron ore imports with detailed breakdown by year for 2019-2023
```

```
I need a detailed report on bauxite exports from 2020-2023
```

### Troubleshooting Queries

```
What information is available about the BGS WFS service?
```

```
Check the status of the mineral statistics service
```

```
I'm having trouble getting data - can you check service capabilities?
```

## Query Tips

### Commodity Names

Use exact commodity names from the list. If unsure, search first:
- ✅ "copper", "lithium", "rare earth elements"
- ❌ "REE", "Cu", "Li" (use full names)

### Year Ranges

- Valid range: 1970 to present
- Smaller ranges (3-5 years) return faster
- Large ranges may timeout - reduce range if this happens

### Response Formats

**Concise (default)**: Summary statistics with top 5 countries
- Best for: Quick insights, comparisons, overview
- Example: "Show me copper production 2020-2022"

**Detailed**: Year-by-year breakdown with top 3 countries per year
- Best for: Trend analysis, detailed reports
- Example: "Give me detailed gold data from 2018-2023"

### Handling Errors

If you get errors:
1. **Commodity not found**: Use search_commodities to find correct name
2. **Timeout**: Reduce year range (try 3-5 years)
3. **No data**: Check service status with get_capabilities

## Available Commodities

Currently supported minerals (18 total):

### Base Metals
- Copper
- Lead
- Zinc
- Nickel
- Tin

### Precious Metals
- Gold
- Silver
- Platinum

### Steel Industry
- Iron ore
- Manganese
- Chromium

### Battery Materials
- Lithium
- Cobalt
- Graphite

### Other Critical Minerals
- Antimony
- Bauxite (Aluminum)
- Tungsten
- Rare earth elements

## Complex Query Examples

### Multi-Step Analysis

```
First, show me which countries are the top 5 copper producers from 2020-2023.
Then, for those same countries, show me their copper exports during the same period.
Finally, analyze which countries are producing copper primarily for export vs domestic use.
```

### Comparative Studies

```
Compare the production, imports, and exports of lithium between 2015 and 2023.
Identify which countries went from being importers to exporters (or vice versa).
```

### Supply Chain Analysis

```
Show me the global supply chain for cobalt from 2020-2023:
1. Top producing countries
2. Top exporting countries
3. Top importing countries
Explain the flow and any notable patterns.
```

### Market Intelligence

```
For rare earth elements from 2018-2023:
1. Which countries dominate production?
2. What's the concentration of supply?
3. Which countries are trying to diversify their supply through imports?
```

## Technical Details

### Data Source
- **Provider**: British Geological Survey (BGS)
- **Service**: WFS 2.0.0 (Web Feature Service)
- **Format**: GeoJSON (converted to readable summaries)
- **URL**: https://ogc2.bgs.ac.uk/cgi-bin/UKWM/ows

### Performance
- **Timeout**: 30 seconds
- **Character Limit**: 25,000 characters per response
- **Optimal Range**: 3-10 years for fastest responses

### Units
- Units vary by commodity type (tonnes, kg, etc.)
- Units are included in all responses
- Some records may have different commodity subtypes (e.g., metal content vs gross weight)

## Example Conversation Starters

1. "What commodities are available? Then show me lithium production trends."

2. "Which countries produce the most cobalt? Show me data from 2020-2023."

3. "I'm researching battery materials supply chains. Show me production and trade data for lithium, cobalt, and graphite from 2020-2023."

4. "Compare rare earth elements production between 2010 and 2023. Which countries increased production the most?"

5. "Show me the top copper producing countries and analyze their export patterns from 2018-2023."

## Additional Resources

- **BGS Website**: https://www.bgs.ac.uk/technologies/web-services/
- **Dataset Info**: https://www.bgs.ac.uk/datasets/world-mineral-statistics/
- **Data License**: Open Government Licence
- **CGI Commodity Codes**: http://resource.geosciml.org/classifier/cgi/commodity-code/
