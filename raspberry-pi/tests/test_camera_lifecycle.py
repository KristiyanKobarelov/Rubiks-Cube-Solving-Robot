"""Hardware-free lifecycle tests; Qt and Picamera2 are replaced with test doubles.

These test cleanup and control state, not real rendering or camera performance.
Run from raspberry-pi/: python3 -B -m unittest discover -s tests -v
"""

from contextlib import nullcontext, redirect_stderr
import importlib.util
import io
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import Mock, patch

import numpy as np


APP_DIR = Path(__file__).resolve().parents[1]


def load_application():
    # Only QWidget's base type is needed: the tests bypass widget construction.
    widgets = types.ModuleType("PyQt5.QtWidgets")
    widgets.QWidget = type("QWidget", (), {})
    for name in ("QApplication", "QHBoxLayout", "QLabel", "QPushButton",
                 "QStackedLayout", "QVBoxLayout"):
        setattr(widgets, name, Mock(name=name))
    widgets.QSizePolicy = types.SimpleNamespace(Expanding=1)
    core = types.ModuleType("PyQt5.QtCore")
    core.Qt = types.SimpleNamespace(AlignCenter=1)
    modules = {
        "PyQt5": types.ModuleType("PyQt5"),
        "PyQt5.QtCore": core,
        "PyQt5.QtWidgets": widgets,
    }
    spec = importlib.util.spec_from_file_location(
        "smartcube_app", APP_DIR / "main.py"
    )
    application = importlib.util.module_from_spec(spec)
    with patch.dict("sys.modules", modules):
        spec.loader.exec_module(application)
    return application


application = load_application()


class CameraLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.window = object.__new__(application.SmartCubeWindow)
        self.window.camera = None
        self.window.preview = None
        for name in ("start_button", "stop_button", "status", "placeholder",
                     "preview_layout", "swatch", "color_name"):
            setattr(self.window, name, Mock(name=name))
        self.camera = Mock(name="camera")
        self.camera.camera_configuration.return_value = {"main": {"size": (1280, 720)}}
        self.preview = Mock(name="preview")
        camera_module = types.ModuleType("picamera2")
        camera_module.Picamera2 = Mock(return_value=self.camera)
        self.map_frame = camera_module.MappedArray = Mock()
        qt_module = types.ModuleType("picamera2.previews.qt")
        qt_module.QPicamera2 = Mock(return_value=self.preview)
        self.camera_factory = camera_module.Picamera2
        self.preview_factory = qt_module.QPicamera2
        modules = {
            "picamera2": camera_module,
            "picamera2.previews": types.ModuleType("picamera2.previews"),
            "picamera2.previews.qt": qt_module,
        }
        self.enterContext(patch.object(sys, "path", [str(APP_DIR), *sys.path]))
        self.enterContext(patch.dict("sys.modules", modules))
        # Keep expected driver-failure messages out of unittest's output.
        self.enterContext(redirect_stderr(io.StringIO()))

    def test_start_embeds_preview_with_aspect_ratio_preserved(self):
        self.window.start_camera()
        self.assertIs(self.window.camera, self.camera)
        self.assertIs(self.window.preview, self.preview)
        self.camera.create_preview_configuration.assert_called_once_with(
            main={"size": (1280, 720), "format": "RGB888"}, controls={"FrameRate": 30}
        )
        self.assertTrue(self.preview_factory.call_args.kwargs["keep_ar"])
        self.window.preview_layout.setCurrentWidget.assert_called_with(self.preview)
        self.camera.start.assert_called_once()
        self.window.start_button.setEnabled.assert_called_with(False)
        self.window.stop_button.setEnabled.assert_called_with(True)

    def test_preview_overlay_and_detection_use_the_same_center_square(self):
        self.window.start_camera()
        overlay = self.preview.set_overlay.call_args.args[0]
        self.assertEqual(overlay.shape, (720, 1280, 4))
        self.assertEqual(overlay[360, 640, 3], 0)
        self.assertEqual(overlay[320, 640, 3], 255)
        self.assertEqual(overlay[360, 600, 3], 255)
        self.assertEqual(overlay[0, 0, 3], 0)

        frame = np.full((720, 1280, 3), (255, 0, 0), dtype=np.uint8)
        frame[320:400, 600:680] = (0, 0, 255)
        frame.flags.writeable = False
        self.map_frame.return_value = nullcontext(types.SimpleNamespace(array=frame))
        request = Mock()
        for _ in range(3):
            self.camera.post_callback(request)
        self.map_frame.assert_called_with(request, "main", write=False)
        self.window.color_name.setText.assert_called_with("Red")
        style = self.window.swatch.setStyleSheet.call_args.args[0]
        self.assertIn(application.SWATCHES["Red"], style)

        self.window.stop_camera()
        self.assertIsNone(self.camera.post_callback)
        self.window.color_name.setText.assert_called_with("Unknown")
        self.window.start_camera()
        self.camera.post_callback(request)
        self.window.color_name.setText.assert_called_with("Unknown")

    def test_mapping_failure_leaves_preview_and_stop_available(self):
        self.window.start_camera()
        self.map_frame.side_effect = RuntimeError("Mapping failed")
        self.camera.post_callback(Mock())
        self.assertIsNone(self.camera.post_callback)
        self.window.color_name.setText.assert_called_with("Unknown")
        self.assertIn("unavailable", self.window.status.setText.call_args.args[0])
        self.preview.close.assert_not_called()
        self.assertEqual(self.window.stop_camera(), [])

    def test_repeated_start_does_not_open_another_camera(self):
        self.window.start_camera()
        self.window.start_camera()
        self.camera_factory.assert_called_once()
        self.camera.start.assert_called_once()

    def test_stop_releases_camera_and_detaches_preview_before_device_close(self):
        self.window.start_camera()
        order = []
        self.camera.stop.side_effect = lambda: order.append("stop")
        self.preview.close.side_effect = lambda: order.append("detach")
        self.camera.close.side_effect = lambda: order.append("release")
        self.assertEqual(self.window.stop_camera(), [])
        self.assertEqual(order, ["stop", "detach", "release"])
        self.assertIsNone(self.window.camera)
        self.assertIsNone(self.window.preview)
        self.preview.deleteLater.assert_called_once()
        self.window.start_button.setEnabled.assert_called_with(True)
        self.window.stop_button.setEnabled.assert_called_with(False)

    def test_repeated_stop_is_safe(self):
        self.window.stop_camera()
        self.window.start_camera()
        self.window.stop_camera()
        self.window.stop_camera()
        self.camera.close.assert_called_once()
        self.preview.close.assert_called_once()

    def test_start_after_stop_acquires_a_new_camera(self):
        another_camera = Mock()
        another_camera.camera_configuration.return_value = {"main": {"size": (1280, 720)}}
        another_preview = Mock()
        self.camera_factory.side_effect = [self.camera, another_camera]
        self.preview_factory.side_effect = [self.preview, another_preview]
        self.window.start_camera()
        self.window.stop_camera()
        self.window.start_camera()
        self.camera.close.assert_called_once()
        self.assertIs(self.window.camera, another_camera)
        self.assertIs(self.window.preview, another_preview)
        another_camera.start.assert_called_once()

    def test_camera_creation_failure_allows_retry(self):
        self.camera_factory.side_effect = RuntimeError("No camera found")
        self.window.start_camera()
        self.assertIsNone(self.window.camera)
        self.window.start_button.setEnabled.assert_called_with(True)
        self.assertIn("No camera found", self.window.status.setText.call_args.args[0])

    def test_missing_picamera2_dependency_is_reported_without_opening_a_camera(self):
        with patch.dict("sys.modules", {"picamera2": None}):
            self.window.start_camera()
        self.camera_factory.assert_not_called()
        self.assertIsNone(self.window.camera)
        self.window.start_button.setEnabled.assert_called_with(True)
        self.assertIn("Could not start camera", self.window.status.setText.call_args.args[0])

    def test_configuration_failure_releases_acquired_camera(self):
        self.camera.configure.side_effect = RuntimeError("Unsupported configuration")
        self.window.start_camera()
        self.camera.close.assert_called_once()
        self.assertIsNone(self.window.camera)
        self.preview_factory.assert_not_called()

    def test_preview_creation_failure_releases_camera(self):
        self.preview_factory.side_effect = RuntimeError("Preview unavailable")
        self.window.start_camera()
        self.camera.close.assert_called_once()
        self.assertIsNone(self.window.camera)

    def test_start_failure_closes_preview_and_releases_camera(self):
        self.camera.start.side_effect = RuntimeError("Camera busy")
        self.window.start_camera()
        self.preview.close.assert_called_once()
        self.camera.close.assert_called_once()
        self.assertIsNone(self.window.camera)
        self.assertIsNone(self.window.preview)
        self.assertIn("Camera busy", self.window.status.setText.call_args.args[0])

    def test_stop_failure_still_attempts_release(self):
        self.window.start_camera()
        self.camera.stop.side_effect = RuntimeError("Stop failed")
        errors = self.window.stop_camera()
        self.camera.close.assert_called_once()
        self.assertIsNone(self.window.camera)
        self.assertIn("Stop failed", errors[0])

    def test_preview_cleanup_failure_still_attempts_camera_release(self):
        self.window.start_camera()
        self.preview.close.side_effect = RuntimeError("Preview cleanup failed")
        errors = self.window.stop_camera()
        self.camera.close.assert_called_once()
        self.preview.deleteLater.assert_called_once()
        self.assertIsNone(self.window.camera)
        self.assertIn("Preview cleanup failed", errors[0])

    def test_release_failure_keeps_handle_for_retry_and_blocks_reopening(self):
        self.window.start_camera()
        self.camera.close.side_effect = RuntimeError("Release failed")
        self.window.stop_camera()
        self.assertIs(self.window.camera, self.camera)
        self.window.start_button.setEnabled.assert_called_with(False)
        self.window.stop_button.setEnabled.assert_called_with(True)
        self.window.start_camera()
        self.camera_factory.assert_called_once()
        self.camera.close.side_effect = None
        self.window.stop_camera()
        self.assertIsNone(self.window.camera)
        self.window.start_button.setEnabled.assert_called_with(True)

    def test_window_close_releases_camera(self):
        self.window.start_camera()
        event = Mock()
        self.window.closeEvent(event)
        self.camera.close.assert_called_once()
        self.assertIsNone(self.window.camera)
        event.accept.assert_called_once()

    def test_entry_point_keeps_fullscreen_and_connects_application_quit_cleanup(self):
        qt_app = Mock()
        qt_app.exec_.return_value = 0
        window = Mock()
        with patch.object(application, "QApplication", return_value=qt_app), \
             patch.object(application, "SmartCubeWindow", return_value=window):
            self.assertEqual(application.main(), 0)
        window.showFullScreen.assert_called_once()
        qt_app.aboutToQuit.connect.assert_called_once_with(window.stop_camera)


if __name__ == "__main__":
    unittest.main()
