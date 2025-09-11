"""
Test Builder GUI

This module provides a graphical interface for building, editing, and managing
hierarchical test configurations.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from typing import Dict, List, Optional, Any
import uuid

from hierarchical_test_framework import (
    TestPlan, TestNode, AtomicTestNode, CompositeTestNode, AggregationStrategy
)
from test_node_types import (
    WebContentTestNode, RegexTestNode, HTMLValidationTestNode,
    ConditionalTestNode, SequentialTestNode
)
from test_config_serialization import TestConfigManager, TestConfigSerializer


class NodeEditorDialog:
    """Dialog for editing test node properties."""
    
    def __init__(self, parent, node: TestNode = None, node_type: str = "AtomicTestNode"):
        self.parent = parent
        self.node = node
        self.node_type = node_type
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Edit Test Node" if node else "Create Test Node")
        self.dialog.geometry("500x600")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.create_widgets()
        self.populate_fields()
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
    
    def create_widgets(self):
        """Create the dialog widgets."""
        main_frame = ttk.Frame(self.dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Basic properties
        basic_frame = ttk.LabelFrame(main_frame, text="Basic Properties", padding="5")
        basic_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(basic_frame, text="Name:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.name_var = tk.StringVar()
        ttk.Entry(basic_frame, textvariable=self.name_var, width=40).grid(row=0, column=1, padx=5, pady=2)
        
        ttk.Label(basic_frame, text="Description:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.description_var = tk.StringVar()
        ttk.Entry(basic_frame, textvariable=self.description_var, width=40).grid(row=1, column=1, padx=5, pady=2)
        
        ttk.Label(basic_frame, text="Weight:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=2)
        self.weight_var = tk.DoubleVar(value=1.0)
        ttk.Entry(basic_frame, textvariable=self.weight_var, width=20).grid(row=2, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(basic_frame, text="Max Score:").grid(row=3, column=0, sticky=tk.W, padx=5, pady=2)
        self.max_score_var = tk.DoubleVar(value=100.0)
        ttk.Entry(basic_frame, textvariable=self.max_score_var, width=20).grid(row=3, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(basic_frame, text="Pass Threshold:").grid(row=4, column=0, sticky=tk.W, padx=5, pady=2)
        self.pass_threshold_var = tk.DoubleVar(value=70.0)
        ttk.Entry(basic_frame, textvariable=self.pass_threshold_var, width=20).grid(row=4, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Node type specific properties
        self.type_frame = ttk.LabelFrame(main_frame, text="Type-Specific Properties", padding="5")
        self.type_frame.pack(fill=tk.X, pady=5)
        
        self.create_type_specific_widgets()
        
        # Tags
        tags_frame = ttk.LabelFrame(main_frame, text="Tags", padding="5")
        tags_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(tags_frame, text="Tags (comma-separated):").pack(anchor=tk.W)
        self.tags_var = tk.StringVar()
        ttk.Entry(tags_frame, textvariable=self.tags_var, width=50).pack(fill=tk.X, pady=2)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(button_frame, text="OK", command=self.ok_clicked).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=self.cancel_clicked).pack(side=tk.RIGHT)
    
    def create_type_specific_widgets(self):
        """Create widgets specific to the node type."""
        # Clear existing widgets
        for widget in self.type_frame.winfo_children():
            widget.destroy()
        
        if self.node_type == "CompositeTestNode":
            ttk.Label(self.type_frame, text="Aggregation Strategy:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
            self.aggregation_var = tk.StringVar(value="weighted_average")
            strategy_combo = ttk.Combobox(self.type_frame, textvariable=self.aggregation_var, 
                                        values=[s.value for s in AggregationStrategy], state="readonly")
            strategy_combo.grid(row=0, column=1, padx=5, pady=2)
            
        elif self.node_type == "WebContentTestNode":
            ttk.Label(self.type_frame, text="URL:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
            self.url_var = tk.StringVar()
            ttk.Entry(self.type_frame, textvariable=self.url_var, width=40).grid(row=0, column=1, padx=5, pady=2)
            
        elif self.node_type == "RegexTestNode":
            ttk.Label(self.type_frame, text="Pattern:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
            self.pattern_var = tk.StringVar()
            ttk.Entry(self.type_frame, textvariable=self.pattern_var, width=40).grid(row=0, column=1, padx=5, pady=2)
            
            ttk.Label(self.type_frame, text="Content Key:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
            self.content_key_var = tk.StringVar(value="html_content")
            ttk.Entry(self.type_frame, textvariable=self.content_key_var, width=30).grid(row=1, column=1, padx=5, pady=2)
            
            ttk.Label(self.type_frame, text="Min Matches:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=2)
            self.min_matches_var = tk.IntVar(value=1)
            ttk.Entry(self.type_frame, textvariable=self.min_matches_var, width=10).grid(row=2, column=1, sticky=tk.W, padx=5, pady=2)
            
            self.match_required_var = tk.BooleanVar(value=True)
            ttk.Checkbutton(self.type_frame, text="Match Required", variable=self.match_required_var).grid(row=3, column=1, sticky=tk.W, padx=5, pady=2)
            
        elif self.node_type == "HTMLValidationTestNode":
            ttk.Label(self.type_frame, text="Required Tags:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
            self.required_tags_var = tk.StringVar()
            ttk.Entry(self.type_frame, textvariable=self.required_tags_var, width=40).grid(row=0, column=1, padx=5, pady=2)
            
            ttk.Label(self.type_frame, text="Forbidden Tags:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
            self.forbidden_tags_var = tk.StringVar()
            ttk.Entry(self.type_frame, textvariable=self.forbidden_tags_var, width=40).grid(row=1, column=1, padx=5, pady=2)
            
        elif self.node_type == "SequentialTestNode":
            self.stop_on_failure_var = tk.BooleanVar(value=True)
            ttk.Checkbutton(self.type_frame, text="Stop on Failure", variable=self.stop_on_failure_var).grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
    
    def populate_fields(self):
        """Populate fields with existing node data."""
        if not self.node:
            return
        
        self.name_var.set(self.node.name)
        self.description_var.set(self.node.description)
        self.weight_var.set(self.node.weight)
        self.max_score_var.set(self.node.max_score)
        self.pass_threshold_var.set(self.node.pass_threshold)
        self.tags_var.set(", ".join(self.node.tags))
        
        # Type-specific fields
        if isinstance(self.node, CompositeTestNode):
            self.aggregation_var.set(self.node.aggregation_strategy.value)
        elif isinstance(self.node, WebContentTestNode):
            self.url_var.set(self.node.url or "")
        elif isinstance(self.node, RegexTestNode):
            self.pattern_var.set(self.node.pattern.pattern)
            self.content_key_var.set(self.node.content_key)
            self.min_matches_var.set(self.node.min_matches)
            self.match_required_var.set(self.node.match_required)
        elif isinstance(self.node, HTMLValidationTestNode):
            self.required_tags_var.set(", ".join(self.node.required_tags))
            self.forbidden_tags_var.set(", ".join(self.node.forbidden_tags))
        elif isinstance(self.node, SequentialTestNode):
            self.stop_on_failure_var.set(self.node.stop_on_failure)
    
    def ok_clicked(self):
        """Handle OK button click."""
        try:
            # Create node based on type
            base_params = {
                "node_id": self.node.node_id if self.node else str(uuid.uuid4()),
                "name": self.name_var.get(),
                "description": self.description_var.get(),
                "weight": self.weight_var.get(),
                "max_score": self.max_score_var.get(),
                "pass_threshold": self.pass_threshold_var.get(),
                "tags": [tag.strip() for tag in self.tags_var.get().split(",") if tag.strip()]
            }
            
            if self.node_type == "CompositeTestNode":
                aggregation_strategy = AggregationStrategy(self.aggregation_var.get())
                self.result = CompositeTestNode(aggregation_strategy=aggregation_strategy, **base_params)
            elif self.node_type == "WebContentTestNode":
                self.result = WebContentTestNode(url=self.url_var.get(), **base_params)
            elif self.node_type == "RegexTestNode":
                self.result = RegexTestNode(
                    pattern=self.pattern_var.get(),
                    content_key=self.content_key_var.get(),
                    match_required=self.match_required_var.get(),
                    min_matches=self.min_matches_var.get(),
                    **base_params
                )
            elif self.node_type == "HTMLValidationTestNode":
                required_tags = [tag.strip() for tag in self.required_tags_var.get().split(",") if tag.strip()]
                forbidden_tags = [tag.strip() for tag in self.forbidden_tags_var.get().split(",") if tag.strip()]
                self.result = HTMLValidationTestNode(
                    required_tags=required_tags,
                    forbidden_tags=forbidden_tags,
                    **base_params
                )
            elif self.node_type == "SequentialTestNode":
                self.result = SequentialTestNode(
                    stop_on_failure=self.stop_on_failure_var.get(),
                    **base_params
                )
            else:  # AtomicTestNode
                self.result = AtomicTestNode(**base_params)
            
            self.dialog.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create node: {str(e)}")
    
    def cancel_clicked(self):
        """Handle Cancel button click."""
        self.result = None
        self.dialog.destroy()


class TestBuilderGUI:
    """Main GUI application for building test configurations."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Test Builder - Hierarchical Test Framework")
        self.root.geometry("1000x700")
        
        self.config_manager = TestConfigManager()
        self.current_test_plan: Optional[TestPlan] = None
        self.selected_node_id: Optional[str] = None
        
        self.create_widgets()
        self.create_menu()
        self.new_test_plan()
    
    def create_menu(self):
        """Create the application menu."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Test Plan", command=self.new_test_plan)
        file_menu.add_command(label="Open Test Plan...", command=self.open_test_plan)
        file_menu.add_command(label="Save Test Plan", command=self.save_test_plan)
        file_menu.add_command(label="Save As...", command=self.save_test_plan_as)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Add Node", command=self.add_node)
        edit_menu.add_command(label="Edit Node", command=self.edit_node)
        edit_menu.add_command(label="Delete Node", command=self.delete_node)
        edit_menu.add_separator()
        edit_menu.add_command(label="Validate Plan", command=self.validate_plan)
        
        # Test menu
        test_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Test", menu=test_menu)
        test_menu.add_command(label="Run Test Plan", command=self.run_test_plan)
        test_menu.add_command(label="Visualize Plan", command=self.visualize_plan)
    
    def create_widgets(self):
        """Create the main GUI widgets."""
        # Main paned window
        main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left panel for test plan tree
        left_frame = ttk.Frame(main_paned, width=400)
        main_paned.add(left_frame, weight=0)
        
        # Right panel for node details
        right_frame = ttk.Frame(main_paned)
        main_paned.add(right_frame, weight=1)
        
        self.create_left_panel(left_frame)
        self.create_right_panel(right_frame)
    
    def create_left_panel(self, parent):
        """Create the left panel with test plan tree."""
        # Test plan info
        info_frame = ttk.LabelFrame(parent, text="Test Plan", padding="5")
        info_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(info_frame, text="Name:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.plan_name_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=self.plan_name_var, width=30).grid(row=0, column=1, padx=5, pady=2)
        
        ttk.Label(info_frame, text="Description:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.plan_description_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=self.plan_description_var, width=30).grid(row=1, column=1, padx=5, pady=2)
        
        # Test tree
        tree_frame = ttk.LabelFrame(parent, text="Test Structure", padding="5")
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tree with scrollbar
        tree_container = ttk.Frame(tree_frame)
        tree_container.pack(fill=tk.BOTH, expand=True)
        
        self.tree = ttk.Treeview(tree_container, columns=("type", "score"), show="tree headings")
        self.tree.heading("#0", text="Test Name")
        self.tree.heading("type", text="Type")
        self.tree.heading("score", text="Max Score")
        self.tree.column("#0", width=200)
        self.tree.column("type", width=100)
        self.tree.column("score", width=80)
        
        tree_scrollbar = ttk.Scrollbar(tree_container, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind tree events
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)
        self.tree.bind("<Double-1>", self.on_tree_double_click)
        
        # Buttons
        button_frame = ttk.Frame(tree_frame)
        button_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(button_frame, text="Add Node", command=self.add_node).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Edit", command=self.edit_node).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Delete", command=self.delete_node).pack(side=tk.LEFT, padx=2)
    
    def create_right_panel(self, parent):
        """Create the right panel with node details."""
        # Node details
        details_frame = ttk.LabelFrame(parent, text="Node Details", padding="5")
        details_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Scrollable text widget
        text_container = ttk.Frame(details_frame)
        text_container.pack(fill=tk.BOTH, expand=True)
        
        self.details_text = tk.Text(text_container, wrap=tk.WORD, state=tk.DISABLED)
        details_scrollbar = ttk.Scrollbar(text_container, orient=tk.VERTICAL, command=self.details_text.yview)
        self.details_text.configure(yscrollcommand=details_scrollbar.set)
        
        self.details_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        details_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def new_test_plan(self):
        """Create a new test plan."""
        self.current_test_plan = TestPlan(
            name="New Test Plan",
            description="A new hierarchical test plan",
            version="1.0",
            author="Test Builder"
        )
        self.plan_name_var.set(self.current_test_plan.name)
        self.plan_description_var.set(self.current_test_plan.description)
        self.refresh_tree()

    def open_test_plan(self):
        """Open an existing test plan."""
        file_path = filedialog.askopenfilename(
            title="Open Test Plan",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

        if file_path:
            try:
                self.current_test_plan = TestConfigSerializer.load_from_file(file_path)
                self.plan_name_var.set(self.current_test_plan.name)
                self.plan_description_var.set(self.current_test_plan.description)
                self.refresh_tree()
                messagebox.showinfo("Success", "Test plan loaded successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load test plan: {str(e)}")

    def save_test_plan(self):
        """Save the current test plan."""
        if not self.current_test_plan:
            return

        # Update test plan properties
        self.current_test_plan.name = self.plan_name_var.get()
        self.current_test_plan.description = self.plan_description_var.get()

        try:
            saved_path = self.config_manager.save_configuration(self.current_test_plan)
            messagebox.showinfo("Success", f"Test plan saved to: {saved_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save test plan: {str(e)}")

    def save_test_plan_as(self):
        """Save the test plan with a new name."""
        if not self.current_test_plan:
            return

        file_path = filedialog.asksaveasfilename(
            title="Save Test Plan As",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

        if file_path:
            try:
                # Update test plan properties
                self.current_test_plan.name = self.plan_name_var.get()
                self.current_test_plan.description = self.plan_description_var.get()

                TestConfigSerializer.save_to_file(self.current_test_plan, file_path)
                messagebox.showinfo("Success", "Test plan saved successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save test plan: {str(e)}")

    def add_node(self):
        """Add a new test node."""
        if not self.current_test_plan:
            return

        # Show node type selection dialog
        node_types = [
            "AtomicTestNode",
            "CompositeTestNode",
            "WebContentTestNode",
            "RegexTestNode",
            "HTMLValidationTestNode",
            "SequentialTestNode"
        ]

        # Simple selection dialog
        selection_dialog = tk.Toplevel(self.root)
        selection_dialog.title("Select Node Type")
        selection_dialog.geometry("300x200")
        selection_dialog.transient(self.root)
        selection_dialog.grab_set()

        selected_type = tk.StringVar(value=node_types[0])

        ttk.Label(selection_dialog, text="Select node type:").pack(pady=10)

        for node_type in node_types:
            ttk.Radiobutton(selection_dialog, text=node_type, variable=selected_type,
                           value=node_type).pack(anchor=tk.W, padx=20)

        button_frame = ttk.Frame(selection_dialog)
        button_frame.pack(pady=10)

        def ok_clicked():
            selection_dialog.destroy()
            self.create_node(selected_type.get())

        def cancel_clicked():
            selection_dialog.destroy()

        ttk.Button(button_frame, text="OK", command=ok_clicked).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=cancel_clicked).pack(side=tk.LEFT, padx=5)

    def create_node(self, node_type: str):
        """Create a new node of the specified type."""
        editor = NodeEditorDialog(self.root, node_type=node_type)
        self.root.wait_window(editor.dialog)

        if editor.result:
            # Register the node
            self.current_test_plan.executor.register_test(editor.result)

            # If no parent is selected, make it a root node
            if not self.selected_node_id:
                self.current_test_plan.add_root_node(editor.result)
            else:
                # Add as child to selected composite node
                parent_node = self.current_test_plan.executor.test_registry.get(self.selected_node_id)
                if isinstance(parent_node, CompositeTestNode):
                    parent_node.add_child(editor.result)
                else:
                    messagebox.showwarning("Warning", "Can only add children to composite nodes")
                    return

            self.refresh_tree()

    def edit_node(self):
        """Edit the selected node."""
        if not self.selected_node_id or not self.current_test_plan:
            return

        node = self.current_test_plan.executor.test_registry.get(self.selected_node_id)
        if not node:
            return

        editor = NodeEditorDialog(self.root, node=node, node_type=node.__class__.__name__)
        self.root.wait_window(editor.dialog)

        if editor.result:
            # Update the node in the registry
            self.current_test_plan.executor.test_registry[self.selected_node_id] = editor.result
            self.refresh_tree()
            self.update_node_details(editor.result)

    def delete_node(self):
        """Delete the selected node."""
        if not self.selected_node_id or not self.current_test_plan:
            return

        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this node and all its children?"):
            # Remove from parent if it's a child
            for node_id, node in self.current_test_plan.executor.test_registry.items():
                if isinstance(node, CompositeTestNode):
                    for child in node.children[:]:  # Copy list to avoid modification during iteration
                        if child.node_id == self.selected_node_id:
                            node.remove_child(child)

            # Remove from root nodes if it's a root
            if self.selected_node_id in self.current_test_plan.root_nodes:
                self.current_test_plan.root_nodes.remove(self.selected_node_id)

            # Remove from registry
            self.current_test_plan.executor.unregister_test(self.selected_node_id)

            self.selected_node_id = None
            self.refresh_tree()
            self.update_details("")

    def validate_plan(self):
        """Validate the current test plan."""
        if not self.current_test_plan:
            return

        errors = self.current_test_plan.validate_plan()

        if errors:
            error_text = "Validation Errors:\n\n"
            for node_id, node_errors in errors.items():
                error_text += f"Node {node_id}:\n"
                for error in node_errors:
                    error_text += f"  - {error}\n"
                error_text += "\n"

            messagebox.showerror("Validation Errors", error_text)
        else:
            messagebox.showinfo("Validation", "Test plan is valid!")

    def run_test_plan(self):
        """Run the test plan with sample data."""
        if not self.current_test_plan:
            return

        # Create sample context
        sample_html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Sample Page</title>
            <style>body { font-family: Arial; }</style>
        </head>
        <body>
            <h1>Test Page</h1>
            <p>This is a test.</p>
        </body>
        </html>
        """

        context = {
            'html_content': sample_html,
            'url': 'http://example.com/test.html'
        }

        try:
            results = self.current_test_plan.execute_plan(context)

            # Show results in a new window
            self.show_test_results(results)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to run test plan: {str(e)}")

    def show_test_results(self, results):
        """Show test results in a new window."""
        results_window = tk.Toplevel(self.root)
        results_window.title("Test Results")
        results_window.geometry("600x400")

        text_widget = tk.Text(results_window, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(results_window, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)

        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Format results
        results_text = "Test Execution Results\n" + "=" * 50 + "\n\n"

        for result in results:
            results_text += self.format_test_result(result, 0)

        text_widget.insert(1.0, results_text)
        text_widget.config(state=tk.DISABLED)

    def format_test_result(self, result, indent=0):
        """Format a test result for display."""
        indent_str = "  " * indent
        status = "PASS" if result.passed else "FAIL"

        text = f"{indent_str}{result.test_name}: {status}\n"
        text += f"{indent_str}  Score: {result.score:.1f}/{result.max_score:.1f} ({result.percentage:.1f}%)\n"
        text += f"{indent_str}  Message: {result.message}\n"

        if result.child_results:
            text += f"{indent_str}  Child Results:\n"
            for child_result in result.child_results:
                text += self.format_test_result(child_result, indent + 2)

        text += "\n"
        return text

    def visualize_plan(self):
        """Launch the visualization GUI for the current test plan."""
        if not self.current_test_plan:
            messagebox.showwarning("Warning", "No test plan to visualize")
            return

        try:
            import test_visualization_gui

            # Create new window for visualization
            viz_window = tk.Toplevel(self.root)
            viz_app = test_visualization_gui.TestVisualizationGUI(viz_window)

            # Load the current test plan
            viz_app.current_test_plan = self.current_test_plan
            viz_app.config_label.config(text=f"Loaded: {self.current_test_plan.name}")
            viz_app.graph_canvas.load_test_plan(self.current_test_plan)

        except ImportError as e:
            messagebox.showerror("Error", f"Could not launch visualization: {e}")
        except Exception as e:
            messagebox.showerror("Error", f"Visualization error: {e}")

    def refresh_tree(self):
        """Refresh the test tree display."""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)

        if not self.current_test_plan:
            return

        # Add root nodes
        for root_id in self.current_test_plan.root_nodes:
            if root_id in self.current_test_plan.executor.test_registry:
                root_node = self.current_test_plan.executor.test_registry[root_id]
                self.add_tree_node("", root_node)

    def add_tree_node(self, parent_item, node):
        """Add a node to the tree."""
        node_type = node.__class__.__name__.replace("TestNode", "")

        item = self.tree.insert(parent_item, "end",
                               text=node.name,
                               values=(node_type, f"{node.max_score:.1f}"),
                               tags=(node.node_id,))

        # Add children if it's a composite node
        if isinstance(node, CompositeTestNode):
            for child in node.children:
                self.add_tree_node(item, child)

        return item

    def on_tree_select(self, event):
        """Handle tree selection events."""
        selection = self.tree.selection()
        if selection:
            item = selection[0]
            tags = self.tree.item(item, "tags")
            if tags:
                self.selected_node_id = tags[0]
                node = self.current_test_plan.executor.test_registry.get(self.selected_node_id)
                if node:
                    self.update_node_details(node)

    def on_tree_double_click(self, event):
        """Handle tree double-click events."""
        self.edit_node()

    def update_node_details(self, node):
        """Update the node details panel."""
        details = f"Node ID: {node.node_id}\n"
        details += f"Name: {node.name}\n"
        details += f"Type: {node.__class__.__name__}\n"
        details += f"Description: {node.description}\n"
        details += f"Weight: {node.weight}\n"
        details += f"Max Score: {node.max_score}\n"
        details += f"Pass Threshold: {node.pass_threshold}\n"
        details += f"Tags: {', '.join(node.tags)}\n"

        if isinstance(node, CompositeTestNode):
            details += f"Aggregation Strategy: {node.aggregation_strategy.value}\n"
            details += f"Children: {len(node.children)}\n"
        elif isinstance(node, WebContentTestNode):
            details += f"URL: {node.url or 'Not set'}\n"
        elif isinstance(node, RegexTestNode):
            details += f"Pattern: {node.pattern.pattern}\n"
            details += f"Content Key: {node.content_key}\n"
            details += f"Min Matches: {node.min_matches}\n"
            details += f"Match Required: {node.match_required}\n"
        elif isinstance(node, HTMLValidationTestNode):
            details += f"Required Tags: {', '.join(node.required_tags)}\n"
            details += f"Forbidden Tags: {', '.join(node.forbidden_tags)}\n"
        elif isinstance(node, SequentialTestNode):
            details += f"Stop on Failure: {node.stop_on_failure}\n"

        if node.dependencies:
            details += f"Dependencies: {', '.join(node.dependencies)}\n"

        self.update_details(details)

    def update_details(self, text):
        """Update the details text widget."""
        self.details_text.config(state=tk.NORMAL)
        self.details_text.delete(1.0, tk.END)
        self.details_text.insert(1.0, text)
        self.details_text.config(state=tk.DISABLED)


def main():
    """Main entry point for the test builder GUI."""
    root = tk.Tk()
    app = TestBuilderGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
