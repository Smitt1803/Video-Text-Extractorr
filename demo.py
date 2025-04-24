import streamlit as st
import cv2
import pytesseract
import pandas as pd
import numpy as np
import tempfile
import os
from PIL import Image
import io

# You may need to set the path to tesseract executable on Windows
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

st.set_page_config(
    page_title="Video Text Extractor",
    page_icon="📝",
    layout="wide"
)

def extract_frames_and_text(video_path, interval_seconds=20):
    """
    Extract frames from video at specified intervals and detect text
    
    Args:
        video_path: Path to the video file
        interval_seconds: Interval in seconds between frames
        
    Returns:
        DataFrame with frame data and extracted text
    """
    # Open the video file
    video = cv2.VideoCapture(video_path)
    
    if not video.isOpened():
        st.error("Error: Could not open video")
        return None
    
    # Get video properties
    fps = video.get(cv2.CAP_PROP_FPS)
    frame_count = int(video.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = frame_count / fps
    
    st.info(f"Video info: {frame_count} frames, {fps:.2f} FPS, {duration:.2f} seconds")
    
    # Calculate frames to extract
    frames_to_extract = []
    for sec in np.arange(0, duration, interval_seconds):
        frames_to_extract.append(int(sec * fps))
    
    # Create progress bar
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Data for DataFrame
    frame_data = []
    
    # Create columns for gallery display
    st.subheader("Extracted Frames Preview")
    gallery_cols = st.columns(4)
    
    # Extract frames and detect text
    for i, frame_number in enumerate(frames_to_extract):
        # Update progress
        progress = (i + 1) / len(frames_to_extract)
        progress_bar.progress(progress)
        status_text.text(f"Processing frame {i+1} of {len(frames_to_extract)} at {i*interval_seconds}s")
        
        # Set video to the desired frame
        video.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        success, frame = video.read()
        
        if success:
            # Save the frame to a temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
                frame_filename = tmp_file.name
                cv2.imwrite(frame_filename, frame)
            
            # Convert to grayscale for OCR
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Apply some preprocessing to improve OCR accuracy
            # Thresholding
            _, binary = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Extract text using Tesseract
            text = pytesseract.image_to_string(binary)
            
            # Calculate timestamp
            timestamp = frame_number / fps
            
            # Display image in gallery (show every 4th image to avoid cluttering)
            if i % 4 == 0:
                col_idx = (i // 4) % 4
                with gallery_cols[col_idx]:
                    # Convert the frame to RGB for displaying in Streamlit
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    st.image(rgb_frame, caption=f"Frame at {timestamp:.2f}s", use_column_width=True)
            
            # Add data to list
            frame_data.append({
                'frame_number': frame_number,
                'timestamp_seconds': timestamp,
                'time_formatted': f"{int(timestamp // 60):02d}:{int(timestamp % 60):02d}",
                'filename': os.path.basename(frame_filename),
                'extracted_text': text.strip(),
                'has_text': len(text.strip()) > 0
            })
            
        else:
            st.warning(f"Failed to extract frame at {frame_number}")
    
    # Release the video
    video.release()
    
    # Create DataFrame
    if frame_data:
        df = pd.DataFrame(frame_data)
        return df
    else:
        return None

def main():
    st.title("📽️ Video Text Extractor")
    st.write("Upload a video to extract text from frames at regular intervals.")
    
    # File uploader
    uploaded_file = st.file_uploader("Choose a video file", type=["mp4", "avi", "mov", "mkv"])
    
    # Parameters
    col1, col2 = st.columns(2)
    with col1:
        interval = st.slider("Extract frames every X seconds", 
                           min_value=1, max_value=30, value=10, step=1)
    
    if uploaded_file is not None:
        # Create a temporary file for the uploaded video
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            video_path = tmp_file.name
        
        # Process button
        if st.button("Process Video"):
            # Extract frames and detect text
            with st.spinner("Processing video..."):
                df = extract_frames_and_text(video_path, interval)
            
            if df is not None:
                # Display text extraction results
                st.subheader("Text Extraction Results")
                
                # Display dataframe
                st.dataframe(df[['timestamp_seconds', 'time_formatted', 'has_text', 'extracted_text']])
                
                # Count frames with text
                frames_with_text = df['has_text'].sum()
                st.success(f"Extracted {len(df)} frames. {frames_with_text} frames contain text.")
                
                # Option to download results
                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Download Results CSV",
                    data=csv,
                    file_name="video_text_results.csv",
                    mime="text/csv",
                )
                
                # Display frames with text
                st.subheader("Frames Containing Text")
                text_frames = df[df['has_text'] == True]
                
                if len(text_frames) > 0:
                    for _, row in text_frames.iterrows():
                        with st.expander(f"Frame at {row['time_formatted']} (timestamp: {row['timestamp_seconds']:.2f}s)"):
                            st.write(f"**Extracted Text:**\n{row['extracted_text']}")
                else:
                    st.info("No frames with text were detected.")
            
            # Clean up the temporary file
            os.unlink(video_path)

if __name__ == "__main__":
    main()