"""Synthetic BGR crops. No Qt, Picamera2 or camera required."""

from pathlib import Path
import sys
import unittest

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from color_detection import ColorSmoother, center_roi, classify_color


def solid(bgr):
    return np.full((40, 40, 3), bgr, dtype=np.uint8)


class ColorDetectionTests(unittest.TestCase):
    def test_six_sticker_colors_in_bgr_order(self):
        samples = {
            "White": (245, 240, 235),
            "Yellow": (0, 255, 255),
            "Red": (0, 0, 255),
            "Orange": (0, 140, 255),
            "Green": (0, 185, 0),
            "Blue": (255, 0, 0),
        }
        for name, bgr in samples.items():
            with self.subTest(color=name):
                self.assertEqual(classify_color(solid(bgr)), name)

    def test_both_ends_of_red_hue_range_vote_together(self):
        hsv = solid((179, 230, 215))
        hsv[:20, :, 0] = 1
        self.assertEqual(classify_color(cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)), "Red")

    def test_unknown_for_unsupported_dark_and_gray_samples(self):
        for bgr in [(255, 0, 255), (0, 0, 0), (0, 0, 30), (125, 125, 125)]:
            with self.subTest(bgr=bgr):
                self.assertEqual(classify_color(solid(bgr)), "Unknown")

    def test_glare_and_one_wrong_center_pixel_do_not_override_majority(self):
        crop = solid((0, 170, 0))
        crop[:10] = (255, 255, 255)
        crop[20, 20] = (0, 0, 255)
        self.assertEqual(classify_color(crop), "Green")

    def test_ambiguous_or_mostly_unmatched_crop_is_unknown(self):
        crop = solid((0, 0, 255))
        crop[:20] = (255, 0, 0)
        self.assertEqual(classify_color(crop), "Unknown")
        crop[:25] = (0, 0, 0)
        self.assertEqual(classify_color(crop), "Unknown")
        self.assertEqual(classify_color(crop[:0]), "Unknown")

    def test_center_square_fits_landscape_and_small_frames(self):
        self.assertEqual(center_roi(1280, 720), (600, 320, 80))
        self.assertEqual(center_roi(30, 50), (0, 10, 30))

    def test_smoothing_ignores_outliers_then_changes_and_clears(self):
        smoother = ColorSmoother()
        samples = ["Red"] * 3 + ["Blue", "Red", "Unknown", "Blue", "Blue"]
        results = [smoother.update(name) for name in samples]
        self.assertEqual(results, ["Unknown"] * 2 + ["Red"] * 4 + ["Unknown", "Blue"])
        for _ in range(3):
            result = smoother.update("Unknown")
        self.assertEqual(result, "Unknown")


if __name__ == "__main__":
    unittest.main()
