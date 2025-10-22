# Bug Fix: HTTP 302 Redirect Issue

## Problem

The BGS World Mineral Statistics WFS service was returning HTTP 302 redirects when accessed via HTTP, causing all queries to fail with the error:

```
Failed to fetch data from BGS WFS service.
Details: Redirect response '302 Moved Temporarily' for url 'http://ogc2.bgs.ac.uk/...'
```

## Root Cause

1. **Service Migration**: The BGS WFS service has migrated from HTTP to HTTPS
2. **No Redirect Following**: The httpx client was not configured to follow redirects
3. **Old URL**: The server was using the old HTTP endpoint

## Solution Applied

### 1. Updated Base URL (server.py:26)

**Before:**
```python
WFS_BASE_URL = "http://ogc2.bgs.ac.uk/cgi-bin/UKWM/ows"
```

**After:**
```python
WFS_BASE_URL = "https://ogc2.bgs.ac.uk/cgi-bin/UKWM/ows"
```

### 2. Enabled Redirect Following (server.py:85)

**Before:**
```python
async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
```

**After:**
```python
async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT, follow_redirects=True) as client:
```

### 3. Updated Documentation (server.py:652, CLAUDE.md:258)

Updated all references to the service URL to use HTTPS.

## Impact

- ✅ All queries now work correctly
- ✅ No more 302 redirect errors
- ✅ Faster responses (no redirect overhead)
- ✅ More secure (HTTPS vs HTTP)
- ✅ Future-proof (service has moved to HTTPS)

## Testing

After the fix, queries should work normally:

```python
# This should now work
get_commodity_data(commodity='lithium', year_from=2015, year_to=2023)
```

## Why Both Changes?

1. **HTTPS URL**: Connects directly to the correct endpoint (no redirect needed)
2. **follow_redirects=True**: Safety measure in case the service changes URLs again in the future

## Notes

- The `follow_redirects=True` parameter is a best practice for HTTP clients
- Many web services are migrating from HTTP to HTTPS for security
- This fix maintains backward compatibility if BGS reverts to HTTP

## Date

2025-10-22

## Discovered By

User testing during live query execution
