import os
import tempfile
import streamlit as st
import sys

# Add src to Python path so we can import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.graph.workflow import execute_workflow
from src.config.settings import settings

st.set_page_config(page_title="Meeting Intelligence Agent", layout="wide")

st.title("🎙️ Meeting Intelligence Agent")
st.markdown("Upload a meeting transcript or an audio file to generate a structured markdown report.")

# Check for API Key
if not settings.OPENAI_API_KEY:
    st.error("OpenAI API Key not found. Please set OPENAI_API_KEY in your .env file or environment variables.")
    st.stop()

uploaded_file = st.file_uploader("Upload Meeting File", type=["txt", "md", "mp3", "wav", "m4a"])

if uploaded_file is not None:
    # Save uploaded file to temp directory
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp:
        tmp.write(uploaded_file.getvalue())
        tmp_path = tmp.name

    if st.button("Generate Report", type="primary"):
        with st.spinner("Executing workflow... This may take a while depending on file size and AI processing."):
            try:
                final_state = execute_workflow(tmp_path)
                
                if final_state.get("errors"):
                    st.error("Workflow completed with errors:")
                    for e in final_state["errors"]:
                        st.write(f"- {e}")
                else:
                    st.success(f"Report generated successfully! (Run ID: {final_state['run_id']})")
                    
                    if final_state.get("is_satisfactory") is False:
                        st.warning(
                            "⚠️ **Quality Warning**: The final report did not pass the automated quality evaluation "
                            f"after {final_state.get('revision_count')} revisions. "
                            f"Feedback: {final_state.get('evaluation_feedback')}"
                        )
                    
                    # Display report
                    st.markdown("---")
                    st.markdown("### Generated Markdown Report")
                    report_md = final_state.get("markdown_report", "")
                    
                    st.markdown(report_md)
                    
                    # Download button
                    st.download_button(
                        label="Download Markdown Report",
                        data=report_md,
                        file_name=f"meeting_report_{final_state['run_id']}.md",
                        mime="text/markdown"
                    )
                    
                    # Expander for raw extracted info
                    with st.expander("View Raw Extraction Data"):
                        st.json({
                            "Summary": final_state.get("summary"),
                            "Participants": final_state.get("speakers"),
                            "Decisions": final_state.get("decisions"),
                            "Action Items": final_state.get("action_items"),
                            "Open Questions": final_state.get("open_questions")
                        })
            except Exception as e:
                st.error(f"An unexpected error occurred: {str(e)}")
            finally:
                # Cleanup temp file
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)
