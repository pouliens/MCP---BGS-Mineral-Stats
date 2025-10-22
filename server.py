"""
BGS World Mineral Statistics MCP Server

Provides access to global mineral production, import, and export data
from the British Geological Survey (1970-present).

Usage:
    python server.py

Data source: https://www.bgs.ac.uk/technologies/web-services/
License: Open Government Licence
"""

from fastmcp import FastMCP
from pydantic import BaseModel, Field, field_validator
import httpx
from typing import Literal, Optional, Any
from datetime import datetime
import json

# ============================================================================
# CONFIGURATION
# ============================================================================
mcp = FastMCP("bgs-minerals")

WFS_BASE_URL = "http://ogc2.bgs.ac.uk/cgi-bin/UKWM/ows"
CHARACTER_LIMIT = 25000
CURRENT_YEAR = datetime.now().year
REQUEST_TIMEOUT = 30.0

# Common commodities with their CGI URI codes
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
# SHARED UTILITIES
# ============================================================================


async def fetch_wfs(
    stored_query_id: str, params: dict[str, str], output_format: str = "JSON"
) -> Any:
    """
    Fetch data from BGS WFS service.

    Args:
        stored_query_id: WFS stored query identifier
        params: Query parameters (CGI_URL, YEAR-FROM, YEAR-TO)
        output_format: Response format (JSON, CSV, GML)

    Returns:
        Parsed JSON response from WFS service

    Raises:
        httpx.HTTPError: If request fails
        json.JSONDecodeError: If response is not valid JSON
    """
    query_params = {
        "service": "WFS",
        "version": "2.0.0",
        "request": "GetFeature",
        "STOREDQUERY_ID": stored_query_id,
        "outputFormat": output_format,
        **params,
    }

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
        response = await client.get(WFS_BASE_URL, params=query_params)
        response.raise_for_status()
        return response.json()


def find_commodity_uri(name: str) -> Optional[str]:
    """
    Match commodity name to CGI URI.

    Args:
        name: Commodity name (case-insensitive)

    Returns:
        CGI URI if found, None otherwise
    """
    name_lower = name.lower().strip()

    # Exact match
    if name_lower in COMMODITY_URIS:
        return COMMODITY_URIS[name_lower]

    # Partial match
    for key, uri in COMMODITY_URIS.items():
        if name_lower in key or key in name_lower:
            return uri

    return None


def format_mineral_data(
    data: dict[str, Any], commodity_name: str, format_type: str = "concise"
) -> str:
    """
    Format WFS response for LLM consumption.

    Args:
        data: GeoJSON FeatureCollection from WFS
        commodity_name: Name of the commodity
        format_type: "concise" or "detailed"

    Returns:
        Formatted string suitable for LLM
    """
    features = data.get("features", [])

    if not features:
        return f"No data found for {commodity_name} in the specified year range."

    # Separate data by type and aggregate
    production_data = []
    import_data = []
    export_data = []

    for feature in features:
        props = feature["properties"]
        year = props.get("YEAR")
        country = props.get("COUNTRY_NAME")

        # Production
        if props.get("PROD_AMOUNT"):
            production_data.append(
                {
                    "year": year,
                    "country": country,
                    "amount": props["PROD_AMOUNT"],
                    "unit": props.get("PROD_UNIT", ""),
                    "commodity_type": props.get("ERML_COMMODITY", ""),
                }
            )

        # Imports
        if props.get("IMP_AMOUNT"):
            import_data.append(
                {
                    "year": year,
                    "country": country,
                    "amount": props["IMP_AMOUNT"],
                    "unit": props.get("IMP_UNIT", ""),
                    "commodity_type": props.get("ERML_COMMODITY", ""),
                }
            )

        # Exports
        if props.get("EXP_AMOUNT"):
            export_data.append(
                {
                    "year": year,
                    "country": country,
                    "amount": props["EXP_AMOUNT"],
                    "unit": props.get("EXP_UNIT", ""),
                    "commodity_type": props.get("ERML_COMMODITY", ""),
                }
            )

    if format_type == "concise":
        return _format_concise(
            commodity_name, production_data, import_data, export_data
        )
    else:
        return _format_detailed(
            commodity_name, production_data, import_data, export_data
        )


