"""
Hierarchical GUI Integration

This module provides integration between the hierarchical test framework
and the existing grader_gui.py, allowing users to select between legacy
and hierarchical test modes.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, List, Any, Optional

from hierarchical_test_framework import TestPlan, TestResult
from legacy_grader_migration import LegacyGraderRegistry
from test_config_serialization import TestConfigManager


class HierarchicalTestExecutor:
    """Executor for hierarchical tests that integrates with the existing GUI."""
    
    def __init__(self):
        self.legacy_registry = LegacyGraderRegistry()
        self.config_manager = TestConfigManager()
        self.available_plans: Dict[str, TestPlan] = {}
        self.load_available_plans()
    
    def load_available_plans(self):
        """Load all available test plans (legacy migrations + saved configs)."""
        # Load legacy migrations
        for grader_name in self.legacy_registry.get_available_migrations():
            try:
                plan = self.legacy_registry.migrate_grader(grader_name)
                self.available_plans[f"Legacy: {grader_name}"] = plan
            except Exception as e:
                print(f"Failed to load legacy grader {grader_name}: {e}")
        
        # Load saved configurations
        try:
            configs = self.config_manager.list_configurations()
            for config in configs:
                try:
                    plan = self.config_manager.load_configuration(config['file_path'].split('/')[-1])
                    self.available_plans[f"Custom: {plan.name}"] = plan
                except Exception as e:
                    print(f"Failed to load config {config['name']}: {e}")
        except Exception as e:
            print(f"Failed to load configurations: {e}")
    
    def get_available_plan_names(self) -> List[str]:
        """Get list of available test plan names."""
        return list(self.available_plans.keys())
    
    def execute_hierarchical_test(self, plan_name: str, context: Dict[str, Any]) -> List[TestResult]:
        """Execute a hierarchical test plan."""
        if plan_name not in self.available_plans:
            raise ValueError(f"Test plan not found: {plan_name}")
        
        plan = self.available_plans[plan_name]
        return plan.execute_plan(context)
    
    def get_plan_details(self, plan_name: str) -> Dict[str, Any]:
        """Get details about a test plan."""
        if plan_name not in self.available_plans:
            return {}
        
        plan = self.available_plans[plan_name]
        return {
            'name': plan.name,
            'description': plan.description,
            'version': plan.version,
            'author': plan.author,
            'root_nodes': len(plan.root_nodes),
            'total_nodes': len(plan.executor.test_registry)
        }


class HierarchicalResultsDialog:
    """Dialog for displaying hierarchical test results."""
    
    def __init__(self, parent, results: List[TestResult]):
        self.parent = parent
        self.results = results
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Hierarchical Test Results")
        self.dialog.geometry("800x600")
        self.dialog.transient(parent)
        
        self.create_widgets()
        self.populate_results()
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
    
    def create_widgets(self):
        """Create the dialog widgets."""
        main_frame = ttk.Frame(self.dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Results tree
        tree_frame = ttk.LabelFrame(main_frame, text="Test Results", padding="5")
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create treeview with columns
        columns = ("status", "score", "max_score", "percentage")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="tree headings")
        
        # Configure columns
        self.tree.heading("#0", text="Test Name")
        self.tree.heading("status", text="Status")
        self.tree.heading("score", text="Score")
        self.tree.heading("max_score", text="Max Score")
        self.tree.heading("percentage", text="Percentage")
        
        self.tree.column("#0", width=300)
        self.tree.column("status", width=80)
        self.tree.column("score", width=80)
        self.tree.column("max_score", width=80)
        self.tree.column("percentage", width=100)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack tree and scrollbars
        self.tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Details panel
        details_frame = ttk.LabelFrame(main_frame, text="Test Details", padding="5")
        details_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.details_text = tk.Text(details_frame, height=8, wrap=tk.WORD, state=tk.DISABLED)
        details_scrollbar = ttk.Scrollbar(details_frame, orient=tk.VERTICAL, command=self.details_text.yview)
        self.details_text.configure(yscrollcommand=details_scrollbar.set)
        
        self.details_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        details_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind tree selection
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)
        
        # Close button
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="Close", command=self.dialog.destroy).pack(side=tk.RIGHT)
    
    def populate_results(self):
        """Populate the results tree."""
        for result in self.results:
            self.add_result_to_tree("", result)
    
    def add_result_to_tree(self, parent_item: str, result: TestResult):
        """Add a test result to the tree."""
        status = "PASS" if result.passed else "FAIL"
        
        # Determine status color
        status_tag = "pass" if result.passed else "fail"
        
        item = self.tree.insert(parent_item, "end",
                               text=result.test_name,
                               values=(status, f"{result.score:.1f}", f"{result.max_score:.1f}", f"{result.percentage:.1f}%"),
                               tags=(status_tag, result.test_id))
        
        # Configure tags for coloring
        self.tree.tag_configure("pass", foreground="green")
        self.tree.tag_configure("fail", foreground="red")
        
        # Add child results
        for child_result in result.child_results:
            self.add_result_to_tree(item, child_result)
        
        # Expand the item if it has children
        if result.child_results:
            self.tree.item(item, open=True)
    
    def on_tree_select(self, event):
        """Handle tree selection to show details."""
        selection = self.tree.selection()
        if not selection:
            return
        
        item = selection[0]
        tags = self.tree.item(item, "tags")
        
        # Find the corresponding result
        if len(tags) >= 2:
            test_id = tags[1]
            result = self.find_result_by_id(test_id)
            if result:
                self.show_result_details(result)
    
    def find_result_by_id(self, test_id: str) -> Optional[TestResult]:
        """Find a result by test ID."""
        def search_result(result: TestResult) -> Optional[TestResult]:
            if result.test_id == test_id:
                return result
            for child in result.child_results:
                found = search_result(child)
                if found:
                    return found
            return None
        
        for result in self.results:
            found = search_result(result)
            if found:
                return found
        return None
    
    def show_result_details(self, result: TestResult):
        """Show detailed information about a test result."""
        details = f"Test: {result.test_name}\n"
        details += f"ID: {result.test_id}\n"
        details += f"Status: {'PASS' if result.passed else 'FAIL'}\n"
        details += f"Score: {result.score:.1f}/{result.max_score:.1f} ({result.percentage:.1f}%)\n"
        details += f"Message: {result.message}\n"
        details += f"Execution Time: {result.execution_time:.3f}s\n"
        details += f"Timestamp: {result.timestamp}\n"
        
        if result.details:
            details += "\nAdditional Details:\n"
            for key, value in result.details.items():
                details += f"  {key}: {value}\n"
        
        # Update details text
        self.details_text.config(state=tk.NORMAL)
        self.details_text.delete(1.0, tk.END)
        self.details_text.insert(1.0, details)
        self.details_text.config(state=tk.DISABLED)


def add_hierarchical_support_to_gui(grader_gui_instance):
    """Add hierarchical testing support to an existing GraderGUI instance."""
    
    # Store reference to the original GUI
    gui = grader_gui_instance
    
    # Create hierarchical executor
    gui.hierarchical_executor = HierarchicalTestExecutor()
    
    # Add hierarchical test mode selection
    hierarchical_frame = ttk.LabelFrame(gui.root.children['!frame'], text="Test Mode", padding="5")
    hierarchical_frame.grid(row=9, column=1, pady=10, sticky="ew")
    
    # Test mode selection
    gui.test_mode = tk.StringVar(value="legacy")
    
    ttk.Radiobutton(hierarchical_frame, text="Legacy Tests", 
                   variable=gui.test_mode, value="legacy").pack(anchor=tk.W)
    ttk.Radiobutton(hierarchical_frame, text="Hierarchical Tests", 
                   variable=gui.test_mode, value="hierarchical").pack(anchor=tk.W)
    
    # Hierarchical test plan selection
    gui.hierarchical_plan_var = tk.StringVar()
    plan_combo = ttk.Combobox(hierarchical_frame, textvariable=gui.hierarchical_plan_var,
                             values=gui.hierarchical_executor.get_available_plan_names(),
                             state="readonly")
    plan_combo.pack(fill=tk.X, pady=5)
    
    # Bind mode change to update plan selection
    def on_mode_change(*args):
        if gui.test_mode.get() == "hierarchical":
            plan_combo.config(state="readonly")
        else:
            plan_combo.config(state="disabled")
    
    gui.test_mode.trace("w", on_mode_change)
    on_mode_change()  # Initialize state
    
    # Store original grading method
    gui.original_grade_extracted_files_with_urls = gui.grade_extracted_files_with_urls
    
    # Override grading method to support hierarchical tests
    def enhanced_grade_extracted_files_with_urls(grading_function, results_path, extracted_files, assignment_name):
        if gui.test_mode.get() == "hierarchical":
            return gui.execute_hierarchical_grading(results_path, extracted_files, assignment_name)
        else:
            return gui.original_grade_extracted_files_with_urls(grading_function, results_path, extracted_files, assignment_name)
    
    gui.grade_extracted_files_with_urls = enhanced_grade_extracted_files_with_urls
    
    # Add hierarchical grading method
    def execute_hierarchical_grading(results_path, extracted_files, assignment_name):
        plan_name = gui.hierarchical_plan_var.get()
        if not plan_name:
            raise ValueError("No hierarchical test plan selected")
        
        grading_tuples = []
        pulled_path = os.path.join(results_path, "pulled_html")
        
        for file_name in extracted_files:
            file_path = os.path.join(pulled_path, file_name)
            if os.path.isdir(file_path):
                continue
            
            try:
                # Extract student name
                name_parts = file_name.split('_')
                student_name = name_parts[0] if name_parts else file_name.split('.')[0]
                
                # Get URL from HTML file
                from utilities import extract_url_from_html
                url = extract_url_from_html(file_path)
                
                if not url or "localhost" in url or "127.0.0.1" in url:
                    grading_tuples.append((student_name, 1, "Invalid or local URL submitted."))
                    continue
                
                # Create context for hierarchical test
                context = {
                    'url': url,
                    'student_name': student_name,
                    'assignment_name': assignment_name,
                    'file_path': file_path
                }
                
                # Execute hierarchical test
                results = gui.hierarchical_executor.execute_hierarchical_test(plan_name, context)
                
                # Aggregate results for compatibility with existing GUI
                if results:
                    main_result = results[0]  # Use first result as main
                    score = main_result.score
                    feedback = main_result.message
                    
                    # Store URL for viewing
                    gui.student_urls[student_name] = url
                    
                    grading_tuples.append((student_name, score, feedback))
                    
                    # Store detailed results for later viewing
                    if not hasattr(gui, 'detailed_results'):
                        gui.detailed_results = {}
                    gui.detailed_results[student_name] = results
                else:
                    grading_tuples.append((student_name, 0, "No test results returned"))
                
            except Exception as e:
                grading_tuples.append((student_name, 1, f"Error during hierarchical testing: {str(e)}"))
        
        return grading_tuples
    
    gui.execute_hierarchical_grading = execute_hierarchical_grading
    
    # Add method to show detailed hierarchical results
    def show_detailed_results():
        if not hasattr(gui, 'detailed_results') or not gui.detailed_results:
            messagebox.showinfo("No Results", "No detailed hierarchical results available")
            return
        
        # Get selected student
        selected_items = gui.tree.selection()
        if not selected_items:
            messagebox.showinfo("No Selection", "Please select a student to view detailed results")
            return
        
        selected_item = selected_items[0]
        item_values = gui.tree.item(selected_item, "values")
        if not item_values:
            return
        
        student_name = item_values[0]
        if student_name in gui.detailed_results:
            HierarchicalResultsDialog(gui.root, gui.detailed_results[student_name])
        else:
            messagebox.showinfo("No Results", f"No detailed results available for {student_name}")
    
    gui.show_detailed_results = show_detailed_results
    
    # Add button to show detailed results
    detailed_results_btn = ttk.Button(gui.root.children['!frame2'].children['!frame'], 
                                     text="Detailed Results", command=gui.show_detailed_results)
    detailed_results_btn.grid(row=0, column=2, padx=5)
    
    return gui


# Example usage function
def create_enhanced_grader_gui():
    """Create an enhanced grader GUI with hierarchical support."""
    import tkinter as tk
    from grader_gui import GraderGUI
    
    root = tk.Tk()
    gui = GraderGUI(root)
    
    # Add hierarchical support
    enhanced_gui = add_hierarchical_support_to_gui(gui)
    
    return enhanced_gui, root


if __name__ == "__main__":
    # Demonstrate the integration
    try:
        gui, root = create_enhanced_grader_gui()
        print("Enhanced GUI created with hierarchical support!")
        root.mainloop()
    except ImportError as e:
        print(f"Could not create enhanced GUI: {e}")
        print("Make sure grader_gui.py is available in the current directory")
