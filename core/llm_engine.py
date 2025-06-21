import sys
import asyncio
from typing import Optional
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QMenuBar, QMenu, QAction, QSplitter, QTextEdit, QLabel
)
from PyQt5.QtCore import Qt
from qasync import QEventLoop
from ui.theme_manager import load_stylesheet, load_theme, save_theme
import threading
from typing import Optional, Callable, Dict, Any
from transformers import AutoModelForCausalLM, AutoTokenizer, TextIteratorStreamer
import torch

class MainWindow(QMainWindow):
    """
    Advanced Main application window:
    - Integrates AIWidget in a splitter alongside context summary panel
    - Provides dynamic theme switching via menu
    - Includes status bar for connection and model status
    - Supports docking/floating panels for future extensions
    """
    def __init__(self):
        super().__init__()
        # Load and apply theme
        self.current_theme = load_theme() or "light"
        self.setWindowTitle("Dante Lab Assistant")
        self.resize(1200, 800)
        self._build_menus()
        self._build_ui()
        self.apply_theme(self.current_theme)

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
        # Central splitter: left chat, right context
        splitter = QSplitter(Qt.Horizontal, self)
        # Chat panel
        self.ai_widget = AIWidget()
        splitter.addWidget(self.ai_widget)
        # Context summary panel
        context_panel = QWidget()
        ctx_layout = QVBoxLayout(context_panel)
        ctx_label = QLabel("Conversation Summary:")
        ctx_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        self.context_view = QTextEdit()
        self.context_view.setReadOnly(True)
        ctx_layout.addWidget(ctx_label)
        ctx_layout.addWidget(self.context_view)
        splitter.addWidget(context_panel)
        splitter.setSizes([800, 400])

        # Status bar
        self.statusBar().showMessage("Dante loaded. Model: GPT2 (local)")

        # Set central widget
        central = QWidget()
        main_layout = QHBoxLayout(central)
        main_layout.addWidget(splitter)
        self.setCentralWidget(central)

        # Timer to refresh context periodically
        self._start_context_refresh()

    def apply_theme(self, theme: str):
        sheet = load_stylesheet(theme)
        self.setStyleSheet(sheet)
        save_theme(theme)
        self.current_theme = theme
        self.statusBar().showMessage(f"Theme switched to {theme}")

    def _show_about(self):
        from PyQt5.QtWidgets import QMessageBox
        QMessageBox.information(self, "About Dante", 
            "Dante Lab Assistant v1.0\nAn AI-powered lab notebook and conversational partner.")

    def _start_context_refresh(self):
        # Refresh context summaries every 30 seconds
        from PyQt5.QtCore import QTimer
        timer = QTimer(self)
        timer.timeout.connect(self._refresh_context)
        timer.start(30000)

    def _refresh_context(self):
        # Pull latest summary from dialogue context
        try:
            summaries = self.ai_widget.dialogue.context.get_summary()
            text = ''
            for s in summaries[-5:]:
                text += f"[{s['at_entry']}] {s['summary']}\n"
            self.context_view.setPlainText(text)
        except Exception:
            pass

class LLMEengine:
    """
    Local LLM engine wrapper using HuggingFace transformers for streaming responses.

    - Loads a specified model and tokenizer
    - Supports text generation with streaming to callback
    - Handles basic chat prompt building
    """
    def __init__(
        self,
        model_name: str = 'gpt2',
        device: Optional[str] = None,
        **gen_kwargs: Any
    ):
        # Determine device
        self.device = device or ('cuda' if torch.cuda.is_available() else 'cpu')
        # Load tokenizer and model
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(model_name).to(self.device)
        # Default generation kwargs
        self.gen_kwargs = {
            'max_new_tokens': 256,
            'temperature': 0.7,
            'do_sample': True,
            'top_p': 0.9,
            **gen_kwargs
        }

    def generate(
        self,
        prompt: str,
        callback: Optional[Callable[[str], None]] = None
    ) -> str:
        """
        Generate text for a single prompt. If callback is provided, stream tokens.
        Otherwise, return full response.
        """
        inputs = self.tokenizer(prompt, return_tensors='pt').to(self.device)
        if callback:
            streamer = TextIteratorStreamer(self.tokenizer, skip_prompt=True, skip_special_tokens=True)
            thread = threading.Thread(
                target=self.model.generate,
                kwargs={**inputs, 'streamer': streamer, **self.gen_kwargs}
            )
            thread.start()
            full_output = ''
            for chunk in streamer:
                full_output += chunk
                callback(chunk)
            thread.join()
            return full_output
        else:
            output_ids = self.model.generate(**inputs, **self.gen_kwargs)
            text = self.tokenizer.decode(output_ids[0], skip_special_tokens=True)
            return text[len(prompt):]

    def call(
        self,
        prompt: str,
        callback: Optional[Callable[[str], None]] = None
    ) -> str:
        """
        Convenience alias to generate for chat integration.
        """
        return self.generate(prompt, callback)

# Entry point
if __name__ == '__main__':
    app = QApplication(sys.argv)
    # Integrate asyncio with Qt event loop using qasync
    loop = QEventLoop(app)
    asyncio.set_event_loop(loop)
    window = MainWindow()
    window.show()
    with loop:
        loop.run_forever()