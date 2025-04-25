from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
import tempfile
import os
import shutil
from frame_extraction import extract_frames
from text_detection import extract_text_from_frame, detect_text_in_image
import uuid

app = Flask(__name__)

@app.route('/process_video', methods=['POST'])
def process_video():
    file = request.files.get('video')
    interval = int(request.form.get('interval', 10))

    if not file:
        return jsonify({'error': 'No file provided'}), 400

    with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
        tmp_file.write(file.read())
        video_path = tmp_file.name

    try:
        frames, fps = extract_frames(video_path, interval)
        data = []
        for frame_number, frame, timestamp in frames:
            text = extract_text_from_frame(frame)
            data.append({
                'frame_number': frame_number,
                'timestamp': round(timestamp, 2),
                'time_formatted': f"{int(timestamp // 60):02d}:{int(timestamp % 60):02d}",
                'text': text,
                'has_text': len(text) > 0
            })
        return jsonify({'results': data})
    finally:
        os.unlink(video_path)


TEMP_DIR = "temp_uploads"
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/extract-text-from-image/', methods=['POST'])
def extract_text_from_image():
    """
    Extract text from an uploaded image
    """
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    if file and allowed_file(file.filename):
        # Create temporary directory for this request
        temp_dir = os.path.join(TEMP_DIR, str(uuid.uuid4()))
        os.makedirs(temp_dir, exist_ok=True)
        
        try:
            # Save uploaded file with secure filename
            filename = secure_filename(file.filename)
            file_path = os.path.join(temp_dir, filename)
            file.save(file_path)
            
            # Detect text (assuming detect_text_in_image is defined elsewhere)
            text_data = detect_text_in_image(file_path)
            
            return jsonify({
                "filename": filename,
                "text": text_data["text"],
                "confidence": text_data["confidence"],
                "has_text": text_data["has_text"],
                "blocks": text_data["blocks"]
            })
            
        except Exception as e:
            return jsonify({"error": str(e)}), 500
        finally:
            # Clean up temporary directory
            shutil.rmtree(temp_dir, ignore_errors=True)
    else:
        return jsonify({"error": "File type not allowed"}), 400

if __name__ == "__main__":
    app.run(debug=True)
