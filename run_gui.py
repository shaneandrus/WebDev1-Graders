#!/usr/bin/env python3
"""
Simple script to run the Test Visualization GUI
"""

import sys
import tkinter as tk
from test_visualization_gui import TestVisualizationGUI

def main():
    """Run the Test Visualization GUI."""
    root = tk.Tk()
    app = TestVisualizationGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
