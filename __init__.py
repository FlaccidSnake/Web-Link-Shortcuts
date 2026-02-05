"""
Web Links Addon - Initialization
"""

from aqt import mw
from . import web_links
from . import config_dialog

# This tells Anki: "When the user clicks Config in the Addon Manager, run this function"
mw.addonManager.setConfigAction(__name__, config_dialog.show_config_dialog)