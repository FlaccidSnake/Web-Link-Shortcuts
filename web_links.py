"""
Web Links Addon - Main functionality
Adds customizable web link bubbles to the Anki main window.
Supports opening Web Links, Local Programs, AND In-Program Shortcuts.
"""

from aqt import mw, gui_hooks
from aqt.qt import (
    QWidget,
    QVBoxLayout,
    QPushButton,
    Qt,
    QMenu,
    QDockWidget,
    QKeySequence,
    QKeyEvent,
    QEvent,
    QShortcut,
    QAction,
    QApplication,
)
from aqt.utils import openLink, showInfo
import json
import os
import sys
import subprocess
import platform


class WebLinkBubble(QPushButton):
    """A single web link bubble button."""
    
    def __init__(self, emoji, title, url, parent=None):
        super().__init__(parent)
        self.emoji = emoji
        self.title = title
        self.url = url
        
        # Set fixed size and prevent stealing focus from reviewer/browser
        self.setFixedSize(45, 45)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        
        # Set the emoji text
        self.setText(emoji)
        self.setToolTip(title)
        
        # Connect CLICK signal (Left click only)
        self.clicked.connect(self.handle_click)
        
        # Apply styling
        self.apply_style()

    def mousePressEvent(self, event):
        """Force handle right-click to ensure it works on Mac."""
        if event.button() == Qt.MouseButton.RightButton:
            # Calculate global position safely for both Qt5 and Qt6
            global_pos = self.mapToGlobal(event.pos())
            self.show_context_menu(global_pos)
        else:
            # Pass left clicks back to the standard handler so the button 'clicks' visually
            super().mousePressEvent(event)
    
    def apply_style(self):
        """Apply the appropriate style based on theme."""
        # Detect if dark mode is enabled
        is_dark_mode = mw.pm.night_mode() if hasattr(mw.pm, 'night_mode') else False
        
        # Base style - adjusted to strip padding so emojis are visible
        base_style = """
            QPushButton {
                font-size: 24px;
                border-radius: 22px;
                padding: 0px;          /* REMOVES DEFAULT PADDING */
                margin: 0px;
                text-align: center;    /* ENSURES CENTERING */
                min-width: 45px;       /* ENFORCES SIZE IN CSS */
                max-width: 45px;
                min-height: 45px;
                max-height: 45px;
        """
        
        if is_dark_mode:
            self.setStyleSheet(base_style + """
                background-color: #404040;
                border: 2px solid #454545;
                color: #ffffff;
                font-family: "Segoe UI Emoji", "Apple Color Emoji", "Noto Color Emoji", "Segoe UI", Arial, sans-serif;
            }
            QPushButton:hover {
                background-color: #4c4a48;
                border: 2px solid #5EB3B3;
            }
            QPushButton:pressed {
                background-color: #2c2c2c;
                border: 2px solid #5EB3B3;
            }
            """)
        else:
            self.setStyleSheet(base_style + """
                background-color: #d6daf0;
                border: 2px solid #414167;
                color: #111111;
                font-family: "Segoe UI Emoji", "Apple Color Emoji", "Noto Color Emoji", "Segoe UI", Arial, sans-serif;
            }
            QPushButton:hover {
                background-color: #eef2ff;
                border: 2px solid #414167;
            }
            QPushButton:pressed {
                background-color: #b6bae0;
                border: 2px solid #0f0c5d;
            }
            """)

    def handle_click(self):
        """Decide whether to trigger a shortcut, open a web link, or open a local program."""
        path = self.url.strip()
        
        if path.lower().startswith("shortcut:"):
            shortcut_str = path.split(":", 1)[1].strip()
            self.trigger_shortcut(shortcut_str)
        elif path.startswith(("http://", "https://", "www.")):
            if path.startswith("www."):
                path = "https://" + path
            openLink(path)
        else:
            # Assume it is a local file or program
            self.open_local_program(path)

    def trigger_shortcut(self, shortcut_str: str):
        """Trigger an in-program QShortcut, QAction, or key press."""
        seq = QKeySequence(shortcut_str)
        if seq.isEmpty():
            showInfo(f"Invalid shortcut:\n{shortcut_str}")
            return

        # 1. Match enabled QShortcuts and QActions on the active window / main window
        roots = [w for w in (QApplication.activeWindow(), mw) if w is not None]
        seen = set()
        for root in roots:
            for sc in root.findChildren(QShortcut):
                if id(sc) not in seen and sc.isEnabled() and sc.key() == seq:
                    seen.add(id(sc))
                    sc.activated.emit()
                    return

            for act in root.findChildren(QAction):
                if id(act) not in seen and act.isEnabled() and act.shortcut() == seq:
                    seen.add(id(act))
                    act.trigger()
                    return

        # 2. Fallback: send a raw key press/release event to the focused widget
        try:
            # Qt6
            comb = seq[0]
            key = comb.key()
            mods = comb.keyboardModifiers()
        except AttributeError:
            # Qt5
            val = seq[0]
            key = val & 0x01FFFFFF
            mods = Qt.KeyboardModifier(val & 0xFE000000)

        target = QApplication.focusWidget() or mw
        text = seq.toString(QKeySequence.SequenceFormat.PortableText)
        if len(text) > 1:
            text = ""

        QApplication.sendEvent(target, QKeyEvent(QEvent.Type.KeyPress, key, mods, text))
        QApplication.sendEvent(target, QKeyEvent(QEvent.Type.KeyRelease, key, mods, text))

    def open_local_program(self, path):
        """Launch a local program or file in a cross-platform way."""
        try:
            current_os = platform.system()
            
            if current_os == 'Windows':
                os.startfile(path)
            elif current_os == 'Darwin':  # macOS
                subprocess.Popen(['open', path])
            else:  # Linux
                subprocess.Popen(['xdg-open', path])
                
        except Exception as e:
            showInfo(f"Could not open program:\n{path}\n\nError: {str(e)}")
    
    def show_context_menu(self, global_pos):
        """Show context menu on right-click."""
        menu = QMenu()
        config_action = menu.addAction("Configure Web Links...")
        action = menu.exec(global_pos)
        
        if action == config_action:
            try:
                from . import config_dialog
                config_dialog.show_config_dialog()
            except ImportError:
                pass


