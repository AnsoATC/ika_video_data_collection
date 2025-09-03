# camera_realsense.py - Handles initialization and recording for the Intel RealSense camera (RGB stream only).
import pyrealsense2 as rs
import cv2
import numpy as np
import time
from utils import ensure_folder

# Global pipeline
realsense_pipeline = None

TARGET_WIDTH_FRONT = 640
TARGET_HEIGHT_FRONT = 480
SAVE_DIR = "saved_videos/front_camera"

def initialize_realsense(logger):
    """Initialize Intel RealSense RGB stream only"""
    global realsense_pipeline
    try:
        config = rs.config()
        config.enable_stream(rs.stream.color, TARGET_WIDTH_FRONT, TARGET_HEIGHT_FRONT, rs.format.bgr8, 30)
        realsense_pipeline = rs.pipeline()
        realsense_pipeline.start(config)
        logger.info("RealSense initialized successfully with GPU (RGB only)")
        return True
    except Exception as e:
        logger.error(f"RealSense initialization failed: {e}")
        return False

def record_realsense(logger, stop_event):
    """Record RGB video from RealSense, display frames, and save with GPU acceleration until stop_event is set or 'q' is pressed"""
    global realsense_pipeline
    ensure_folder(SAVE_DIR)
    video_filename = f"{SAVE_DIR}/front_{int(time.time())}.avi"
    out = cv2.VideoWriter(video_filename, cv2.VideoWriter_fourcc(*'XVID'), 30, (TARGET_WIDTH_FRONT, TARGET_HEIGHT_FRONT))
    logger.info(f"Recording RealSense video to {video_filename} with GPU")
    gpu_frame = cv2.cuda_GpuMat()  # GPU buffer
    try:
        while not stop_event.is_set():
            frames = realsense_pipeline.wait_for_frames()
            color_frame = frames.get_color_frame()
            if not color_frame:
                continue
            # Convert to numpy array (important!)
            color_image = np.asanyarray(color_frame.get_data())
            # Upload to GPU
            gpu_frame.upload(color_image)
            # Optional GPU resize
            gpu_resized = cv2.cuda.resize(gpu_frame, (TARGET_WIDTH_FRONT, TARGET_HEIGHT_FRONT))
            # Download back to CPU for saving & display
            frame_cpu = gpu_resized.download()
            out.write(frame_cpu)
            cv2.imshow("RealSense RGB", frame_cpu)
            # Check for 'q' press
            if cv2.waitKey(1) & 0xFF == ord('q'):
                stop_event.set()
                break
    except Exception as e:
        logger.error(f"Error during RealSense recording: {e}")
        stop_event.set()  # Set event to stop other threads if any
    finally:
        out.release()
        cv2.destroyAllWindows()
        if realsense_pipeline:
            realsense_pipeline.stop()
        logger.info("RealSense recording finished (GPU enabled)")