def _format_concise(
    commodity_name: str, production_data: list, import_data: list, export_data: list
) -> str:
    """Format data in concise mode."""
    output = [f"{commodity_name.title()} Data Summary\n"]
    output.append("=" * 50)

    # Production summary
    if production_data:
        total_prod = sum(d["amount"] for d in production_data)
        years = sorted(set(d["year"] for d in production_data))
        countries_count = len(set(d["country"] for d in production_data))

        # Top producers
        country_totals = {}
        for d in production_data:
            country_totals[d["country"]] = (
                country_totals.get(d["country"], 0) + d["amount"]
            )
        top_producers = sorted(
            country_totals.items(), key=lambda x: x[1], reverse=True
        )[:5]

        output.append(f"\nProduction ({years[0]}-{years[-1]}):")
        output.append(f"  Total: {total_prod:,.0f} {production_data[0]['unit']}")
        output.append(f"  Countries: {countries_count}")
        output.append(f"  Top 5 producers:")
        for country, amount in top_producers:
            percentage = (amount / total_prod) * 100
            output.append(f"    - {country}: {amount:,.0f} ({percentage:.1f}%)")

    # Imports summary
    if import_data:
        total_imp = sum(d["amount"] for d in import_data)
        countries_count = len(set(d["country"] for d in import_data))

        country_totals = {}
        for d in import_data:
            country_totals[d["country"]] = (
                country_totals.get(d["country"], 0) + d["amount"]
            )
        top_importers = sorted(
            country_totals.items(), key=lambda x: x[1], reverse=True
        )[:5]

        output.append(f"\nImports:")
        output.append(f"  Total: {total_imp:,.0f} {import_data[0]['unit']}")
        output.append(f"  Countries: {countries_count}")
        output.append(f"  Top 5 importers:")
        for country, amount in top_importers:
            percentage = (amount / total_imp) * 100
            output.append(f"    - {country}: {amount:,.0f} ({percentage:.1f}%)")

    # Exports summary
    if export_data:
        total_exp = sum(d["amount"] for d in export_data)
        countries_count = len(set(d["country"] for d in export_data))

        country_totals = {}
        for d in export_data:
            country_totals[d["country"]] = (
                country_totals.get(d["country"], 0) + d["amount"]
            )
        top_exporters = sorted(
            country_totals.items(), key=lambda x: x[1], reverse=True
        )[:5]

        output.append(f"\nExports:")
        output.append(f"  Total: {total_exp:,.0f} {export_data[0]['unit']}")
        output.append(f"  Countries: {countries_count}")
        output.append(f"  Top 5 exporters:")
        for country, amount in top_exporters:
            percentage = (amount / total_exp) * 100
            output.append(f"    - {country}: {amount:,.0f} ({percentage:.1f}%)")

    output.append(
        f"\nTotal records: {len(production_data) + len(import_data) + len(export_data)}"
    )

    result = "\n".join(output)

    # Enforce character limit
    if len(result) > CHARACTER_LIMIT:
        result = (
            result[: CHARACTER_LIMIT - 100] + "\n\n[Output truncated due to size limit]"
        )

    return result


