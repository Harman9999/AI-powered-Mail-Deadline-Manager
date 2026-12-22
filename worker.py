from PySide6.QtCore import QThread
from main import scan_emails


class ScanWorker(QThread):

    def __init__(self):
        super().__init__()
        self.error = None

    def run(self):
        self.error = None

        try:
            scan_emails(should_stop=self.isInterruptionRequested)
        except Exception as e:
            self.error = str(e)