"""
Web Links Addon - Configuration Dialog
"""

from aqt import mw
from aqt.qt import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QDialogButtonBox,
    QListWidget,
    QListWidgetItem,
    QWidget,
    QMessageBox,
    QKeySequence,
    QKeySequenceEdit,
)

ADDON_NAME = __package__ or __name__


class RecordShortcutDialog(QDialog):
    """Popup dialog that captures a keyboard shortcut press."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Record Shortcut")
        self.setMinimumWidth(300)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Press the shortcut combination you want to trigger:"))

        self.key_edit = QKeySequenceEdit(self)
        layout.addWidget(self.key_edit)

        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

    def get_shortcut_string(self) -> str:
        return self.key_edit.keySequence().toString(QKeySequence.SequenceFormat.PortableText)


class LinkItemWidget(QWidget):
    """Widget representing a single link in the list."""

    def __init__(self, link_data, parent=None):
        super().__init__(parent)
        self.link_data = link_data
        self.setup_ui()

    def setup_ui(self):
        """Set up the item UI."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)

        # Display emoji and title
        display_label = QLabel(f"{self.link_data['emoji']} {self.link_data['title']}")
        display_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(display_label)

        # URL / Path / Shortcut label (truncated)
        url_text = self.link_data['url']
        if len(url_text) > 40:
            url_text = url_text[:37] + "..."
        url_label = QLabel(url_text)
        url_label.setStyleSheet("color: #666;")
        layout.addWidget(url_label)

        layout.addStretch()


class AddEditLinkDialog(QDialog):
    """Dialog for adding or editing a link, program path, or shortcut."""

    def __init__(self, parent=None, link_data=None):
        super().__init__(parent)
        self.link_data = link_data
        self.setWindowTitle("Add Link" if link_data is None else "Edit Link")
        self.setMinimumWidth(480)
        self.setup_ui()

    def setup_ui(self):
        """Set up the dialog UI."""
        layout = QVBoxLayout(self)

        # Emoji input
        emoji_layout = QHBoxLayout()
        emoji_label = QLabel("Emoji:")
        emoji_label.setMinimumWidth(85)
        self.emoji_input = QLineEdit()
        self.emoji_input.setPlaceholderText("e.g., 🔗 📚 🎓 ⏩")
        self.emoji_input.setMaxLength(4)
        if self.link_data:
            self.emoji_input.setText(self.link_data.get("emoji", ""))
        emoji_layout.addWidget(emoji_label)
        emoji_layout.addWidget(self.emoji_input)
        layout.addLayout(emoji_layout)

        # Title input
        title_layout = QHBoxLayout()
        title_label = QLabel("Title:")
        title_label.setMinimumWidth(85)
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Hover text for the bubble")
        if self.link_data:
            self.title_input.setText(self.link_data.get("title", ""))
        title_layout.addWidget(title_label)
        title_layout.addWidget(self.title_input)
        layout.addLayout(title_layout)

        # URL / Path / Shortcut input
        url_layout = QHBoxLayout()
        url_label = QLabel("Action / URL:")
        url_label.setMinimumWidth(85)
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText(
            "https://example.com  OR  C:\\Path\\App.exe  OR  shortcut:Shift+A"
        )
        if self.link_data:
            self.url_input.setText(self.link_data.get("url", ""))
        url_layout.addWidget(url_label)
        url_layout.addWidget(self.url_input)

        record_btn = QPushButton("Record Shortcut…")
        record_btn.setToolTip("Press a key combination to insert shortcut:...")
        record_btn.clicked.connect(self.record_shortcut)
        url_layout.addWidget(record_btn)

        layout.addLayout(url_layout)

        # Helper text
        help_label = QLabel(
            "Tip: Enter a web URL, a full path to a local program, or "
            "<b>shortcut:Keys</b> (e.g., <code>shortcut:Shift+A</code>)."
        )
        help_label.setWordWrap(True)
        help_label.setStyleSheet("color: #666; font-size: 10px;")
        layout.addWidget(help_label)

        # Dialog buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.validate_and_accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

    def record_shortcut(self):
        """Open a key-capture dialog and fill in shortcut:<Keys>."""
        rec = RecordShortcutDialog(self)
        if rec.exec():
            seq_str = rec.get_shortcut_string()
            if seq_str:
                self.url_input.setText(f"shortcut:{seq_str}")

    def validate_and_accept(self):
        """Validate inputs before accepting."""
        emoji = self.emoji_input.text().strip()
        title = self.title_input.text().strip()
        url = self.url_input.text().strip()

        if not emoji:
            QMessageBox.warning(self, "Missing Emoji", "Please enter an emoji.")
            return

        if not title:
            QMessageBox.warning(self, "Missing Title", "Please enter a title.")
            return

        if not url:
            QMessageBox.warning(
                self,
                "Missing Action",
                "Please enter a URL, file path, or shortcut (e.g., shortcut:Shift+A).",
            )
            return

        if url.lower().startswith("shortcut:"):
            seq_str = url.split(":", 1)[1].strip()
            if not seq_str or QKeySequence(seq_str).isEmpty():
                QMessageBox.warning(
                    self,
                    "Invalid Shortcut",
                    f"'{seq_str}' is not a valid keyboard shortcut.\n"
                    "Try something like shortcut:Shift+A or use 'Record Shortcut…'.",
                )
                return

        self.accept()

    def get_link_data(self):
        """Return the link data."""
        return {
            "emoji": self.emoji_input.text().strip(),
            "title": self.title_input.text().strip(),
            "url": self.url_input.text().strip(),
        }


