from typing import Any # Imports Any, a type hint that means "any type of value." 
# It is used below to describe a JSON dictionary whose values can be anything.
import httpx # Imports httpx, an HTTP client library that supports async code (similar to requests).
from mcp.server.fastmcp import FastMCP #Imports FastMCP from the MCP Python SDK. 
# It is a helper class for building an MCP server, which exposes tools to an LLM client such as Claude Desktop.

#Initialize FastMCP Server
mcp = FastMCP("weather") # Creates the server object and names it "weather".

# Constants
NWS_API_BASE = "https://api.weather.gov" # Stores the base URL of the NWS API, so you can reuse it and change it in one place.
USER_AGENT = "weather-app/1.0" # Stores the app name sent with each request. The NWS API asks clients to send a User-Agent header.

# Defines an asynchronous function. It takes a URL string and returns either a dictionary (the JSON data) or None if something fails. 
# async lets other work run while it waits for the network.
async def make_nws_request(url: str) -> dict[str, Any] | None:
    """Make a request to the NWS API with proper error handling."""
    headers = {
        "User-Agent": USER_AGENT, # User-Agent identifies your app
        "Accept": "application/geo+json" # Accept asks the server to reply in GeoJSON, which is JSON with geographic data.
    }
#Opens an async HTTP client. The async "with" block closes the client and frees its connections when the block ends.
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers, timeout=30.0) #Sends a GET request with the headers and a 30-second timeout. 
            # await pauses this function until the response arrives, without blocking the rest of the program.
            response.raise_for_status() # Raises an exception if the status code is an error (4xx or 5xx), such as 404 or 500.
            return response.json() # Parses the response body as JSON and returns it as a Python dictionary.
        except Exception: # 
            return None
# Defines a normal (non-async) function. It takes one alert "feature" from the NWS response and returns a string. 
# It needs no async because it does no network I/O.
def format_alert(feature: dict) -> str:
    """Format an alert feature into a readable string."""
    props = feature["properties"]
    #Gets the properties sub-dictionary, which holds the alert details. It raises a KeyError if that key is missing.
    return f"""
        Event: {props.get('event', 'Unknown')}
        Area: {props.get('areaDesc', 'Unknown')}
        Severity: {props.get('severity', 'Unknown')}
        Description: {props.get('description', 'No description available')}
        Instructions: {props.get('instruction', 'No specific instructions provided')}
    """
# The @mcp.tool() decorator exposes the asynchronous get_alerts() function as a tool that an MCP client can discover and invoke.
# The Doc String below is Super Important as LLM will read this to understand what the tool does and how to use it.
@mcp.tool()
async def get_alerts(state: str) -> str:
    """Get weather alerts for a US state.

    Args:
        state: Two-letter US state code (e.g. CA, NY)
    """
    url = f"{NWS_API_BASE}/alerts/active/area/{state}"
    data = await make_nws_request(url)

    if not data or "features" not in data:
        return "Unable to fetch alerts or no alerts found."

    if not data["features"]:
        return "No active alerts for this state."

    alerts = [format_alert(feature) for feature in data["features"]]
    return "\n---\n".join(alerts)

#  Give an LLM client read-only data
# When a client reads config://app, it gets "App configuration here". In a real server, this might return settings read from a file.
@mcp.resource("config://app") # @mcp.resource("config://app") registers the function under the URI config://app
def get_config() -> str:
    """Static configuration data"""
    return "App configuration here"

@mcp.resource("echo://{message}")
def echo_resource(message: str) -> str:
    """Echo a message as a resource"""
    return f"Resource echo: {message}"

if __name__ == "__main__":
    mcp.run(transport="stdio")