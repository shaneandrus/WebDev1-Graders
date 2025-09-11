"""
Test Configuration Serialization System

This module provides functionality to save and load hierarchical test configurations
to/from JSON files with proper validation and error handling.
"""

import json
import jsonschema
from typing import Dict, List, Any, Optional, Type
from pathlib import Path
import uuid
from datetime import datetime

from hierarchical_test_framework import (
    TestNode, AtomicTestNode, CompositeTestNode, TestPlan, 
    AggregationStrategy, TestExecutor
)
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


# JSON Schema for test configuration validation
TEST_CONFIG_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "description": {"type": "string"},
        "version": {"type": "string"},
        "author": {"type": "string"},
        "created_date": {"type": "string"},
        "modified_date": {"type": "string"},
        "metadata": {"type": "object"},
        "root_nodes": {
            "type": "array",
            "items": {"type": "string"}
        },
        "nodes": {
            "type": "object",
            "patternProperties": {
                "^[a-fA-F0-9-]+$": {
                    "type": "object",
                    "properties": {
                        "node_id": {"type": "string"},
                        "node_type": {"type": "string"},
                        "name": {"type": "string"},
                        "description": {"type": "string"},
                        "weight": {"type": "number"},
                        "max_score": {"type": "number"},
                        "pass_threshold": {"type": "number"},
                        "tags": {
                            "type": "array",
                            "items": {"type": "string"}
                        },
                        "metadata": {"type": "object"},
                        "dependencies": {
                            "type": "array",
                            "items": {"type": "string"}
                        }
                    },
                    "required": ["node_id", "node_type", "name"]
                }
            }
        },
        "custom_edges": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "from": {"type": "string"},
                    "to": {"type": "string"}
                },
                "required": ["from", "to"]
            }
        }
    },
    "required": ["name", "version", "root_nodes", "nodes"]
}


