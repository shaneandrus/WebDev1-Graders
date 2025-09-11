"""
Hierarchical Test Framework for WebDev1 Grading Tool

This module provides a flexible, graph-based testing system that allows for
hierarchical composition of tests while maintaining backward compatibility
with existing individual grading functions.

Core Components:
- TestNode: Base class for all test nodes
- AtomicTestNode: Leaf nodes that perform actual testing operations
- CompositeTestNode: Parent nodes that aggregate results from child nodes
- TestResult: Encapsulates test execution results
- TestExecutor: Manages test execution and result aggregation
"""

from abc import ABC, abstractmethod
from enum import Enum
from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, field
import uuid
import json
from datetime import datetime


class AggregationStrategy(Enum):
    """Defines how composite test nodes aggregate results from child nodes."""
    SUM = "sum"                    # Sum all child scores
    AVERAGE = "average"            # Average of all child scores
    WEIGHTED_AVERAGE = "weighted_average"  # Weighted average based on child weights
    BOOLEAN_AND = "boolean_and"    # All children must pass
    BOOLEAN_OR = "boolean_or"      # At least one child must pass
    MAJORITY = "majority"          # Majority of children must pass
    CUSTOM = "custom"              # Custom aggregation function


@dataclass
class TestResult:
    """Encapsulates the result of a test execution."""
    test_id: str
    test_name: str
    passed: bool
    score: float
    max_score: float
    message: str = ""
    details: Dict[str, Any] = field(default_factory=dict)
    child_results: List['TestResult'] = field(default_factory=list)
    execution_time: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)
    
    @property
    def percentage(self) -> float:
        """Calculate percentage score."""
        if self.max_score == 0:
            return 100.0 if self.passed else 0.0
        return (self.score / self.max_score) * 100.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary for serialization."""
        return {
            'test_id': self.test_id,
            'test_name': self.test_name,
            'passed': self.passed,
            'score': self.score,
            'max_score': self.max_score,
            'percentage': self.percentage,
            'message': self.message,
            'details': self.details,
            'child_results': [child.to_dict() for child in self.child_results],
            'execution_time': self.execution_time,
            'timestamp': self.timestamp.isoformat()
        }


class TestNode(ABC):
    """Abstract base class for all test nodes in the hierarchical system."""
    
    def __init__(self, 
                 node_id: str = None,
                 name: str = "",
                 description: str = "",
                 weight: float = 1.0,
                 max_score: float = 100.0,
                 pass_threshold: float = 70.0,
                 tags: List[str] = None,
                 metadata: Dict[str, Any] = None):
        self.node_id = node_id or str(uuid.uuid4())
        self.name = name
        self.description = description
        self.weight = weight
        self.max_score = max_score
        self.pass_threshold = pass_threshold
        self.tags = tags or []
        self.metadata = metadata or {}
        self.dependencies: List[str] = []  # Node IDs that must pass before this node
        
    @abstractmethod
    def execute(self, context: Dict[str, Any]) -> TestResult:
        """Execute the test and return results."""
        pass
    
    @abstractmethod
    def validate(self) -> List[str]:
        """Validate the test configuration and return any error messages."""
        pass
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert node to dictionary for serialization."""
        return {
            'node_id': self.node_id,
            'name': self.name,
            'description': self.description,
            'weight': self.weight,
            'max_score': self.max_score,
            'pass_threshold': self.pass_threshold,
            'tags': self.tags,
            'metadata': self.metadata,
            'dependencies': self.dependencies,
            'node_type': self.__class__.__name__
        }


