import streamlit as st
import requests
import pandas as pd

st.set_page_config(
    page_title="Video Text Extractor",
    page_icon="📝",
    layout="wide"
)

API_URL = "http://localhost:5000"

tab1, tab2, tab3 = st.tabs(["Video Processing", "Image Processing", "About"])

with tab1:
    st.title("📽️ Video Text Extractor (via Flask API)")
    st.write("Upload a video to extract text from frames at regular intervals.")

    uploaded_file = st.file_uploader("Choose a video file", type=["mp4", "avi", "mov", "mkv"])
    interval = st.slider("Extract frames every X seconds", 1, 60, 10)

    if uploaded_file is not None and st.button("Process Video"):
        with st.spinner("Uploading and processing video..."):
            files = {"video": uploaded_file}
            data = {"interval": interval}
            response = requests.post(f"{API_URL}/process_video", files=files, data=data)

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


def process_single_image(image_file):
    """Enhanced image processing function with proper file handling"""
    if image_file is None:
        st.warning("Please upload an image first")
        return None
    
    try:
        with st.status("Uploading image to API..."):
            files = {
                'file': (image_file.name, image_file, image_file.type)
            }
            response = requests.post(
                f"{API_URL}/extract-text-from-image/",
                files=files,
                timeout=30
            )

        if response.status_code == 200:
            return response.json()
        else:
            error_msg = response.json().get('error', 'Unknown error')
            st.error(f"API Error ({response.status_code}): {error_msg}")
            return None
            
    except requests.exceptions.ConnectionError:
        st.error(f"Connection failed. Is the API server running at {API_URL}?")
        return None
    except requests.exceptions.Timeout:
        st.error("Request timed out. Try again with a smaller image.")
        return None
    except Exception as e:
        st.error(f"Unexpected error: {str(e)}")
        return None
    
def display_results(result):
    """Display the OCR results in a structured way"""
    st.success("Text extracted successfully!")
    
    # Display results in expandable sections
    with st.expander("📝 Extracted Text", expanded=True):
        st.write(result['text'] or "No text detected")
    
    with st.expander("🔍 Detailed Analysis"):
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Confidence Score", f"{result.get('confidence', 0):.1f}%")
            st.metric("Contains Text", "Yes" if result.get('has_text') else "No")
        
        with col2:
            st.write("**Text Blocks:**")
            if result.get('blocks'):
                for block in result['blocks']:
                    st.code(f"{block.get('text', '')}\n(Confidence: {block.get('confidence', 0):.1f}%)")
            else:
                st.write("No text blocks detected")

    # Download options
    st.download_button(
        label="📥 Download Text",
        data=result['text'],
        file_name="extracted_text.txt",
        mime="text/plain"
    )
    
with tab2:
    st.title("🖼️ Image Text Extractor (via Flask API)")
    st.write("Upload an image to extract text using OCR.")

    uploaded_image = st.file_uploader(
        "Choose an image file",
        type=["png", "jpg", "jpeg", "bmp"],
        key="image_uploader"
    )

    # uploaded_image = uploaded_image.resize((200, 100))

    if uploaded_image is not None:
        st.image(uploaded_image, caption="Uploaded Image", use_container_width=False, width=400)

        if st.button("Extract Text", key="extract_text_btn"):
            with st.spinner("Processing image..."):
                result = process_single_image(uploaded_image)

                if result:
                    display_results(result)

        
with tab3:
    st.header("About This Application")
    st.write("""
        ## Video Text Extraction Tool
        
        This application helps you extract text from videos by:
        
        1. Converting your video into frames at specified intervals
        2. Processing each frame to detect text using OCR (Optical Character Recognition)
        3. Presenting the results in an organized manner
        
        ### How it works:
        
        - **Backend**: FLASK server that handles video processing and text extraction
        - **Frontend**: This Streamlit interface that you're using right now
        - **Processing Pipeline**:
            - Frame extraction at regular intervals
            - Image preprocessing to enhance text visibility
            - Text detection using Tesseract OCR
            - Results analysis and presentation
        
        ### Tips for best results:
        
        - Use videos with clear, high-contrast text
        - Choose an appropriate frame interval based on how often text changes in your video
        - Consider that OCR works best with horizontal, printed text rather than handwritten or stylized fonts
        
        ### Technologies Used:
        
        - OpenCV for video and image processing
        - Tesseract OCR for text detection
        - FLASK for the backend server
        - Streamlit for this user interface
    """)
