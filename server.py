"""
BGS World Mineral Statistics MCP Server

Access global mineral production, import, and export data from the
British Geological Survey (1970-present).

Data source: https://www.bgs.ac.uk/technologies/web-services/
License: Open Government Licence
"""

from fastmcp import FastMCP
from pydantic import BaseModel, Field, field_validator
import httpx
from typing import Literal
from datetime import datetime

# ============================================================================
# CONFIGURATION
# ============================================================================

mcp = FastMCP("bgs-minerals")

WFS_BASE_URL = "https://ogc2.bgs.ac.uk/cgi-bin/UKWM/ows"
CURRENT_YEAR = datetime.now().year
REQUEST_TIMEOUT = 30.0
CHARACTER_LIMIT = 25000

# CGI commodity codes - add more from: http://resource.geosciml.org/classifier/cgi/commodity-code/
COMMODITY_URIS = {
    "antimony": "http://resource.geosciml.org/classifier/cgi/commodity-code/antimony",
    "bauxite": "http://resource.geosciml.org/classifier/cgi/commodity-code/bauxite",
    "chromium": "http://resource.geosciml.org/classifier/cgi/commodity-code/chromium",
    "cobalt": "http://resource.geosciml.org/classifier/cgi/commodity-code/cobalt",
    "copper": "http://resource.geosciml.org/classifier/cgi/commodity-code/copper",
    "gold": "http://resource.geosciml.org/classifier/cgi/commodity-code/gold",
    "graphite": "http://resource.geosciml.org/classifier/cgi/commodity-code/graphite",
    "iron ore": "http://resource.geosciml.org/classifier/cgi/commodity-code/iron-ore",
    "lead": "http://resource.geosciml.org/classifier/cgi/commodity-code/lead",
    "lithium": "http://resource.geosciml.org/classifier/cgi/commodity-code/lithium",
    "manganese": "http://resource.geosciml.org/classifier/cgi/commodity-code/manganese",
    "nickel": "http://resource.geosciml.org/classifier/cgi/commodity-code/nickel",
    "platinum": "http://resource.geosciml.org/classifier/cgi/commodity-code/platinum",
    "rare earth elements": "http://resource.geosciml.org/classifier/cgi/commodity-code/rare-earth-element",
    "silver": "http://resource.geosciml.org/classifier/cgi/commodity-code/silver",
    "tin": "http://resource.geosciml.org/classifier/cgi/commodity-code/tin",
    "tungsten": "http://resource.geosciml.org/classifier/cgi/commodity-code/tungsten",
    "zinc": "http://resource.geosciml.org/classifier/cgi/commodity-code/zinc",
}

# ============================================================================
# UTILITIES
# ============================================================================


async def fetch_wfs(stored_query_id: str, params: dict[str, str]) -> dict:
    """Fetch data from BGS WFS service."""
    query_params = {
        "service": "WFS",
        "version": "2.0.0",
        "request": "GetFeature",
        "STOREDQUERY_ID": stored_query_id,
        "outputFormat": "JSON",
        **params,
    }

    async with httpx.AsyncClient(
        timeout=REQUEST_TIMEOUT, follow_redirects=True
    ) as client:
        response = await client.get(WFS_BASE_URL, params=query_params)
        response.raise_for_status()
        return response.json()


def find_commodity_uri(name: str) -> str | None:
    """Match commodity name to CGI URI (exact or partial match)."""
    name_lower = name.lower().strip()

    if name_lower in COMMODITY_URIS:
        return COMMODITY_URIS[name_lower]

    for key, uri in COMMODITY_URIS.items():
        if name_lower in key or key in name_lower:
            return uri

    return None


def aggregate_by_country(data: list[dict]) -> list[tuple[str, float]]:
    """Aggregate data by country and return sorted by amount."""
    totals = {}
    for record in data:
        country = record["country"]
        totals[country] = totals.get(country, 0) + record["amount"]
    return sorted(totals.items(), key=lambda x: x[1], reverse=True)


def group_by_year(data: list[dict]) -> dict[int, list[dict]]:
    """Group data records by year."""
    yearly = {}
    for record in data:
        year = record["year"]
        if year not in yearly:
            yearly[year] = []
        yearly[year].append(record)
    return yearly


