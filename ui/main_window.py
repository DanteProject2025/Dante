import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QMenuBar, QMenu, QAction, QSplitter, QTextEdit, QLabel, QMessageBox
)
from PyQt5.QtCore import Qt


class MainWindow(QMainWindow):
    """
    Dante Lab Assistant main window:
    - Theme switcher
    - Split view: chat (left) and context summary (right)
    - Status bar
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Dante Lab Assistant")
        self.resize(1200, 800)
        self._build_menus()
        self._build_ui()
        self.statusBar().showMessage("Ready. Model: GPT2 (placeholder)")

    def _build_menus(self):
        menubar = QMenuBar(self)
        # Theme menu
        theme_menu = QMenu("Theme", self)
        light_act = QAction("Light", self)
        dark_act = QAction("Dark", self)
        light_act.triggered.connect(lambda: self.apply_theme('light'))
        dark_act.triggered.connect(lambda: self.apply_theme('dark'))
        theme_menu.addAction(light_act)
        theme_menu.addAction(dark_act)
        menubar.addMenu(theme_menu)
        # Help menu
        help_menu = QMenu("Help", self)
        about_act = QAction("About Dante", self)
        about_act.triggered.connect(self._show_about)
        help_menu.addAction(about_act)
        menubar.addMenu(help_menu)
        self.setMenuBar(menubar)

    def _build_ui(self):
        splitter = QSplitter(Qt.Horizontal, self)
        # Left: Placeholder for chat (could add actual widget later)
        chat_panel = QTextEdit()
        chat_panel.setPlaceholderText("Chat goes here…")
        splitter.addWidget(chat_panel)
        # Right: Context summary
        context_panel = QWidget()
        ctx_layout = QVBoxLayout(context_panel)
        ctx_label = QLabel("Conversation Summary:")
        ctx_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        context_view = QTextEdit()
        context_view.setReadOnly(True)
        ctx_layout.addWidget(ctx_label)
        ctx_layout.addWidget(context_view)
        splitter.addWidget(context_panel)
        splitter.setSizes([800, 400])

        central = QWidget()
        main_layout = QHBoxLayout(central)
        main_layout.addWidget(splitter)
        self.setCentralWidget(central)

    def apply_theme(self, theme: str):
        # Simple placeholder: add your real stylesheet logic here
        if theme == 'dark':
            self.setStyleSheet("QMainWindow { background: #232323; color: #eee; }")
        else:
            self.setStyleSheet("")
        self.statusBar().showMessage(f"Theme switched to {theme}")

    def _show_about(self):
        QMessageBox.information(
            self,
            "About Dante",
            "Dante Lab Assistant v1.0\nAn AI-powered lab notebook and conversational partner.")


if __name__ == '__main__':
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())