def _format_detailed(
    commodity_name: str, production_data: list, import_data: list, export_data: list
) -> str:
    """Format data in detailed mode with year-by-year breakdown."""
    output = [f"{commodity_name.title()} Data - Detailed View\n"]
    output.append("=" * 50)

    # Production by year
    if production_data:
        output.append("\nProduction by Year:")
        output.append("-" * 50)

        # Group by year
        yearly_data = {}
        for d in production_data:
            year = d["year"]
            if year not in yearly_data:
                yearly_data[year] = []
            yearly_data[year].append(d)

        for year in sorted(yearly_data.keys()):
            year_records = yearly_data[year]
            year_total = sum(r["amount"] for r in year_records)
            output.append(f"\n{year}: {year_total:,.0f} {year_records[0]['unit']}")

            # Top 3 countries for this year
            country_amounts = {}
            for r in year_records:
                country_amounts[r["country"]] = (
                    country_amounts.get(r["country"], 0) + r["amount"]
                )
            top_3 = sorted(country_amounts.items(), key=lambda x: x[1], reverse=True)[
                :3
            ]

            for country, amount in top_3:
                output.append(f"  {country}: {amount:,.0f}")

    # Imports by year
    if import_data:
        output.append("\n\nImports by Year:")
        output.append("-" * 50)

        yearly_data = {}
        for d in import_data:
            year = d["year"]
            if year not in yearly_data:
                yearly_data[year] = []
            yearly_data[year].append(d)

        for year in sorted(yearly_data.keys()):
            year_records = yearly_data[year]
            year_total = sum(r["amount"] for r in year_records)
            output.append(f"\n{year}: {year_total:,.0f} {year_records[0]['unit']}")

            country_amounts = {}
            for r in year_records:
                country_amounts[r["country"]] = (
                    country_amounts.get(r["country"], 0) + r["amount"]
                )
            top_3 = sorted(country_amounts.items(), key=lambda x: x[1], reverse=True)[
                :3
            ]

            for country, amount in top_3:
                output.append(f"  {country}: {amount:,.0f}")

    # Exports by year
    if export_data:
        output.append("\n\nExports by Year:")
        output.append("-" * 50)

        yearly_data = {}
        for d in export_data:
            year = d["year"]
            if year not in yearly_data:
                yearly_data[year] = []
            yearly_data[year].append(d)

        for year in sorted(yearly_data.keys()):
            year_records = yearly_data[year]
            year_total = sum(r["amount"] for r in year_records)
            output.append(f"\n{year}: {year_total:,.0f} {year_records[0]['unit']}")

            country_amounts = {}
            for r in year_records:
                country_amounts[r["country"]] = (
                    country_amounts.get(r["country"], 0) + r["amount"]
                )
            top_3 = sorted(country_amounts.items(), key=lambda x: x[1], reverse=True)[
                :3
            ]

            for country, amount in top_3:
                output.append(f"  {country}: {amount:,.0f}")

    result = "\n".join(output)

    # Enforce character limit
    if len(result) > CHARACTER_LIMIT:
        result = (
            result[: CHARACTER_LIMIT - 100] + "\n\n[Output truncated due to size limit]"
        )

    return result


# ============================================================================
# PYDANTIC MODELS
# ============================================================================


class CommodityDataInput(BaseModel):
    """Input model for get_commodity_data tool."""

    model_config = {"str_strip_whitespace": True}

    commodity: str = Field(
        ...,
        description="Commodity name (e.g., 'copper', 'lithium', 'gold'). "
        "Use search_commodities tool to find available commodity names.",
        min_length=1,
        examples=["copper", "lithium", "gold", "rare earth elements"],
    )
    year_from: int = Field(
        ...,
        ge=1970,
        le=CURRENT_YEAR,
        description=f"Start year for data range (1970-{CURRENT_YEAR})",
        examples=[2020, 2015, 2010],
    )
    year_to: int = Field(
        ...,
        ge=1970,
        le=CURRENT_YEAR,
        description=f"End year for data range (1970-{CURRENT_YEAR})",
        examples=[2022, 2023, 2024],
    )
    response_format: Literal["concise", "detailed"] = Field(
        default="concise",
        description="Output format: 'concise' for summary, 'detailed' for year-by-year breakdown",
    )

    @field_validator("year_to")
    @classmethod
    def validate_year_range(cls, year_to: int, info) -> int:
        """Ensure year_to >= year_from."""
        year_from = info.data.get("year_from")
        if year_from and year_to < year_from:
            raise ValueError(f"year_to ({year_to}) must be >= year_from ({year_from})")
        return year_to


class SearchCommoditiesInput(BaseModel):
    """Input model for search_commodities tool."""

    model_config = {"str_strip_whitespace": True}

    search_term: Optional[str] = Field(
        default=None,
        description="Optional keyword to filter commodities (case-insensitive)",
        examples=["copper", "rare", "earth"],
    )


# ============================================================================
# TOOLS
# ============================================================================