class AtomicTestNode(TestNode):
    """Leaf node that performs an actual testing operation."""
    
    def __init__(self, 
                 test_function: Callable[[Dict[str, Any]], TestResult] = None,
                 **kwargs):
        super().__init__(**kwargs)
        self.test_function = test_function
        
    def execute(self, context: Dict[str, Any]) -> TestResult:
        """Execute the atomic test function."""
        start_time = datetime.now()
        
        try:
            if self.test_function:
                result = self.test_function(context)
                # Ensure the result has the correct test_id and name
                result.test_id = self.node_id
                result.test_name = self.name
            else:
                result = TestResult(
                    test_id=self.node_id,
                    test_name=self.name,
                    passed=False,
                    score=0.0,
                    max_score=self.max_score,
                    message="No test function defined"
                )
        except Exception as e:
            result = TestResult(
                test_id=self.node_id,
                test_name=self.name,
                passed=False,
                score=0.0,
                max_score=self.max_score,
                message=f"Test execution failed: {str(e)}"
            )
        
        end_time = datetime.now()
        result.execution_time = (end_time - start_time).total_seconds()
        return result
    
    def validate(self) -> List[str]:
        """Validate the atomic test configuration."""
        errors = []
        if not self.name:
            errors.append(f"Node {self.node_id}: Name is required")
        if self.max_score < 0:
            errors.append(f"Node {self.node_id}: Max score must be non-negative (0 allowed for utility nodes)")
        if not self.test_function:
            errors.append(f"Node {self.node_id}: Test function is required")
        return errors
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert atomic node to dictionary."""
        data = super().to_dict()
        data['has_test_function'] = self.test_function is not None
        return data


class CompositeTestNode(TestNode):
    """Parent node that aggregates results from child nodes."""
    
    def __init__(self,
                 aggregation_strategy: AggregationStrategy = AggregationStrategy.SUM,
                 custom_aggregator: Callable[[List[TestResult]], TestResult] = None,
                 **kwargs):
        super().__init__(**kwargs)
        self.children: List[TestNode] = []
        self.aggregation_strategy = aggregation_strategy
        self.custom_aggregator = custom_aggregator
        
    def add_child(self, child: TestNode):
        """Add a child test node."""
        if child not in self.children:
            self.children.append(child)
    
    def remove_child(self, child: TestNode):
        """Remove a child test node."""
        if child in self.children:
            self.children.remove(child)
    
    def execute(self, context: Dict[str, Any]) -> TestResult:
        """Execute all child tests and aggregate results."""
        start_time = datetime.now()
        child_results = []
        
        # Execute all child tests
        for child in self.children:
            child_result = child.execute(context)
            child_results.append(child_result)
        
        # Aggregate results based on strategy
        aggregated_result = self._aggregate_results(child_results)
        
        end_time = datetime.now()
        aggregated_result.execution_time = (end_time - start_time).total_seconds()
        aggregated_result.child_results = child_results
        
        return aggregated_result
    
    def _aggregate_results(self, child_results: List[TestResult]) -> TestResult:
        """Aggregate child results based on the configured strategy."""
        if not child_results:
            return TestResult(
                test_id=self.node_id,
                test_name=self.name,
                passed=False,
                score=0.0,
                max_score=self.max_score,
                message="No child tests to execute"
            )
        
        if self.aggregation_strategy == AggregationStrategy.CUSTOM and self.custom_aggregator:
            return self.custom_aggregator(child_results)
        
        # Calculate aggregated score and pass status
        total_score = 0.0
        total_weight = 0.0
        passed_count = 0
        
        for result in child_results:
            if self.aggregation_strategy == AggregationStrategy.SUM:
                total_score += result.score
            elif self.aggregation_strategy == AggregationStrategy.WEIGHTED_AVERAGE:
                # Find the corresponding child node to get its weight
                child_weight = 1.0
                for child in self.children:
                    if child.node_id == result.test_id:
                        child_weight = child.weight
                        break
                total_score += result.score * child_weight
                total_weight += child_weight
            else:  # AVERAGE, BOOLEAN_AND, BOOLEAN_OR, MAJORITY
                total_score += result.score
                total_weight += 1.0
            
            if result.passed:
                passed_count += 1
        
        # Calculate final score based on strategy
        if self.aggregation_strategy == AggregationStrategy.WEIGHTED_AVERAGE and total_weight > 0:
            # Calculate weighted average as percentage, then scale to parent's max_score
            child_max_total = sum(result.max_score for result in child_results)
            if child_max_total > 0:
                percentage = total_score / child_max_total
                final_score = percentage * self.max_score
            else:
                final_score = 0.0
        elif self.aggregation_strategy in [AggregationStrategy.AVERAGE]:
            # Calculate average as percentage, then scale to parent's max_score
            child_max_total = sum(result.max_score for result in child_results)
            if child_max_total > 0:
                percentage = total_score / child_max_total
                final_score = percentage * self.max_score
            else:
                final_score = 0.0
        else:  # SUM or boolean strategies
            final_score = total_score

        # Determine pass status based on strategy
        if self.aggregation_strategy == AggregationStrategy.BOOLEAN_AND:
            passed = passed_count == len(child_results)
        elif self.aggregation_strategy == AggregationStrategy.BOOLEAN_OR:
            passed = passed_count > 0
        elif self.aggregation_strategy == AggregationStrategy.MAJORITY:
            passed = passed_count > len(child_results) / 2
        else:
            # Use percentage for pass threshold
            child_max_total = sum(result.max_score for result in child_results)
            if child_max_total > 0:
                percentage = (total_score / child_max_total) * 100
                passed = percentage >= self.pass_threshold
            else:
                passed = False

        return TestResult(
            test_id=self.node_id,
            test_name=self.name,
            passed=passed,
            score=final_score,
            max_score=self.max_score,
            message=f"Aggregated from {len(child_results)} child tests"
        )
    
    def validate(self) -> List[str]:
        """Validate the composite test configuration."""
        errors = []
        if not self.name:
            errors.append(f"Node {self.node_id}: Name is required")
        if self.max_score < 0:
            errors.append(f"Node {self.node_id}: Max score must be non-negative (0 allowed for utility nodes)")
        if not self.children:
            errors.append(f"Node {self.node_id}: Composite node must have at least one child")
        
        # Validate all children
        for child in self.children:
            errors.extend(child.validate())
        
        return errors
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert composite node to dictionary."""
        data = super().to_dict()
        data.update({
            'aggregation_strategy': self.aggregation_strategy.value,
            'children': [child.to_dict() for child in self.children],
            'has_custom_aggregator': self.custom_aggregator is not None
        })
        return data


