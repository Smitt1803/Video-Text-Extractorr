import streamlit as st
import requests
import pandas as pd
import io

st.set_page_config(page_title="Video Text Extractor", layout="wide")

st.title("📽️ Video Text Extractor (via Flask API)")
st.write("Upload a video to extract text from frames at regular intervals.")

uploaded_file = st.file_uploader("Choose a video file", type=["mp4", "avi", "mov", "mkv"])
interval = st.slider("Extract frames every X seconds", 1, 60, 10)

if uploaded_file is not None and st.button("Process Video"):
    with st.spinner("Uploading and processing video..."):
        files = {"video": uploaded_file}
        data = {"interval": interval}
        response = requests.post("http://localhost:5000/process_video", files=files, data=data)

        if response.ok:
            result_data = response.json().get('results', [])
            df = pd.DataFrame(result_data)

            if not df.empty:
                st.subheader("Text Extraction Results")
                st.dataframe(df[['timestamp', 'time_formatted', 'has_text', 'text']])
                st.success(f"Extracted {len(df)} frames. {df['has_text'].sum()} frames contain text.")

                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button("Download CSV", csv, "video_text_results.csv", "text/csv")

                st.subheader("Frames Containing Text")
                for _, row in df[df['has_text'] == True].iterrows():
                    with st.expander(f"Frame at {row['time_formatted']} (timestamp: {row['timestamp']}s)"):
                        st.write(f"**Extracted Text:**\n{row['text']}")
            else:
                st.info("No text found in the extracted frames.")
        else:
            st.error(f"API Error: {response.text}")
