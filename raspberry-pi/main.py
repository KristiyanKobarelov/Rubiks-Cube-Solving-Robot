import sys
from PyQt5.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout
)
from PyQt5.QtCore import Qt

app = QApplication(sys.argv)

window = QWidget()
window.setWindowTitle("SmartCube")

layout = QVBoxLayout()

title = QLabel("Welcome to SmartCube")
title.setAlignment(Qt.AlignCenter)
title.setStyleSheet("font-size: 40px;")

exit_button = QPushButton("Exit")
exit_button.setMinimumHeight(60)
exit_button.clicked.connect(app.quit)

layout.addWidget(title)
layout.addWidget(exit_button)

window.setLayout(layout)
window.showFullScreen()

sys.exit(app.exec_())