class WebLinksPanel(QWidget):
    """Panel containing all web link bubbles."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.load_links()
        self.setStyleSheet("background-color: transparent;")
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        layout.setSpacing(10)
        layout.setContentsMargins(0, 10, 0, 10)
        self.setFixedWidth(55)
    
    def load_links(self):
        layout = self.layout()
        while layout.count():
            child = layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        config = mw.addonManager.getConfig(__name__)
        if not config:
            config = {"links": []}
        
        links = config.get("links", [])
        
        for link_data in links:
            emoji = link_data.get("emoji", "🔗")
            title = link_data.get("title", "Link")
            url = link_data.get("url", "")
            
            if url:
                bubble = WebLinkBubble(emoji, title, url, self)
                layout.addWidget(bubble)
        
        layout.addStretch()
    
    def refresh(self):
        self.load_links()


# Global reference
web_links_dock = None
web_links_panel = None


def add_web_links_panel():
    """Add the web links panel as a Dock Widget."""
    global web_links_dock, web_links_panel
    
    if hasattr(mw, 'web_links_dock'):
        return
    
    web_links_panel = WebLinksPanel()
    
    dock = QDockWidget("Web Links", mw)
    dock.setObjectName("WebLinksAddonDock") 
    dock.setAllowedAreas(Qt.DockWidgetArea.RightDockWidgetArea | Qt.DockWidgetArea.LeftDockWidgetArea)
    dock.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetMovable | QDockWidget.DockWidgetFeature.DockWidgetClosable)
    
    dock.setWidget(web_links_panel)
    
    empty_title_bar = QWidget()
    dock.setTitleBarWidget(empty_title_bar)
    
    mw.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, dock)
    
    mw.web_links_dock = dock
    mw.web_links_panel = web_links_panel


def refresh_web_links():
    if hasattr(mw, 'web_links_panel'):
        mw.web_links_panel.refresh()


gui_hooks.main_window_did_init.append(add_web_links_panel)