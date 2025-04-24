from flask import Flask, request, jsonify
import tempfile
import os
from frame_extraction import extract_frames
from text_detection import extract_text_from_frame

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

if __name__ == "__main__":
    app.run(debug=True)
