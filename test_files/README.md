# Organized Test Files for Legacy Grader Configurations

This directory contains systematically organized HTML test files for validating the test execution and debugging features of the hierarchical test framework visualization GUI.

## Directory Structure

Each legacy grader configuration has its own directory with targeted test files:

```
test_files/
├── my_first_webpage_grader/          # Tests for cereal webpage (40 points)
├── heading_hr_grader/                # Tests for heading diversity (20 points)
├── test_part_2_grader/               # Tests for advanced features (41 points)
├── my_first_website_grader/          # Tests for link validation (20 points)
├── dungeon_grader/                   # Tests for table requirements (40 points)
├── my_second_webpage_grader/         # Tests for content variety (40 points)
└── README.md                         # This file
```

## Test File Categories

### 🏆 Perfect Score Files
- **`perfect_score.html`** - Meets all requirements for 100% score
- Demonstrates what complete, correct implementation looks like
- Useful for validating that the grader works correctly

### 🎯 Targeted Failure Files
- **Specific missing elements** - Tests individual component failures
- **Structural problems** - Tests HTML structure validation
- **Content issues** - Tests content-specific requirements

### ❌ Complete Failure Files
- **`complete_failure.html`** - Fundamental HTML errors
- Simulates students who don't understand basic concepts

## Grader-Specific Test Details

### 📝 My First Webpage Grader (40 points)
**Tests:** Basic HTML structure, cereal content, lists, images

**Files:**
- `perfect_score.html` - All requirements met (40/40)
- `missing_image_alt.html` - Image without alt attribute (-2 points)
- `insufficient_list_items.html` - Lists with <3 items (-4 points)
- `missing_structure.html` - Missing head/hr elements (-5.75 points)
- `complete_failure.html` - Broken HTML structure (0-2 points)

### 📊 Heading HR Grader (20 points)
**Tests:** H1, H2, H3 heading diversity, horizontal rules, paragraphs

**Files:**
- `perfect_score.html` - All heading types + hr + p (20/20)
- `missing_h3.html` - No H3 headings (-1.66 points)
- `missing_hr.html` - No horizontal rule (-5 points)
- `only_h1.html` - Only H1 headings (-3.33 points)

### 🚀 Test Part 2 Grader (41 points)
**Tests:** Advanced features, tables, styling, links

**Files:**
- `perfect_score.html` - All advanced features (41/41)
- `missing_title.html` - No title tag (-2 points)
- `missing_table_headers.html` - Tables without th tags (-points vary)

### 🔗 My First Website Grader (20 points)
**Tests:** Internal/external links, target attributes

**Files:**
- `perfect_score.html` - Proper link structure (20/20)
- `external_links_only.html` - No internal links (-13 points)
- `internal_links_wrong_target.html` - Internal links with target="_blank" (-points vary)

### 🏰 Dungeon Grader (40 points)
**Tests:** 5x5 tables, table structure, images, external links

**Files:**
- `perfect_score.html` - Proper 5x5 dungeon map (40/40)
- `wrong_table_size.html` - Incorrect table dimensions (-points vary)

### 🎨 My Second Webpage Grader (40 points)
**Tests:** Content variety, images, inline styling

**Files:**
- `perfect_score.html` - Rich content with inline styles (40/40)
- `missing_inline_styles.html` - No inline styling (-points vary)

## Testing Workflow

### 1. Load Configuration
```
File → Open Configuration → Select legacy grader JSON
```

### 2. Select Test File
```
Browse → Navigate to appropriate test directory → Select HTML file
```

### 3. Execute Tests
```
▶ Run All Tests (quick validation)
🔍 Debug Mode (step-by-step)
```

### 4. Observe Results
- **Visual indicators** - Node colors in graph
- **Score display** - Points earned/total
- **Results tree** - Detailed pass/fail breakdown

## Expected Visual Results

### Perfect Score Files
- **All green nodes** ✅
- **100% score** in summary
- **All checkmarks** in results tree

### Targeted Failure Files
- **Mixed green/red nodes** 🟢🔴
- **Specific point deductions**
- **Clear failure messages** for missing elements

### Complete Failure Files
- **Mostly red nodes** ❌
- **Very low scores** (0-10%)
- **Multiple structural failures**

## Student Learning Simulation

These files simulate realistic progression:

1. **Complete Failure** - Student doesn't understand HTML basics
2. **Structural Issues** - Student knows some HTML but makes mistakes
3. **Missing Elements** - Student understands structure but forgets details
4. **Perfect Implementation** - Student follows all requirements correctly

## Usage Tips

### For Quick Testing
1. Use `perfect_score.html` files to verify grader functionality
2. Use targeted failure files to test specific validation logic
3. Use complete failure files to test error handling

### For Debug Mode Testing
1. Load a partial failure file
2. Enable debug mode
3. Step through tests to see incremental results
4. Watch node highlighting and result population

### For Comprehensive Validation
1. Test each grader with its full set of files
2. Verify score calculations match expected deductions
3. Confirm visual indicators update correctly
4. Check that results tree shows proper hierarchy

This organized structure provides systematic validation of all grader configurations and testing features! 🎯
