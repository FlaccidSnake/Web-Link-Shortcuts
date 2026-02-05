"""
Web Links Addon - Main functionality
Adds customizable web link bubbles to the Anki main window.
Supports opening Web Links AND Local Programs.
"""

from aqt import mw, gui_hooks
from aqt.qt import (
    QWidget,
    QVBoxLayout,
    QPushButton,
    Qt,
    QMenu,
    QDockWidget,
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
        
        # Set fixed size first
        self.setFixedSize(45, 45)
        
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
        """Decide whether to open a web link or a local program."""
        path = self.url.strip()
        
        # Check if it looks like a web URL
        if path.startswith("http://") or path.startswith("https://") or path.startswith("www."):
            if path.startswith("www."):
                path = "https://" + path
            openLink(path)
        else:
            # Assume it is a local file or program
            self.open_local_program(path)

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