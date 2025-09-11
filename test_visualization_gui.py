"""
Test Visualization GUI

This module provides a graphical interface for visualizing hierarchical test structures
as interactive graph views using tkinter and custom drawing.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import math
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from bs4 import BeautifulSoup

from hierarchical_test_framework import TestPlan, TestNode, CompositeTestNode, AtomicTestNode, TestResult, AggregationStrategy
from test_config_serialization import TestConfigManager, TestConfigSerializer
from test_node_types import (
    WebContentTestNode, RegexTestNode, HTMLValidationTestNode,
    ConditionalTestNode, SequentialTestNode
)
from atomic_test_components import (
    URLFetchTestNode, DOCTYPETestNode, SingleTagExistsTestNode, ElementCountTestNode,
    AttributeExistsTestNode, AttributeValueTestNode, AttributePatternTestNode,
    WordCountTestNode, CharacterCountTestNode, TableRowCountTestNode,
    TableColumnCountTestNode, TableHeaderTestNode, LinkTypeTestNode,
    LinkTargetTestNode, InlineStyleTestNode, InternalStyleTestNode
)


class ComponentLibrary:
    """Manages loading and providing test component definitions."""

    def __init__(self, library_file: str = "component_library.json"):
        self.library_file = library_file
        self.atomic_components = []
        self.composite_templates = []
        self.load_library()

    def load_library(self):
        """Load component definitions from JSON file."""
        try:
            library_path = Path(self.library_file)
            if library_path.exists():
                with open(library_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.atomic_components = data.get('atomic_components', [])
                    self.composite_templates = data.get('composite_templates', [])
            else:
                print(f"Warning: Component library file {self.library_file} not found. Using empty library.")
        except Exception as e:
            print(f"Error loading component library: {e}")
            self.atomic_components = []
            self.composite_templates = []

    def get_component_class(self, component_name: str):
        """Get the actual class for a component name."""
        class_map = {
            'WebContentTestNode': WebContentTestNode,
            'RegexTestNode': RegexTestNode,
            'HTMLValidationTestNode': HTMLValidationTestNode,
            'ConditionalTestNode': ConditionalTestNode,
            'SequentialTestNode': SequentialTestNode,
            'URLFetchTestNode': URLFetchTestNode,
            'DOCTYPETestNode': DOCTYPETestNode,
            'SingleTagExistsTestNode': SingleTagExistsTestNode,
            'ElementCountTestNode': ElementCountTestNode,
            'AttributeExistsTestNode': AttributeExistsTestNode,
            'AttributeValueTestNode': AttributeValueTestNode,
            'AttributePatternTestNode': AttributePatternTestNode,
            'WordCountTestNode': WordCountTestNode,
            'CharacterCountTestNode': CharacterCountTestNode,
            'TableRowCountTestNode': TableRowCountTestNode,
            'TableColumnCountTestNode': TableColumnCountTestNode,
            'TableHeaderTestNode': TableHeaderTestNode,
            'LinkTypeTestNode': LinkTypeTestNode,
            'LinkTargetTestNode': LinkTargetTestNode,
            'InlineStyleTestNode': InlineStyleTestNode,
            'InternalStyleTestNode': InternalStyleTestNode,
        }
        return class_map.get(component_name)

    def get_component_default_properties(self, component_name: str):
        """Get the default properties for a component."""
        # Check atomic components first
        for component in self.atomic_components:
            if component['name'] == component_name:
                return component.get('default_properties', {})

        # Check composite templates
        for template in self.composite_templates:
            if template['name'] == component_name:
                return template.get('default_properties', {})

        return {}


class NodePropertiesDialog:
    """Dialog for editing node properties."""

    def __init__(self, parent, node):
        self.result = None
        self.node = node


        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"Edit {node.__class__.__name__}")
        self.dialog.geometry("400x300")
        self.dialog.transient(parent)
        self.dialog.grab_set()

        self.create_widgets()
        self.load_node_data()

        # Center dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")

        # Wait for dialog to close
        self.dialog.wait_window()

    def create_widgets(self):
        """Create dialog widgets."""
        main_frame = ttk.Frame(self.dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Use a simple frame instead of scrollable for now to debug
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)

        self.property_vars = {}
        current_row = 0

        # Name field
        ttk.Label(content_frame, text="Name:").grid(row=current_row, column=0, sticky="w", pady=2, padx=(0, 10))
        self.name_var = tk.StringVar()
        ttk.Entry(content_frame, textvariable=self.name_var, width=40).grid(row=current_row, column=1, pady=2)
        current_row += 1

        # Description field
        ttk.Label(content_frame, text="Description:").grid(row=current_row, column=0, sticky="nw", pady=2, padx=(0, 10))
        self.description_text = tk.Text(content_frame, width=40, height=3)
        self.description_text.grid(row=current_row, column=1, pady=2)
        current_row += 1

        # Max score field (for atomic nodes only)
        if isinstance(self.node, AtomicTestNode):
            ttk.Label(content_frame, text="Max Score:").grid(row=current_row, column=0, sticky="w", pady=2, padx=(0, 10))
            self.max_score_var = tk.DoubleVar()
            ttk.Entry(content_frame, textvariable=self.max_score_var, width=20).grid(row=current_row, column=1, sticky="w", pady=2)
            current_row += 1

        # Add configurable properties based on node type
        current_row = self.create_configurable_properties(content_frame, current_row)

        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(side=tk.BOTTOM, pady=10)

        ttk.Button(button_frame, text="OK", command=self.ok_clicked).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=self.cancel_clicked).pack(side=tk.LEFT, padx=5)

    def create_configurable_properties(self, parent_frame, start_row):
        """Create configurable property fields based on node type."""
        current_row = start_row

        # Get configurable properties for this node type
        node_class_name = self.node.__class__.__name__
        configurable_props = self.get_configurable_properties(node_class_name)


        if configurable_props:
            # Add separator
            ttk.Separator(parent_frame, orient='horizontal').grid(row=current_row, column=0, columnspan=2, sticky="ew", pady=10)
            current_row += 1

            # Add section label
            ttk.Label(parent_frame, text="Configurable Properties:", font=('TkDefaultFont', 9, 'bold')).grid(row=current_row, column=0, columnspan=2, sticky="w", pady=2)
            current_row += 1

            for prop_name, prop_config in configurable_props.items():

                self.create_property_field(parent_frame, current_row, prop_name, prop_config)
                current_row += 1

        return current_row

    def get_configurable_properties(self, node_class_name):
        """Get configurable properties for a specific node type."""
        property_configs = {
            'SingleTagExistsTestNode': {
                'tag_name': {
                    'type': 'string',
                    'label': 'Tag Name',
                    'default': 'html',
                    'help': 'HTML tag to validate (e.g., html, head, body, h1, img, table)'
                }
            },
            'ElementCountTestNode': {
                'tag_name': {
                    'type': 'string',
                    'label': 'Tag Name',
                    'default': 'h1',
                    'help': 'HTML tag to count'
                },
                'count_type': {
                    'type': 'choice',
                    'label': 'Count Type',
                    'choices': ['minimum', 'maximum'],
                    'default': 'minimum',
                    'help': 'Whether to check minimum or maximum count'
                },
                'count_value': {
                    'type': 'integer',
                    'label': 'Count Value',
                    'default': 1,
                    'help': 'The count threshold to validate'
                }
            },
            'AttributeExistsTestNode': {
                'tag_name': {
                    'type': 'string',
                    'label': 'Tag Name',
                    'default': 'img',
                    'help': 'HTML tag to check for attribute'
                },
                'attribute_name': {
                    'type': 'string',
                    'label': 'Attribute Name',
                    'default': 'alt',
                    'help': 'Attribute name to validate (e.g., alt, src, href)'
                }
            },
            'AttributeValueTestNode': {
                'tag_name': {
                    'type': 'string',
                    'label': 'Tag Name',
                    'default': 'a',
                    'help': 'HTML tag to check'
                },
                'attribute_name': {
                    'type': 'string',
                    'label': 'Attribute Name',
                    'default': 'target',
                    'help': 'Attribute name to check'
                },
                'expected_value': {
                    'type': 'string',
                    'label': 'Expected Value',
                    'default': '_blank',
                    'help': 'Expected attribute value'
                }
            },
            'AttributePatternTestNode': {
                'tag_name': {
                    'type': 'string',
                    'label': 'Tag Name',
                    'default': 'img',
                    'help': 'HTML tag to check'
                },
                'attribute_name': {
                    'type': 'string',
                    'label': 'Attribute Name',
                    'default': 'src',
                    'help': 'Attribute name to check'
                },
                'pattern': {
                    'type': 'string',
                    'label': 'Regex Pattern',
                    'default': '.*\\.(jpg|png|gif)$',
                    'help': 'Regular expression pattern to match'
                }
            },
            'WordCountTestNode': {
                'tag_name': {
                    'type': 'string',
                    'label': 'Tag Name',
                    'default': 'p',
                    'help': 'HTML tag to check word count'
                },
                'min_words': {
                    'type': 'integer',
                    'label': 'Minimum Words',
                    'default': 5,
                    'help': 'Minimum number of words required'
                }
            },
            'CharacterCountTestNode': {
                'tag_name': {
                    'type': 'string',
                    'label': 'Tag Name',
                    'default': 'p',
                    'help': 'HTML tag to check character count'
                },
                'min_chars': {
                    'type': 'integer',
                    'label': 'Minimum Characters',
                    'default': 25,
                    'help': 'Minimum number of characters required'
                }
            },
            'LinkTypeTestNode': {
                'link_type': {
                    'type': 'choice',
                    'label': 'Link Type',
                    'choices': ['internal', 'external'],
                    'default': 'external',
                    'help': 'Type of links to validate'
                },
                'min_count': {
                    'type': 'integer',
                    'label': 'Minimum Count',
                    'default': 1,
                    'help': 'Minimum number of links required'
                }
            },
            'LinkTargetTestNode': {
                'target_value': {
                    'type': 'string',
                    'label': 'Target Value',
                    'default': '_blank',
                    'help': 'Expected target attribute value'
                },
                'min_count': {
                    'type': 'integer',
                    'label': 'Minimum Count',
                    'default': 1,
                    'help': 'Minimum number of links with target'
                }
            },
            'TableRowCountTestNode': {
                'min_rows': {
                    'type': 'integer',
                    'label': 'Minimum Rows',
                    'default': 2,
                    'help': 'Minimum number of table rows required'
                },
                'table_index': {
                    'type': 'integer',
                    'label': 'Table Index',
                    'default': 0,
                    'help': 'Index of table to check (0 for first table)'
                }
            },
            'TableColumnCountTestNode': {
                'min_cols': {
                    'type': 'integer',
                    'label': 'Minimum Columns',
                    'default': 2,
                    'help': 'Minimum number of table columns required'
                },
                'table_index': {
                    'type': 'integer',
                    'label': 'Table Index',
                    'default': 0,
                    'help': 'Index of table to check (0 for first table)'
                }
            },
            'TableHeaderTestNode': {
                'table_index': {
                    'type': 'integer',
                    'label': 'Table Index',
                    'default': 0,
                    'help': 'Index of table to check (0 for first table)'
                }
            },
            'InlineStyleTestNode': {
                'tag_name': {
                    'type': 'string',
                    'label': 'Tag Name',
                    'default': 'div',
                    'help': 'HTML tag to check for inline styles (optional)'
                },
                'style_property': {
                    'type': 'string',
                    'label': 'Style Property',
                    'default': 'color',
                    'help': 'CSS property to check for (optional)'
                },
                'min_count': {
                    'type': 'integer',
                    'label': 'Minimum Count',
                    'default': 1,
                    'help': 'Minimum number of elements with inline styles'
                }
            },
            'InternalStyleTestNode': {
                'min_count': {
                    'type': 'integer',
                    'label': 'Minimum Count',
                    'default': 1,
                    'help': 'Minimum number of internal stylesheets required'
                }
            },
            'DOCTYPETestNode': {
                # No configurable properties for DOCTYPE test
            },
            'URLFetchTestNode': {
                'url': {
                    'type': 'string',
                    'label': 'URL',
                    'default': 'https://example.com',
                    'help': 'URL to fetch content from'
                }
            }
        }

        return property_configs.get(node_class_name, {})

    def create_property_field(self, parent_frame, row, prop_name, prop_config):
        """Create a property field based on configuration."""
        prop_type = prop_config.get('type', 'string')
        label = prop_config.get('label', prop_name)
        default = prop_config.get('default', '')
        help_text = prop_config.get('help', '')

        # Create label with tooltip
        label_widget = ttk.Label(parent_frame, text=f"{label}:")
        label_widget.grid(row=row, column=0, sticky="w", pady=2)

        # Add tooltip if help text exists
        if help_text:
            self.create_tooltip(label_widget, help_text)

        # Create appropriate input widget based on type
        if prop_type == 'string':
            var = tk.StringVar(value=str(default))
            widget = ttk.Entry(parent_frame, textvariable=var, width=30)
            widget.grid(row=row, column=1, sticky="w", pady=2)
            self.property_vars[prop_name] = var

        elif prop_type == 'integer':
            var = tk.IntVar(value=int(default))
            widget = ttk.Entry(parent_frame, textvariable=var, width=15)
            widget.grid(row=row, column=1, sticky="w", pady=2)
            self.property_vars[prop_name] = var

        elif prop_type == 'choice':
            var = tk.StringVar(value=str(default))
            choices = prop_config.get('choices', [])
            widget = ttk.Combobox(parent_frame, textvariable=var, values=choices, state="readonly", width=25)
            widget.grid(row=row, column=1, sticky="w", pady=2)
            self.property_vars[prop_name] = var

    def create_tooltip(self, widget, text):
        """Create a tooltip for a widget."""
        def on_enter(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            label = tk.Label(tooltip, text=text, background="lightyellow",
                           relief="solid", borderwidth=1, font=("Arial", 8))
            label.pack()
            widget.tooltip = tooltip

        def on_leave(event):
            if hasattr(widget, 'tooltip'):
                widget.tooltip.destroy()
                del widget.tooltip

        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)

    def load_node_data(self):
        """Load current node data into dialog."""
        self.name_var.set(getattr(self.node, 'name', ''))

        description = getattr(self.node, 'description', '')
        self.description_text.insert('1.0', description)

        if isinstance(self.node, AtomicTestNode):
            max_score = getattr(self.node, 'max_score', 0) or 0
            self.max_score_var.set(max_score)

        # Load configurable property values
        for prop_name, var in self.property_vars.items():
            current_value = getattr(self.node, prop_name, None)
            if current_value is not None:
                if isinstance(var, tk.StringVar):
                    var.set(str(current_value))
                elif isinstance(var, tk.IntVar):
                    var.set(int(current_value))
                elif isinstance(var, tk.DoubleVar):
                    var.set(float(current_value))

    def ok_clicked(self):
        """Handle OK button click."""
        result = {
            'name': self.name_var.get(),
            'description': self.description_text.get('1.0', tk.END).strip()
        }

        if isinstance(self.node, AtomicTestNode):
            result['max_score'] = self.max_score_var.get()

        # Save configurable property values
        for prop_name, var in self.property_vars.items():
            try:
                if isinstance(var, tk.StringVar):
                    result[prop_name] = var.get()
                elif isinstance(var, tk.IntVar):
                    result[prop_name] = var.get()
                elif isinstance(var, tk.DoubleVar):
                    result[prop_name] = var.get()
            except tk.TclError:
                # Handle invalid values gracefully
                pass

        self.result = result
        self.dialog.destroy()

    def cancel_clicked(self):
        """Handle Cancel button click."""
        self.dialog.destroy()


@dataclass
class NodePosition:
    """Represents the position and visual properties of a node in the graph."""
    x: float
    y: float
    width: float = 120
    height: float = 60
    color: str = "#E8F4FD"
    border_color: str = "#2196F3"
    text_color: str = "#000000"


class TestGraphCanvas(tk.Canvas):
    """Custom canvas widget for drawing and interacting with test graphs."""

    def __init__(self, parent, **kwargs):
        # Set default background if not provided
        if 'bg' not in kwargs:
            kwargs['bg'] = "white"
        super().__init__(parent, **kwargs)

        self.test_plan: Optional[TestPlan] = None
        self.node_positions: Dict[str, NodePosition] = {}
        self.selected_node: Optional[str] = None
        self.dragging_node: Optional[str] = None
        self.drag_start_x = 0
        self.drag_start_y = 0

        # Bind events
        self.bind("<Button-1>", self.on_click)
        self.bind("<B1-Motion>", self.on_drag)
        self.bind("<ButtonRelease-1>", self.on_release)
        self.bind("<Double-Button-1>", self.on_double_click)
        self.bind("<Motion>", self.on_mouse_move)
        self.bind("<Button-3>", self.on_right_click)  # Right-click context menu
        self.bind("<Delete>", self.on_delete_key)     # Delete key support

        # Zoom and pan support
        self.zoom_factor = 1.0
        self.pan_offset_x = 0
        self.pan_offset_y = 0
        self.pan_start_x = 0
        self.pan_start_y = 0
        self.is_panning = False
        self.is_dragging_node = False

        # Callback functions
        self.on_node_selected_callback = None
        self.on_node_double_click_callback = None

        # Node type colors
        self.node_colors = {
            "AtomicTestNode": "#E8F5E8",
            "CompositeTestNode": "#FFF3E0",
            "WebContentTestNode": "#E3F2FD",
            "RegexTestNode": "#F3E5F5",
            "HTMLValidationTestNode": "#E8F5E8",
            "ConditionalTestNode": "#FFF8E1",
            "SequentialTestNode": "#FCE4EC"
        }
        # Custom user-created edges (list of {'from': source_id, 'to': target_id})
        self.custom_edges: List[Dict[str, str]] = []

        # Edge drawing interaction state
        self.is_drawing_edge: bool = False
        self.edge_start_node: Optional[str] = None
        self.edge_preview_x: float = 0.0
        self.edge_preview_y: float = 0.0
        self.selected_edge_index: Optional[int] = None
        # Edge selection mapping: canvas item id <-> edge index
        self.edge_item_by_index: Dict[int, int] = {}
        self.edge_index_by_item: Dict[int, int] = {}



    def set_callbacks(self, on_node_selected=None, on_node_double_click=None):
        """Set callback functions for node events."""
        self.on_node_selected_callback = on_node_selected
        self.on_node_double_click_callback = on_node_double_click

    def zoom_to_fit(self):
        """Zoom to fit all content in the canvas."""
        if not self.node_positions:
            return

        # Calculate bounding box of all nodes
        min_x = min(pos.x for pos in self.node_positions.values())
        max_x = max(pos.x + pos.width for pos in self.node_positions.values())
        min_y = min(pos.y for pos in self.node_positions.values())
        max_y = max(pos.y + pos.height for pos in self.node_positions.values())

        # Add padding
        padding = 50
        content_width = max_x - min_x + 2 * padding
        content_height = max_y - min_y + 2 * padding

        # Get canvas size
        canvas_width = self.winfo_width()
        canvas_height = self.winfo_height()

        if canvas_width > 1 and canvas_height > 1:
            # Calculate zoom factor to fit content
            zoom_x = canvas_width / content_width
            zoom_y = canvas_height / content_height
            self.zoom_factor = min(zoom_x, zoom_y, 1.0)  # Don't zoom in beyond 100%

            # Reset pan offset when fitting to view
            self.pan_offset_x = 0
            self.pan_offset_y = 0

            # Center the content
            self.delete("all")
            self.draw_graph()

    def apply_zoom(self, x, y):
        """Apply zoom factor and pan offset to coordinates."""
        canvas_width = self.winfo_width()
        canvas_height = self.winfo_height()

        # Center the zoomed content and apply pan offset
        center_x = canvas_width / 2
        center_y = canvas_height / 2

        return (
            center_x + (x - center_x) * self.zoom_factor + self.pan_offset_x,
            center_y + (y - center_y) * self.zoom_factor + self.pan_offset_y
        )

    def _screen_to_world(self, sx: float, sy: float) -> Tuple[float, float]:
        """Convert screen (canvas) coords to world coords, inverse of apply_zoom."""
        canvas_width = self.winfo_width()
        canvas_height = self.winfo_height()
        center_x = canvas_width / 2
        center_y = canvas_height / 2
        # reverse pan, then reverse zoom around center
        x = (sx - self.pan_offset_x - center_x) / (self.zoom_factor if self.zoom_factor != 0 else 1.0) + center_x
        y = (sy - self.pan_offset_y - center_y) / (self.zoom_factor if self.zoom_factor != 0 else 1.0) + center_y
        return x, y

    def load_test_plan(self, test_plan: TestPlan, preserve_positions: bool = False):
        """Load and display a test plan."""
        self.test_plan = test_plan

        # Check if we have saved positions to restore
        if hasattr(test_plan, '_saved_node_positions') and test_plan._saved_node_positions:
            self._restore_node_positions(test_plan._saved_node_positions)
        elif not preserve_positions or not self.node_positions:
            self.calculate_layout()
            self.zoom_to_fit()  # Automatically fit to view

        self.draw_graph()

    def _restore_node_positions(self, saved_positions: Dict[str, Dict[str, float]]):
        """Restore node positions from saved data."""
        if not self.test_plan:
            return

        self.node_positions.clear()
        for node_id, pos_data in saved_positions.items():
            if node_id in self.test_plan.executor.test_registry:
                self.node_positions[node_id] = NodePosition(
                    x=pos_data["x"],
                    y=pos_data["y"],
                    width=pos_data["width"],
                    height=pos_data["height"],
                    color=self.node_colors.get(
                        self.test_plan.executor.test_registry[node_id].__class__.__name__,
                        "#E8F4FD"
                    )
                )

    def calculate_layout(self):
        """Calculate positions for all nodes using a hierarchical layout with overlap prevention."""
        if not self.test_plan:
            return

        self.node_positions.clear()

        # Get canvas dimensions with minimum requirements
        canvas_width = max(self.winfo_width() or 1200, 1200)  # Ensure minimum width
        canvas_height = max(self.winfo_height() or 800, 800)   # Ensure minimum height

        # Calculate layout for each root node
        root_count = len(self.test_plan.root_nodes)
        if root_count == 0:
            return

        # Pre-calculate required width based on tree structure with very generous margins
        if self.test_plan.root_nodes:
            root_id = self.test_plan.root_nodes[0]
            if root_id in self.test_plan.executor.test_registry:
                root_node = self.test_plan.executor.test_registry[root_id]
                required_width = self._calculate_required_width(root_node)
                # Add very generous padding to accommodate all level 3 nodes
                canvas_width = max(canvas_width, required_width + 1000)  # Much more generous margins

        # Update canvas scroll region to accommodate larger layouts
        self.configure(scrollregion=(0, 0, canvas_width, canvas_height))

        # Use global level-based positioning to distribute nodes evenly
        self._calculate_global_level_layout(canvas_width, canvas_height)

        # Post-process to resolve any remaining overlaps
        self._resolve_overlaps()

    def _calculate_global_level_layout(self, canvas_width: float, canvas_height: float):
        """Calculate layout by distributing all nodes at each level evenly across the canvas."""
        if not self.test_plan.root_nodes:
            return

        # Collect all nodes by level
        nodes_by_level = {}

        # Start with root nodes at level 0
        root_count = len(self.test_plan.root_nodes)
        for root_id in self.test_plan.root_nodes:
            if root_id in self.test_plan.executor.test_registry:
                root_node = self.test_plan.executor.test_registry[root_id]
                self._collect_nodes_by_level(root_node, 0, nodes_by_level)

        # Position nodes level by level
        for level, nodes in nodes_by_level.items():
            self._position_nodes_at_level(nodes, level, canvas_width)

    def _collect_nodes_by_level(self, node: TestNode, level: int, nodes_by_level: dict):
        """Recursively collect all nodes organized by their level."""
        if level not in nodes_by_level:
            nodes_by_level[level] = []
        nodes_by_level[level].append(node)

        # Recursively collect children
        if isinstance(node, CompositeTestNode) and node.children:
            for child in node.children:
                self._collect_nodes_by_level(child, level + 1, nodes_by_level)

    def _position_nodes_at_level(self, nodes: list, level: int, canvas_width: float):
        """Position all nodes at a specific level evenly across the canvas width."""
        if not nodes:
            return

        node_count = len(nodes)

        # Calculate Y position for this level - add 20px vertical spacing
        level_y = 80 + (level * 140)  # 80px start + 140px per level (was 120px, now +20px)

        # Calculate horizontal distribution - reduce horizontal spacing by 30px
        margin = 50  # Keep same margin from canvas edges
        available_width = canvas_width - (2 * margin)

        if node_count == 1:
            # Single node - center it
            x_position = canvas_width / 2
            self.node_positions[nodes[0].node_id] = NodePosition(
                x=x_position,
                y=level_y,
                width=160,
                height=80,
                color=self.node_colors.get(nodes[0].__class__.__name__, "#E8F4FD")
            )
        else:
            # Multiple nodes - distribute with reduced horizontal spacing
            # Use 50% of available width to reduce spacing by ~30px between nodes
            compact_width = available_width * 0.5
            spacing = compact_width / (node_count - 1) if node_count > 1 else 0
            # Center the compact layout
            start_x = margin + (available_width - compact_width) / 2

            for i, node in enumerate(nodes):
                x_position = start_x + (spacing * i)
                self.node_positions[node.node_id] = NodePosition(
                    x=x_position,
                    y=level_y,
                    width=160,
                    height=80,
                    color=self.node_colors.get(node.__class__.__name__, "#E8F4FD")
                )

    def _calculate_required_width(self, node: TestNode, level: int = 0) -> float:
        """Calculate the minimum width required for a node and its subtree."""
        if not isinstance(node, CompositeTestNode) or not node.children:
            return 160  # Single node width

        child_count = len(node.children)
        node_width = 160
        horizontal_spacing = 180  # Consistent spacing for all levels

        # Calculate width for horizontal layout (all siblings on same level)
        if child_count == 1:
            this_level_width = node_width
        else:
            this_level_width = horizontal_spacing * (child_count - 1) + node_width

        # For child levels, calculate the total width needed by all child subtrees
        # This is critical for level 3 nodes that need to be spread out
        total_child_width = 0
        if child_count > 0:
            child_widths = []
            for child in node.children:
                child_width = self._calculate_required_width(child, level + 1)
                child_widths.append(child_width)

            # Sum all child widths plus spacing between them
            total_child_width = sum(child_widths)
            if child_count > 1:
                total_child_width += horizontal_spacing * (child_count - 1)

        # Return the maximum of this level's width and total child width
        # This ensures we have enough space for all descendants
        return max(this_level_width, total_child_width)

    def _resolve_overlaps(self):
        """Detect and resolve any overlapping nodes."""
        positions = list(self.node_positions.values())

        # Check for overlaps and adjust positions
        for i, pos1 in enumerate(positions):
            for pos2 in positions[i+1:]:
                if self._nodes_overlap(pos1, pos2):
                    # Move the rightmost node further right
                    if pos1.x < pos2.x:
                        pos2.x = pos1.x + pos1.width + 50
                    else:
                        pos1.x = pos2.x + pos2.width + 50

    def _nodes_overlap(self, pos1: NodePosition, pos2: NodePosition) -> bool:
        """Check if two nodes overlap."""
        return (pos1.x < pos2.x + pos2.width and
                pos2.x < pos1.x + pos1.width and
                pos1.y < pos2.y + pos2.height and
                pos2.y < pos1.y + pos1.height)

    def _calculate_node_layout(self, node: TestNode, x: float, y: float, canvas_width: float, canvas_height: float, level: int = 0):
        """Recursively calculate layout for a node and its children with overlap prevention."""
        # Enhanced node sizing and positioning
        node_width = 160  # Node width
        node_height = 90   # Node height

        node_pos = NodePosition(
            x=x - node_width/2,  # Center the node properly
            y=y,
            width=node_width,
            height=node_height,
            color=self.node_colors.get(node.__class__.__name__, "#E8F4FD")
        )
        self.node_positions[node.node_id] = node_pos

        # Position is now handled by global level layout - no recursive positioning needed
        pass

    def _calculate_grid_layout(self, node: CompositeTestNode, parent_x: float, parent_y: float,
                              node_width: float, node_height: float, canvas_width: float,
                              canvas_height: float, level: int):
        """Calculate grid layout for composite nodes with many children."""
        child_count = len(node.children)

        # Determine optimal grid dimensions
        if child_count <= 4:
            cols = 2
            rows = 2
        elif child_count <= 6:
            cols = 3
            rows = 2
        elif child_count <= 9:
            cols = 3
            rows = 3
        else:
            cols = 4
            rows = (child_count + cols - 1) // cols  # Ceiling division

        # Calculate spacing
        horizontal_spacing = 180
        vertical_spacing = 120

        # Calculate grid dimensions
        grid_width = (cols - 1) * horizontal_spacing
        grid_height = (rows - 1) * vertical_spacing

        # Starting position (top-left of grid)
        start_x = parent_x - grid_width / 2
        start_y = parent_y + node_height + 80  # Extra space for grid layout

        # Ensure grid doesn't extend too far to the right
        rightmost_x = start_x + grid_width + 160  # Add node width
        if rightmost_x > canvas_width - 200:  # Leave margin
            # Shift the entire grid left to fit
            adjustment = rightmost_x - (canvas_width - 200)
            start_x -= adjustment

        # Position each child in the grid
        for i, child in enumerate(node.children):
            row = i // cols
            col = i % cols

            child_x = start_x + col * horizontal_spacing
            child_y = start_y + row * vertical_spacing

            self._calculate_node_layout(child, child_x, child_y, canvas_width, canvas_height, level + 1)

    def _draw_custom_edges(self):
        """Draw user-created edges from composite outputs to node inputs."""
        if not self.test_plan or not hasattr(self.test_plan, 'custom_edges'):
            return
        # Clear previous item mappings
        self.edge_item_by_index.clear()
        self.edge_index_by_item.clear()
        for idx, edge in enumerate(getattr(self.test_plan, 'custom_edges', [])):
            src_id = edge.get('from')
            dst_id = edge.get('to')
            if not src_id or not dst_id:
                continue
            if src_id not in self.node_positions or dst_id not in self.node_positions:
                continue
            src_node = self.test_plan.executor.test_registry.get(src_id)
            # Only allow composite as source
            if not isinstance(src_node, CompositeTestNode):
                continue
            src_pos = self.node_positions[src_id]
            dst_pos = self.node_positions[dst_id]
            x1 = src_pos.x + src_pos.width/2
            y1 = src_pos.y + src_pos.height
            x2 = dst_pos.x + dst_pos.width/2
            y2 = dst_pos.y
            # Draw in purple dashed style, slightly thicker, and keep mapping for selection
            item_id = self._draw_curved_connection(x1, y1, x2, y2, color="#8E24AA", dash=(4, 3), tags=("custom_edge",), line_width_mult=1.2)
            self.edge_item_by_index[idx] = item_id
            self.edge_index_by_item[item_id] = idx

    def _edge_at_screen(self, sx: int, sy: int) -> Optional[int]:
        """Return custom edge index under screen coords, if any."""
        pad = 6
        for item in self.find_overlapping(sx - pad, sy - pad, sx + pad, sy + pad):
            if item in self.edge_index_by_item:
                return self.edge_index_by_item[item]
        return None





    def draw_graph(self):
        """Draw the complete graph on the canvas."""
        self.delete("all")

        if not self.test_plan or not self.node_positions:
            return

        # Draw connections first (so they appear behind nodes)
        self._draw_connections()
        # Draw user-created edges (distinct style)
        self._draw_custom_edges()

        # Draw nodes
        for node_id, position in self.node_positions.items():
            self._draw_node(node_id, position)

    def _draw_connections(self):
        """Draw curved connections between parent and child nodes."""
        if not self.test_plan:
            return

        for node_id, node in self.test_plan.executor.test_registry.items():
            if isinstance(node, CompositeTestNode):
                parent_pos = self.node_positions.get(node_id)
                if not parent_pos:
                    continue

                parent_center_x = parent_pos.x + parent_pos.width / 2
                parent_bottom_y = parent_pos.y + parent_pos.height

                for child in node.children:
                    child_pos = self.node_positions.get(child.node_id)
                    if child_pos:
                        child_center_x = child_pos.x + child_pos.width / 2
                        child_top_y = child_pos.y

                        # Draw curved connection
                        self._draw_curved_connection(
                            parent_center_x, parent_bottom_y,
                            child_center_x, child_top_y
                        )

    def _draw_curved_connection(self, x1: float, y1: float, x2: float, y2: float,
                                 color: str = "#4A90E2", dash: Optional[Tuple[int, int]] = None,
                                 tags: Tuple[str, ...] = ("connection",), line_width_mult: float = 1.0) -> int:
        """Draw a curved connection line between two points with zoom support.
        Returns the canvas item id of the line. Color/dash/tags customize style.
        """
        # Apply zoom to coordinates
        zx1, zy1 = self.apply_zoom(x1, y1)
        zx2, zy2 = self.apply_zoom(x2, y2)

        # Create a smooth S-curve or straight curve depending on horizontal distance
        horizontal_distance = abs(zx2 - zx1)
        line_width = max(1, int(2 * self.zoom_factor * line_width_mult))

        kwargs = {"fill": color, "width": line_width, "smooth": True, "capstyle": "round", "tags": tags}
        if dash is not None:
            kwargs["dash"] = dash

        if horizontal_distance < 20 * self.zoom_factor:  # Nearly vertical - use simple curve
            control_offset = (zy2 - zy1) * 0.4
            points = [
                zx1, zy1,
                zx1, zy1 + control_offset,
                zx2, zy2 - control_offset,
                zx2, zy2
            ]
            line_id = self.create_line(points, splinesteps=12, **kwargs)
        else:
            control_offset = (zy2 - zy1) * 0.3
            cp1_x = zx1
            cp1_y = zy1 + control_offset
            cp2_x = zx2
            cp2_y = zy2 - control_offset
            points = [
                zx1, zy1,
                cp1_x, cp1_y,
                cp2_x, cp2_y,
                zx2, zy2
            ]
            line_id = self.create_line(points, splinesteps=16, **kwargs)

        # Add arrowhead at the end (only if zoom is reasonable)
        if self.zoom_factor > 0.3:
            self._draw_arrowhead(zx2, zy2, zx1, zy1)
        return line_id

    def _draw_arrowhead(self, x: float, y: float, from_x: float, from_y: float):
        """Draw an arrowhead pointing towards (x, y) from (from_x, from_y)."""
        import math

        # Calculate angle
        angle = math.atan2(y - from_y, x - from_x)

        # Arrowhead size
        arrow_length = 8
        arrow_angle = math.pi / 6  # 30 degrees

        # Calculate arrowhead points
        x1 = x - arrow_length * math.cos(angle - arrow_angle)
        y1 = y - arrow_length * math.sin(angle - arrow_angle)
        x2 = x - arrow_length * math.cos(angle + arrow_angle)
        y2 = y - arrow_length * math.sin(angle + arrow_angle)

        # Draw arrowhead
        self.create_polygon(
            [x, y, x1, y1, x2, y2],
            fill="#4A90E2", outline="#4A90E2",
            tags="connection"
        )

    def _draw_node(self, node_id: str, position: NodePosition):
        """Draw a single node with improved styling and zoom support."""
        if not self.test_plan or node_id not in self.test_plan.executor.test_registry:
            return

        node = self.test_plan.executor.test_registry[node_id]

        # Apply zoom to position and size
        x, y = self.apply_zoom(position.x, position.y)
        width = position.width * self.zoom_factor
        height = position.height * self.zoom_factor

        # Determine styling based on selection and node type
        is_selected = node_id == self.selected_node
        border_color = "#FF5722" if is_selected else "#CCCCCC"
        border_width = max(1, int(3 * self.zoom_factor)) if is_selected else max(1, int(1 * self.zoom_factor))

        # Enhanced node colors based on type
        if isinstance(node, AtomicTestNode):
            fill_color = "#E8F5E8" if not is_selected else "#C8E6C9"
            type_color = "#4CAF50"
        else:
            fill_color = "#E3F2FD" if not is_selected else "#BBDEFB"
            type_color = "#2196F3"

        # Draw subtle shadow effect
        shadow_offset = max(1, int(2 * self.zoom_factor))
        self.create_rectangle(
            x + shadow_offset, y + shadow_offset,
            x + width + shadow_offset, y + height + shadow_offset,
            fill="#E0E0E0", outline="", tags=("node", node_id)
        )

        # Draw main node rectangle
        self.create_rectangle(
            x, y, x + width, y + height,
            fill=fill_color, outline=border_color, width=border_width,
            tags=("node", node_id)
        )

        # Add node type indicator (only if zoom is reasonable)
        if self.zoom_factor > 0.3:
            indicator_size = max(4, int(12 * self.zoom_factor))
            self.create_oval(
                x + max(2, int(8 * self.zoom_factor)), y + max(2, int(8 * self.zoom_factor)),
                x + max(2, int(8 * self.zoom_factor)) + indicator_size,
                y + max(2, int(8 * self.zoom_factor)) + indicator_size,
                fill=type_color, outline="white", width=max(1, int(2 * self.zoom_factor)),
                tags=("node", node_id)
            )


        # -- Connection vertices drawing and helpers --

        def _port_radius():
            return max(3, int(5 * self.zoom_factor))

        def _draw_circle(cx, cy, r, fill, outline, tags):
            zx, zy = self.apply_zoom(cx - r, cy - r)
            zx2, zy2 = self.apply_zoom(cx + r, cy + r)
            return self.create_oval(zx, zy, zx2, zy2, fill=fill, outline=outline, width=max(1, int(1 * self.zoom_factor)), tags=tags)

        def _input_port_position(npos: NodePosition):
            # Top-center input
            return (npos.x + npos.width / 2, npos.y)

        def _output_port_position(npos: NodePosition):
            # Bottom-center output
            return (npos.x + npos.width / 2, npos.y + npos.height)

        def _draw_ports(node_id_local: str, npos: NodePosition, node_obj: TestNode):
            r = _port_radius()
            # Input port for all nodes
            inx, iny = _input_port_position(npos)
            _draw_circle(inx, iny, r, fill="#0D47A1", outline="#FFFFFF", tags=("port", "input_port", f"in_{node_id_local}", node_id_local))
            # Output port only for composite nodes
            from hierarchical_test_framework import CompositeTestNode
            if isinstance(node_obj, CompositeTestNode):
                outx, outy = _output_port_position(npos)
                _draw_circle(outx, outy, r, fill="#1B5E20", outline="#FFFFFF", tags=("port", "output_port", f"out_{node_id_local}", node_id_local))

        # Draw ports now
        _draw_ports(node_id, position, node)


        # Draw node text with zoom-appropriate font size
        if self.zoom_factor > 0.2:  # Only show text if zoom is reasonable
            text_x = x + width / 2
            text_y = y + height / 2

            font_size = max(6, int(9 * self.zoom_factor))
            small_font_size = max(4, int(7 * self.zoom_factor))
            tiny_font_size = max(3, int(6 * self.zoom_factor))

            # Node name (truncated if too long)
            display_name = node.name[:18] + "..." if len(node.name) > 18 else node.name
            self.create_text(
                text_x, text_y - max(4, int(12 * self.zoom_factor)),
                text=display_name, font=("Arial", font_size, "bold"),
                fill="#2C3E50", tags=("node", node_id)
            )

            # Node type (only if zoom is sufficient)
            if self.zoom_factor > 0.4:
                node_type = node.__class__.__name__.replace("TestNode", "")
                self.create_text(
                    text_x, text_y + max(1, int(2 * self.zoom_factor)),
                    text=node_type, font=("Arial", small_font_size),
                    fill="#7F8C8D", tags=("node", node_id)
                )

                # Score/weight info (only if zoom is good)
                if self.zoom_factor > 0.6:
                    info_text = ""
                    if isinstance(node, AtomicTestNode):
                        # Show editable score for atomic nodes
                        score = getattr(node, 'max_score', 0) or 0
                        info_text = f"Score: {score}"

                        # Add visual indicator for editable area
                        score_area_y = text_y + max(6, int(15 * self.zoom_factor))
                        score_area_height = max(8, int(12 * self.zoom_factor))

                        # Draw subtle background for score area
                        self.create_rectangle(
                            x + max(4, int(8 * self.zoom_factor)),
                            score_area_y - score_area_height/2,
                            x + width - max(4, int(8 * self.zoom_factor)),
                            score_area_y + score_area_height/2,
                            fill="#F0F8FF", outline="#87CEEB", width=1,
                            tags=("node", node_id)
                        )

                        # Add edit icon or indicator
                        if self.zoom_factor > 0.8:
                            self.create_text(
                                x + width - max(8, int(12 * self.zoom_factor)),
                                score_area_y,
                                text="✎", font=("Arial", max(6, int(8 * self.zoom_factor))),
                                fill="#4169E1", tags=("node", node_id)
                            )
                    elif isinstance(node, CompositeTestNode) and hasattr(node, 'children'):
                        # Calculate total points for composite nodes
                        total_points = self._calculate_total_points(node)
                        child_count = len(node.children)
                        info_text = f"Total: {total_points} pts ({child_count} children)"

                        # Add visual indicator for composite nodes with total points
                        total_area_y = text_y + max(6, int(15 * self.zoom_factor))
                        total_area_height = max(8, int(12 * self.zoom_factor))

                        # Draw background for total points area
                        self.create_rectangle(
                            x + max(4, int(8 * self.zoom_factor)),
                            total_area_y - total_area_height/2,
                            x + width - max(4, int(8 * self.zoom_factor)),
                            total_area_y + total_area_height/2,
                            fill="#FFF8DC", outline="#DAA520", width=1,
                            tags=("node", node_id)
                        )

                        # Add summary icon for composite nodes
                        if self.zoom_factor > 0.8:
                            self.create_text(
                                x + width - max(8, int(12 * self.zoom_factor)),
                                total_area_y,
                                text="Σ", font=("Arial", max(6, int(8 * self.zoom_factor)), "bold"),
                                fill="#B8860B", tags=("node", node_id)
                            )

                    if info_text:
                        # Use different colors for atomic vs composite nodes
                        if isinstance(node, AtomicTestNode):
                            text_color = "#2C3E50"  # Dark blue-gray for atomic nodes
                        else:
                            text_color = "#8B4513"  # Brown for composite nodes (total points)

                        self.create_text(
                            text_x, text_y + max(6, int(15 * self.zoom_factor)),
                            text=info_text, font=("Arial", tiny_font_size, "bold" if isinstance(node, CompositeTestNode) else "normal"),
                            fill=text_color,
                            tags=("node", node_id)
                        )


    def on_double_click(self, event):
        """Handle double-click events to open node properties."""
        # Use precise hit detection
        clicked_node_id = self._get_node_at_position(event.x, event.y)

        if clicked_node_id:
            # Open properties dialog directly
            self.edit_node_properties(clicked_node_id)
        elif self.on_node_double_click_callback:
            # Fallback to callback if available
            self.on_node_double_click_callback(clicked_node_id)

    def edit_node_score(self, node_id: str):
        """Open a dialog to edit the score of an atomic test node."""
        if not self.test_plan or node_id not in self.test_plan.executor.test_registry:
            return

        node = self.test_plan.executor.test_registry[node_id]
        if not isinstance(node, AtomicTestNode):
            return

        # Create a simple input dialog
        import tkinter.simpledialog as simpledialog
        current_score = getattr(node, 'max_score', 0) or 0

        new_score = simpledialog.askfloat(
            "Edit Score",
            f"Enter new max score for '{node.name}':",
            initialvalue=current_score,
            minvalue=0,
            maxvalue=1000
        )

        if new_score is not None:
            node.max_score = new_score
            self.draw_graph()  # Redraw to show updated score and recalculate totals

    # -- Edge interaction handlers --

    def _get_port_hit(self, x: float, y: float) -> Optional[Tuple[str, str]]:
        """Return (node_id, port_type) if a port is under screen coords (x,y).
        Enlarged hit area scales with zoom.
        """
        radius = max(8, int(10 * self.zoom_factor))
        for node_id, pos in self.node_positions.items():
            # Input port (top-center)
            in_world_x = pos.x + pos.width/2
            in_world_y = pos.y
            in_sx, in_sy = self.apply_zoom(in_world_x, in_world_y)
            if (x >= in_sx - radius and x <= in_sx + radius and
                y >= in_sy - radius and y <= in_sy + radius):
                return (node_id, "input")
            # Output port (bottom-center) only for Composite nodes
            from hierarchical_test_framework import CompositeTestNode
            node = self.test_plan.executor.test_registry.get(node_id) if self.test_plan else None
            if node and isinstance(node, CompositeTestNode):
                out_world_x = pos.x + pos.width/2
                out_world_y = pos.y + pos.height
                out_sx, out_sy = self.apply_zoom(out_world_x, out_world_y)
                if (x >= out_sx - radius and x <= out_sx + radius and
                    y >= out_sy - radius and y <= out_sy + radius):
                    return (node_id, "output")
        return None

    def on_click(self, event):
        """Handle mouse click events with precise hit detection."""
        # edge start detection has priority when clicking on an output port
        port_hit = self._get_port_hit(event.x, event.y)
        if port_hit:
            node_id, port_type = port_hit
            if port_type == "output":
                # start drawing new edge from this node
                self.is_drawing_edge = True
                self.edge_start_node = node_id
                self.edge_preview_x = event.x
                self.edge_preview_y = event.y
                return

        # fall back to existing click logic
        # Check if we clicked inside any node bounds
        clicked_node_id = self._get_node_at_position(event.x, event.y)

        if clicked_node_id:
            self.selected_node = clicked_node_id
            self.dragging_node = clicked_node_id
            self.is_dragging_node = True
            self.drag_start_x = event.x
            self.drag_start_y = event.y

            # score edit area detection (unchanged)
            if self.test_plan and clicked_node_id in self.test_plan.executor.test_registry:
                node = self.test_plan.executor.test_registry[clicked_node_id]
                if isinstance(node, AtomicTestNode) and self.zoom_factor > 0.6:
                    pos = self.node_positions[clicked_node_id]
                    zx, zy = self.apply_zoom(pos.x, pos.y)
                    zw, zh = pos.width * self.zoom_factor, pos.height * self.zoom_factor
                    text_y = zy + zh / 2
                    score_area_y = text_y + max(6, int(15 * self.zoom_factor))
                    score_area_height = max(8, int(12 * self.zoom_factor))
                    score_area_left = zx + max(4, int(8 * self.zoom_factor))
                    score_area_right = zx + zw - max(4, int(8 * self.zoom_factor))
                    score_area_top = score_area_y - score_area_height/2
                    score_area_bottom = score_area_y + score_area_height/2
                    if (event.x >= score_area_left and event.x <= score_area_right and
                        event.y >= score_area_top and event.y <= score_area_bottom):
                        self.edit_node_score(clicked_node_id)
                        return
            self.draw_graph()
            if self.on_node_selected_callback:
                self.on_node_selected_callback(clicked_node_id)
        else:
            # Clicked on background - deselect and start panning
            self.selected_node = None
            self.dragging_node = None
            self.is_dragging_node = False
            self.is_panning = True
            self.pan_start_x = event.x
            self.pan_start_y = event.y
            self.draw_graph()

    def on_drag(self, event):
        """Handle mouse drag events."""
        if self.is_drawing_edge and self.edge_start_node:
            # update preview line
            self.edge_preview_x = event.x
            self.edge_preview_y = event.y
            self.draw_graph()
            # draw live preview on top
            start_pos = self.node_positions[self.edge_start_node]
            sx = start_pos.x + start_pos.width/2
            sy = start_pos.y + start_pos.height
            tx, ty = self._screen_to_world(event.x, event.y)
            self._draw_curved_connection(sx, sy, tx, ty, color="#8E24AA", dash=(4, 2), tags=("edge_preview",))
            return
        elif self.is_panning:
            # Pan the canvas
            dx = event.x - self.pan_start_x
            dy = event.y - self.pan_start_y

            self.pan_offset_x += dx
            self.pan_offset_y += dy

            self.pan_start_x = event.x
            self.pan_start_y = event.y

            self.draw_graph()
        elif self.is_dragging_node and self.dragging_node and self.dragging_node in self.node_positions:
            # Calculate movement delta
            dx = event.x - self.drag_start_x
            dy = event.y - self.drag_start_y

            # Update node position
            position = self.node_positions[self.dragging_node]
            position.x += dx / self.zoom_factor  # Account for zoom when updating world coordinates
            position.y += dy / self.zoom_factor

            # Update drag start position
            self.drag_start_x = event.x
            self.drag_start_y = event.y

            # Redraw graph
            self.draw_graph()

    def on_release(self, event):
        """Finalize drags: node drag, pan, and edge creation."""
        # Finish edge creation on mouse up
        if self.is_drawing_edge and self.edge_start_node:
            hit = self._get_port_hit(event.x, event.y)
            if hit:
                target_id, port_type = hit
                if port_type == "input" and target_id != self.edge_start_node:
                    if self.test_plan is not None:
                        edge = {"from": self.edge_start_node, "to": target_id}
                        if edge not in getattr(self.test_plan, 'custom_edges', []):
                            getattr(self.test_plan, 'custom_edges').append(edge)
            # reset edge draw state either way
            self.is_drawing_edge = False
            self.edge_start_node = None
            self.draw_graph()
            return

        # Reset drag/pan states
        self.dragging_node = None
        self.is_dragging_node = False
        self.is_panning = False

        # existing logic below...

    def on_mouse_move(self, event):
        """Handle mouse movement for cursor changes."""
        # Use precise hit detection
        node_id = self._get_node_at_position(event.x, event.y)

        if node_id and self.test_plan and node_id in self.test_plan.executor.test_registry:
            node = self.test_plan.executor.test_registry[node_id]
            if isinstance(node, AtomicTestNode) and self.zoom_factor > 0.6:
                # Check if we're in the score editing area
                pos = self.node_positions[node_id]
                zx, zy = self.apply_zoom(pos.x, pos.y)
                zw, zh = pos.width * self.zoom_factor, pos.height * self.zoom_factor

                # Calculate score area position exactly as drawn
                text_y = zy + zh / 2
                score_area_y = text_y + max(6, int(15 * self.zoom_factor))
                score_area_height = max(8, int(12 * self.zoom_factor))
                score_area_left = zx + max(4, int(8 * self.zoom_factor))
                score_area_right = zx + zw - max(4, int(8 * self.zoom_factor))
                score_area_top = score_area_y - score_area_height/2
                score_area_bottom = score_area_y + score_area_height/2

                if (event.x >= score_area_left and event.x <= score_area_right and
                    event.y >= score_area_top and event.y <= score_area_bottom):
                    self.config(cursor="hand2")  # Show editable cursor
                    return

            # Over a node but not in score area
            self.config(cursor="hand1")  # Show node cursor
            return

        # Default cursor for panning
        self.config(cursor="arrow")

    def _get_node_at_position(self, x: float, y: float) -> Optional[str]:
        """Get the node ID at the given position, or None if no node is there."""
        for node_id, pos in self.node_positions.items():
            # Apply zoom and pan transformations
            zx, zy = self.apply_zoom(pos.x, pos.y)
            zw = pos.width * self.zoom_factor
            zh = pos.height * self.zoom_factor

            # Check if click is within node bounds
            if (x >= zx and x <= zx + zw and
                y >= zy and y <= zy + zh):
                return node_id

        return None

    def _calculate_total_points(self, node: CompositeTestNode) -> float:
        """Calculate the total points for a composite node by summing all child scores."""
        total = 0.0
        counted_nodes = set()  # Track nodes we've already counted to avoid duplicates

        # First, count hierarchical children
        for child in node.children:
            child_id = getattr(child, 'node_id', id(child))
            if child_id not in counted_nodes:
                counted_nodes.add(child_id)
                if isinstance(child, AtomicTestNode):
                    # Add atomic node's max score
                    child_score = getattr(child, 'max_score', 0) or 0
                    total += child_score
                elif isinstance(child, CompositeTestNode):
                    # Recursively calculate composite node's total
                    total += self._calculate_total_points(child)

        # Then, add points from nodes connected via custom edges
        if self.test_plan and hasattr(self.test_plan, 'custom_edges'):
            node_id = getattr(node, 'node_id', None)
            if node_id:
                for edge in self.test_plan.custom_edges:
                    # If this composite node is the source of an edge
                    if edge.get('from') == node_id:
                        target_id = edge.get('to')
                        if target_id and target_id not in counted_nodes:
                            target_node = self.test_plan.executor.test_registry.get(target_id)
                            if target_node:
                                counted_nodes.add(target_id)
                                if isinstance(target_node, AtomicTestNode):
                                    target_score = getattr(target_node, 'max_score', 0) or 0
                                    total += target_score
                                elif isinstance(target_node, CompositeTestNode):
                                    total += self._calculate_total_points(target_node)

        return total

    def on_right_click(self, event):
        """Handle right-click for context menu."""
        # Edge context takes priority
        edge_idx = self._edge_at_screen(event.x, event.y)
        if edge_idx is not None and self.test_plan and 0 <= edge_idx < len(self.test_plan.custom_edges):
            menu = tk.Menu(self, tearoff=0)
            menu.add_command(label="Delete Edge", command=lambda i=edge_idx: self.delete_custom_edge(i))
            try:
                menu.tk_popup(event.x_root, event.y_root)
            finally:
                menu.grab_release()
            return
        else:
            # Clicked on empty area, clear selection
            self.selected_edge_index = None

        clicked_node_id = self._get_node_at_position(event.x, event.y)

        if clicked_node_id:
            self.selected_node = clicked_node_id
            self.draw_graph()
            self.show_context_menu(event, clicked_node_id)

    def delete_custom_edge(self, index: int):
        """Delete a custom edge by index and redraw."""
        if not self.test_plan or not hasattr(self.test_plan, 'custom_edges'):
            return
        if 0 <= index < len(self.test_plan.custom_edges):
            del self.test_plan.custom_edges[index]
            self.selected_edge_index = None
            self.draw_graph()

    def on_delete_key(self, event):
        """Handle delete key press."""
        if self.selected_node:
            self.delete_node(self.selected_node)

    def show_context_menu(self, event, node_id):
        """Show context menu for a node."""
        context_menu = tk.Menu(self, tearoff=0)

        context_menu.add_command(label="Edit Properties", command=lambda: self.edit_node_properties(node_id))
        context_menu.add_command(label="Delete Node", command=lambda: self.delete_node(node_id))

        # Add "Add Child" option for composite nodes
        if self.test_plan and node_id in self.test_plan.executor.test_registry:
            node = self.test_plan.executor.test_registry[node_id]
            if isinstance(node, CompositeTestNode):
                context_menu.add_separator()
                context_menu.add_command(label="Add Child", command=lambda: self.add_child_node(node_id))

        try:
            context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            context_menu.grab_release()

    def edit_node_properties(self, node_id):
        """Open node properties dialog."""
        if not self.test_plan or node_id not in self.test_plan.executor.test_registry:
            return

        node = self.test_plan.executor.test_registry[node_id]
        dialog = NodePropertiesDialog(self, node)

        if dialog.result:
            # Update node properties
            for key, value in dialog.result.items():
                setattr(node, key, value)

            self.draw_graph()
            # Notify parent of modification
            if hasattr(self, 'parent_gui') and hasattr(getattr(self, 'parent_gui'), 'mark_modified'):
                getattr(self, 'parent_gui').mark_modified()

    def delete_node(self, node_id):
        """Delete a node and handle cascading effects."""
        if not self.test_plan or node_id not in self.test_plan.executor.test_registry:
            return

        node = self.test_plan.executor.test_registry[node_id]

        # Confirm deletion
        if isinstance(node, CompositeTestNode) and hasattr(node, 'children') and node.children:
            result = messagebox.askyesno(
                "Confirm Deletion",
                f"Delete '{node.name}' and all {len(node.children)} child nodes?"
            )
        else:
            result = messagebox.askyesno("Confirm Deletion", f"Delete '{node.name}'?")

        if result:
            self._remove_node_from_plan(node_id)
            self.selected_node = None
            self.draw_graph()

            # Notify parent of modification
            if hasattr(self, 'parent_gui') and hasattr(getattr(self, 'parent_gui'), 'mark_modified'):
                getattr(self, 'parent_gui').mark_modified()

    def add_child_node(self, parent_id):
        """Add a new child node to a composite node."""
        # This would open a dialog to create a new child node
        print(f"Adding child to {parent_id}")

    def _remove_node_from_plan(self, node_id):
        """Remove a node from the test plan."""
        if not self.test_plan or not hasattr(self.test_plan, 'executor'):
            return

        if node_id in self.test_plan.executor.test_registry:
            node = self.test_plan.executor.test_registry[node_id]

            # Remove from parent's children if it has a parent
            for parent_id, parent_node in self.test_plan.executor.test_registry.items():
                if isinstance(parent_node, CompositeTestNode) and hasattr(parent_node, 'children'):
                    if node in parent_node.children:
                        parent_node.children.remove(node)

            # Remove from root nodes if it's a root
            if hasattr(self.test_plan, 'root_nodes') and node_id in self.test_plan.root_nodes:
                self.test_plan.root_nodes.remove(node_id)

            # Remove from registry
            del self.test_plan.executor.test_registry[node_id]

            # Remove from positions
            if node_id in self.node_positions:
                del self.node_positions[node_id]

    def update_node_color(self, node_id, color):
        """Update the color of a specific node."""
        if node_id in self.node_positions:
            # Update the stored color
            self.node_positions[node_id].color = color
            # Redraw the canvas to reflect the change
            self.draw_graph()

    def reset_node_colors(self):
        """Reset all node colors to their default values."""
        for node_id, position in self.node_positions.items():
            if self.test_plan and node_id in self.test_plan.executor.test_registry:
                node = self.test_plan.executor.test_registry[node_id]
                # Reset to default color based on node type
                default_color = self.node_colors.get(node.__class__.__name__, "#E8F4FD")
                position.color = default_color

        # Redraw the canvas to reflect the changes
        self.draw_graph()


class TestVisualizationGUI(tk.Frame):
    """Main GUI application for test visualization."""

    def __init__(self, root):
        super().__init__(root)
        self.root = root
        self.root.title("Test Visualization - Hierarchical Test Framework")
        self.root.geometry("1200x800")

        self.config_manager = TestConfigManager()
        self.current_test_plan: Optional[TestPlan] = None
        self.component_library = ComponentLibrary()

        # Pack this frame to fill the root window
        self.pack(fill=tk.BOTH, expand=True)

        self.create_widgets()
        self.create_menu()

    def create_menu(self):
        """Create the application menu."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open Configuration...", command=self.open_configuration)
        file_menu.add_command(label="Save Configuration...", command=self.save_configuration)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)

        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Refresh Layout", command=self.refresh_layout)
        view_menu.add_command(label="Fit to Window", command=self.fit_to_window)

        # Test menu
        test_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Test", menu=test_menu)
        test_menu.add_command(label="Select Test File...", command=self.browse_test_file)
        test_menu.add_command(label="Run All Tests", command=self.run_all_tests)
        test_menu.add_command(label="Debug Mode", command=self.toggle_debug_mode)
        test_menu.add_separator()
        test_menu.add_command(label="Clear Results", command=self.clear_results)

    def create_widgets(self):
        """Create the main GUI widgets with horizontal layout for editing and test execution."""
        # Main horizontal paned window with three panels
        main_paned = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        main_paned.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        # Left sidebar for component library - reduced width
        self.sidebar_frame = ttk.Frame(main_paned, width=150)
        main_paned.add(self.sidebar_frame, weight=0)

        # Middle panel for canvas and controls
        middle_panel = ttk.Frame(main_paned)
        main_paned.add(middle_panel, weight=1)

        # Right panel for test execution - fixed width
        self.execution_frame = ttk.Frame(main_paned, width=300)
        main_paned.add(self.execution_frame, weight=0)

        # Canvas area (top of middle panel)
        canvas_frame = ttk.Frame(middle_panel)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        # Bottom control strip
        control_frame = ttk.Frame(middle_panel, height=80)
        control_frame.pack(fill=tk.X, side=tk.BOTTOM)

        # Initialize test execution components
        self.create_execution_panel()

        # Create sidebar content
        self.create_sidebar_content()

        # Create bottom control panel
        self.create_control_panel(control_frame)

        # Graph canvas with editing functionality
        self.graph_canvas = TestGraphCanvas(canvas_frame)
        self.graph_canvas.pack(fill=tk.BOTH, expand=True)

        # Set up parent reference for callbacks
        setattr(self.graph_canvas, 'parent_gui', self)

        # Track modification state
        self.is_modified = False

        # Set up keyboard shortcuts
        self.setup_keyboard_shortcuts()

        # Add zoom functionality
        self.zoom_factor = 1.0
        self.min_zoom = 0.1
        self.max_zoom = 3.0

        # Bind mouse wheel for zooming
        self.graph_canvas.bind("<MouseWheel>", self.on_mouse_wheel)
        self.graph_canvas.bind("<Button-4>", self.on_mouse_wheel)  # Linux
        self.graph_canvas.bind("<Button-5>", self.on_mouse_wheel)  # Linux
        self.graph_canvas.focus_set()  # Allow canvas to receive focus for mouse events

        # Set up canvas callbacks
        self.graph_canvas.set_callbacks(
            on_node_selected=self.on_node_selected,
            on_node_double_click=self.on_node_double_click
        )

    def create_bottom_panel(self, parent):
        """Create the bottom control panel with horizontal layout."""
        # Create horizontal layout for controls
        controls_frame = ttk.Frame(parent)
        controls_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        # Left section - Configuration
        config_frame = ttk.LabelFrame(controls_frame, text="Configuration", padding="3")
        config_frame.pack(side=tk.LEFT, fill=tk.Y, padx=2)

        ttk.Button(config_frame, text="Load Config",
                  command=self.open_configuration).pack(pady=1)

        self.config_label = ttk.Label(config_frame, text="No config loaded", font=("Arial", 8))
        self.config_label.pack(pady=1)

        # Middle section - Zoom controls
        zoom_frame = ttk.LabelFrame(controls_frame, text="Zoom", padding="3")
        zoom_frame.pack(side=tk.LEFT, fill=tk.Y, padx=2)

        ttk.Button(zoom_frame, text="Fit", command=self.fit_to_view).pack(pady=1)
        ttk.Button(zoom_frame, text="100%", command=self.zoom_100).pack(pady=1)

        # Zoom level display
        self.zoom_label = ttk.Label(zoom_frame, text="100%", font=("Arial", 8))
        self.zoom_label.pack(pady=1)

        # Right section - Node details (expandable)
        details_frame = ttk.LabelFrame(controls_frame, text="Node Details", padding="3")
        details_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=2)

        # Scrollable text widget for node details
        details_text_frame = ttk.Frame(details_frame)
        details_text_frame.pack(fill=tk.BOTH, expand=True)

        self.details_text = tk.Text(details_text_frame, wrap=tk.WORD, state=tk.DISABLED,
                                   font=("Arial", 8), height=4)
        details_scrollbar = ttk.Scrollbar(details_text_frame, orient=tk.VERTICAL,
                                        command=self.details_text.yview)
        self.details_text.configure(yscrollcommand=details_scrollbar.set)

        self.details_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        details_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def create_sidebar_content(self):
        """Create the component library sidebar."""
        # Main sidebar container with scrolling
        sidebar_canvas = tk.Canvas(self.sidebar_frame, bg="white")
        sidebar_scrollbar = ttk.Scrollbar(self.sidebar_frame, orient=tk.VERTICAL, command=sidebar_canvas.yview)
        scrollable_frame = ttk.Frame(sidebar_canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: sidebar_canvas.configure(scrollregion=sidebar_canvas.bbox("all"))
        )

        sidebar_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        sidebar_canvas.configure(yscrollcommand=sidebar_scrollbar.set)

        # Pack sidebar components
        sidebar_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sidebar_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Atomic Tests Section
        atomic_frame = ttk.LabelFrame(scrollable_frame, text="Atomic Test Components", padding="5")
        atomic_frame.pack(fill=tk.X, padx=5, pady=5)

        self.create_atomic_components(atomic_frame)

        # Composite Templates Section
        template_frame = ttk.LabelFrame(scrollable_frame, text="Composite Templates", padding="5")
        template_frame.pack(fill=tk.X, padx=5, pady=5)

        self.create_template_components(template_frame)

    def create_control_panel(self, parent):
        """Create the bottom control panel with editing features."""
        # File operations
        file_frame = ttk.LabelFrame(parent, text="File Operations", padding="3")
        file_frame.pack(side=tk.LEFT, fill=tk.Y, padx=2)

        ttk.Button(file_frame, text="Load Config", command=self.open_configuration).pack(pady=1)
        ttk.Button(file_frame, text="Load Legacy Grader", command=self.load_legacy_grader).pack(pady=1)
        ttk.Button(file_frame, text="Save Test Plan", command=self.save_test_plan).pack(pady=1)
        ttk.Button(file_frame, text="New Composite", command=self.create_new_composite).pack(pady=1)

        self.config_label = ttk.Label(file_frame, text="No config loaded", font=("Arial", 8))
        self.config_label.pack(pady=1)

        # Zoom controls
        zoom_frame = ttk.LabelFrame(parent, text="View", padding="3")
        zoom_frame.pack(side=tk.LEFT, fill=tk.Y, padx=2)

        ttk.Button(zoom_frame, text="Fit", command=self.fit_to_view).pack(pady=1)
        ttk.Button(zoom_frame, text="100%", command=self.zoom_100).pack(pady=1)

        self.zoom_label = ttk.Label(zoom_frame, text="100%", font=("Arial", 8))
        self.zoom_label.pack(pady=1)

        # Selected node details
        details_frame = ttk.LabelFrame(parent, text="Selected Node", padding="3")
        details_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=2)

        self.details_text = tk.Text(details_frame, wrap=tk.WORD, state=tk.DISABLED,
                                   font=("Arial", 8), height=3)
        self.details_text.pack(fill=tk.BOTH, expand=True)

    def create_atomic_components(self, parent):
        """Create draggable atomic test components from library."""
        for component in self.component_library.atomic_components:
            self.create_draggable_component(
                parent,
                component['display_name'],
                component['icon'],
                component['description'],
                "atomic",
                component['name']  # Pass the class name
            )

    def create_template_components(self, parent):
        """Create draggable composite template components from library."""
        for template in self.component_library.composite_templates:
            self.create_draggable_component(
                parent,
                template['name'],
                template['icon'],
                template['description'],
                "template",
                template['name']  # Pass the template name
            )

    def create_draggable_component(self, parent, name, icon, description, component_type, class_name=None):
        """Create a single draggable component."""
        frame = ttk.Frame(parent, relief="raised", borderwidth=1)
        frame.pack(fill=tk.X, pady=2)

        # Component header
        header_frame = ttk.Frame(frame)
        header_frame.pack(fill=tk.X, padx=5, pady=2)

        ttk.Label(header_frame, text=name, font=("Arial", 9, "bold")).pack(side=tk.LEFT)

        # Description
        ttk.Label(frame, text=description, font=("Arial", 7), foreground="gray").pack(
            fill=tk.X, padx=5, pady=(0, 2)
        )

        # Make draggable and double-clickable
        frame.bind("<Button-1>", lambda e: self.start_component_drag(e, name, component_type, class_name))
        frame.bind("<B1-Motion>", self.drag_component)
        frame.bind("<ButtonRelease-1>", self.drop_component)
        frame.bind("<Double-Button-1>", lambda e: self.insert_component_at_center(name, component_type, class_name))
        frame.bind("<Button-3>", lambda e: self.show_component_menu(e, name, component_type, class_name))

        # Store component info as attributes
        setattr(frame, 'component_name', name)
        setattr(frame, 'component_type', component_type)
        setattr(frame, 'class_name', class_name)

        # Add hover effects only to the main frame
        frame.bind("<Enter>", lambda e: self._on_component_hover_enter(frame))
        frame.bind("<Leave>", lambda e: self._on_component_hover_leave(frame))

        # Recursively bind events to all child widgets
        self._bind_component_events(frame, name, component_type, class_name)

    def _bind_component_events(self, widget, name, component_type, class_name):
        """Recursively bind events to a widget and all its children."""
        # Bind events to the widget itself
        widget.bind("<Button-1>", lambda e: self.start_component_drag(e, name, component_type, class_name))
        widget.bind("<B1-Motion>", self.drag_component)
        widget.bind("<ButtonRelease-1>", self.drop_component)
        widget.bind("<Double-Button-1>", lambda e: self.insert_component_at_center(name, component_type, class_name))
        widget.bind("<Button-3>", lambda e: self.show_component_menu(e, name, component_type, class_name))

        # Set cursor to indicate draggable
        widget.configure(cursor="hand2")

        # Recursively bind to all children
        for child in widget.winfo_children():
            self._bind_component_events(child, name, component_type, class_name)

    def _on_component_hover_enter(self, frame):
        """Handle mouse enter on component frame."""
        try:
            # Slightly highlight the main component frame on hover
            frame.configure(relief="solid", borderwidth=2)
        except:
            pass

    def _on_component_hover_leave(self, frame):
        """Handle mouse leave on component frame."""
        try:
            # Reset the main component frame appearance
            frame.configure(relief="raised", borderwidth=1)
        except:
            pass

    def start_component_drag(self, event, name, component_type, class_name=None):
        """Start dragging a component from the library."""
        self.dragging_component = {
            'name': name,
            'type': component_type,
            'class_name': class_name,
            'start_x': event.x_root,
            'start_y': event.y_root
        }

        # Change cursor to indicate dragging
        self.root.configure(cursor="plus")
        event.widget.configure(cursor="plus")

    def drag_component(self, event):
        """Handle component dragging."""
        if hasattr(self, 'dragging_component'):
            # Update cursor to show we're dragging
            self.root.configure(cursor="plus")
            event.widget.configure(cursor="plus")

            # Optional: Add visual feedback on canvas
            # You could draw a temporary ghost image here if desired

    def drop_component(self, event):
        """Handle component drop."""
        if hasattr(self, 'dragging_component'):
            # Get mouse position relative to canvas
            canvas_x = self.graph_canvas.winfo_pointerx() - self.graph_canvas.winfo_rootx()
            canvas_y = self.graph_canvas.winfo_pointery() - self.graph_canvas.winfo_rooty()

            # Check if drop is within canvas bounds
            if (0 <= canvas_x <= self.graph_canvas.winfo_width() and
                0 <= canvas_y <= self.graph_canvas.winfo_height()):

                # Create new node at drop location
                component = self.dragging_component
                if component['type'] == 'atomic':
                    # Use the stored class_name for atomic components
                    class_name = component.get('class_name', component['name'])
                    self.create_atomic_node(class_name, canvas_x, canvas_y)
                elif component['type'] == 'template':
                    self.create_template_node(component['name'], canvas_x, canvas_y)

                print(f"Dropped {component['name']} ({component['type']}) at ({canvas_x}, {canvas_y})")

            # Reset cursor
            self.root.configure(cursor="")

            delattr(self, 'dragging_component')

    def create_node_from_component(self, component, x, y):
        """Create a new test node from a dropped component."""
        if component['type'] == 'atomic':
            self.create_atomic_node(component['name'], x, y)
        elif component['type'] == 'template':
            self.create_template_node(component['name'], x, y)

        self.mark_modified()

    def insert_component_at_center(self, name, component_type, class_name=None):
        """Insert a component at the center of the canvas."""
        # Get canvas center
        canvas_width = self.graph_canvas.winfo_width()
        canvas_height = self.graph_canvas.winfo_height()
        center_x = canvas_width / 2
        center_y = canvas_height / 2

        # Create the component directly
        if component_type == 'atomic':
            # Use class_name if provided, otherwise fall back to name
            node_class = class_name or name
            self.create_atomic_node(node_class, center_x, center_y)
        elif component_type == 'template':
            self.create_template_node(name, center_x, center_y)

        print(f"Double-clicked to insert {name} ({component_type}) at center")

    def show_component_menu(self, event, name, component_type, class_name=None):
        """Show right-click menu for component."""
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(
            label=f"Add {name} to Center",
            command=lambda: self.insert_component_at_center(name, component_type, class_name)
        )
        menu.add_command(
            label=f"Add {name} at Mouse",
            command=lambda: self.add_component_at_mouse(name, component_type, class_name, event)
        )
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def add_component_at_mouse(self, name, component_type, class_name, event):
        """Add component at mouse position."""
        # Convert screen coordinates to canvas coordinates
        canvas_x = self.graph_canvas.canvasx(event.x)
        canvas_y = self.graph_canvas.canvasy(event.y)

        # Convert to world coordinates
        world_x, world_y = self.graph_canvas._screen_to_world(canvas_x, canvas_y)

        if component_type == 'atomic':
            self.create_atomic_node(class_name or name, world_x, world_y)
        elif component_type == 'template':
            self.create_template_node(name, world_x, world_y)

        self.mark_modified()

    def create_atomic_node(self, test_type, x, y):
        """Create a new atomic test node."""
        if not self.current_test_plan:
            # Create a new test plan if none exists
            self.create_new_test_plan()

        # Ensure test plan is properly initialized
        if not hasattr(self.current_test_plan, 'executor') or not getattr(self.current_test_plan, 'executor', None):
            from hierarchical_test_framework import TestExecutor
            setattr(self.current_test_plan, 'executor', TestExecutor())

        if not hasattr(self.current_test_plan, 'root_nodes') or not getattr(self.current_test_plan, 'root_nodes', None):
            setattr(self.current_test_plan, 'root_nodes', [])

        # Create a new atomic node of the specific type
        import atomic_test_components

        # Get the specific class from atomic_test_components
        try:
            node_class = getattr(atomic_test_components, test_type)


            # Create node with appropriate default parameters based on type
            if test_type == 'SingleTagExistsTestNode':
                node = node_class(tag_name="html", name="Single Tag Exists Test", description="Validates existence of exactly one HTML tag type", max_score=10.0)
            elif test_type == 'ElementCountTestNode':
                node = node_class(tag_name="h1", count_type="minimum", count_value=1, name="Element Count Test", description="Validates element count", max_score=10.0)
            elif test_type == 'AttributeExistsTestNode':
                node = node_class(tag_name="img", attribute_name="alt", name="Attribute Exists Test", description="Validates attribute exists", max_score=10.0)
            elif test_type == 'AttributeValueTestNode':
                node = node_class(tag_name="a", attribute_name="target", expected_value="_blank", name="Attribute Value Test", description="Validates attribute value", max_score=10.0)
            elif test_type == 'AttributePatternTestNode':
                node = node_class(tag_name="img", attribute_name="src", pattern=".*\\.(jpg|png|gif)$", name="Attribute Pattern Test", description="Validates attribute pattern", max_score=10.0)
            elif test_type == 'WordCountTestNode':
                node = node_class(tag_name="p", min_words=5, name="Word Count Test", description="Validates minimum word count", max_score=10.0)
            elif test_type == 'CharacterCountTestNode':
                node = node_class(tag_name="p", min_chars=25, name="Character Count Test", description="Validates minimum character count", max_score=10.0)
            elif test_type == 'TableRowCountTestNode':
                node = node_class(min_rows=2, name="Table Row Count Test", description="Validates table row count", max_score=10.0)
            elif test_type == 'TableColumnCountTestNode':
                node = node_class(min_cols=2, name="Table Column Count Test", description="Validates table column count", max_score=10.0)
            elif test_type == 'TableHeaderTestNode':
                node = node_class(name="Table Header Test", description="Validates table has header cells", max_score=10.0)
            elif test_type == 'LinkTypeTestNode':
                node = node_class(link_type="external", min_count=1, name="Link Type Test", description="Validates link type", max_score=10.0)
            elif test_type == 'LinkTargetTestNode':
                node = node_class(target_value="_blank", min_count=1, name="Link Target Test", description="Validates link target", max_score=10.0)
            elif test_type == 'InlineStyleTestNode':
                node = node_class(name="Inline Style Test", description="Validates inline styles", max_score=10.0)
            elif test_type == 'InternalStyleTestNode':
                node = node_class(name="Internal Style Test", description="Validates internal stylesheets", max_score=10.0)
            elif test_type == 'DOCTYPETestNode':
                node = node_class(name="DOCTYPE Test", description="Validates HTML5 DOCTYPE declaration", max_score=10.0)
            elif test_type == 'URLFetchTestNode':
                node = node_class(url="https://example.com", name="URL Fetch Test", description="Fetches URL content", max_score=10.0)
            else:
                # Fallback to generic atomic node
                from test_node_types import AtomicTestNode
                node = AtomicTestNode(
                    name=test_type.replace("Test", ""),
                    description=f"Auto-generated {test_type}",
                    max_score=10.0
                )

        except (KeyError, NameError, AttributeError):
            # Fallback to generic atomic node
            from test_node_types import AtomicTestNode
            node = AtomicTestNode(
                name=test_type.replace("Test", ""),
                description=f"Auto-generated {test_type}",
                max_score=10.0
            )

        # Always use the node's intrinsic UUID everywhere
        node_id = node.node_id

        # Add to test plan (register by the node's UUID)
        executor = getattr(self.current_test_plan, 'executor')
        registry = getattr(executor, 'test_registry', {})
        registry[node_id] = node
        root_nodes = getattr(self.current_test_plan, 'root_nodes', [])
        root_nodes.append(node_id)

        # Optional: seed a starting position before layout (will be recalculated)
        self.graph_canvas.node_positions[node_id] = NodePosition(x, y, 160, 80)

        # Update the canvas test plan reference
        self.graph_canvas.test_plan = self.current_test_plan

        # Refresh the canvas (don't recalculate layout to preserve existing positions)
        self.graph_canvas.delete("all")
        self.graph_canvas.draw_graph()

        # Mark as modified
        self.mark_modified()

        print(f"Created atomic node: {test_type} at ({x}, {y}) with ID: {node_id}")
        print(f"Node positions: {list(self.graph_canvas.node_positions.keys())}")
        print(f"Test registry: {list(registry.keys())}")

    def create_template_node(self, template_name, x, y):
        """Create a new composite template node."""
        if not self.current_test_plan:
            self.create_new_test_plan()

        # Ensure test plan is properly initialized
        if not hasattr(self.current_test_plan, 'executor') or not getattr(self.current_test_plan, 'executor', None):
            from hierarchical_test_framework import TestExecutor
            setattr(self.current_test_plan, 'executor', TestExecutor())

        if not hasattr(self.current_test_plan, 'root_nodes') or not getattr(self.current_test_plan, 'root_nodes', None):
            setattr(self.current_test_plan, 'root_nodes', [])

        from test_node_types import CompositeTestNode
        from hierarchical_test_framework import AggregationStrategy

        # Create the composite node (default aggregation = SUM)
        node = CompositeTestNode(
            name=template_name,
            description=f"Auto-generated {template_name} template",
            aggregation_strategy=AggregationStrategy.SUM
        )

        # Use the node's intrinsic UUID everywhere
        node_id = node.node_id

        # Add to test plan
        executor = getattr(self.current_test_plan, 'executor')
        registry = getattr(executor, 'test_registry', {})
        registry[node_id] = node
        root_nodes = getattr(self.current_test_plan, 'root_nodes', [])
        root_nodes.append(node_id)

        # Seed a starting position before layout (will be recalculated)
        self.graph_canvas.node_positions[node_id] = NodePosition(x, y, 160, 80)

        # Create child nodes based on template
        self.create_template_children(node, template_name, x, y + 120)

        # Update the canvas test plan reference
        self.graph_canvas.test_plan = self.current_test_plan

        # Force refresh the canvas (don't recalculate layout to preserve child positions)
        self.graph_canvas.delete("all")  # Clear canvas first
        self.graph_canvas.draw_graph()

        # Mark as modified
        self.mark_modified()

        print(f"Created template node: {template_name} at ({x}, {y}) with ID: {node_id}")
        print(f"Node positions: {list(self.graph_canvas.node_positions.keys())}")
        print(f"Test registry: {list(registry.keys())}")

    def create_new_test_plan(self):
        """Create a new empty test plan."""
        from hierarchical_test_framework import TestPlan, TestExecutor

        self.current_test_plan = TestPlan(
            name="New Test Plan",
            description="Created in editor",
            version="1.0",
            author="Test Editor"
        )
        self.current_test_plan.executor = TestExecutor()
        self.current_test_plan.root_nodes = []

        # Update UI
        self.config_label.config(text="New Test Plan *modified*")
        self.is_modified = True

    def create_template_children(self, parent_node, template_name, start_x, start_y):
        """Create child nodes for a template."""
        children_data = self.get_template_children_data(template_name)

        for i, (child_name, child_type) in enumerate(children_data):
            if child_type == "atomic":
                # For now, use generic AtomicTestNode to ensure children appear
                from hierarchical_test_framework import AtomicTestNode
                child_node = AtomicTestNode(
                    name=child_name,
                    description=f"Part of {template_name}",
                    max_score=5.0
                )
            else:
                # For composite/template children, recursively create them
                from hierarchical_test_framework import CompositeTestNode, AggregationStrategy
                child_node = CompositeTestNode(
                    name=child_name,
                    description=f"Part of {template_name}",
                    aggregation_strategy=AggregationStrategy.SUM
                )

            # Always use each node's intrinsic UUID as the ID everywhere
            child_id = child_node.node_id

            # Add to registry
            executor = getattr(self.current_test_plan, 'executor')
            registry = getattr(executor, 'test_registry', {})
            registry[child_id] = child_node

            # Add to parent
            parent_node.children.append(child_node)

            # Position child nodes
            child_x = start_x + (i * 180)
            self.graph_canvas.node_positions[child_id] = NodePosition(child_x, start_y, 160, 80)

    def get_template_children_data(self, template_name):
        """Get the child node data for a template."""
        # Find the template in our component library
        for template in self.component_library.composite_templates:
            if template['name'] == template_name:
                children_data = []
                for child_name in template['children']:
                    # Check if child is an atomic component or another template
                    is_atomic = any(comp['name'] == child_name for comp in self.component_library.atomic_components)
                    is_template = any(temp['name'] == child_name for temp in self.component_library.composite_templates)

                    if is_atomic:
                        children_data.append((child_name, "atomic"))
                    elif is_template:
                        children_data.append((child_name, "template"))
                    else:
                        # Default to atomic if not found
                        children_data.append((child_name, "atomic"))

                return children_data

        # Fallback for unknown templates
        return [("Default Test", "atomic")]

    def create_new_composite(self):
        """Create a new empty composite node."""
        if not self.current_test_plan:
            self.create_new_test_plan()

        # Get canvas center
        canvas_width = self.graph_canvas.winfo_width()
        canvas_height = self.graph_canvas.winfo_height()
        center_x = canvas_width / 2
        center_y = canvas_height / 2

        # Prompt for composite name
        import tkinter.simpledialog as simpledialog
        name = simpledialog.askstring("New Composite", "Enter name for the new composite test:")

        if name:
            # Create composite node
            self.create_custom_composite_node(name, center_x, center_y)

    def create_custom_composite_node(self, name, x, y):
        """Create a custom composite node."""
        if not self.current_test_plan:
            self.create_new_test_plan()

        # Ensure test plan is properly initialized
        if not hasattr(self.current_test_plan, 'executor') or not getattr(self.current_test_plan, 'executor', None):
            from hierarchical_test_framework import TestExecutor
            setattr(self.current_test_plan, 'executor', TestExecutor())

        if not hasattr(self.current_test_plan, 'root_nodes') or not getattr(self.current_test_plan, 'root_nodes', None):
            setattr(self.current_test_plan, 'root_nodes', [])

        from test_node_types import CompositeTestNode
        from hierarchical_test_framework import AggregationStrategy

        # Create the composite node
        node = CompositeTestNode(
            name=name,
            description=f"Custom composite test: {name}",
            aggregation_strategy=AggregationStrategy.SUM
        )

        # Always use the node's intrinsic UUID
        node_id = node.node_id

        # Add to test plan
        executor = getattr(self.current_test_plan, 'executor')
        registry = getattr(executor, 'test_registry', {})
        registry[node_id] = node
        root_nodes = getattr(self.current_test_plan, 'root_nodes', [])
        root_nodes.append(node_id)

        # Calculate position (use simple coordinates for now)
        pos_x = x
        pos_y = y

        # Add to node positions
        self.graph_canvas.node_positions[node_id] = NodePosition(pos_x, pos_y, 160, 80)

        # Update the canvas test plan reference
        self.graph_canvas.test_plan = self.current_test_plan

        # Force refresh the canvas (don't recalculate layout to preserve existing positions)
        self.graph_canvas.delete("all")  # Clear canvas first
        self.graph_canvas.draw_graph()

        # Mark as modified
        self.mark_modified()

        print(f"Created custom composite node: {name} at ({x}, {y})")

    def mark_modified(self):
        """Mark the test plan as modified."""
        self.is_modified = True
        current_text = self.config_label.cget("text")
        if not current_text.endswith("*modified*"):
            self.config_label.config(text=f"{current_text} *modified*")

    def save_test_plan(self):
        """Save the current test plan to a JSON file."""
        if not self.current_test_plan:
            messagebox.showwarning("No Test Plan", "No test plan loaded to save.")
            return

        # Validate test plan before saving
        validation_errors = self.validate_test_plan()
        if validation_errors:
            messagebox.showerror("Validation Errors", "\n".join(validation_errors))
            return

        # Get save file path
        file_path = filedialog.asksaveasfilename(
            title="Save Test Plan",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

        if file_path:
            try:
                self.config_manager.save_configuration(
                    self.current_test_plan,
                    file_path,
                    node_positions=self.graph_canvas.node_positions
                )
                messagebox.showinfo("Save Successful", f"Test plan saved to:\n{file_path}")
                self.is_modified = False
                self.config_label.config(text=f"Loaded: {self.current_test_plan.name}")
            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save test plan:\n{str(e)}")

    def validate_test_plan(self):
        """Validate the current test plan."""
        errors = []

        if not self.current_test_plan:
            errors.append("No test plan loaded")
            return errors

        # Check all nodes in the test plan
        for node_id, node in self.current_test_plan.executor.test_registry.items():
            # Check node name
            if not node.name or node.name.strip() == "":
                errors.append(f"Node {node_id} has empty name")

            # Check atomic node scores
            if isinstance(node, AtomicTestNode):
                max_score = getattr(node, 'max_score', 0) or 0
                if max_score <= 0:
                    errors.append(f"Atomic node '{node.name}' has invalid max_score: {max_score}")

        return errors

    def setup_keyboard_shortcuts(self):
        """Set up keyboard shortcuts for common operations."""
        self.root.bind('<Control-s>', lambda e: self.save_test_plan())
        self.root.bind('<Control-S>', lambda e: self.save_test_plan())
        self.root.bind('<Control-o>', lambda e: self.open_configuration())
        self.root.bind('<Control-O>', lambda e: self.open_configuration())

        # Focus the canvas to receive key events
        self.graph_canvas.focus_set()
        self.graph_canvas.bind('<KeyPress>', self.on_key_press)

    def on_key_press(self, event):
        """Handle key press events."""
        if event.keysym == 'Delete':
            if self.graph_canvas.selected_node:
                self.graph_canvas.delete_node(self.graph_canvas.selected_node)

    def open_configuration(self):
        """Open and load a test configuration file."""
        file_path = filedialog.askopenfilename(
            title="Open Test Configuration",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

        if file_path:
            try:
                self.current_test_plan = TestConfigSerializer.load_from_file(file_path)
                self.config_label.config(text=f"Loaded: {self.current_test_plan.name}")
                # Preserve existing node positions if we have any (user has been working on layout)
                preserve_positions = bool(self.graph_canvas.node_positions)
                self.graph_canvas.load_test_plan(self.current_test_plan, preserve_positions=preserve_positions)
                self.update_details("Configuration loaded successfully")
                # Update execution buttons when test plan is loaded
                self.update_execution_buttons()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load configuration: {str(e)}")

    def load_legacy_grader(self):
        """Load a legacy grader configuration."""
        import os

        # Check if legacy_grader_configs directory exists
        legacy_dir = "legacy_grader_configs"
        if not os.path.exists(legacy_dir):
            messagebox.showerror("Error", f"Legacy grader configs directory not found: {legacy_dir}")
            return

        # Get available legacy configurations
        legacy_configs = []
        for filename in os.listdir(legacy_dir):
            if filename.endswith('.json') and filename != 'README.md':
                config_name = filename[:-5]  # Remove .json extension
                legacy_configs.append((config_name, filename))

        if not legacy_configs:
            messagebox.showinfo("Info", "No legacy grader configurations found")
            return

        # Create selection dialog
        selection_dialog = tk.Toplevel(self.root)
        selection_dialog.title("Load Legacy Grader Configuration")
        selection_dialog.geometry("500x400")
        selection_dialog.transient(self.root)
        selection_dialog.grab_set()

        # Center the dialog
        selection_dialog.geometry("+%d+%d" % (
            self.root.winfo_rootx() + 50,
            self.root.winfo_rooty() + 50
        ))

        # Main frame
        main_frame = ttk.Frame(selection_dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = ttk.Label(main_frame, text="Select Legacy Grader Configuration",
                               font=('TkDefaultFont', 12, 'bold'))
        title_label.pack(pady=(0, 10))

        # Listbox with scrollbar
        list_frame = ttk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set, font=('TkDefaultFont', 10))
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)

        # Populate listbox with legacy configs
        config_descriptions = {
            'my_first_webpage_grader': 'My First Webpage Grader (40 pts) - Basic HTML webpage about favorite cereal',
            'my_second_webpage_grader': 'My Second Webpage Grader (40 pts) - Structure, content, images, and inline styling',
            'heading_hr_grader': 'Heading HR Grader (20 pts) - Heading diversity and basic structure',
            'test_part_2_grader': 'Test Part 2 Grader (41 pts) - Advanced styling, tables, and content organization',
            'dungeon_grader': 'Dungeon Grader (40 pts) - Dungeon map with specific table requirements',
            'my_first_website_grader': 'My First Website Grader (20 pts) - Multi-page website with link validation'
        }

        for config_name, filename in legacy_configs:
            description = config_descriptions.get(config_name, f'{config_name} - Legacy grader configuration')
            listbox.insert(tk.END, description)

        # Description text area
        desc_frame = ttk.LabelFrame(main_frame, text="Description", padding="5")
        desc_frame.pack(fill=tk.X, pady=(0, 10))

        desc_text = tk.Text(desc_frame, height=4, wrap=tk.WORD, state=tk.DISABLED, font=('TkDefaultFont', 9))
        desc_text.pack(fill=tk.X)

        def on_selection_change(event):
            """Update description when selection changes."""
            selection = listbox.curselection()
            if selection:
                config_name = legacy_configs[selection[0]][0]

                # Load config to get description
                try:
                    import json
                    config_path = os.path.join(legacy_dir, f"{config_name}.json")
                    with open(config_path, 'r') as f:
                        config = json.load(f)

                    test_plan = config['test_plan']
                    desc_text.config(state=tk.NORMAL)
                    desc_text.delete(1.0, tk.END)
                    desc_text.insert(1.0, f"Name: {test_plan['name']}\n")
                    desc_text.insert(tk.END, f"Max Score: {test_plan['max_score']} points\n")
                    desc_text.insert(tk.END, f"Description: {test_plan['description']}")
                    desc_text.config(state=tk.DISABLED)
                except Exception as e:
                    desc_text.config(state=tk.NORMAL)
                    desc_text.delete(1.0, tk.END)
                    desc_text.insert(1.0, f"Error loading description: {e}")
                    desc_text.config(state=tk.DISABLED)

        listbox.bind('<<ListboxSelect>>', on_selection_change)

        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)

        def load_selected():
            """Load the selected legacy configuration."""
            selection = listbox.curselection()
            if not selection:
                messagebox.showwarning("Warning", "Please select a configuration")
                return

            config_name, filename = legacy_configs[selection[0]]
            config_path = os.path.join(legacy_dir, filename)

            try:
                self.current_test_plan = TestConfigSerializer.load_from_file(config_path)
                self.config_label.config(text=f"Loaded: {self.current_test_plan.name}")
                # Preserve existing node positions if we have any (user has been working on layout)
                preserve_positions = bool(self.graph_canvas.node_positions)
                self.graph_canvas.load_test_plan(self.current_test_plan, preserve_positions=preserve_positions)
                self.update_details("Legacy grader configuration loaded successfully")
                # Update execution buttons when test plan is loaded
                self.update_execution_buttons()
                selection_dialog.destroy()
                messagebox.showinfo("Success", f"Legacy grader '{config_name}' loaded successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load legacy grader: {str(e)}")

        ttk.Button(button_frame, text="Load", command=load_selected).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(button_frame, text="Cancel", command=selection_dialog.destroy).pack(side=tk.RIGHT)

        # Select first item by default
        if legacy_configs:
            listbox.selection_set(0)
            on_selection_change(None)

    def save_configuration(self):
        """Save the current test configuration."""
        if not self.current_test_plan:
            messagebox.showwarning("Warning", "No configuration to save")
            return

        file_path = filedialog.asksaveasfilename(
            title="Save Test Configuration",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

        if file_path:
            try:
                # Ask user if they want to convert custom edges to hierarchical edges
                convert_edges = messagebox.askyesno(
                    "Convert Edges",
                    "Convert custom workflow edges to permanent hierarchical relationships?\n\n"
                    "Yes: Custom edges become permanent parent-child relationships\n"
                    "No: Keep custom edges as workflow connections"
                )

                if convert_edges:
                    self.convert_custom_edges_to_hierarchy()

                # Include current node positions when saving
                TestConfigSerializer.save_to_file(
                    self.current_test_plan,
                    file_path,
                    node_positions=self.graph_canvas.node_positions
                )
                messagebox.showinfo("Success", "Configuration saved successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save configuration: {str(e)}")

    def convert_custom_edges_to_hierarchy(self):
        """Convert custom workflow edges to permanent hierarchical parent-child relationships."""
        if not self.current_test_plan or not hasattr(self.current_test_plan, 'custom_edges'):
            return

        converted_count = 0
        for edge in self.current_test_plan.custom_edges[:]:  # Copy list to avoid modification during iteration
            from_id = edge.get('from')
            to_id = edge.get('to')

            if from_id and to_id:
                from_node = self.current_test_plan.executor.test_registry.get(from_id)
                to_node = self.current_test_plan.executor.test_registry.get(to_id)

                if (from_node and to_node and
                    isinstance(from_node, CompositeTestNode) and
                    to_node not in from_node.children):

                    # Add as hierarchical child
                    from_node.children.append(to_node)
                    converted_count += 1

        # Clear custom edges after conversion
        self.current_test_plan.custom_edges.clear()

        if converted_count > 0:
            # Refresh the display
            self.graph_canvas.draw_graph()
            print(f"Converted {converted_count} custom edges to hierarchical relationships")

    def refresh_layout(self):
        """Refresh the graph layout."""
        if self.current_test_plan:
            self.graph_canvas.calculate_layout()
            self.graph_canvas.draw_graph()

    def fit_to_window(self):
        """Fit the graph to the window size."""
        # This would implement auto-scaling logic
        self.refresh_layout()

    def on_node_selected(self, node_id: str):
        """Handle node selection events."""
        if self.current_test_plan and node_id in self.current_test_plan.executor.test_registry:
            node = self.current_test_plan.executor.test_registry[node_id]
            self.update_node_details(node)

    def on_node_double_click(self, node_id: str):
        """Handle node double-click events."""
        # Could open a detailed editor for the node
        messagebox.showinfo("Node Details", f"Double-clicked on node: {node_id}")

    def on_mouse_wheel(self, event):
        """Handle mouse wheel events for zooming."""
        if event.delta > 0 or event.num == 4:  # Zoom in
            zoom_factor = 1.1
        else:  # Zoom out
            zoom_factor = 0.9

        # Update zoom
        new_zoom = self.graph_canvas.zoom_factor * zoom_factor
        new_zoom = max(self.min_zoom, min(self.max_zoom, new_zoom))

        if new_zoom != self.graph_canvas.zoom_factor:
            self.graph_canvas.zoom_factor = new_zoom
            self.graph_canvas.draw_graph()
            self.update_zoom_label()

    def fit_to_view(self):
        """Fit the entire graph to the view."""
        self.graph_canvas.zoom_to_fit()
        self.update_zoom_label()

    def zoom_100(self):
        """Reset zoom to 100%."""
        self.graph_canvas.zoom_factor = 1.0
        self.graph_canvas.draw_graph()
        self.update_zoom_label()

    def update_zoom_label(self):
        """Update the zoom level display."""
        zoom_percent = int(self.graph_canvas.zoom_factor * 100)
        self.zoom_label.config(text=f"{zoom_percent}%")

    def update_node_details(self, node: TestNode):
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

        if node.dependencies:
            details += f"Dependencies: {', '.join(node.dependencies)}\n"

        self.update_details(details)

    def update_details(self, text: str):
        """Update the details text widget."""
        self.details_text.config(state=tk.NORMAL)
        self.details_text.delete(1.0, tk.END)
        self.details_text.insert(1.0, text)
        self.details_text.config(state=tk.DISABLED)

    def create_execution_panel(self):
        """Create the test execution and debugging panel."""
        # Initialize execution state variables
        self.test_file_path = tk.StringVar()
        self.execution_results = {}
        self.is_executing = False
        self.debug_mode = False
        self.current_debug_node = None
        self.debug_step_count = 0
        self.debug_total_steps = 0
        self.debug_execution_queue = []

        # Main execution panel title
        title_frame = ttk.Frame(self.execution_frame)
        title_frame.pack(fill=tk.X, padx=5, pady=5)

        title_label = ttk.Label(title_frame, text="Test Execution & Debug",
                               font=("Arial", 12, "bold"))
        title_label.pack()

        # File selection section
        file_frame = ttk.LabelFrame(self.execution_frame, text="Test File Selection", padding=5)
        file_frame.pack(fill=tk.X, padx=5, pady=5)

        # File path display
        path_frame = ttk.Frame(file_frame)
        path_frame.pack(fill=tk.X, pady=2)

        ttk.Label(path_frame, text="File:").pack(side=tk.LEFT)
        self.file_path_label = ttk.Label(path_frame, textvariable=self.test_file_path,
                                        relief="sunken", width=25)
        self.file_path_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))

        # Browse button
        browse_btn = ttk.Button(file_frame, text="Browse...", command=self.browse_test_file)
        browse_btn.pack(pady=2)

        # Execution controls section
        controls_frame = ttk.LabelFrame(self.execution_frame, text="Execution Controls", padding=5)
        controls_frame.pack(fill=tk.X, padx=5, pady=5)

        # Quick validation button
        self.run_all_btn = ttk.Button(controls_frame, text="▶ Run All Tests",
                                     command=self.run_all_tests, state="disabled")
        self.run_all_btn.pack(fill=tk.X, pady=2)

        # Debug mode controls
        debug_frame = ttk.Frame(controls_frame)
        debug_frame.pack(fill=tk.X, pady=2)

        self.debug_btn = ttk.Button(debug_frame, text="🔍 Debug Mode",
                                   command=self.toggle_debug_mode, state="disabled")
        self.debug_btn.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.step_btn = ttk.Button(debug_frame, text="Step",
                                  command=self.debug_step, state="disabled")
        self.step_btn.pack(side=tk.RIGHT, padx=(5, 0))

        # Debug step indicator
        self.debug_step_label = ttk.Label(controls_frame, text="", font=("Arial", 9))
        self.debug_step_label.pack(fill=tk.X, pady=2)

        # Stop button
        self.stop_btn = ttk.Button(controls_frame, text="⏹ Stop",
                                  command=self.stop_execution, state="disabled")
        self.stop_btn.pack(fill=tk.X, pady=2)

        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(controls_frame, variable=self.progress_var,
                                           maximum=100, mode='determinate')
        self.progress_bar.pack(fill=tk.X, pady=2)

        # Results section
        results_frame = ttk.LabelFrame(self.execution_frame, text="Test Results", padding=5)
        results_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Summary stats
        summary_frame = ttk.Frame(results_frame)
        summary_frame.pack(fill=tk.X, pady=2)

        self.score_label = ttk.Label(summary_frame, text="Score: --/--")
        self.score_label.pack(side=tk.LEFT)

        self.status_label = ttk.Label(summary_frame, text="Status: Ready")
        self.status_label.pack(side=tk.RIGHT)

        # Results tree
        tree_frame = ttk.Frame(results_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=2)

        # Create treeview with scrollbar
        self.results_tree = ttk.Treeview(tree_frame, columns=("status", "score"), show="tree headings")
        self.results_tree.heading("#0", text="Test Name")
        self.results_tree.heading("status", text="Status")
        self.results_tree.heading("score", text="Score")

        self.results_tree.column("#0", width=150)
        self.results_tree.column("status", width=60)
        self.results_tree.column("score", width=60)

        # Scrollbar for results tree
        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=tree_scroll.set)

        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # Bind tree selection to show details
        self.results_tree.bind("<<TreeviewSelect>>", self.on_result_select)

    def browse_test_file(self):
        """Open file dialog to select a test file."""
        file_path = filedialog.askopenfilename(
            title="Select Test File",
            filetypes=[
                ("HTML files", "*.html"),
                ("All files", "*.*")
            ]
        )

        if file_path:
            self.test_file_path.set(file_path)
            # Enable execution buttons when file is selected
            if self.current_test_plan:
                self.run_all_btn.config(state="normal")
                self.debug_btn.config(state="normal")
            self.status_label.config(text="Status: File Selected")

    def run_all_tests(self):
        """Execute all tests in the current test plan."""
        if not self.current_test_plan or not self.test_file_path.get():
            messagebox.showwarning("Warning", "Please load a test plan and select a test file.")
            return

        self.is_executing = True
        self.debug_mode = False
        self.update_execution_buttons()

        try:
            # Prepare execution context
            context = self.prepare_execution_context()

            # Clear previous results
            self.clear_results()
            self.status_label.config(text="Status: Executing...")
            self.progress_var.set(0)

            # Execute the test plan
            results = self.current_test_plan.execute_plan(context)

            # Process and display results
            self.process_execution_results(results)
            self.update_visual_indicators(results)

            # Update summary
            total_score = sum(r.score for r in results)
            max_score = sum(r.max_score for r in results)
            self.score_label.config(text=f"Score: {total_score:.1f}/{max_score:.1f}")
            self.status_label.config(text="Status: Complete")
            self.progress_var.set(100)

        except Exception as e:
            messagebox.showerror("Execution Error", f"Failed to execute tests: {str(e)}")
            self.status_label.config(text="Status: Error")
        finally:
            self.is_executing = False
            self.update_execution_buttons()

    def toggle_debug_mode(self):
        """Toggle debug mode on/off."""
        if not self.current_test_plan or not self.test_file_path.get():
            messagebox.showwarning("Warning", "Please load a test plan and select a test file.")
            return

        self.debug_mode = not self.debug_mode

        if self.debug_mode:
            self.debug_btn.config(text="🔍 Exit Debug")
            self.step_btn.config(state="normal")
            self.run_all_btn.config(state="disabled")
            self.status_label.config(text="Status: Debug Mode - Ready")
            # Initialize debug state
            self.current_debug_node = None
            self.debug_step_count = 0
            self.debug_execution_queue = self._build_debug_execution_queue()
            self.debug_total_steps = len(self.debug_execution_queue)
            self._update_debug_step_display()
            # Initialize debug results tree with all tests in "not started" state
            self._initialize_debug_results_tree()
        else:
            self.debug_btn.config(text="🔍 Debug Mode")
            self.step_btn.config(state="disabled")
            self.run_all_btn.config(state="normal")
            self.status_label.config(text="Status: Ready")
            self.debug_step_label.config(text="")
            # Clear debug highlighting and results
            self.clear_debug_highlighting()
            self.clear_results()

    def debug_step(self):
        """Execute one step in debug mode."""
        if (not self.debug_mode or
            self.debug_step_count >= len(self.debug_execution_queue) or
            not self.current_test_plan or
            not hasattr(self.current_test_plan, 'executor')):
            return

        try:
            # Get next node from queue
            next_node_id = self.debug_execution_queue[self.debug_step_count]
            self.debug_step_count += 1

            # Update step display
            self._update_debug_step_display()

            # Prepare execution context
            context = self.prepare_execution_context()

            # Get the actual node object
            if next_node_id in self.current_test_plan.executor.test_registry:
                self.current_debug_node = next_node_id

                # Highlight current test in tree view
                self._highlight_current_test_in_tree(next_node_id)

                # Highlight current node in graph
                self.highlight_current_debug_node(next_node_id)

                # Execute single node
                result = self.current_test_plan.executor.execute_test(next_node_id, context)

                # Update the tree view with the result
                self._update_tree_item_result(next_node_id, result)

                # Update visual indicators in graph
                color = "#D4EDDA" if result.passed else "#F8D7DA"
                if hasattr(self, 'graph_canvas'):
                    self.graph_canvas.update_node_color(next_node_id, color)

                # Update progress and score
                progress = (self.debug_step_count / self.debug_total_steps) * 100
                self.progress_var.set(progress)
                self._update_debug_score_display()

            # Check if debug complete
            if self.debug_step_count >= len(self.debug_execution_queue):
                self.status_label.config(text="Status: Debug Complete")
                self.step_btn.config(state="disabled")
                self.debug_step_label.config(text="Debug Complete! All tests executed.")
                self._clear_tree_highlighting()

        except Exception as e:
            messagebox.showerror("Debug Error", f"Debug step failed: {str(e)}")

    def stop_execution(self):
        """Stop current test execution."""
        self.is_executing = False
        self.debug_mode = False
        self.current_debug_node = None
        self.status_label.config(text="Status: Stopped")
        self.progress_var.set(0)
        self.update_execution_buttons()
        self.clear_debug_highlighting()

    def on_result_select(self, event):
        """Handle selection of result in tree view."""
        selection = self.results_tree.selection()
        if selection:
            item = selection[0]
            # Get result data and show details
            # This will be implemented when we add result processing

    def prepare_execution_context(self):
        """Prepare the execution context with the selected test file."""
        file_path = self.test_file_path.get()
        if not file_path:
            raise ValueError("No test file selected")

        # Read the file content
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            raise ValueError(f"Failed to read test file: {str(e)}")

        # Parse HTML content with BeautifulSoup
        try:
            soup = BeautifulSoup(content, 'html.parser')
        except Exception as e:
            raise ValueError(f"Failed to parse HTML content: {str(e)}")

        # Create context dictionary
        context = {
            'file_path': file_path,
            'content': content,
            'html_content': content,  # For compatibility with different test types
            'soup': soup,  # Parsed HTML for atomic test components
            'url': f"file://{file_path}",  # For URL-based tests
        }

        return context

    def update_execution_buttons(self):
        """Update the state of execution control buttons."""
        has_file = bool(self.test_file_path.get())
        has_plan = bool(self.current_test_plan)

        if self.is_executing:
            self.run_all_btn.config(state="disabled")
            self.debug_btn.config(state="disabled")
            self.stop_btn.config(state="normal")
            self.step_btn.config(state="disabled")
        elif self.debug_mode:
            self.run_all_btn.config(state="disabled")
            self.debug_btn.config(state="normal")
            self.stop_btn.config(state="normal")
            self.step_btn.config(state="normal")
        else:
            # Normal mode
            state = "normal" if (has_file and has_plan) else "disabled"
            self.run_all_btn.config(state=state)
            self.debug_btn.config(state=state)
            self.stop_btn.config(state="disabled")
            self.step_btn.config(state="disabled")

    def clear_results(self):
        """Clear the results tree and reset visual indicators."""
        # Clear results tree
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)

        # Reset visual indicators
        self.execution_results.clear()

        # Reset node colors to default
        if hasattr(self, 'graph_canvas'):
            self.graph_canvas.reset_node_colors()

    def process_execution_results(self, results):
        """Process test results and populate the results tree."""
        self.execution_results.clear()

        for result in results:
            self.add_result_to_tree("", result)
            self.execution_results[result.test_id] = result

    def add_result_to_tree(self, parent, result):
        """Recursively add test results to the tree view."""
        # Determine status icon
        status = "✓" if result.passed else "✗"
        score_text = f"{result.score:.1f}/{result.max_score:.1f}"

        # Insert into tree
        item = self.results_tree.insert(parent, "end",
                                       text=result.test_name,
                                       values=(status, score_text))

        # Add child results
        for child_result in result.child_results:
            self.add_result_to_tree(item, child_result)

        # Expand the item to show children
        self.results_tree.item(item, open=True)

    def update_visual_indicators(self, results):
        """Update node colors in the graph based on test results."""
        if not hasattr(self, 'graph_canvas'):
            return

        # Create a mapping of test_id to result
        result_map = {}
        self.flatten_results(results, result_map)

        # Update node colors
        for node_id, result in result_map.items():
            if result.passed:
                color = "#D4EDDA"  # Green for passed
            else:
                color = "#F8D7DA"  # Red for failed

            self.graph_canvas.update_node_color(node_id, color)

    def flatten_results(self, results, result_map):
        """Flatten hierarchical results into a flat dictionary."""
        for result in results:
            result_map[result.test_id] = result
            if result.child_results:
                self.flatten_results(result.child_results, result_map)

    def _build_debug_execution_queue(self):
        """Build a queue of nodes to execute in debug mode."""
        if not self.current_test_plan or not hasattr(self.current_test_plan, 'executor'):
            return []

        execution_queue = []

        def add_node_to_queue(node_id):
            """Recursively add nodes to execution queue."""
            if node_id in self.current_test_plan.executor.test_registry:
                node = self.current_test_plan.executor.test_registry[node_id]

                # Check if it's a composite node (has children)
                from hierarchical_test_framework import CompositeTestNode
                if isinstance(node, CompositeTestNode) and node.children:
                    # For composite nodes, add children first, then the composite
                    for child in node.children:
                        add_node_to_queue(child.node_id)
                    execution_queue.append(node_id)
                else:
                    # Add atomic nodes to queue
                    execution_queue.append(node_id)

        # Start with root nodes
        for root_id in self.current_test_plan.root_nodes:
            add_node_to_queue(root_id)

        return execution_queue

    def _update_debug_step_display(self):
        """Update the debug step indicator display."""
        if self.debug_total_steps > 0:
            current_node_name = "Ready to start"
            if (self.debug_step_count > 0 and
                self.debug_step_count <= len(self.debug_execution_queue) and
                self.current_test_plan and
                hasattr(self.current_test_plan, 'executor')):

                current_node_id = self.debug_execution_queue[self.debug_step_count - 1]
                if current_node_id in self.current_test_plan.executor.test_registry:
                    current_node = self.current_test_plan.executor.test_registry[current_node_id]
                    current_node_name = current_node.name

            step_text = f"Step {self.debug_step_count}/{self.debug_total_steps}: {current_node_name}"
            self.debug_step_label.config(text=step_text)
        else:
            self.debug_step_label.config(text="No tests to debug")

    def _initialize_debug_results_tree(self):
        """Initialize the results tree with all tests in 'not started' state."""
        if not self.current_test_plan or not hasattr(self.current_test_plan, 'executor'):
            return

        # Clear existing results
        self.clear_results()

        # Create initial results for all tests
        try:
            context = self.prepare_execution_context()

            # Build the complete test hierarchy with initial "not started" results
            for root_id in self.current_test_plan.root_nodes:
                if root_id in self.current_test_plan.executor.test_registry:
                    root_node = self.current_test_plan.executor.test_registry[root_id]
                    initial_result = self._create_initial_result(root_node)
                    self.add_result_to_tree("", initial_result)

            # Store mapping of node_id to tree item for quick updates
            self.debug_tree_items = {}
            self._map_tree_items("", self.results_tree.get_children())

            # Update summary
            total_max_score = sum(
                self.current_test_plan.executor.test_registry[root_id].max_score
                for root_id in self.current_test_plan.root_nodes
                if root_id in self.current_test_plan.executor.test_registry
            )
            self.score_label.config(text=f"Score: 0.0/{total_max_score:.1f}")

        except Exception as e:
            print(f"Error initializing debug tree: {e}")

    def _create_initial_result(self, node):
        """Create an initial 'not started' result for a test node."""
        from hierarchical_test_framework import TestResult, CompositeTestNode

        # Create child results for composite nodes
        child_results = []
        if isinstance(node, CompositeTestNode):
            for child in node.children:
                child_result = self._create_initial_result(child)
                child_results.append(child_result)

        return TestResult(
            test_id=node.node_id,
            test_name=node.name,
            passed=False,
            score=0.0,
            max_score=node.max_score,
            message="Not started",
            child_results=child_results
        )

    def _map_tree_items(self, parent_item, tree_items):
        """Create a mapping of node_id to tree item for quick updates."""
        for item in tree_items:
            # Get the test name from the tree item
            test_name = self.results_tree.item(item, "text")

            # Find the corresponding node by name
            for node_id, node in self.current_test_plan.executor.test_registry.items():
                if node.name == test_name:
                    self.debug_tree_items[node_id] = item
                    break

            # Recursively map child items
            children = self.results_tree.get_children(item)
            if children:
                self._map_tree_items(item, children)

    def _highlight_current_test_in_tree(self, node_id):
        """Highlight the currently executing test in the tree view."""
        if not hasattr(self, 'debug_tree_items'):
            return

        # Clear previous highlighting
        self._clear_tree_highlighting()

        # Highlight current test
        if node_id in self.debug_tree_items:
            item = self.debug_tree_items[node_id]
            # Use yellow background to indicate currently executing
            self.results_tree.set(item, "status", "⏳")
            # Ensure the item is visible
            self.results_tree.see(item)
            self.results_tree.selection_set(item)

    def _update_tree_item_result(self, node_id, result):
        """Update a specific tree item with test result."""
        if not hasattr(self, 'debug_tree_items') or node_id not in self.debug_tree_items:
            return

        item = self.debug_tree_items[node_id]

        # Update status and score
        status = "✓" if result.passed else "✗"
        score_text = f"{result.score:.1f}/{result.max_score:.1f}"

        self.results_tree.set(item, "status", status)
        self.results_tree.set(item, "score", score_text)

    def _update_debug_score_display(self):
        """Update the total score display during debug mode."""
        if not hasattr(self, 'debug_tree_items') or not self.current_test_plan:
            return

        # Calculate current total score from executed tests
        total_score = 0.0
        total_max_score = 0.0

        for root_id in self.current_test_plan.root_nodes:
            if root_id in self.current_test_plan.executor.test_registry:
                node = self.current_test_plan.executor.test_registry[root_id]
                total_max_score += node.max_score

                # Get current score from tree if test has been executed
                if root_id in self.debug_tree_items:
                    item = self.debug_tree_items[root_id]
                    score_text = self.results_tree.set(item, "score")
                    if score_text and "/" in score_text:
                        try:
                            current_score = float(score_text.split("/")[0])
                            total_score += current_score
                        except ValueError:
                            pass

        self.score_label.config(text=f"Score: {total_score:.1f}/{total_max_score:.1f}")

    def _clear_tree_highlighting(self):
        """Clear highlighting from all tree items."""
        if not hasattr(self, 'debug_tree_items'):
            return

        # Clear selection
        self.results_tree.selection_remove(self.results_tree.selection())

    def get_next_debug_node(self):
        """Get the next node to execute in debug mode."""
        if not self.current_test_plan:
            return None

        # Simple implementation: get first root node if no current node
        if not self.current_debug_node:
            if self.current_test_plan.root_nodes:
                return self.current_test_plan.root_nodes[0]

        # For now, return None to indicate debug complete
        # This can be enhanced to traverse the hierarchy
        return None

    def update_debug_display(self, node_id, result):
        """Update the display with debug information for a single node."""
        # In the new debug mode, tree updates are handled by _update_tree_item_result
        # This method is kept for compatibility but delegates to the new approach
        self._update_tree_item_result(node_id, result)

        # Update visual indicator in graph
        color = "#D4EDDA" if result.passed else "#F8D7DA"
        if hasattr(self, 'graph_canvas'):
            self.graph_canvas.update_node_color(node_id, color)

    def highlight_current_debug_node(self, node_id):
        """Highlight the currently executing node in debug mode."""
        if hasattr(self, 'graph_canvas'):
            # Use yellow to indicate currently executing
            self.graph_canvas.update_node_color(node_id, "#FFF3CD")

    def clear_debug_highlighting(self):
        """Clear all debug highlighting from nodes."""
        if hasattr(self, 'graph_canvas'):
            self.graph_canvas.reset_node_colors()


def main():
    """Main entry point for the test visualization GUI."""
    root = tk.Tk()
    TestVisualizationGUI(root)  # GUI handles its own lifecycle
    root.mainloop()


if __name__ == "__main__":
    main()