@mcp.tool(
    readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True
)
async def get_commodity_data(input: CommodityDataInput) -> str:
    """
    Get production, imports, and exports data for a mineral commodity.

    Retrieves global mineral statistics from the British Geological Survey's
    World Mineral Statistics dataset. Returns production, import, and export
    data for all countries that reported data for the specified commodity
    and year range.

    This tool queries the BGS WFS 2.0 service using stored queries to fetch
    comprehensive mineral statistics. Data coverage spans from 1970 to present,
    covering all countries and commodities.

    Use this tool when you need to:
    - Analyze global production trends for a specific mineral
    - Compare import/export volumes across countries
    - Identify top producing/importing/exporting countries
    - Get historical data for mineral commodities

    Examples of when to use this tool:
    - "What was global copper production from 2020-2022?"
    - "Which countries imported the most lithium between 2015-2023?"
    - "Show me gold export data for the last 5 years"

    Args:
        input: CommodityDataInput containing:
            - commodity: Name of the mineral (e.g., "copper", "lithium")
            - year_from: Start year (1970-present)
            - year_to: End year (1970-present)
            - response_format: "concise" (summary) or "detailed" (year-by-year)

    Returns:
        Formatted string containing:
        - Production summary with totals and top producers
        - Import summary with totals and top importers
        - Export summary with totals and top exporters

        Concise format provides aggregated totals and top 5 countries.
        Detailed format provides year-by-year breakdown with top 3 countries per year.

    Error Handling:
        - If commodity not found: Returns list of available commodities
        - If no data for year range: Returns message suggesting different years
        - If WFS service error: Returns error message with retry suggestion
        - If network timeout: Returns timeout message (service may be slow)

    Data Notes:
        - Units vary by commodity type (tonnes, kg, etc.)
        - Not all countries report all data types (production/imports/exports)
        - Some records may have different commodity subtypes (e.g., metal content vs gross weight)
        - Data is sourced from BGS under Open Government Licence
    """
    try:
        # Find commodity URI
        commodity_uri = find_commodity_uri(input.commodity)

        if not commodity_uri:
            available = ", ".join(sorted(COMMODITY_URIS.keys()))
            return (
                f"Commodity '{input.commodity}' not recognized.\n\n"
                f"**Next Steps:**\n"
                f"1. Use search_commodities tool to find similar commodities\n"
                f"2. Or try one of these exact names: {available}\n\n"
                f"Example: get_commodity_data(commodity='copper', year_from=2020, year_to=2022)"
            )

        # Fetch data from WFS
        params = {
            "CGI_URL": commodity_uri,
            "YEAR-FROM": str(input.year_from),
            "YEAR-TO": str(input.year_to),
        }

        data = await fetch_wfs("CommodityURIByYearRangeStoredQuery", params)

        # Format response
        result = format_mineral_data(data, input.commodity, input.response_format)

        return result

    except httpx.TimeoutException:
        return (
            f"Request timed out after {REQUEST_TIMEOUT} seconds.\n\n"
            f"**Next Steps:**\n"
            f"1. Try a smaller year range (e.g., 3-5 years instead of {input.year_to - input.year_from + 1})\n"
            f"2. Wait 30 seconds and retry the same request\n"
            f"3. Use get_capabilities tool to check service status"
        )
    except httpx.HTTPError as e:
        return (
            f"Failed to fetch data from BGS WFS service.\n\n"
            f"Details: {str(e)}\n\n"
            f"**Next Steps:**\n"
            f"1. Use get_capabilities tool to verify service is operational\n"
            f"2. Try again in 1-2 minutes if service is under maintenance\n"
            f"3. Check service status: https://www.bgs.ac.uk/technologies/web-services/"
        )
    except json.JSONDecodeError:
        return (
            f"Received invalid response from WFS service.\n\n"
            f"**Next Steps:**\n"
            f"1. Use get_capabilities tool to verify service is operational\n"
            f"2. Try a different commodity or year range\n"
            f"3. The service may be returning an error in HTML/XML format"
        )
    except Exception as e:
        return (
            f"Unexpected error occurred: {str(e)}\n\n"
            f"**Next Steps:**\n"
            f"1. Try the request again with the same parameters\n"
            f"2. If error persists, try a different commodity or year range\n"
            f"3. Report persistent issues to the user"
        )


