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
        layout.addWidget(self.status)
        layout.addLayout(buttons)
        self.setLayout(layout)

    def start_camera(self):
        if self.camera is not None:
            return

        self.start_button.setEnabled(False)
        try:
            # Import on demand so the GUI/Exit button still work if camera setup fails.
            from picamera2 import Picamera2
            from picamera2.previews.qt import QPicamera2

            self.camera = Picamera2()
            configuration = self.camera.create_preview_configuration(
                main={"size": (1280, 720)}, controls={"FrameRate": 30}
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
