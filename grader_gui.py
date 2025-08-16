import tkinter as tk
from tkinter import filedialog, ttk, messagebox
import os
import webbrowser

class ToolTip:
    """Simple tooltip class for tkinter widgets"""
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip = None
        self.widget.bind("<Enter>", self.on_enter)
        self.widget.bind("<Leave>", self.on_leave)

    def on_enter(self, event=None):
        x, y, _, _ = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25

        self.tooltip = tk.Toplevel(self.widget)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")

        label = tk.Label(self.tooltip, text=self.text, background="lightyellow",
                        relief="solid", borderwidth=1, font=("Arial", 8))
        label.pack()

    def on_leave(self, event=None):
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None
from my_first_website_grader import grade_my_first_website
from utilities import grading_setup, grade_extracted_files, extract_url_from_html
from auto_canvas import putGradesIn
from dungeon_grader import grade_dungeon_map
from test_part_2_grader import grade_html_test_part_2
from my_first_webpage_grader import grade_my_first_webpage
from my_second_webpage_grader import grade_my_second_webpage
import threading

# Grading functions list
grading_functions = [
    ("my first webpage", grade_my_first_webpage),
    ("my second webpage", grade_my_second_webpage),
    ("my first website", grade_my_first_website),
    ("dungeon", grade_dungeon_map),
    ("html test", grade_html_test_part_2),
]

class GradingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Assignment Grader - WebDev1 Grading Tool")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)

        # Variables
        self.uploaded_file_path = tk.StringVar()
        self.results_path = tk.StringVar()
        self.selected_grading_function = tk.StringVar()
        self.canvas_url = tk.StringVar()
        self.username = tk.StringVar()  # New: Username variable
        self.password = tk.StringVar()  # New: Password variable
        self.student_urls = {}

        # Register Chrome explicitly
        self.chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        if os.path.exists(self.chrome_path):
            webbrowser.register('chrome', None, webbrowser.BackgroundBrowser(self.chrome_path))
        else:
            self.chrome_path = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
            if os.path.exists(self.chrome_path):
                webbrowser.register('chrome', None, webbrowser.BackgroundBrowser(self.chrome_path))

        # GUI Elements
        self.create_widgets()

    def create_widgets(self):
        # Frame for input fields
        input_frame = ttk.Frame(self.root, padding="10")
        input_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Zip file selection
        ttk.Label(input_frame, text="Zip File Path:").grid(row=0, column=0, padx=5, pady=5)
        zip_entry = ttk.Entry(input_frame, textvariable=self.uploaded_file_path, width=50)
        zip_entry.grid(row=0, column=1, padx=5, pady=5)
        ToolTip(zip_entry, "Select the ZIP file containing student submissions")
        browse_zip_btn = ttk.Button(input_frame, text="Browse", command=self.browse_zip)
        browse_zip_btn.grid(row=0, column=2, padx=5, pady=5)
        ToolTip(browse_zip_btn, "Browse for ZIP file")

        # Results folder selection
        ttk.Label(input_frame, text="Results Folder:").grid(row=1, column=0, padx=5, pady=5)
        results_entry = ttk.Entry(input_frame, textvariable=self.results_path, width=50)
        results_entry.grid(row=1, column=1, padx=5, pady=5)
        ToolTip(results_entry, "Folder where grading results will be saved")
        browse_results_btn = ttk.Button(input_frame, text="Browse", command=self.browse_results)
        browse_results_btn.grid(row=1, column=2, padx=5, pady=5)
        ToolTip(browse_results_btn, "Browse for results folder")

        # Grading function selection
        ttk.Label(input_frame, text="Grading Function:").grid(row=2, column=0, padx=5, pady=5)
        grading_options = [name for name, _ in grading_functions]
        self.grading_combo = ttk.Combobox(input_frame, textvariable=self.selected_grading_function, values=grading_options, state="readonly")
        self.grading_combo.grid(row=2, column=1, padx=5, pady=5)
        self.grading_combo.set(grading_options[0])
        ToolTip(self.grading_combo, "Select the assignment type to grade")

        # Canvas URL input
        ttk.Label(input_frame, text="Canvas SpeedGrader URL:").grid(row=3, column=0, padx=5, pady=5)
        ttk.Entry(input_frame, textvariable=self.canvas_url, width=50).grid(row=3, column=1, padx=5, pady=5)

        # Username input
        ttk.Label(input_frame, text="Canvas Username:").grid(row=4, column=0, padx=5, pady=5)
        ttk.Entry(input_frame, textvariable=self.username, width=50).grid(row=4, column=1, padx=5, pady=5)

        # Password input (masked)
        ttk.Label(input_frame, text="Canvas Password:").grid(row=5, column=0, padx=5, pady=5)
        ttk.Entry(input_frame, textvariable=self.password, width=50, show="*").grid(row=5, column=1, padx=5, pady=5)

        # Run grading button
        self.run_grading_button = ttk.Button(input_frame, text="Run Grading", command=self.start_grading)
        self.run_grading_button.grid(row=6, column=1, pady=10)

        # Progress bar and status label
        self.progress = ttk.Progressbar(input_frame, mode='determinate', length=300)
        self.progress.grid(row=7, column=1, pady=5)
        self.progress.grid_remove()

        self.status_label = ttk.Label(input_frame, text="Ready to grade assignments")
        self.status_label.grid(row=8, column=1, pady=5)

        # Results frame
        results_frame = ttk.Frame(self.root, padding="10")
        results_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Treeview for results
        self.tree = ttk.Treeview(results_frame, columns=("Student", "Score", "Feedback"), show="headings", height=15)
        self.tree.heading("Student", text="Student Name")
        self.tree.heading("Score", text="Score")
        self.tree.heading("Feedback", text="Feedback")
        self.tree.column("Student", width=150)
        self.tree.column("Score", width=50)
        self.tree.column("Feedback", width=500)
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Scrollbar for Treeview
        scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Context menu for right-click
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="View URL in Chrome", command=self.view_url_in_chrome)
        self.tree.bind("<Button-3>", self.show_context_menu)

        # Buttons frame
        buttons_frame = ttk.Frame(results_frame)
        buttons_frame.grid(row=1, column=0, pady=10, sticky="ew")

        # Submit to Canvas button
        submit_btn = ttk.Button(buttons_frame, text="Submit to Canvas", command=self.submit_to_canvas)
        submit_btn.grid(row=0, column=0, padx=5)
        ToolTip(submit_btn, "Submit grades to Canvas SpeedGrader")

        # Preview ZIP contents button
        preview_btn = ttk.Button(buttons_frame, text="Preview ZIP", command=self.preview_zip_contents)
        preview_btn.grid(row=0, column=1, padx=5)
        ToolTip(preview_btn, "Preview contents of selected ZIP file")

        # Make the window resizable
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)
        input_frame.columnconfigure(1, weight=1)
        results_frame.columnconfigure(0, weight=1)

    def browse_zip(self):
        file_path = filedialog.askopenfilename(filetypes=[("Zip files", "*.zip")])
        if file_path:
            self.uploaded_file_path.set(file_path)

    def browse_results(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.results_path.set(folder_path)

    def preview_zip_contents(self):
        """Preview the contents of the selected ZIP file"""
        zip_path = self.uploaded_file_path.get().strip()
        if not zip_path:
            messagebox.showwarning("Warning", "Please select a ZIP file first.")
            return

        if not os.path.exists(zip_path):
            messagebox.showerror("Error", "Selected ZIP file does not exist.")
            return

        try:
            import zipfile
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                file_list = zip_ref.namelist()

            # Create preview window
            preview_window = tk.Toplevel(self.root)
            preview_window.title("ZIP File Contents Preview")
            preview_window.geometry("600x400")

            # Add scrollable text widget
            text_frame = ttk.Frame(preview_window)
            text_frame.pack(fill="both", expand=True, padx=10, pady=10)

            text_widget = tk.Text(text_frame, wrap="none")
            scrollbar_v = ttk.Scrollbar(text_frame, orient="vertical", command=text_widget.yview)
            scrollbar_h = ttk.Scrollbar(text_frame, orient="horizontal", command=text_widget.xview)

            text_widget.configure(yscrollcommand=scrollbar_v.set, xscrollcommand=scrollbar_h.set)

            text_widget.pack(side="left", fill="both", expand=True)
            scrollbar_v.pack(side="right", fill="y")
            scrollbar_h.pack(side="bottom", fill="x")

            # Display file contents
            content = f"ZIP File: {os.path.basename(zip_path)}\n"
            content += f"Total Files: {len(file_list)}\n\n"
            content += "Files in archive:\n"
            content += "-" * 50 + "\n"

            for file_name in sorted(file_list):
                content += f"{file_name}\n"

            text_widget.insert("1.0", content)
            text_widget.config(state="disabled")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to read ZIP file: {str(e)}")

    def start_grading(self):
        uploaded_file = self.uploaded_file_path.get().strip()
        results_folder = self.results_path.get().strip()
        grading_func_name = self.selected_grading_function.get()

        # Validate inputs
        if not uploaded_file or not results_folder:
            messagebox.showerror("Error", "Please select both a zip file and a results folder.")
            return

        if not os.path.exists(uploaded_file):
            messagebox.showerror("Error", "The selected zip file does not exist.")
            return

        if not uploaded_file.lower().endswith('.zip'):
            messagebox.showerror("Error", "Please select a valid ZIP file.")
            return

        if not grading_func_name:
            messagebox.showerror("Error", "Please select a grading function.")
            return

        # Check if results folder is writable
        try:
            os.makedirs(results_folder, exist_ok=True)
            test_file = os.path.join(results_folder, "test_write.tmp")
            with open(test_file, 'w') as f:
                f.write("test")
            os.remove(test_file)
        except Exception as e:
            messagebox.showerror("Error", f"Cannot write to results folder: {str(e)}")
            return

        self.progress.grid()
        self.progress['value'] = 0
        self.status_label.config(text="Starting grading process...")
        self.run_grading_button.config(state='disabled')
        threading.Thread(target=self.run_grading, args=(uploaded_file, results_folder, grading_func_name), daemon=True).start()

    def run_grading(self, uploaded_file, results_folder, grading_func_name):
        try:
            self.root.after(0, lambda: self.update_status("Clearing previous results..."))
            self.tree.delete(*self.tree.get_children())

            self.root.after(0, lambda: self.update_status("Extracting files from ZIP archive..."))
            self.root.after(0, lambda: self.update_progress(10))
            extracted_files = grading_setup(uploaded_file, results_folder)

            self.root.after(0, lambda: self.update_status("Finding grading function..."))
            self.root.after(0, lambda: self.update_progress(20))
            grading_function = next(func for name, func in grading_functions if name == grading_func_name)

            self.root.after(0, lambda: self.update_status("Starting grading process..."))
            self.root.after(0, lambda: self.update_progress(30))
            grading_tuples = self.grade_extracted_files_with_urls(grading_function, results_folder, extracted_files, grading_func_name)

            self.root.after(0, lambda: self.update_status("Displaying results..."))
            self.root.after(0, lambda: self.update_progress(90))
            self.root.after(0, lambda: self.display_results(grading_tuples))
        except Exception as e:
            self.root.after(0, lambda: self.update_status("Error occurred during grading"))
            self.root.after(0, lambda: messagebox.showerror("Error", f"An error occurred during grading: {str(e)}"))
        finally:
            self.root.after(0, self.stop_progress)

    def grade_extracted_files_with_urls(self, grading_function, results_path, extracted_files, assignment_name):
        grading_tuples = []
        pulled_path = os.path.join(results_path, "pulled_html")

        if not extracted_files:
            raise ValueError("No files found in the uploaded ZIP archive.")

        total_files = len([f for f in extracted_files if not os.path.isdir(os.path.join(pulled_path, f))])
        processed_files = 0

        for file_name in extracted_files:
            file_path = os.path.join(pulled_path, file_name)
            if os.path.isdir(file_path):
                continue

            try:
                # Extract student name with better error handling
                name_parts = file_name.split('_')
                if len(name_parts) < 1:
                    student_name = file_name.split('.')[0]  # Fallback to filename without extension
                else:
                    student_name = name_parts[0]

                # Update progress
                processed_files += 1
                progress_value = 30 + (processed_files / total_files) * 50  # Progress from 30% to 80%
                self.root.after(0, lambda pv=progress_value: self.update_progress(pv))
                self.root.after(0, lambda sn=student_name, pf=processed_files, tf=total_files:
                               self.update_status(f"Grading {sn} ({pf}/{tf})..."))

                url = extract_url_from_html(file_path)
                if not url or "localhost" in url or "127.0.0.1" in url:
                    feedback = "Invalid or local URL submitted."
                    score = 1
                else:
                    try:
                        score, feedback = grading_function(url, student_name, assignment_name)
                        if isinstance(feedback, list):
                            feedback = "; ".join(feedback) if feedback else "Good job!"
                        elif not feedback:
                            feedback = "Good job!"
                        self.student_urls[student_name] = url
                    except Exception as grading_error:
                        score = 1
                        feedback = f"Error during grading: {str(grading_error)}"

                grading_tuples.append((student_name, score, feedback))
            except Exception as e:
                # Use filename as fallback for student name
                fallback_name = file_name.split('.')[0] if '.' in file_name else file_name
                grading_tuples.append((fallback_name, 1, f"Error processing file: {str(e)}"))
                processed_files += 1

        return grading_tuples

    def display_results(self, grading_tuples):
        for student_name, score, feedback in grading_tuples:
            self.tree.insert("", "end", values=(student_name, score, feedback))
        self.grading_tuples = grading_tuples
        messagebox.showinfo("Success", "Grading completed successfully. Results are displayed below.")

    def update_status(self, message):
        """Update the status label with a new message"""
        self.status_label.config(text=message)

    def update_progress(self, value):
        """Update the progress bar value"""
        self.progress['value'] = value

    def stop_progress(self):
        self.progress['value'] = 100
        self.progress.grid_remove()
        self.status_label.config(text="Ready to grade assignments")
        self.run_grading_button.config(state='normal')

    def submit_to_canvas(self):
        if not hasattr(self, 'grading_tuples') or not self.grading_tuples:
            messagebox.showerror("Error", "No grading results available to submit. Please run grading first.")
            return

        canvas_url = self.canvas_url.get()
        username = self.username.get()
        password = self.password.get()

        if not canvas_url:
            messagebox.showerror("Error", "Please enter a Canvas SpeedGrader URL.")
            return

        try:
            # Pass username and password to putGradesIn if provided
            putGradesIn(self.grading_tuples, canvas_url, username, password)
            messagebox.showinfo("Success", "Grades submitted to Canvas successfully.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to submit grades to Canvas: {str(e)}")

    def show_context_menu(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)

    def view_url_in_chrome(self):
        selected_items = self.tree.selection()
        if selected_items:
            # Get the first selected item
            selected_item = selected_items[0]
            item_values = self.tree.item(selected_item, "values")
            if not item_values:
                return
            student_name = item_values[0]
            url = self.student_urls.get(student_name)
            if url:
                try:
                    # Try to use Chrome if available
                    try:
                        webbrowser.get('chrome').open(url)
                    except webbrowser.Error:
                        # Fallback to default browser
                        webbrowser.open(url)
                        messagebox.showwarning("Browser Issue", "Chrome not found. Opening in default browser.")
                except webbrowser.Error:
                    messagebox.showerror("Error", "Could not open Chrome. Ensure it’s installed or check the path.")
            else:
                messagebox.showinfo("No URL", f"No valid URL found for {student_name}.")



def main():
    root = tk.Tk()
    app = GradingApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()