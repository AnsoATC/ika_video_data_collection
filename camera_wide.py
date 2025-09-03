# camera_wide.py - Handles initialization and recording for the wide-angle Arducam USB camera.
import cv2
import time
import os
from utils import ensure_folder

# ---------- User-facing settings ----------
TARGET_WIDTH_LAZER = 640  # Smaller for faster display
TARGET_HEIGHT_LAZER = 480
PREFERRED_FPS = 30
CANDIDATE_DEVICES = [6, 7, 8, 9]
SAVE_DIR = "saved_videos/lazer_camera"
# -----------------------------------------

wide_cap = None

def _try_open_device(dev_index, logger):
    cap = cv2.VideoCapture(dev_index, cv2.CAP_V4L2)
    if not cap.isOpened():
        logger.warning(f"Device /dev/video{dev_index} could not be opened")
        return None
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, TARGET_WIDTH_LAZER)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, TARGET_HEIGHT_LAZER)
    cap.set(cv2.CAP_PROP_FPS, PREFERRED_FPS)
    # Warm-up frames
    for _ in range(5):
        ret, frame = cap.read()
        if ret and frame is not None and frame.size > 0:
            break
        time.sleep(0.02)
    else:
        logger.warning(f"/dev/video{dev_index} opened but no frames received")
        cap.release()
        return None
    actual_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    actual_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    actual_fps = cap.get(cv2.CAP_PROP_FPS)
    codec = int(cap.get(cv2.CAP_PROP_FOURCC))
    fourcc_str = "".join([chr((codec >> 8 * i) & 0xFF) for i in range(4)])
    logger.info(f"/dev/video{dev_index} active: {actual_w}x{actual_h} @ {actual_fps:.1f} FPS, FOURCC={fourcc_str}")
    return cap

def initialize_wide_cam(logger, device_index=None):
    global wide_cap
    if device_index is not None:
        cap = _try_open_device(device_index, logger)
        if cap is None:
            logger.error("Wide camera initialization failed on the requested index")
            return False
        wide_cap = cap
        logger.info("Wide-angle camera initialized successfully")
        return True
    for idx in CANDIDATE_DEVICES:
        cap = _try_open_device(idx, logger)
        if cap:
            wide_cap = cap
            logger.info(f"Wide-angle camera initialized on /dev/video{idx}")
            return True
    logger.error("Wide camera initialization failed: no usable /dev/video node found")
    return False

def record_wide(logger, stop_event, zoom_center=None, zoom_factor=2.0):
    global wide_cap
    ensure_folder(SAVE_DIR)
    ts = int(time.time())
    video_filename = os.path.join(SAVE_DIR, f"lazer_{ts}.mp4")
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    actual_w = int(wide_cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    actual_h = int(wide_cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out = cv2.VideoWriter(video_filename, fourcc, PREFERRED_FPS, (actual_w, actual_h))
    logger.info(f"Recording Wide camera video to {video_filename} (press 'q' to stop)")
    try:
        while not stop_event.is_set():
            ret, frame = wide_cap.read()
            if not ret or frame is None:
                logger.warning("Failed to read from wide camera")
                break
            # Optional zoom
            if zoom_center:
                h, w = frame.shape[:2]
                cx, cy = zoom_center
                new_w, new_h = int(w / zoom_factor), int(h / zoom_factor)
                x1 = max(cx - new_w//2, 0)
                y1 = max(cy - new_h//2, 0)
                x2 = min(x1 + new_w, w)
                y2 = min(y1 + new_h, h)
                frame = cv2.resize(frame[y1:y2, x1:x2], (w, h))
            out.write(frame)
            cv2.imshow("Wide Camera (Arducam)", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                stop_event.set()
                break
    except Exception as e:
        logger.error(f"Error during Wide camera recording: {e}")
        stop_event.set()  # Set event to stop other threads if any
    finally:
        out.release()
        cv2.destroyAllWindows()
        if wide_cap:
            wide_cap.release()
        logger.info("Wide camera recording finished")
