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
        
        # Connect signals
        self.clicked.connect(self.handle_click)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
        
        # Apply styling
        self.apply_style()
    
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
        
        # Styling for the bubble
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
                # Windows: os.startfile is the most robust way
                os.startfile(path)
                
            elif current_os == 'Darwin':  # macOS
                # Mac: use the 'open' command
                subprocess.Popen(['open', path])
                
            else:  # Linux
                # Linux: use 'xdg-open'
                subprocess.Popen(['xdg-open', path])
                
        except Exception as e:
            # If the path is wrong or the program can't be found
            showInfo(f"Could not open program:\n{path}\n\nError: {str(e)}")
    
    def show_context_menu(self, position):
        """Show context menu on right-click."""
        menu = QMenu()
        config_action = menu.addAction("Configure Web Links...")
        action = menu.exec(self.mapToGlobal(position))
        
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
        
        # Transparent background for the container
        self.setStyleSheet("background-color: transparent;")
    
    def setup_ui(self):
        """Set up the UI layout."""
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        layout.setSpacing(10)
        # Reduced margins to ensure 45px buttons fit within 55px width
        layout.setContentsMargins(0, 10, 0, 10)
        
        # Panel width logic is now handled by the Dock
        self.setFixedWidth(55)
    
    def load_links(self):
        """Load and display web links from config."""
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
    
    # Prevent double loading
    if hasattr(mw, 'web_links_dock'):
        return
    
    # 1. Create the content panel
    web_links_panel = WebLinksPanel()
    
    # 2. Create a Dock Widget to hold the panel
    dock = QDockWidget("Web Links", mw)
    dock.setObjectName("WebLinksAddonDock") 
    dock.setAllowedAreas(Qt.DockWidgetArea.RightDockWidgetArea | Qt.DockWidgetArea.LeftDockWidgetArea)
    dock.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetMovable | QDockWidget.DockWidgetFeature.DockWidgetClosable)
    
    # 3. Add the panel to the dock
    dock.setWidget(web_links_panel)
    
    # 4. Hide the Title Bar for a cleaner "Bubble" look
    empty_title_bar = QWidget()
    dock.setTitleBarWidget(empty_title_bar)
    
    # 5. Add to Main Window (Right side by default)
    mw.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, dock)
    
    # Store references
    mw.web_links_dock = dock
    mw.web_links_panel = web_links_panel


def refresh_web_links():
    """Refresh the web links panel."""
    if hasattr(mw, 'web_links_panel'):
        mw.web_links_panel.refresh()


# Hook into Anki's main window ready event
gui_hooks.main_window_did_init.append(add_web_links_panel)