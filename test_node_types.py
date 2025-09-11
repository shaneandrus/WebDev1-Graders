"""
Extended Test Node Types and Specialized Aggregation Strategies

This module provides specialized test node types and advanced aggregation
strategies for the hierarchical testing framework.
"""

from typing import Dict, List, Any, Optional, Callable, Union, Pattern
import re
import requests
from bs4 import BeautifulSoup
from hierarchical_test_framework import AtomicTestNode, CompositeTestNode, TestResult, AggregationStrategy
import time


class WebContentTestNode(AtomicTestNode):
    """Specialized test node for web content validation."""
    
    def __init__(self, url: str = None, **kwargs):
        super().__init__(**kwargs)
        self.url = url
        
    def execute(self, context: Dict[str, Any]) -> TestResult:
        """Execute web content test with URL fetching."""
        start_time = time.time()
        
        try:
            # Use URL from context if not provided in constructor
            test_url = self.url or context.get('url', '')
            if not test_url:
                return TestResult(
                    test_id=self.node_id,
                    test_name=self.name,
                    passed=False,
                    score=0.0,
                    max_score=self.max_score,
                    message="No URL provided for web content test"
                )
            
            # Fetch web content
            response = requests.get(test_url, timeout=10)
            response.raise_for_status()
            
            # Add fetched content to context
            enhanced_context = context.copy()
            enhanced_context.update({
                'html_content': response.text,
                'status_code': response.status_code,
                'headers': dict(response.headers),
                'url': test_url
            })
            
            # Execute the test function with enhanced context
            if self.test_function:
                result = self.test_function(enhanced_context)
                result.test_id = self.node_id
                result.test_name = self.name
            else:
                result = TestResult(
                    test_id=self.node_id,
                    test_name=self.name,
                    passed=True,
                    score=self.max_score,
                    max_score=self.max_score,
                    message="Web content fetched successfully"
                )
            
            result.details.update({
                'url': test_url,
                'status_code': response.status_code,
                'content_length': len(response.text)
            })
            
        except requests.RequestException as e:
            result = TestResult(
                test_id=self.node_id,
                test_name=self.name,
                passed=False,
                score=0.0,
                max_score=self.max_score,
                message=f"Failed to fetch web content: {str(e)}"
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
        
        result.execution_time = time.time() - start_time
        return result


class RegexTestNode(AtomicTestNode):
    """Test node that performs regex pattern matching."""
    
    def __init__(self, 
                 pattern: Union[str, Pattern],
                 content_key: str = 'html_content',
                 match_required: bool = True,
                 min_matches: int = 1,
                 **kwargs):
        super().__init__(**kwargs)
        self.pattern = re.compile(pattern) if isinstance(pattern, str) else pattern
        self.content_key = content_key
        self.match_required = match_required
        self.min_matches = min_matches
        
    def execute(self, context: Dict[str, Any]) -> TestResult:
        """Execute regex pattern matching test."""
        start_time = time.time()
        
        try:
            content = context.get(self.content_key, '')
            if not content:
                return TestResult(
                    test_id=self.node_id,
                    test_name=self.name,
                    passed=not self.match_required,
                    score=0.0 if self.match_required else self.max_score,
                    max_score=self.max_score,
                    message=f"No content found for key '{self.content_key}'"
                )
            
            matches = self.pattern.findall(content)
            match_count = len(matches)
            
            if self.match_required:
                passed = match_count >= self.min_matches
                score = self.max_score if passed else 0.0
            else:
                passed = True
                score = self.max_score
            
            message = f"Found {match_count} matches (required: {self.min_matches})"
            
            result = TestResult(
                test_id=self.node_id,
                test_name=self.name,
                passed=passed,
                score=score,
                max_score=self.max_score,
                message=message,
                details={
                    'pattern': self.pattern.pattern,
                    'match_count': match_count,
                    'matches': matches[:10],  # Limit to first 10 matches
                    'content_key': self.content_key
                }
            )
            
        except Exception as e:
            result = TestResult(
                test_id=self.node_id,
                test_name=self.name,
                passed=False,
                score=0.0,
                max_score=self.max_score,
                message=f"Regex test failed: {str(e)}"
            )
        
        result.execution_time = time.time() - start_time
        return result


class HTMLValidationTestNode(AtomicTestNode):
    """Test node for HTML structure validation."""
    
    def __init__(self, 
                 required_tags: List[str] = None,
                 forbidden_tags: List[str] = None,
                 required_attributes: Dict[str, List[str]] = None,
                 **kwargs):
        super().__init__(**kwargs)
        self.required_tags = required_tags or []
        self.forbidden_tags = forbidden_tags or []
        self.required_attributes = required_attributes or {}
        
    def execute(self, context: Dict[str, Any]) -> TestResult:
        """Execute HTML validation test."""
        start_time = time.time()
        
        try:
            html_content = context.get('html_content', '')
            if not html_content:
                return TestResult(
                    test_id=self.node_id,
                    test_name=self.name,
                    passed=False,
                    score=0.0,
                    max_score=self.max_score,
                    message="No HTML content provided"
                )
            
            soup = BeautifulSoup(html_content, 'html.parser')
            issues = []
            score_deductions = 0
            
            # Check required tags
            for tag in self.required_tags:
                if not soup.find(tag):
                    issues.append(f"Missing required tag: {tag}")
                    score_deductions += 1
            
            # Check forbidden tags
            for tag in self.forbidden_tags:
                if soup.find(tag):
                    issues.append(f"Found forbidden tag: {tag}")
                    score_deductions += 1
            
            # Check required attributes
            for tag, attributes in self.required_attributes.items():
                elements = soup.find_all(tag)
                if not elements:
                    issues.append(f"No {tag} elements found for attribute check")
                    score_deductions += 1
                else:
                    for element in elements:
                        for attr in attributes:
                            if not element.get(attr):
                                issues.append(f"{tag} element missing required attribute: {attr}")
                                score_deductions += 0.5
            
            # Calculate score
            max_deductions = len(self.required_tags) + len(self.forbidden_tags) + sum(len(attrs) for attrs in self.required_attributes.values())
            if max_deductions > 0:
                score = max(0, self.max_score * (1 - score_deductions / max_deductions))
            else:
                score = self.max_score
            
            passed = len(issues) == 0
            message = "HTML validation passed" if passed else f"Found {len(issues)} issues"
            
            result = TestResult(
                test_id=self.node_id,
                test_name=self.name,
                passed=passed,
                score=score,
                max_score=self.max_score,
                message=message,
                details={
                    'issues': issues,
                    'required_tags': self.required_tags,
                    'forbidden_tags': self.forbidden_tags,
                    'required_attributes': self.required_attributes
                }
            )
            
        except Exception as e:
            result = TestResult(
                test_id=self.node_id,
                test_name=self.name,
                passed=False,
                score=0.0,
                max_score=self.max_score,
                message=f"HTML validation failed: {str(e)}"
            )
        
        result.execution_time = time.time() - start_time
        return result


class ConditionalTestNode(CompositeTestNode):
    """Composite test node that executes children based on conditions."""
    
    def __init__(self, 
                 condition_function: Callable[[Dict[str, Any]], bool],
                 **kwargs):
        super().__init__(**kwargs)
        self.condition_function = condition_function
        
    def execute(self, context: Dict[str, Any]) -> TestResult:
        """Execute children only if condition is met."""
        start_time = time.time()
        
        try:
            # Evaluate condition
            should_execute = self.condition_function(context)
            
            if not should_execute:
                result = TestResult(
                    test_id=self.node_id,
                    test_name=self.name,
                    passed=True,  # Skipped tests are considered passed
                    score=self.max_score,
                    max_score=self.max_score,
                    message="Test skipped due to condition not met"
                )
            else:
                # Execute normally if condition is met
                result = super().execute(context)
            
        except Exception as e:
            result = TestResult(
                test_id=self.node_id,
                test_name=self.name,
                passed=False,
                score=0.0,
                max_score=self.max_score,
                message=f"Condition evaluation failed: {str(e)}"
            )
        
        result.execution_time = time.time() - start_time
        return result


class SequentialTestNode(CompositeTestNode):
    """Composite test node that executes children in sequence, stopping on first failure."""
    
    def __init__(self, stop_on_failure: bool = True, **kwargs):
        super().__init__(**kwargs)
        self.stop_on_failure = stop_on_failure
        
    def execute(self, context: Dict[str, Any]) -> TestResult:
        """Execute children in sequence."""
        start_time = time.time()
        child_results = []
        
        for child in self.children:
            child_result = child.execute(context)
            child_results.append(child_result)
            
            # Stop on first failure if configured to do so
            if self.stop_on_failure and not child_result.passed:
                break
        
        # Aggregate results
        aggregated_result = self._aggregate_results(child_results)
        aggregated_result.execution_time = time.time() - start_time
        aggregated_result.child_results = child_results
        
        return aggregated_result
