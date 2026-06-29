import os
import sys

# Add src to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.graph.workflow import build_workflow

def generate():
    print("Building workflow...")
    app = build_workflow()
    
    print("Generating Mermaid PNG...")
    png_data = app.get_graph().draw_mermaid_png()
    
    output_path = os.path.join(os.path.dirname(__file__), "graph.png")
    with open(output_path, "wb") as f:
        f.write(png_data)
        
    print(f"Graph image saved to {output_path}")
    
    # Also save the Mermaid text format
    mermaid_txt = app.get_graph().draw_mermaid()
    with open("graph.md", "w") as f:
        f.write("```mermaid\n")
        f.write(mermaid_txt)
        f.write("\n```")
    print("Mermaid markdown saved to graph.md")

if __name__ == "__main__":
    generate()
