# main.py
import sys
from PyQt5.QtWidgets import QApplication
from main_window import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("SampleTimer")
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())