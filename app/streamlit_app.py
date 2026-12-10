
import tempfile
import uuid
import sys
from pathlib import Path
from langgraph.types import Command

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


import pandas as pd
import streamlit as st

from pipeline.workflow import build_pipeline


st.set_page_config(
    page_title="Autonomous Data Pipeline Builder",
    page_icon="⚙️",
    layout="wide"
)

st.title("Autonomous Data Pipeline Builder")

st.write(
    "Upload a CSV file and describe the data-cleaning "
    "operations you want to perform."
)

# Keep the workflow alive between Streamlit reruns.
if "pipeline" not in st.session_state:
    st.session_state.pipeline = build_pipeline()

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())


st.subheader("1. Upload your CSV file")

uploaded_file = st.file_uploader(
    "Choose a CSV file",
    type=["csv"]
)

st.subheader("2. Describe your cleaning request")

user_request = st.text_area(
    "What would you like to do with your data?",
    placeholder="Example: Convert age to int64."
)

if st.button(
    "Generate transformation preview",
    disabled=uploaded_file is None or not user_request.strip()
):
    try:
        # Start a fresh LangGraph checkpoint for each run.
        st.session_state.thread_id = str(uuid.uuid4())

        # Save the uploaded file temporarily.
        with tempfile.NamedTemporaryFile(
            mode="wb",
            suffix=".csv",
            delete=False

        ) as temp_file:
            temp_file.write(uploaded_file.getvalue())
            file_path = temp_file.name

        config = {
            "configurable": {
                "thread_id": st.session_state.thread_id
            }
        }

        with st.spinner("Running the data pipeline..."):
            result = st.session_state.pipeline.invoke(
                {
                    "file_path": file_path,
                    "user_request": user_request
                },
                config=config
            )

        interrupts = result.get("__interrupt__", [])

        if interrupts:
            st.session_state.approval_payload = interrupts[0].value
            st.success("Transformation preview is ready!")
        else:
            st.error(
                f"Pipeline finished without approval: "
                f"{result.get('status')}"
            )
            st.write("Error:", result.get("error_message"))
            st.write("Repair attempts:", result.get("repair_attempts"))

    except Exception as exc:
        st.error(f"Pipeline error: {exc}")



# Display the preview when the workflow pauses for approval.
if st.session_state.get("approval_payload") is not None:
    payload = st.session_state.approval_payload

    st.subheader("3. Transformation preview")

    st.info(payload["message"])

    st.write(f"Rows: {payload['row_count']}")
    st.write(f"Columns: {', '.join(payload['columns'])}")

    preview_df = pd.DataFrame(payload["preview"])
    st.dataframe(preview_df, use_container_width=True)

    st.subheader("4. Human approval")

    col1, col2 = st.columns(2)

    config = {
        "configurable": {
            "thread_id": st.session_state.thread_id
        }
    }

    with col1:
        if st.button("Approve and save", type="primary"):
            try:
                result = st.session_state.pipeline.invoke(
                    Command(resume="approve"),
                    config=config
                )

                st.session_state.approval_payload = None

                if result.get("status") == "saved":
                    st.success("Output approved and saved!")
                    output_path = result.get("output_path")

                    st.write(f"Saved to: {output_path}")

                    with open(output_path, "rb") as output_file:
                        st.download_button(
                            label="Download approved CSV",
                            data=output_file,
                            file_name="transformed_output.csv",
                            mime="text/csv"
                    )
                else:
                    st.error(
                        f"Unexpected workflow status: "
                        f"{result.get('status')}"
                    )

            except Exception as exc:
                st.error(f"Approval error: {exc}")

    with col2:
        if st.button("Reject output"):
            try:
                result = st.session_state.pipeline.invoke(
                    Command(resume="reject"),
                    config=config
                )

                st.session_state.approval_payload = None

                if result.get("status") == "rejected":
                    st.warning("Output rejected. Nothing was saved.")
                else:
                    st.error(
                        f"Unexpected workflow status: "
                        f"{result.get('status')}"
                    )

            except Exception as exc:
                st.error(f"Rejection error: {exc}")
