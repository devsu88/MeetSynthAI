import os
import json
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("MeetingTranscriptServer")

@mcp.tool()
def get_transcript_metadata(execution_json_path: str) -> str:
    """Read a JSON execution file and return metadata about the transcript."""
    if not os.path.exists(execution_json_path):
        return json.dumps({"error": f"Execution file not found: {execution_json_path}"})
    
    try:
        with open(execution_json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        transcript = data.get("transcript", "")
        speakers = data.get("speakers", [])
        
        return json.dumps({
            "run_id": data.get("run_id"),
            "input_type": data.get("input_type"),
            "word_count": len(transcript.split()),
            "speakers": speakers
        })
    except Exception as e:
        return json.dumps({"error": f"Error parsing execution: {str(e)}"})

@mcp.tool()
def search_transcript(execution_json_path: str, query: str) -> list[str]:
    """Search for a keyword in the transcript and return matching lines."""
    if not os.path.exists(execution_json_path):
        return [f"Execution file not found: {execution_json_path}"]
        
    try:
        with open(execution_json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        transcript = data.get("transcript", "")
        lines = transcript.split('\n')
        matches = [line for line in lines if query.lower() in line.lower()]
        return matches
    except Exception as e:
        return [f"Error searching transcript: {str(e)}"]

if __name__ == "__main__":
    mcp.run()
