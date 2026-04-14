import os
import sys
import logging
from mcp.server.fastmcp import FastMCP
from unstructured.partition.auto import partition

# Mute noisy unstructured logs that might corrupt MCP stdio protocol
logging.getLogger("unstructured").setLevel(logging.ERROR)

mcp = FastMCP("Unstructured Document Loader")

@mcp.tool()
def parse_document(file_path: str) -> str:
    """
    Parses a document (PDF, DOCX, Images, etc.) and extracts its text and structure using unstructured.
    Supports local OCR natively. Provide an absolute file path.
    """
    if not os.path.exists(file_path):
        return f"Error: File not found at {file_path}"
    
    try:
        # partition handles everything automatically
        elements = partition(file_path)
        # convert elements to text separating by double newlines
        text = "\n\n".join([str(el) for el in elements])
        return text
    except Exception as e:
        return f"Error parsing document: {str(e)}"

if __name__ == "__main__":
    mcp.run()