def format_data_section(
    data: list[dict], title: str, top_n: int = 5
) -> list[str]:
    """Format a data section (production/imports/exports)."""
    if not data:
        return []

    output = [f"\n{title}:"]
    total = sum(d["amount"] for d in data)
    years = sorted(set(d["year"] for d in data))
    countries = len(set(d["country"] for d in data))
    unit = data[0]["unit"]

    output.append(f"  Total: {total:,.0f} {unit} ({years[0]}-{years[-1]})")
    output.append(f"  Countries: {countries}")
    output.append(f"  Top {top_n}:")

    for country, amount in aggregate_by_country(data)[:top_n]:
        pct = (amount / total) * 100
        output.append(f"    - {country}: {amount:,.0f} ({pct:.1f}%)")

    return output


def format_year_section(data: list[dict], title: str) -> list[str]:
    """Format year-by-year breakdown."""
    if not data:
        return []

    output = [f"\n{title}:", "-" * 50]
    yearly = group_by_year(data)

    for year in sorted(yearly.keys()):
        records = yearly[year]
        total = sum(r["amount"] for r in records)
        unit = records[0]["unit"]
        output.append(f"\n{year}: {total:,.0f} {unit}")

        for country, amount in aggregate_by_country(records)[:3]:
            output.append(f"  {country}: {amount:,.0f}")

    return output


def format_mineral_data(data: dict, commodity: str, format_type: str) -> str:
    """Format WFS response for LLM consumption."""
    features = data.get("features", [])

    if not features:
        return f"No data found for {commodity} in the specified year range."

    # Extract data by type
    production, imports, exports = [], [], []

    for feature in features:
        props = feature["properties"]
        year, country = props.get("YEAR"), props.get("COUNTRY_NAME")

        if props.get("PROD_AMOUNT"):
            production.append({
                "year": year,
                "country": country,
                "amount": props["PROD_AMOUNT"],
                "unit": props.get("PROD_UNIT", ""),
            })

        if props.get("IMP_AMOUNT"):
            imports.append({
                "year": year,
                "country": country,
                "amount": props["IMP_AMOUNT"],
                "unit": props.get("IMP_UNIT", ""),
            })

        if props.get("EXP_AMOUNT"):
            exports.append({
                "year": year,
                "country": country,
                "amount": props["EXP_AMOUNT"],
                "unit": props.get("EXP_UNIT", ""),
            })

    # Format output
    output = [f"{commodity.title()} Data Summary\n", "=" * 50]

    if format_type == "concise":
        output.extend(format_data_section(production, "Production"))
        output.extend(format_data_section(imports, "Imports"))
        output.extend(format_data_section(exports, "Exports"))
    else:
        output.extend(format_year_section(production, "Production by Year"))
        output.extend(format_year_section(imports, "Imports by Year"))
        output.extend(format_year_section(exports, "Exports by Year"))

    output.append(f"\nTotal records: {len(production) + len(imports) + len(exports)}")

    result = "\n".join(output)

    if len(result) > CHARACTER_LIMIT:
        result = result[:CHARACTER_LIMIT - 50] + "\n\n[Output truncated]"

    return result


# ============================================================================
# MODELS
# ============================================================================


class CommodityDataInput(BaseModel):
    """Input for get_commodity_data tool."""

    model_config = {"str_strip_whitespace": True}

    commodity: str = Field(
        description="Commodity name (e.g., 'copper', 'lithium')",
        min_length=1,
        examples=["copper", "lithium", "rare earth elements"],
    )
    year_from: int = Field(
        ge=1970,
        le=CURRENT_YEAR,
        description=f"Start year (1970-{CURRENT_YEAR})",
        examples=[2020],
    )
    year_to: int = Field(
        ge=1970,
        le=CURRENT_YEAR,
        description=f"End year (1970-{CURRENT_YEAR})",
        examples=[2023],
    )
    response_format: Literal["concise", "detailed"] = Field(
        default="concise",
        description="concise=summary, detailed=year-by-year",
    )

    @field_validator("year_to")
    @classmethod
    def validate_year_range(cls, year_to: int, info) -> int:
        year_from = info.data.get("year_from")
        if year_from and year_to < year_from:
            raise ValueError(f"year_to must be >= year_from ({year_from})")
        return year_to