class TestExecutor:
    """Manages test execution, dependency resolution, and result aggregation."""

    def __init__(self):
        self.test_registry: Dict[str, TestNode] = {}

    def register_test(self, test_node: TestNode):
        """Register a test node in the executor."""
        self.test_registry[test_node.node_id] = test_node

    def unregister_test(self, node_id: str):
        """Unregister a test node from the executor."""
        if node_id in self.test_registry:
            del self.test_registry[node_id]

    def execute_test(self, node_id: str, context: Dict[str, Any]) -> TestResult:
        """Execute a specific test node and handle dependencies."""
        if node_id not in self.test_registry:
            return TestResult(
                test_id=node_id,
                test_name="Unknown Test",
                passed=False,
                score=0.0,
                max_score=0.0,
                message=f"Test node {node_id} not found in registry"
            )

        test_node = self.test_registry[node_id]

        # Check dependencies first
        dependency_results = []
        for dep_id in test_node.dependencies:
            if dep_id in self.test_registry:
                dep_result = self.execute_test(dep_id, context)
                dependency_results.append(dep_result)
                if not dep_result.passed:
                    return TestResult(
                        test_id=node_id,
                        test_name=test_node.name,
                        passed=False,
                        score=0.0,
                        max_score=test_node.max_score,
                        message=f"Dependency {dep_id} failed: {dep_result.message}"
                    )

        # Execute the test
        result = test_node.execute(context)

        # Add dependency results to context for reference
        if dependency_results:
            result.details['dependency_results'] = [dep.to_dict() for dep in dependency_results]

        return result

    def validate_all_tests(self) -> Dict[str, List[str]]:
        """Validate all registered tests and return errors by node ID."""
        validation_results = {}
        for node_id, test_node in self.test_registry.items():
            errors = test_node.validate()
            if errors:
                validation_results[node_id] = errors
        return validation_results

    def get_test_hierarchy(self, root_node_id: str) -> Dict[str, Any]:
        """Get the hierarchical structure of tests starting from a root node."""
        if root_node_id not in self.test_registry:
            return {}

        def build_hierarchy(node: TestNode) -> Dict[str, Any]:
            node_data = node.to_dict()
            if isinstance(node, CompositeTestNode):
                node_data['children'] = [build_hierarchy(child) for child in node.children]
            return node_data

        return build_hierarchy(self.test_registry[root_node_id])


