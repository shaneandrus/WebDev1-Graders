#!/usr/bin/env python3
"""
Test script to verify property dialog functionality
"""

import tkinter as tk
from tkinter import ttk
from atomic_test_components import SingleTagExistsTestNode
from test_visualization_gui import NodePropertiesDialog

def test_property_dialog():
    """Test the property dialog with a SingleTagExistsTestNode."""
    
    # Create root window
    root = tk.Tk()
    root.title("Property Dialog Test")
    root.geometry("300x200")
    
    # Create a test node
    test_node = SingleTagExistsTestNode(
        tag_name="html",
        name="Test HTML Tag",
        description="Test node for HTML tag validation",
        max_score=5.0
    )
    
    def open_dialog():
        """Open the property dialog."""
        dialog = NodePropertiesDialog(root, test_node)
        if dialog.result:
            print("Dialog result:", dialog.result)
            # Apply properties to node
            for key, value in dialog.result.items():
                setattr(test_node, key, value)
            
            # Show updated node properties
            print(f"Updated node properties:")
            print(f"  Name: {getattr(test_node, 'name', 'N/A')}")
            print(f"  Description: {getattr(test_node, 'description', 'N/A')}")
            print(f"  Max Score: {getattr(test_node, 'max_score', 'N/A')}")
            print(f"  Tag Name: {getattr(test_node, 'tag_name', 'N/A')}")
        else:
            print("Dialog was cancelled")
    
    # Create button to open dialog
    button = ttk.Button(root, text="Open Property Dialog", command=open_dialog)
    button.pack(pady=50)
    
    # Show current node properties
    info_label = tk.Label(root, text=f"Current tag_name: {test_node.tag_name}")
    info_label.pack(pady=10)
    
    print("Starting property dialog test...")
    print(f"Initial node properties:")
    print(f"  Class: {test_node.__class__.__name__}")
    print(f"  Tag Name: {test_node.tag_name}")
    print(f"  Name: {getattr(test_node, 'name', 'N/A')}")
    print(f"  Description: {getattr(test_node, 'description', 'N/A')}")
    print(f"  Max Score: {getattr(test_node, 'max_score', 'N/A')}")
    
    root.mainloop()

if __name__ == "__main__":
    test_property_dialog()