class SearchCommoditiesInput(BaseModel):
    """Input for search_commodities tool."""

    model_config = {"str_strip_whitespace": True}

    search_term: str | None = Field(
        default=None,
        description="Optional keyword filter (case-insensitive)",
        examples=["copper", "rare"],
    )


# ============================================================================
# TOOLS
# ============================================================================


@mcp.tool()
async def get_commodity_data(input: CommodityDataInput) -> str:
    """
    Get mineral production, imports, and exports data.

    Retrieves global statistics from the British Geological Survey's World
    Mineral Statistics dataset (1970-present). Returns data for all countries
    that reported the specified commodity.

    Use this for:
    - Analyzing production trends
    - Comparing import/export volumes
    - Identifying top producers/importers/exporters

    Args:
        input: Commodity name, year range, and format

    Returns:
        Formatted summary with totals and top countries
    """
    try:
        commodity_uri = find_commodity_uri(input.commodity)

        if not commodity_uri:
            available = ", ".join(sorted(COMMODITY_URIS.keys())[:10])
            return (
                f"Commodity '{input.commodity}' not recognized.\n\n"
                f"Use search_commodities to find available names.\n"
                f"Examples: {available}..."
            )

        params = {
            "CGI_URL": commodity_uri,
            "YEAR-FROM": str(input.year_from),
            "YEAR-TO": str(input.year_to),
        }

        data = await fetch_wfs("CommodityURIByYearRangeStoredQuery", params)
        return format_mineral_data(data, input.commodity, input.response_format)

    except httpx.TimeoutException:
        return (
            f"Request timed out. Try a smaller year range "
            f"({input.year_to - input.year_from + 1} years requested)."
        )
    except httpx.HTTPError as e:
        return f"Service error: {str(e)}\n\nTry again in a moment or use get_capabilities to check status."
    except Exception as e:
        return f"Error: {str(e)}\n\nTry a different commodity or year range."


@mcp.tool()
async def search_commodities(input: SearchCommoditiesInput) -> str:
    """
    List or search available mineral commodities.

    Use this to discover what commodities are available before querying data.

    Args:
        input: Optional search term to filter results

    Returns:
        List of available commodity names
    """
    commodities = sorted(COMMODITY_URIS.keys())

    if input.search_term:
        search_lower = input.search_term.lower().strip()
        commodities = [c for c in commodities if search_lower in c.lower()]

        if not commodities:
            return f"No matches for '{input.search_term}'. Try a different term or search without filter."

        output = [f"Commodities matching '{input.search_term}' ({len(commodities)}):\n"]
    else:
        output = [f"Available Commodities ({len(commodities)}):\n"]

    for commodity in commodities:
        output.append(f"  - {commodity}")

    output.append("\nUse exact names in get_commodity_data.")
    return "\n".join(output)


@mcp.tool()
async def get_capabilities() -> str:
    """
    Get BGS WFS service information.

    Returns service metadata, data coverage, and documentation links.
    Use for troubleshooting connection issues.
    """
    return """BGS World Mineral Statistics WFS Service

Service: https://ogc2.bgs.ac.uk/cgi-bin/UKWM/ows
Version: WFS 2.0.0

Data Coverage:
- Years: 1970 to present
- Geographic: All countries worldwide
- Data: Production, Imports, Exports
- Commodities: Major minerals and metals

Formats: JSON, CSV, GML
License: Open Government Licence (BGS)

Documentation:
https://www.bgs.ac.uk/technologies/web-services/
https://www.bgs.ac.uk/datasets/world-mineral-statistics/

Troubleshooting:
- Timeout? Try smaller year ranges (3-5 years)
- No data? Use search_commodities to verify name
- Service down? Check documentation links above

Test: get_commodity_data(commodity='copper', year_from=2020, year_to=2022)
"""


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    mcp.run()