class ConfigDialog(QDialog):
    """Configuration dialog for Web Links addon."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Web Links - Configuration")
        self.setMinimumWidth(600)
        self.setMinimumHeight(500)

        # Load current config
        self.config = mw.addonManager.getConfig(ADDON_NAME)
        if not self.config:
            self.config = {"links": []}

        self.setup_ui()
        self.load_links()

    def setup_ui(self):
        """Set up the dialog UI."""
        layout = QVBoxLayout(self)

        # Header
        header_label = QLabel("Manage your web link bubbles:")
        header_label.setStyleSheet("font-weight: bold; font-size: 12px;")
        layout.addWidget(header_label)

        # Links list
        self.links_list = QListWidget()
        self.links_list.setAlternatingRowColors(True)
        layout.addWidget(self.links_list)

        # Buttons for managing links
        buttons_layout = QHBoxLayout()

        add_btn = QPushButton("Add Link")
        add_btn.clicked.connect(self.add_link)
        buttons_layout.addWidget(add_btn)

        edit_btn = QPushButton("Edit Link")
        edit_btn.clicked.connect(self.edit_link)
        buttons_layout.addWidget(edit_btn)

        delete_btn = QPushButton("Delete Link")
        delete_btn.clicked.connect(self.delete_link)
        buttons_layout.addWidget(delete_btn)

        buttons_layout.addStretch()

        move_up_btn = QPushButton("Move Up")
        move_up_btn.clicked.connect(self.move_up)
        buttons_layout.addWidget(move_up_btn)

        move_down_btn = QPushButton("Move Down")
        move_down_btn.clicked.connect(self.move_down)
        buttons_layout.addWidget(move_down_btn)

        layout.addLayout(buttons_layout)

        # Dialog buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.save_config)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

    def load_links(self):
        """Load links from config into the list."""
        self.links_list.clear()
        links = self.config.get("links", [])

        for link_data in links:
            item = QListWidgetItem(self.links_list)
            widget = LinkItemWidget(link_data)
            item.setSizeHint(widget.sizeHint())
            self.links_list.addItem(item)
            self.links_list.setItemWidget(item, widget)

    def add_link(self):
        """Add a new link."""
        dialog = AddEditLinkDialog(self)
        if dialog.exec():
            link_data = dialog.get_link_data()
            if "links" not in self.config:
                self.config["links"] = []
            self.config["links"].append(link_data)
            self.load_links()

    def edit_link(self):
        """Edit the selected link."""
        current_row = self.links_list.currentRow()
        if current_row < 0:
            QMessageBox.information(self, "No Selection", "Please select a link to edit.")
            return

        link_data = self.config["links"][current_row]
        dialog = AddEditLinkDialog(self, link_data)
        if dialog.exec():
            self.config["links"][current_row] = dialog.get_link_data()
            self.load_links()
            self.links_list.setCurrentRow(current_row)

    def delete_link(self):
        """Delete the selected link."""
        current_row = self.links_list.currentRow()
        if current_row < 0:
            QMessageBox.information(self, "No Selection", "Please select a link to delete.")
            return

        link_data = self.config["links"][current_row]
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Delete '{link_data['emoji']} {link_data['title']}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            del self.config["links"][current_row]
            self.load_links()

    def move_up(self):
        """Move the selected link up."""
        current_row = self.links_list.currentRow()
        if current_row <= 0:
            return

        links = self.config["links"]
        links[current_row], links[current_row - 1] = links[current_row - 1], links[current_row]
        self.load_links()
        self.links_list.setCurrentRow(current_row - 1)

    def move_down(self):
        """Move the selected link down."""
        current_row = self.links_list.currentRow()
        if current_row < 0 or current_row >= len(self.config["links"]) - 1:
            return

        links = self.config["links"]
        links[current_row], links[current_row + 1] = links[current_row + 1], links[current_row]
        self.load_links()
        self.links_list.setCurrentRow(current_row + 1)

    def save_config(self):
        """Save configuration and close dialog."""
        mw.addonManager.writeConfig(ADDON_NAME, self.config)

        # Refresh the web links panel
        try:
            from . import web_links
            web_links.refresh_web_links()
        except ImportError:
            pass

        self.accept()


def show_config_dialog():
    """Show the configuration dialog."""
    dialog = ConfigDialog(mw)
    dialog.exec()