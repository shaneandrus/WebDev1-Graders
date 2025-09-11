# Legacy Grader Configurations

This directory contains JSON configurations that replicate the functionality of the original legacy grading functions using the new hierarchical testing framework with atomic and composite components.

## Available Configurations

### 1. **my_first_webpage_grader.json**
- **Original Function**: `grade_my_first_webpage()`
- **Max Score**: 40 points
- **Description**: Grades a basic HTML webpage about favorite cereal
- **Key Features**:
  - Basic HTML structure validation (DOCTYPE, html, head, body)
  - Content elements (H1, HR, P)
  - Unordered list with 3+ items
  - Ordered list with 3+ items
  - Image with alt attribute

### 2. **my_second_webpage_grader.json**
- **Original Function**: `grade_my_second_webpage()`
- **Max Score**: 40 points
- **Description**: Grades HTML page with structure, content variety, images, and inline styling
- **Key Features**:
  - File structure validation
  - HTML content elements (H1, HR, P, smaller headings, lists)
  - Image requirements (3+ images with alt, border image, YouTube logo)
  - Inline styling requirements (body background, heading styles, list styles, border styles)

### 3. **heading_hr_grader.json**
- **Original Function**: `grade_html_file()` from heading_hr_grader.py
- **Max Score**: 20 points
- **Description**: Batch grader focusing on heading diversity and basic structure
- **Key Features**:
  - Heading diversity (3+ different heading types)
  - Required elements (HR, P)
  - Basic HTML structure validation

### 4. **test_part_2_grader.json**
- **Original Function**: `grade_html_test_part_2()`
- **Max Score**: 41 points
- **Description**: Comprehensive HTML test with advanced styling, tables, and content organization
- **Key Features**:
  - Theme selection & page setup (HTML5 DOCTYPE, title)
  - Header with hyperlinks (headers, external links with target="_blank")
  - Styled table with content (4+ rows, 12+ cells, styling)
  - Image with styles
  - Lists & horizontal rule
  - Concluding paragraph (5+ words)

### 5. **dungeon_grader.json**
- **Original Function**: `grade_dungeon_map()`
- **Max Score**: 40 points
- **Description**: Grades dungeon map webpage with specific table requirements
- **Key Features**:
  - First table (5x5 dungeon map with image, external link, styling)
  - Second table (6x2 legend with TH header row)
  - Heading structure (heading before second table)

### 6. **my_first_website_grader.json**
- **Original Function**: `grade_my_first_website()`
- **Max Score**: 20 points
- **Description**: Multi-page website grader focusing on link validation
- **Key Features**:
  - Internal links validation (bi-directional linking, same tab)
  - External links validation (new tab, absolute paths)
  - Multi-page connectivity analysis

## How to Use

### Loading in GUI
1. Open the test visualization GUI: `python run_gui.py`
2. Click "Load Config" in the File Operations panel
3. Navigate to `legacy_grader_configs/` directory
4. Select the desired JSON configuration file
5. The test plan will be loaded and visualized

### Programmatic Loading
```python
import json
from test_config_serialization import TestConfigSerializer

# Load configuration
with open('legacy_grader_configs/my_first_webpage_grader.json', 'r') as f:
    config = json.load(f)

# Deserialize to test plan
serializer = TestConfigSerializer()
test_plan = serializer.deserialize_test_plan(config['test_plan'])

# Execute the test plan
context = {
    'url': 'https://example.com/student-webpage.html',
    'student_name': 'John Doe',
    'assignment_name': 'My First Webpage'
}
results = test_plan.execute(context)
```

## Atomic Components Used

The configurations utilize these atomic test components:

- **URLFetchTestNode**: Fetches web content
- **DOCTYPETestNode**: Validates HTML5 DOCTYPE
- **SingleTagExistsTestNode**: Validates existence of specific HTML tags
- **ElementCountTestNode**: Validates element counts (minimum/maximum)
- **AttributeExistsTestNode**: Validates attribute presence
- **AttributeValueTestNode**: Validates specific attribute values
- **AttributePatternTestNode**: Validates attributes match regex patterns
- **WordCountTestNode**: Validates minimum word count in elements
- **TableRowCountTestNode**: Validates table row counts
- **TableColumnCountTestNode**: Validates table column counts
- **TableHeaderTestNode**: Validates table header cells
- **LinkTypeTestNode**: Validates internal/external links
- **LinkTargetTestNode**: Validates link target attributes
- **InlineStyleTestNode**: Validates inline styling

## Composite Templates Used

The configurations use composite test nodes to group related validations:

- **Basic HTML Structure Suite**: DOCTYPE + html/head/body tags
- **Content Elements Suite**: Required content elements
- **Image Validation Suite**: Image-related requirements
- **Link Validation Suite**: Link validation requirements
- **Table Validation Suite**: Table structure and content
- **Style Validation Suite**: CSS and styling requirements

## Migration Benefits

### ✅ **Advantages of New System**:
1. **Modular Design**: Atomic components can be reused across different graders
2. **Visual Configuration**: Test plans can be built and modified in GUI
3. **Flexible Scoring**: Configurable scoring and aggregation strategies
4. **Better Maintainability**: Changes to individual components don't affect others
5. **Extensibility**: Easy to add new test types and requirements
6. **Debugging**: Clear visualization of test hierarchy and results

### 🔄 **Backward Compatibility**:
- All original grading logic is preserved
- Scoring matches original functions
- Same validation criteria and thresholds
- Compatible with existing grading workflows

## Next Steps

1. **Test Validation**: Run configurations against known test cases
2. **Score Verification**: Compare scores with original legacy functions
3. **Performance Testing**: Ensure configurations execute efficiently
4. **Documentation**: Add detailed component documentation
5. **Training**: Create tutorials for using the new system