class TestPlan:
    """Represents a complete test plan with multiple root test nodes."""

    def __init__(self,
                 name: str = "",
                 description: str = "",
                 version: str = "1.0",
                 author: str = "",
                 metadata: Optional[Dict[str, Any]] = None):
        self.name = name
        self.description = description
        self.version = version
        self.author = author
        self.metadata = metadata or {}
        self.root_nodes: List[str] = []  # Node IDs of root test nodes
        # User-defined edges between nodes (workflow connections beyond hierarchy)
        # Each edge is a dict with keys: 'from' and 'to' (node_id strings)
        self.custom_edges: List[Dict[str, str]] = []
        # Saved node positions for GUI restoration
        self._saved_node_positions: Optional[Dict[str, Dict[str, float]]] = None
        self.executor = TestExecutor()

    def add_root_node(self, test_node: TestNode):
        """Add a root test node to the plan."""
        self.executor.register_test(test_node)
        if test_node.node_id not in self.root_nodes:
            self.root_nodes.append(test_node.node_id)

    def remove_root_node(self, node_id: str):
        """Remove a root test node from the plan."""
        if node_id in self.root_nodes:
            self.root_nodes.remove(node_id)
        self.executor.unregister_test(node_id)

    def execute_plan(self, context: Dict[str, Any]) -> List[TestResult]:
        """Execute all root nodes in the test plan."""
        results = []
        for root_id in self.root_nodes:
            result = self.executor.execute_test(root_id, context)
            results.append(result)
        return results

    def validate_plan(self) -> Dict[str, List[str]]:
        """Validate the entire test plan."""
        return self.executor.validate_all_tests()

    def to_dict(self) -> Dict[str, Any]:
        """Convert test plan to dictionary for serialization."""
        return {
            'name': self.name,
            'description': self.description,
            'version': self.version,
            'author': self.author,
            'metadata': self.metadata,
            'root_nodes': self.root_nodes,
            'test_hierarchy': {
                root_id: self.executor.get_test_hierarchy(root_id)
                for root_id in self.root_nodes
            }
        }


# Utility functions for creating common test patterns

def create_html_tag_test(tag_name: str, required: bool = True, **kwargs) -> AtomicTestNode:
    """Create a test that checks for the presence of an HTML tag."""

    def test_function(context: Dict[str, Any]) -> TestResult:
        html_content = context.get('html_content', '')
        from bs4 import BeautifulSoup

        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            tags = soup.find_all(tag_name)

            if required:
                passed = len(tags) > 0
                message = f"Found {len(tags)} {tag_name} tag(s)" if passed else f"No {tag_name} tags found"
            else:
                passed = True  # Optional tags always pass
                message = f"Found {len(tags)} {tag_name} tag(s)"

            return TestResult(
                test_id="",  # Will be set by the node
                test_name="",  # Will be set by the node
                passed=passed,
                score=100.0 if passed else 0.0,
                max_score=100.0,
                message=message,
                details={'tag_count': len(tags), 'tag_name': tag_name}
            )
        except Exception as e:
            return TestResult(
                test_id="",
                test_name="",
                passed=False,
                score=0.0,
                max_score=100.0,
                message=f"Error checking for {tag_name} tag: {str(e)}"
            )

    return AtomicTestNode(
        test_function=test_function,
        name=kwargs.get('name', f"Check for {tag_name} tag"),
        description=kwargs.get('description', f"Verify that {tag_name} tag is present in HTML"),
        **{k: v for k, v in kwargs.items() if k not in ['name', 'description']}
    )


def create_css_property_test(selector: str, property_name: str, expected_value: Optional[str] = None, **kwargs) -> AtomicTestNode:
    """Create a test that checks for CSS properties."""

    def test_function(context: Dict[str, Any]) -> TestResult:
        css_content = context.get('css_content', '')

        # This is a simplified CSS parser - in practice, you'd want a more robust solution
        try:
            # Basic check for property presence
            property_found = f"{property_name}:" in css_content

            if expected_value:
                value_found = expected_value in css_content
                passed = property_found and value_found
                message = f"CSS property {property_name} with value {expected_value} {'found' if passed else 'not found'}"
            else:
                passed = property_found
                message = f"CSS property {property_name} {'found' if passed else 'not found'}"

            return TestResult(
                test_id="",
                test_name="",
                passed=passed,
                score=100.0 if passed else 0.0,
                max_score=100.0,
                message=message,
                details={
                    'selector': selector,
                    'property_name': property_name,
                    'expected_value': expected_value
                }
            )
        except Exception as e:
            return TestResult(
                test_id="",
                test_name="",
                passed=False,
                score=0.0,
                max_score=100.0,
                message=f"Error checking CSS property: {str(e)}"
            )

    return AtomicTestNode(
        test_function=test_function,
        name=kwargs.get('name', f"Check CSS {property_name} property"),
        description=kwargs.get('description', f"Verify CSS property {property_name} for selector {selector}"),
        **{k: v for k, v in kwargs.items() if k not in ['name', 'description']}
    )
