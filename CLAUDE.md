# BGS Mineral Statistics

Access global mineral production, import, and export data from 1970-present via the British Geological Survey.

## Quick Start

Try these queries:

```
What commodities are available?
```

```
Show me copper production from 2020-2023
```

```
Which countries produced the most lithium from 2015-2023?
```

## Example Queries

### Basic Queries

**Production Data:**
- "What was global lithium production from 2020-2023?"
- "Show me copper production data for the last 5 years"
- "Which countries produce the most cobalt?"

**Imports & Exports:**
- "Which countries imported the most rare earth elements from 2020-2023?"
- "Show me nickel export data from 2018-2023"
- "What are the top graphite exporters?"

**Detailed Breakdowns:**
- "Give me detailed year-by-year gold production from 2019-2023"
- "Show me iron ore imports with year-by-year breakdown"

### Analysis Queries

**Trends:**
- "How has global lithium production changed from 2015-2023?"
- "Show me the trend in cobalt production over the last decade"

**Comparisons:**
- "Compare copper production between China, Chile, and Peru from 2020-2023"
- "Show me the top 5 lithium producers and their market share"

**Market Dynamics:**
- "Which countries are net exporters of tungsten from 2020-2023?"
- "Compare imports and exports of zinc for the United States from 2018-2023"

## Available Commodities

### Battery Materials
Lithium, Cobalt, Graphite, Nickel

### Precious Metals
Gold, Silver, Platinum

### Base Metals
Copper, Lead, Zinc, Tin

### Steel Industry
Iron ore, Manganese, Chromium

### Other Critical Minerals
Rare earth elements, Tungsten, Antimony, Bauxite

## Data Details

- **Coverage**: 1970-present, all countries
- **Data Types**: Production, Imports, Exports
- **Units**: Vary by commodity (tonnes, kg, etc.)
- **Source**: British Geological Survey
- **License**: Open Government Licence

## Tips

**Year Ranges:**
- Smaller ranges (3-5 years) return faster
- Valid years: 1970 to present

**Formats:**
- Default: Concise summary with top 5 countries
- Detailed: Year-by-year with top 3 per year

**Troubleshooting:**
- Commodity not found? Use search_commodities first
- Timeout? Try a smaller year range
- No data? Check commodity name spelling

## More Information

- WFS Service: https://www.bgs.ac.uk/technologies/web-services/
- Dataset Info: https://www.bgs.ac.uk/datasets/world-mineral-statistics/
