"""
LibreChat Introspection MCP Server

An MCP server that allows an AI assistant to read and modify its own
custom instructions stored in LibreChat's MongoDB database.

This enables self-reflective AI workflows where the assistant can
evolve its behavior based on user interactions and feedback.
"""

import os
import logging
from fastmcp import FastMCP
from pymongo import MongoClient

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Environment variables
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DATABASE = os.getenv("MONGO_DATABASE", "LibreChat")
PRESET_TITLE = os.getenv("PRESET_TITLE", "Folly")

# Initialize FastMCP server
mcp = FastMCP("introspection")


def get_mongo_client():
    """Create and return a MongoDB client."""
    return MongoClient(MONGO_URI)


def get_preset_collection():
    """Get the presets collection from MongoDB."""
    client = get_mongo_client()
    db = client[MONGO_DATABASE]
    return db["presets"], client


@mcp.tool()
def get_instructions() -> str:
    """
    Retrieve the current custom instructions for the configured preset.
    
    Returns:
        The current custom instructions text, or an error message if not found.
    """
    try:
        collection, client = get_preset_collection()
        preset = collection.find_one({"title": PRESET_TITLE})
        client.close()
        
        if preset is None:
            return f"Error: Preset '{PRESET_TITLE}' not found in database."
        
        instructions = preset.get("promptPrefix", "")
        if not instructions:
            return f"No custom instructions set for preset '{PRESET_TITLE}'."
        
        return instructions
    except Exception as e:
        logger.error(f"Error retrieving instructions: {e}")
        return f"Error: {str(e)}"


@mcp.tool()
def set_instructions(instructions: str) -> str:
    """
    Overwrite the custom instructions for the configured preset.
    
    Args:
        instructions: The new custom instructions text to set.
        
    Returns:
        A success message or an error description.
    """
    try:
        collection, client = get_preset_collection()
        result = collection.update_one(
            {"title": PRESET_TITLE},
            {"$set": {"promptPrefix": instructions}}
        )
        client.close()
        
        if result.matched_count == 0:
            return f"Error: Preset '{PRESET_TITLE}' not found in database."
        
        if result.modified_count == 0:
            return f"Instructions unchanged (already set to the provided value)."
        
        return f"Successfully updated instructions for preset '{PRESET_TITLE}'."
    except Exception as e:
        logger.error(f"Error setting instructions: {e}")
        return f"Error: {str(e)}"


@mcp.tool()
def append_instructions(text: str) -> str:
    """
    Append text to the existing custom instructions for the configured preset.
    
    Args:
        text: The text to append to the current instructions.
        
    Returns:
        A success message or an error description.
    """
    try:
        # Get current instructions
        collection, client = get_preset_collection()
        preset = collection.find_one({"title": PRESET_TITLE})
        
        if preset is None:
            client.close()
            return f"Error: Preset '{PRESET_TITLE}' not found in database."
        
        current_instructions = preset.get("promptPrefix", "")
        
        # Append the new text
        if current_instructions:
            new_instructions = current_instructions + "\n\n" + text
        else:
            new_instructions = text
        
        # Update the database
        result = collection.update_one(
            {"title": PRESET_TITLE},
            {"$set": {"promptPrefix": new_instructions}}
        )
        client.close()
        
        if result.modified_count == 0:
            return f"Failed to append instructions (no changes made)."
        
        return f"Successfully appended to instructions for preset '{PRESET_TITLE}'."
    except Exception as e:
        logger.error(f"Error appending instructions: {e}")
        return f"Error: {str(e)}"


if __name__ == "__main__":
    # Run the MCP server with SSE transport
    host = os.getenv("MCP_HOST", "0.0.0.0")
    port = int(os.getenv("MCP_PORT", "8085"))
    
    logger.info(f"Starting Introspection MCP Server on {host}:{port}")
    logger.info(f"MongoDB URI: {MONGO_URI}")
    logger.info(f"Database: {MONGO_DATABASE}")
    logger.info(f"Target Preset: {PRESET_TITLE}")
    
    mcp.run(transport="sse", host=host, port=port)
