"""Single-sticker colour detection for 8-bit BGR images."""

from collections import Counter, deque

import cv2


ROI_SIZE = 80
MIN_COVERAGE = 0.60
HISTORY_SIZE = 5

# Inclusive OpenCV (H, S, V) bounds. H runs from 0 to 179, S and V from 0 to 255.
# Keep ranges disjoint. Red straddles the hue boundary, so it has two bands.
HSV_RANGES = {
    "White":  [((0, 0, 165), (179, 50, 255))],
    "Yellow": [((22, 80, 80), (36, 255, 255))],
    "Red":    [((0, 80, 65), (6, 255, 255)), ((170, 80, 65), (179, 255, 255))],
    "Orange": [((7, 80, 80), (21, 255, 255))],
    "Green":  [((40, 65, 55), (85, 255, 255))],
    "Blue":   [((95, 70, 55), (130, 255, 255))],
}


def center_roi(width, height):
    """Return the centre square as (left, top, side) in frame pixels."""
    side = min(ROI_SIZE, width, height)
    return (width - side) // 2, (height - side) // 2, side


def classify_color(roi_bgr):
    """Classify one arbitrary crop, counting unmatched pixels against confidence."""
    if roi_bgr.size == 0:
        return "Unknown"

    hsv = cv2.cvtColor(roi_bgr, cv2.COLOR_BGR2HSV)
    required = hsv.shape[0] * hsv.shape[1] * MIN_COVERAGE
    for name, bands in HSV_RANGES.items():
        matches = sum(
            cv2.countNonZero(cv2.inRange(hsv, lower, upper))
            for lower, upper in bands
        )
        if matches >= required:
            return name
    return "Unknown"


class ColorSmoother:
    """Require a majority of the last five frames, including Unknown votes."""

    def __init__(self):
        self.history = deque(maxlen=HISTORY_SIZE)

    def update(self, name):
        self.history.append(name)
        winner, votes = Counter(self.history).most_common(1)[0]
        return winner if votes > HISTORY_SIZE // 2 else "Unknown"
