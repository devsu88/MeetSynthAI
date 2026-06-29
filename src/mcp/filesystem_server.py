import os
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("MeetingFilesystemServer")

@mcp.tool()
def read_file(filepath: str) -> str:
    """Read a file from the filesystem."""
    if not os.path.exists(filepath):
        return f"File not found: {filepath}"
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"

@mcp.tool()
def list_reports(reports_dir: str) -> list[str]:
    """List all reports in the reports directory."""
    if not os.path.exists(reports_dir):
        return []
    try:
        return [f for f in os.listdir(reports_dir) if f.endswith('.md')]
    except Exception as e:
        return [f"Error listing reports: {str(e)}"]

if __name__ == "__main__":
    mcp.run()
