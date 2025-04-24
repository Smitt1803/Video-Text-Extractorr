import cv2
import numpy as np

def extract_frames(video_path, interval_seconds=20):
    video = cv2.VideoCapture(video_path)
    if not video.isOpened():
        raise ValueError("Could not open video")

    fps = video.get(cv2.CAP_PROP_FPS)
    frame_count = int(video.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = frame_count / fps

    frames = []
    for sec in np.arange(0, duration, interval_seconds):
        frame_number = int(sec * fps)
        video.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        success, frame = video.read()
        if success:
            frames.append((frame_number, frame, sec))
    video.release()
    return frames, fps
