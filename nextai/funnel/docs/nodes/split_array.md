<!-- Last Updated: 2024-08-30 20:32:51.445072 -->
# Split Array

## Overview
The Split Array node splits an array variable into individual items for parallel processing. It creates child tasks for each array element, enabling batch operations and parallel workflow execution.

## Category and Type
- **Category**: Utility
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Process array items in parallel
- Perform batch operations
- Send individual messages to multiple recipients
- Process list of records separately
- Create multiple documents from array
- Distribute workload
- Implement map-reduce patterns

## Configuration Fields

### Array Variable
- **Field Type**: Text field (required)
- **Description**: Name of array variable to split
- **Format**: Variable name without {{}}

### Item Variable
- **Field Type**: Text field (required)
- **Description**: Variable name for each item
- **Default**: "item"

### Index Variable
- **Field Type**: Text field (optional)
- **Description**: Variable name for item index
- **Default**: "index"

### Parallel Processing
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Process items in parallel vs sequential

### Batch Size
- **Field Type**: Number
- **Description**: Number of items to process per batch
- **Default**: No limit

## Variables Usage

### Input Variables
- `{{array_variable}}`: The array to split
- Must be valid array/list

### Output Variables
For each iteration:
- `{{item}}`: Current array element
- `{{index}}`: Current element index (0-based)
- `{{array_length}}`: Total array size

## Common Use Cases

### 1. Send Emails to Multiple Recipients
```
Array Variable: email_list
Item Variable: recipient_email
Use: Send individual personalized emails
```

### 2. Process Order Items
```
Array Variable: order_items
Item Variable: current_item
Use: Calculate pricing for each item
```

### 3. Bulk Document Creation
```
Array Variable: records_to_create
Item Variable: record_data
Use: Create documents from each record
```

## Best Practices

1. **Array Validation**: Ensure variable is an array
2. **Error Handling**: Handle empty arrays
3. **Performance**: Consider batch size for large arrays
4. **Parallel Limits**: Limit parallel execution for resource-intensive operations
5. **Variable Naming**: Use descriptive variable names
6. **Testing**: Test with different array sizes

## Technical Notes
- Creates separate workflow branches for each item
- Supports nested arrays
- Handles various data types as array elements
- Maintains workflow context for each branch
- Error in one branch doesn't affect others
- Supports array modification during iteration

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
