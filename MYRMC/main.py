import sys

from PySide6.QtWidgets import(QApplication, QMainWindow, QTabWidget, QWidget, QVBoxLayout, QLabel,)

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("MYRMC")
        self.resize(1200, 800)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.create_pages()

    def create_pages(self):

        self.form_master_page = QWidget()
        self.stoichiometry_page = QWidget()
        self.rmc_page = QWidget()
        self.result_page = QWidget()

        self.tabs.addTab(self.form_master_page, "Form Master")
        self.tabs.addTab(self.stoichiometry_page, "Stoichiometry")
        self.tabs.addTab(self.rmc_page, "RMC")
        self.tabs.addTab(self.result_page, "Results")

def main():

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()