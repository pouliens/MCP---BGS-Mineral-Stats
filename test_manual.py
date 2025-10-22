"""Manual test script for BGS Minerals MCP Server"""

import asyncio
import sys

# Add current directory to path
sys.path.insert(0, ".")


async def main():
    """Run manual tests of the server tools."""
    print("Testing BGS Minerals MCP Server")
    print("=" * 60)

    # Import after path is set
    from server import (
        get_commodity_data,
        search_commodities,
        get_capabilities,
        CommodityDataInput,
        SearchCommoditiesInput,
    )

    # Test 1: Search commodities
    print("\n[Test 1] Searching for commodities containing 'copper'...")
    try:
        result = await search_commodities(SearchCommoditiesInput(search_term="copper"))
        print(result[:500])
        print("✓ search_commodities PASSED")
    except Exception as e:
        print(f"✗ search_commodities FAILED: {e}")

    # Test 2: Get copper data (concise)
    print("\n[Test 2] Getting copper data 2020-2022 (concise)...")
    try:
        result = await get_commodity_data(
            CommodityDataInput(
                commodity="copper",
                year_from=2020,
                year_to=2022,
                response_format="concise",
            )
        )
        print(result[:800])
        if "Production" in result and "Total" in result:
            print("✓ get_commodity_data (concise) PASSED")
        else:
            print("✗ get_commodity_data (concise) FAILED: Unexpected format")
    except Exception as e:
        print(f"✗ get_commodity_data FAILED: {e}")

    # Test 3: Get lithium data (detailed)
    print("\n[Test 3] Getting lithium data 2021-2022 (detailed)...")
    try:
        result = await get_commodity_data(
            CommodityDataInput(
                commodity="lithium",
                year_from=2021,
                year_to=2022,
                response_format="detailed",
            )
        )
        print(result[:800])
        if "Detailed View" in result:
            print("✓ get_commodity_data (detailed) PASSED")
        else:
            print("✗ get_commodity_data (detailed) FAILED: Unexpected format")
    except Exception as e:
        print(f"✗ get_commodity_data (detailed) FAILED: {e}")

    # Test 4: Invalid commodity
    print("\n[Test 4] Testing error handling with invalid commodity...")
    try:
        result = await get_commodity_data(
            CommodityDataInput(
                commodity="invalid_mineral", year_from=2020, year_to=2022
            )
        )
        if "Error: Commodity" in result and "not found" in result:
            print("✓ Error handling PASSED")
        else:
            print("✗ Error handling FAILED: Expected error message")
    except Exception as e:
        print(f"✗ Error handling FAILED: {e}")

    # Test 5: Get capabilities
    print("\n[Test 5] Getting service capabilities...")
    try:
        result = await get_capabilities()
        if "BGS World Mineral Statistics" in result and "WFS" in result:
            print(result[:500])
            print("✓ get_capabilities PASSED")
        else:
            print("✗ get_capabilities FAILED: Unexpected format")
    except Exception as e:
        print(f"✗ get_capabilities FAILED: {e}")

    print("\n" + "=" * 60)
    print("Manual testing complete!")
    print("\nNote: These tests verify the code works correctly.")
    print("To use in production, run: python server.py")


if __name__ == "__main__":
    asyncio.run(main())