@mcp.tool(readOnlyHint=True, destructiveHint=False, idempotentHint=True)
async def search_commodities(input: SearchCommoditiesInput) -> str:
    """
    List available mineral commodities or search by keyword.

    Returns a list of mineral commodities available in the BGS World Mineral
    Statistics dataset. Commodities can be filtered by an optional search term.

    Use this tool when you need to:
    - Discover what commodities are available
    - Find the correct commodity name before calling get_commodity_data
    - Search for commodities by keyword (e.g., "rare", "earth")

    Examples:
    - "What commodities are available?"
    - "Search for commodities containing 'rare'"
    - "Find all copper-related commodities"

    Args:
        input: SearchCommoditiesInput containing:
            - search_term: Optional keyword to filter results (case-insensitive)

    Returns:
        List of available commodity names matching the search term.
        If no search term provided, returns all available commodities.

    Usage Notes:
        - Commodity names are case-insensitive when used in get_commodity_data
        - Use the exact commodity name from this list in get_commodity_data
        - Some commodities may have limited data for certain year ranges
    """
    commodities = sorted(COMMODITY_URIS.keys())

    if input.search_term:
        search_lower = input.search_term.lower().strip()
        commodities = [c for c in commodities if search_lower in c.lower()]

        if not commodities:
            return (
                f"No commodities found matching '{input.search_term}'.\n\n"
                f"Try a different search term, or call without search_term to see all available commodities."
            )

        output = [
            f"Commodities matching '{input.search_term}' ({len(commodities)} found):\n"
        ]
    else:
        output = [f"Available Commodities ({len(commodities)} total):\n"]

    for commodity in commodities:
        output.append(f"  - {commodity}")

    output.append(f"\nUse these exact names in the get_commodity_data tool.")
    output.append(
        f"Example: get_commodity_data(commodity='copper', year_from=2020, year_to=2022)"
    )

    return "\n".join(output)


@mcp.tool(
    readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True
)
async def get_capabilities() -> str:
    """
    Get information about the BGS World Mineral Statistics WFS service.

    Returns metadata about the BGS WFS service including available stored queries,
    data coverage, supported formats, and service endpoints.

    Use this tool when you need to:
    - Troubleshoot connection issues
    - Understand service capabilities
    - Check what data is available
    - Get service documentation links

    Returns:
        Service metadata including:
        - Service URL and version
        - Data coverage (years, countries)
        - Available stored queries and parameters
        - Supported output formats
        - Documentation links
    """
    return """BGS World Mineral Statistics WFS Service

Service Information:
--------------------
Service URL: http://ogc2.bgs.ac.uk/cgi-bin/UKWM/ows
Version: WFS 2.0.0
Protocol: OGC Web Feature Service

Data Coverage:
--------------
Years: 1970 to present
Geographic Coverage: All countries worldwide
Commodity Coverage: Major minerals, metals, and industrial materials
Data Types: Production, Imports, Exports

Available Stored Queries:
-------------------------
1. CommodityURIByYearRangeStoredQuery
   Purpose: Get production, imports, and exports for a commodity
   Parameters:
     - CGI_URL: Commodity URI from CGI vocabulary
     - YEAR-FROM: Start year (1970-present)
     - YEAR-TO: End year (1970-present)
   Returns: All data types (production, imports, exports) for all countries

2. CommodityImportsByYearRangeStoredQuery
   Purpose: Get imports only for a commodity
   Parameters:
     - ERML_COMMODITY: Commodity name
     - YEAR-FROM: Start year
     - YEAR-TO: End year
   Returns: Import data only

Supported Output Formats:
-------------------------
- JSON (GeoJSON format)
- CSV (Comma-separated values)
- GML (Geography Markup Language)

Commodity Vocabulary:
--------------------
Commodities are identified using CGI (Commission for the Management and
Application of Geoscience Information) vocabulary URIs.

Example: http://resource.geosciml.org/classifier/cgi/commodity-code/copper

Use the search_commodities tool to find available commodities.

Data License:
-------------
Open Government Licence
Data provided by the British Geological Survey (BGS)

Documentation & Support:
------------------------
BGS Web Services: https://www.bgs.ac.uk/technologies/web-services/
WFS Documentation: https://www.bgs.ac.uk/datasets/world-mineral-statistics/

Troubleshooting:
----------------
- If queries fail, the service may be temporarily unavailable
- Try reducing year ranges for faster responses
- Maximum response time is 30 seconds before timeout
- For large datasets, use 'concise' response format to reduce output size

Current Server Status:
----------------------
To test if the service is operational, try:
  get_commodity_data(commodity='copper', year_from=2020, year_to=2022)

If this returns data, the service is working normally.
"""


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    mcp.run()
