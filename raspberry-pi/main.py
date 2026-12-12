import sys

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QStackedLayout,
    QVBoxLayout,
    QWidget,
)


SWATCHES = {
    "White": "#ffffff", "Yellow": "#ffdf00", "Red": "#dc2525",
    "Orange": "#ff8500", "Green": "#009b48", "Blue": "#0055cc",
    "Unknown": "#888888",
}


class SmartCubeWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SmartCube")
        self.camera = None
        self.preview = None

        title = QLabel("Welcome to SmartCube")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 40px;")

        self.placeholder = QLabel("Camera stopped")
        self.placeholder.setAlignment(Qt.AlignCenter)
        self.placeholder.setStyleSheet("background-color: black; color: white;")
        self.placeholder.setMinimumSize(320, 180)
        self.preview_layout = QStackedLayout()
        self.preview_layout.addWidget(self.placeholder)

        self.status = QLabel("Press Start Camera to show the live preview.")
        self.status.setWordWrap(True)
        self.swatch = QLabel()
        self.swatch.setFixedSize(32, 32)
        self.color_name = QLabel()
        self.color_name.setStyleSheet("font-size: 22px; font-weight: bold;")
        self.show_color("Unknown")
        info = QHBoxLayout()
        info.addWidget(self.status, stretch=1)
        info.addWidget(self.swatch)
        info.addWidget(self.color_name)

        self.start_button = QPushButton("Start Camera")
        self.stop_button = QPushButton("Stop Camera")
        self.exit_button = QPushButton("Exit")
        self.stop_button.setEnabled(False)
        self.start_button.clicked.connect(self.start_camera)
        self.stop_button.clicked.connect(self.stop_camera)
        self.exit_button.clicked.connect(self.close)

        buttons = QHBoxLayout()
        for button in (self.start_button, self.stop_button, self.exit_button):
            button.setMinimumHeight(60)
            buttons.addWidget(button)

        layout = QVBoxLayout()
        layout.addWidget(title)
        layout.addLayout(self.preview_layout, stretch=1)
        layout.addLayout(info)
        layout.addLayout(buttons)
        self.setLayout(layout)

    def show_color(self, name):
        if self.color_name.text() != name:
            self.color_name.setText(name)
            self.swatch.setStyleSheet(
                f"background-color: {SWATCHES[name]}; border: 2px solid #555;"
            )

    def setup_color_detection(self):
        import cv2
        import numpy as np
        from picamera2 import MappedArray
        from color_detection import ColorSmoother, center_roi, classify_color

        width, height = self.camera.camera_configuration()["main"]["size"]
        x, y, side = center_roi(width, height)
        smoother = ColorSmoother()

        # QPicamera2 scales this transparent overlay with the preview. It never
        # enters the camera buffer, and the two strokes show up on light and dark.
        overlay = np.zeros((height, width, 4), dtype=np.uint8)
        corners = (x, y), (x + side - 1, y + side - 1)
        cv2.rectangle(overlay, *corners, (0, 0, 0, 255), 6)
        cv2.rectangle(overlay, *corners, (255, 255, 255, 255), 2)
        self.preview.set_overlay(overlay)

        # QPicamera2 processes requests on the Qt event loop. Map the existing
        # request only while reading the crop, without copying the full frame.
        def analyze_frame(request):
            try:
                with MappedArray(request, "main", write=False) as frame:
                    name = classify_color(frame.array[y:y + side, x:x + side])
            except Exception as error:
                # Keep the preview usable if frame processing fails.
                self.camera.post_callback = None
                self.show_color("Unknown")
                self.status.setText("Colour detection unavailable. Restart the camera.")
                print(f"Colour detection failed: {error}", file=sys.stderr)
                return
            self.show_color(smoother.update(name))

        self.camera.post_callback = analyze_frame

    def start_camera(self):
        if self.camera is not None:
            return

        self.start_button.setEnabled(False)
        try:
            # Import on demand so the GUI/Exit button still work if camera setup fails.
            from picamera2 import Picamera2
            from picamera2.previews.qt import QPicamera2

            self.camera = Picamera2()
            # Picamera2's RGB888 format stores bytes in OpenCV's BGR order.
            configuration = self.camera.create_preview_configuration(
                main={"size": (1280, 720), "format": "RGB888"},
                controls={"FrameRate": 30},
            )
            self.camera.configure(configuration)
            # The native Qt widget handles frame delivery and aspect-ratio scaling.
            self.preview = QPicamera2(
                self.camera, width=640, height=360, keep_ar=True,
                bg_colour=(0, 0, 0),
            )
            self.preview.setMinimumSize(320, 180)
            self.preview.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            self.preview_layout.addWidget(self.preview)
            self.preview_layout.setCurrentWidget(self.preview)
            self.setup_color_detection()
            self.camera.start()
        except Exception as error:
            cleanup_errors = self.stop_camera()
            message = f"Could not start camera: {error}"
            if cleanup_errors:
                message += "; " + "; ".join(cleanup_errors)
            self.status.setText(message)
            print(message, file=sys.stderr)
            return

        self.stop_button.setEnabled(True)
        self.status.setText("Camera running")

    def stop_camera(self):
        """Stop capture, detach the Qt preview, and release the camera for reuse."""
        errors = []
        if self.camera is not None:
            self.camera.post_callback = None
            try:
                self.camera.stop()
            except Exception as error:
                errors.append(f"Could not stop camera: {error}")

        if self.preview is not None:
            try:
                # close() detaches the preview and removes its camera notifier.
                self.preview.close()
            except Exception as error:
                errors.append(f"Could not close preview: {error}")
            self.preview_layout.removeWidget(self.preview)
            self.preview.deleteLater()
            self.preview = None
        self.preview_layout.setCurrentWidget(self.placeholder)
        self.show_color("Unknown")

        if self.camera is not None:
            try:
                # Always try close(), including after a start/stop/preview failure.
                self.camera.close()
            except Exception as error:
                errors.append(f"Could not release camera: {error}")
            else:
                self.camera = None

        # If release failed, retain the handle so Stop can retry before restarting.
        self.start_button.setEnabled(self.camera is None)
        self.stop_button.setEnabled(self.camera is not None)
        message = "; ".join(errors) if errors else "Camera stopped"
        self.status.setText(message)
        if errors:
            print(message, file=sys.stderr)
        return errors

    def closeEvent(self, event):
        self.stop_camera()
        event.accept()


def main():
    app = QApplication(sys.argv)
    window = SmartCubeWindow()
    app.aboutToQuit.connect(window.stop_camera)
    window.showFullScreen()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