class TestConfigSerializer:
    """Handles serialization and deserialization of test configurations."""
    
    # Registry of node types for deserialization
    NODE_TYPE_REGISTRY: Dict[str, Type[TestNode]] = {
        'AtomicTestNode': AtomicTestNode,
        'CompositeTestNode': CompositeTestNode,
        'WebContentTestNode': WebContentTestNode,
        'RegexTestNode': RegexTestNode,
        'HTMLValidationTestNode': HTMLValidationTestNode,
        'ConditionalTestNode': ConditionalTestNode,
        'SequentialTestNode': SequentialTestNode,
        # Atomic Test Components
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
        'InternalStyleTestNode': InternalStyleTestNode
    }
    
    @classmethod
    def serialize_test_plan(cls, test_plan: TestPlan, node_positions: Optional[Dict] = None) -> Dict[str, Any]:
        """Serialize a test plan to a dictionary."""
        config = {
            "name": test_plan.name,
            "description": test_plan.description,
            "version": test_plan.version,
            "author": test_plan.author,
            "created_date": datetime.now().isoformat(),
            "modified_date": datetime.now().isoformat(),
            "metadata": test_plan.metadata,
            "root_nodes": [],
            "nodes": {}
        }

        # Handle the artificial test plan root node
        # If we have a single root that's the test plan root, use its children as the real roots
        if (len(test_plan.root_nodes) == 1 and
            test_plan.root_nodes[0] == "test_plan_root" and
            "test_plan_root" in test_plan.executor.test_registry):

            test_plan_root = test_plan.executor.test_registry["test_plan_root"]
            if isinstance(test_plan_root, CompositeTestNode):
                # Use the children of the test plan root as the actual root nodes
                config["root_nodes"] = [child.node_id for child in test_plan_root.children]

                # Serialize all nodes except the artificial test plan root
                for node_id, node in test_plan.executor.test_registry.items():
                    if node_id != "test_plan_root":  # Skip the artificial root
                        config["nodes"][node_id] = cls._serialize_node(node)
            else:
                # Fallback to original behavior
                config["root_nodes"] = test_plan.root_nodes
                for node_id, node in test_plan.executor.test_registry.items():
                    config["nodes"][node_id] = cls._serialize_node(node)
        else:
            # Original behavior for plans without artificial root
            config["root_nodes"] = test_plan.root_nodes
            for node_id, node in test_plan.executor.test_registry.items():
                config["nodes"][node_id] = cls._serialize_node(node)

        # Persist custom edges if present on the plan
        if hasattr(test_plan, 'custom_edges') and test_plan.custom_edges:
            config["custom_edges"] = list(test_plan.custom_edges)

        # Persist node positions if provided
        if node_positions:
            config["node_positions"] = {
                node_id: {
                    "x": pos.x,
                    "y": pos.y,
                    "width": pos.width,
                    "height": pos.height
                }
                for node_id, pos in node_positions.items()
            }

        return config
    
    @classmethod
    def _serialize_node(cls, node: TestNode) -> Dict[str, Any]:
        """Serialize a single test node."""
        base_data = {
            "node_id": node.node_id,
            "node_type": node.__class__.__name__,
            "name": node.name,
            "description": node.description,
            "weight": node.weight,
            "max_score": node.max_score,
            "pass_threshold": node.pass_threshold,
            "tags": node.tags,
            "metadata": node.metadata,
            "dependencies": node.dependencies
        }
        
        # Add type-specific data
        if isinstance(node, CompositeTestNode):
            base_data.update({
                "aggregation_strategy": node.aggregation_strategy.value,
                "children": [child.node_id for child in node.children]
            })
        elif isinstance(node, WebContentTestNode):
            base_data.update({
                "url": node.url
            })
        elif isinstance(node, RegexTestNode):
            base_data.update({
                "pattern": node.pattern.pattern,
                "content_key": node.content_key,
                "match_required": node.match_required,
                "min_matches": node.min_matches
            })
        elif isinstance(node, HTMLValidationTestNode):
            base_data.update({
                "required_tags": node.required_tags,
                "forbidden_tags": node.forbidden_tags,
                "required_attributes": node.required_attributes
            })
        elif isinstance(node, SequentialTestNode):
            base_data.update({
                "stop_on_failure": node.stop_on_failure
            })
        
        return base_data
    
    @classmethod
    def deserialize_test_plan(cls, config: Dict[str, Any]) -> TestPlan:
        """Deserialize a test plan from a dictionary."""
        # Validate configuration
        cls.validate_config(config)
        
        # Create test plan
        test_plan = TestPlan(
            name=config["name"],
            description=config.get("description", ""),
            version=config.get("version", "1.0"),
            author=config.get("author", ""),
            metadata=config.get("metadata", {})
        )
        
        # Deserialize nodes
        nodes_by_id = {}
        for node_id, node_data in config["nodes"].items():
            node = cls._deserialize_node(node_data)
            nodes_by_id[node_id] = node
            test_plan.executor.register_test(node)
        
        # Set up parent-child relationships for composite nodes
        for node_id, node_data in config["nodes"].items():
            if node_data.get("children"):
                parent_node = nodes_by_id[node_id]
                if isinstance(parent_node, CompositeTestNode):
                    for child_id in node_data["children"]:
                        if child_id in nodes_by_id:
                            parent_node.add_child(nodes_by_id[child_id])

        # Set root nodes
        for root_id in config["root_nodes"]:
            if root_id in nodes_by_id:
                test_plan.root_nodes.append(root_id)

        # Load custom edges if provided
        if "custom_edges" in config and isinstance(config["custom_edges"], list):
            # Filter to ensure referenced nodes exist
            for edge in config["custom_edges"]:
                src = edge.get("from")
                dst = edge.get("to")
                if src in nodes_by_id and dst in nodes_by_id:
                    test_plan.custom_edges.append({"from": src, "to": dst})

        # Store node positions if provided (for GUI restoration)
        if "node_positions" in config:
            test_plan._saved_node_positions = config["node_positions"]

        # Create a top-level test plan root node that connects to all root nodes
        # This provides a single entry point for the hierarchical structure
        if test_plan.root_nodes:
            plan_root = CompositeTestNode(
                node_id="test_plan_root",
                name=config["name"],
                description=config.get("description", ""),
                max_score=config.get("metadata", {}).get("max_score", 100),
                aggregation_strategy=AggregationStrategy.WEIGHTED_AVERAGE
            )

            # Add all current root nodes as children of the plan root
            for root_id in test_plan.root_nodes:
                if root_id in nodes_by_id:
                    root_node = nodes_by_id[root_id]
                    plan_root.add_child(root_node)

            # Register the plan root and set it as the single root
            test_plan.executor.register_test(plan_root)
            test_plan.root_nodes = ["test_plan_root"]

        return test_plan
    
    @classmethod
    def _deserialize_node(cls, node_data: Dict[str, Any]) -> TestNode:
        """Deserialize a single test node."""
        node_type = node_data["node_type"]
        
        if node_type not in cls.NODE_TYPE_REGISTRY:
            raise ValueError(f"Unknown node type: {node_type}")
        
        node_class = cls.NODE_TYPE_REGISTRY[node_type]
        
        # Base parameters
        base_params = {
            "node_id": node_data["node_id"],
            "name": node_data["name"],
            "description": node_data.get("description", ""),
            "weight": node_data.get("weight", 1.0),
            "max_score": node_data.get("max_score", 100.0),
            "pass_threshold": node_data.get("pass_threshold", 70.0),
            "tags": node_data.get("tags", []),
            "metadata": node_data.get("metadata", {})
        }
        
        # Type-specific parameters
        if node_type == "CompositeTestNode":
            aggregation_strategy = AggregationStrategy(
                node_data.get("aggregation_strategy", "weighted_average")
            )
            node = node_class(aggregation_strategy=aggregation_strategy, **base_params)
        elif node_type == "WebContentTestNode":
            node = node_class(url=node_data.get("url"), **base_params)
        elif node_type == "RegexTestNode":
            node = node_class(
                pattern=node_data.get("pattern", ""),
                content_key=node_data.get("content_key", "html_content"),
                match_required=node_data.get("match_required", True),
                min_matches=node_data.get("min_matches", 1),
                **base_params
            )
        elif node_type == "HTMLValidationTestNode":
            node = node_class(
                required_tags=node_data.get("required_tags", []),
                forbidden_tags=node_data.get("forbidden_tags", []),
                required_attributes=node_data.get("required_attributes", {}),
                **base_params
            )
        elif node_type == "SequentialTestNode":
            node = node_class(
                stop_on_failure=node_data.get("stop_on_failure", True),
                **base_params
            )
        # Atomic Test Components - create with minimal params and set properties after
        elif node_type in ["URLFetchTestNode", "DOCTYPETestNode", "SingleTagExistsTestNode",
                          "ElementCountTestNode", "AttributeExistsTestNode", "AttributeValueTestNode",
                          "AttributePatternTestNode", "WordCountTestNode", "CharacterCountTestNode",
                          "TableRowCountTestNode", "TableColumnCountTestNode", "TableHeaderTestNode",
                          "LinkTypeTestNode", "LinkTargetTestNode", "InlineStyleTestNode",
                          "InternalStyleTestNode"]:
            # Create node with minimal parameters that all atomic components accept
            minimal_params = {
                "name": base_params["name"],
                "description": base_params["description"],
                "max_score": base_params["max_score"]
            }

            # Create node with specific parameters based on node type
            if node_type == "URLFetchTestNode":
                node = node_class(
                    url=node_data.get("url", ""),
                    **minimal_params
                )
            elif node_type == "DOCTYPETestNode":
                node = node_class(**minimal_params)
            elif node_type == "SingleTagExistsTestNode":
                node = node_class(
                    tag_name=node_data.get("tag_name", "html"),
                    **minimal_params
                )
            elif node_type == "ElementCountTestNode":
                node = node_class(
                    tag_name=node_data.get("tag_name", "div"),
                    count_type=node_data.get("count_type", "minimum"),
                    count_value=node_data.get("count_value", 1),
                    **minimal_params
                )
            elif node_type == "AttributeExistsTestNode":
                node = node_class(
                    tag_name=node_data.get("tag_name", "div"),
                    attribute_name=node_data.get("attribute_name", "id"),
                    **minimal_params
                )
            elif node_type == "AttributeValueTestNode":
                node = node_class(
                    tag_name=node_data.get("tag_name", "div"),
                    attribute_name=node_data.get("attribute_name", "id"),
                    expected_value=node_data.get("expected_value", ""),
                    **minimal_params
                )
            elif node_type == "AttributePatternTestNode":
                node = node_class(
                    tag_name=node_data.get("tag_name", "div"),
                    attribute_name=node_data.get("attribute_name", "id"),
                    pattern=node_data.get("pattern", ".*"),
                    **minimal_params
                )
            elif node_type == "WordCountTestNode":
                node = node_class(
                    tag_name=node_data.get("tag_name", "p"),
                    min_words=node_data.get("min_words", 1),
                    **minimal_params
                )
            elif node_type == "CharacterCountTestNode":
                node = node_class(
                    tag_name=node_data.get("tag_name", "p"),
                    min_chars=node_data.get("min_chars", 1),
                    **minimal_params
                )
            elif node_type == "TableRowCountTestNode":
                node = node_class(
                    min_rows=node_data.get("min_rows", 1),
                    table_index=node_data.get("table_index", 0),
                    **minimal_params
                )
            elif node_type == "TableColumnCountTestNode":
                node = node_class(
                    min_cols=node_data.get("min_cols", 1),
                    table_index=node_data.get("table_index", 0),
                    **minimal_params
                )
            elif node_type == "TableHeaderTestNode":
                node = node_class(
                    table_index=node_data.get("table_index", 0),
                    **minimal_params
                )
            elif node_type == "LinkTypeTestNode":
                node = node_class(
                    link_type=node_data.get("link_type", "external"),
                    min_count=node_data.get("min_count", 1),
                    **minimal_params
                )
            elif node_type == "LinkTargetTestNode":
                node = node_class(
                    target_value=node_data.get("target_value", "_blank"),
                    min_count=node_data.get("min_count", 1),
                    **minimal_params
                )
            elif node_type == "InlineStyleTestNode":
                node = node_class(
                    tag_name=node_data.get("tag_name", ""),
                    style_property=node_data.get("style_property", ""),
                    min_count=node_data.get("min_count", 1),
                    **minimal_params
                )
            elif node_type == "InternalStyleTestNode":
                node = node_class(
                    min_count=node_data.get("min_count", 1),
                    **minimal_params
                )
            else:
                # For any other atomic components, create with minimal params
                node = node_class(**minimal_params)

            # Set the node_id and other base properties after creation
            node.node_id = base_params["node_id"]
            node.weight = base_params.get("weight", 1.0)
            node.pass_threshold = base_params.get("pass_threshold", 70.0)
            node.tags = base_params.get("tags", [])
            node.metadata = base_params.get("metadata", {})
        else:
            # Default to AtomicTestNode
            node = node_class(**base_params)
        
        # Set dependencies
        node.dependencies = node_data.get("dependencies", [])
        
        return node
    
    @classmethod
    def validate_config(cls, config: Dict[str, Any]) -> None:
        """Validate a test configuration against the schema."""
        try:
            jsonschema.validate(config, TEST_CONFIG_SCHEMA)
        except jsonschema.ValidationError as e:
            raise ValueError(f"Invalid test configuration: {e.message}")
    
    @classmethod
    def save_to_file(cls, test_plan: TestPlan, file_path: str, node_positions: Optional[Dict] = None) -> None:
        """Save a test plan to a JSON file."""
        config = cls.serialize_test_plan(test_plan, node_positions)

        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
    
    @classmethod
    def load_from_file(cls, file_path: str) -> TestPlan:
        """Load a test plan from a JSON file."""
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Test configuration file not found: {file_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        return cls.deserialize_test_plan(config)


class TestConfigManager:
    """Manages test configuration files and provides utilities."""
    
    def __init__(self, config_directory: str = "test_configs"):
        self.config_directory = Path(config_directory)
        self.config_directory.mkdir(parents=True, exist_ok=True)
    
    def list_configurations(self) -> List[Dict[str, Any]]:
        """List all available test configurations."""
        configs = []
        
        for config_file in self.config_directory.glob("*.json"):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                configs.append({
                    "file_path": str(config_file),
                    "name": config.get("name", "Unknown"),
                    "description": config.get("description", ""),
                    "version": config.get("version", "1.0"),
                    "author": config.get("author", ""),
                    "created_date": config.get("created_date", ""),
                    "modified_date": config.get("modified_date", "")
                })
            except Exception as e:
                # Skip invalid configuration files
                continue
        
        return configs
    
    def save_configuration(self, test_plan: TestPlan, filename: str = None, node_positions: Optional[Dict] = None) -> str:
        """Save a test configuration with automatic filename generation."""
        if filename is None:
            # Generate filename from test plan name
            safe_name = "".join(c for c in test_plan.name if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_name = safe_name.replace(' ', '_')
            filename = f"{safe_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

        if not filename.endswith('.json'):
            filename += '.json'

        file_path = self.config_directory / filename
        TestConfigSerializer.save_to_file(test_plan, str(file_path), node_positions)

        return str(file_path)
    
    def load_configuration(self, filename: str) -> TestPlan:
        """Load a test configuration by filename."""
        file_path = self.config_directory / filename
        return TestConfigSerializer.load_from_file(str(file_path))
    
    def delete_configuration(self, filename: str) -> bool:
        """Delete a test configuration file."""
        file_path = self.config_directory / filename
        
        if file_path.exists():
            file_path.unlink()
            return True
        
        return False
    
    def validate_configuration_file(self, filename: str) -> List[str]:
        """Validate a configuration file and return any errors."""
        file_path = self.config_directory / filename
        errors = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            TestConfigSerializer.validate_config(config)
            
            # Additional validation - check for circular dependencies
            nodes = config.get("nodes", {})
            for node_id, node_data in nodes.items():
                if TestConfigManager._has_circular_dependency(node_id, nodes):
                    errors.append(f"Circular dependency detected for node {node_id}")
            
        except FileNotFoundError:
            errors.append(f"Configuration file not found: {filename}")
        except json.JSONDecodeError as e:
            errors.append(f"Invalid JSON format: {e}")
        except ValueError as e:
            errors.append(str(e))
        except Exception as e:
            errors.append(f"Unexpected error: {e}")
        
        return errors
    
    @staticmethod
    def _has_circular_dependency(node_id: str, nodes: Dict[str, Any], visited: set = None) -> bool:
        """Check for circular dependencies in the node graph."""
        if visited is None:
            visited = set()
        
        if node_id in visited:
            return True
        
        visited.add(node_id)
        
        node_data = nodes.get(node_id, {})
        dependencies = node_data.get("dependencies", [])
        
        for dep_id in dependencies:
            if TestConfigManager._has_circular_dependency(dep_id, nodes, visited.copy()):
                return True
        
        return False
