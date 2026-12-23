import sys
import ctypes

from db import initialize_db, get_deadlines
from worker import ScanWorker
from pathlib import Path
from PySide6.QtCore import QDate, QTimer, Slot
from PySide6.QtGui import QColor, QTextCharFormat, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QCalendarWidget,
    QListWidget,
    QPushButton
)


class MainWindow(QWidget):

    def __init__(self):
        super().__init__()
        self.closing = False

        self.setWindowTitle("MailDeadlineManager")
        self.resize(1000, 600)

        self.deadlines = []
        self.selected_date = None

        # Main layout
        layout = QHBoxLayout()

        self.calendar = QCalendarWidget()
        layout.addWidget(self.calendar, 2)

        # Deadline panel
        panel = QVBoxLayout()

        self.heading = QLabel("Saved Deadlines")
        self.status = QLabel("Ready")

        self.deadline_list = QListWidget()
        self.deadline_list.setWordWrap(True)

        self.scan_button = QPushButton("Scan Now")
        self.show_all_button = QPushButton("Show All Deadlines")

        panel.addWidget(self.heading)
        panel.addWidget(self.status)
        panel.addWidget(self.deadline_list)
        panel.addWidget(self.scan_button)
        panel.addWidget(self.show_all_button)

        layout.addLayout(panel, 1)
        self.setLayout(layout)

        # Background worker
        self.worker = ScanWorker()
        self.worker.finished.connect(self.scan_finished)

        # Connect buttons
        self.scan_button.clicked.connect(self.start_scan)
        self.show_all_button.clicked.connect(self.show_all)
        self.calendar.clicked.connect(self.date_clicked)

        # Display existing deadlines immediately
        self.refresh_deadlines()

        # Automatically scan when the GUI opens
        QTimer.singleShot(0, self.start_scan)

    @Slot()
    def start_scan(self):
        if self.worker.isRunning():
            return

        self.scan_button.setEnabled(False)
        self.status.setText("Scanning emails...")

        self.worker.start()

    @Slot()
    def scan_finished(self):
        if self.closing:
            self.worker.wait()
            QApplication.instance().quit()
            return

        self.scan_button.setEnabled(True)
        self.scan_button.setText("Scan Now")

        self.refresh_deadlines()

        if self.worker.error:
            print(self.worker.error)

            if "rateLimitExceeded" in self.worker.error:
                self.status.setText("Scan limit reached. Try again shortly.")
            else:
                self.status.setText("Scan failed. Please try again.")

            self.status.setStyleSheet("color: #f87171;")

        else:
            self.status.setText("Scan completed successfully.")
            self.status.setStyleSheet("color: #4ade80;")

    def refresh_deadlines(self):
        self.deadlines = get_deadlines()

        # Remove old calendar highlights
        self.calendar.setDateTextFormat(
            QDate(), QTextCharFormat()
        )

        date_format = QTextCharFormat()
        date_format.setBackground(QColor("#2563eb"))
        date_format.setForeground(QColor("#ffffff"))

        for title, description, date, time in self.deadlines:
            if date:
                due_date = QDate.fromString(date, "yyyy-MM-dd")

                if due_date.isValid():
                    self.calendar.setDateTextFormat(
                        due_date, date_format
                    )

        self.display_deadlines()

    def display_deadlines(self):
        self.deadline_list.clear()

        for title, description, date, time in self.deadlines:

            if self.selected_date is None or date == self.selected_date:
                self.deadline_list.addItem(
                    f"{title}\n"
                    f"{description or ''}\n"
                    f"Due: {date} {time or ''}"
                )

    def date_clicked(self, date):
        self.selected_date = date.toString("yyyy-MM-dd")
        self.display_deadlines()

    def show_all(self):
        self.selected_date = None
        self.display_deadlines()

    def closeEvent(self, event):
        if self.worker.isRunning():
            self.closing = True
            self.worker.requestInterruption()
            self.hide()
            event.ignore()
        else:
            event.accept()


if __name__ == "__main__":

    initialize_db()

    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
        "Harman.MailDeadlineManager"
    )

    app = QApplication(sys.argv)
    style_path = Path(__file__).parent / "style.qss"
    app.setStyleSheet(style_path.read_text(encoding="utf-8"))

    icon_path = Path(__file__).parent / "images" / "D letter icon.png"
    icon = QIcon(str(icon_path))

    app.setWindowIcon(icon)

    window = MainWindow()
    window.setWindowIcon(icon)
    window.show()

    sys.exit(app.exec())