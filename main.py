# main.py - Main entry point for the video data collection project. Initializes cameras and starts recording threads for simultaneous capture.
import threading
from utils import setup_logger
from camera_realsense import initialize_realsense, record_realsense
from camera_wide import initialize_wide_cam, record_wide

if __name__ == "__main__":
    logger = setup_logger()
    stop_event = threading.Event()  # Shared event to signal stop for all threads

    realsense_ok = initialize_realsense(logger)
    wide_ok = initialize_wide_cam(logger)  # Probes /dev/video6..9 automatically

    threads = []

    if realsense_ok:
        realsense_thread = threading.Thread(target=record_realsense, args=(logger, stop_event))
        threads.append(realsense_thread)
        realsense_thread.start()

    if wide_ok:
        wide_thread = threading.Thread(target=record_wide, args=(logger, stop_event))
        threads.append(wide_thread)
        wide_thread.start()

    if not threads:
        logger.error("No cameras available. Exiting.")
    else:
        # Wait for all threads to finish
        for thread in threads:
            thread.join()
        logger.info("All recordings stopped.")
