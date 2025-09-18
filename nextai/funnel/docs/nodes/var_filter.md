<!-- Last Updated: 2025-01-23 18:22:14.030562 -->
# Variable Filter

## Overview
The Variable Filter node filters and transforms variables using JavaScript expressions. It provides powerful data manipulation capabilities including conditional logic, array operations, object transformations, and complex calculations within your workflow.

## Category and Type
- **Category**: Utility
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Transform data between different formats
- Apply conditional logic to variables
- Perform calculations on numeric values
- Filter arrays or objects
- Create new variables from existing ones
- Format strings or dates
- Validate and clean data
- Implement business logic

## Configuration Fields

### JavaScript Expression
- **Field Type**: Code editor (required)
- **Language**: JavaScript
- **Description**: JavaScript code to transform variables
- **Access**: All workflow variables available

### Output Variable
- **Field Type**: Text field (required)
- **Description**: Name of variable to store result

## Variables Usage

### Input Variables
All workflow variables are accessible in the JavaScript context:
- `{{variable_name}}`: Direct variable access
- Arrays, objects, strings, numbers all supported

### Output Variables
- Creates or updates the specified output variable
- Can output any JavaScript type (string, number, object, array, boolean)

## Common Use Cases

### 1. Data Transformation
```javascript
// Convert array to comma-separated string
return items.join(', ');

// Parse JSON string
return JSON.parse(jsonString);

// Format date
return new Date(dateString).toLocaleDateString();
```

### 2. Conditional Logic
```javascript
// Return different values based on condition
if (status === 'approved') {
  return 'Process payment';
} else {
  return 'Pending review';
}
```

### 3. Array Operations
```javascript
// Filter array
return items.filter(item => item.status === 'active');

// Map transformation
return users.map(user => ({
  name: user.full_name,
  email: user.email_id
}));
```

### 4. Calculations
```javascript
// Calculate total
return items.reduce((sum, item) => sum + item.amount, 0);

// Percentage calculation
return (completed / total) * 100;
```

### 5. String Manipulation
```javascript
// Format template
return `Hello ${userName}, your order #${orderId} is ready`;

// Extract domain from email
return email.split('@')[1];
```

## Best Practices

1. **Error Handling**: Use try-catch for robust error handling
2. **Validation**: Validate inputs before processing
3. **Type Checking**: Check variable types to prevent errors
4. **Performance**: Avoid complex operations on large datasets
5. **Readability**: Write clear, commented code
6. **Testing**: Test with various input scenarios
7. **Security**: Avoid eval() or executing user input

## Related Nodes
- **Execute Python**: For Python-based transformations
- **Data to Doc**: For document creation from variables
- **ChatGPT Message**: For AI-based transformations
- **Text Intent Detection**: For NLP-based filtering
- **Split Array**: For array processing

## Technical Notes
- Runs in sandboxed JavaScript environment
- Supports ES6+ JavaScript features
- Automatic type conversion where applicable
- Variables persist across workflow execution
- Supports async operations with promises
- Error messages included in workflow logs

---

**Last Updated:** January 23, 2025 at 06:22:14 PM
