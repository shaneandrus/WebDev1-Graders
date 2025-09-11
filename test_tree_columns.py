#!/usr/bin/env python3
"""
Test script to verify tree column access
"""

import tkinter as tk
from tkinter import ttk

def test_tree_columns():
    """Test tree column access patterns."""
    print("Testing tree column access...")
    
    # Create a simple test window
    root = tk.Tk()
    root.withdraw()  # Hide the window
    
    # Create treeview with same structure as GUI
    tree = ttk.Treeview(root, columns=("status", "score"), show="tree headings")
    tree.heading("#0", text="Test Name")
    tree.heading("status", text="Status")
    tree.heading("score", text="Score")
    
    # Insert a test item
    item = tree.insert("", "end", text="Test Item", values=("✓", "5.0/5.0"))
    
    print(f"✅ Created tree item: {item}")
    
    # Test column access
    try:
        # Test lowercase column names (correct)
        status = tree.set(item, "status")
        score = tree.set(item, "score")
        print(f"✅ Lowercase access - status: '{status}', score: '{score}'")
        
        # Test updating columns
        tree.set(item, "status", "⏳")
        tree.set(item, "score", "0.0/5.0")
        
        new_status = tree.set(item, "status")
        new_score = tree.set(item, "score")
        print(f"✅ After update - status: '{new_status}', score: '{new_score}'")
        
    except Exception as e:
        print(f"❌ Error with lowercase: {e}")
    
    try:
        # Test uppercase column names (should fail)
        status = tree.set(item, "Status")
        print(f"⚠️  Uppercase access worked: '{status}' (unexpected)")
        
    except Exception as e:
        print(f"✅ Uppercase access failed as expected: {e}")
    
    root.destroy()
    print("✅ Tree column test completed!")

if __name__ == "__main__":
    test_tree_columns()
