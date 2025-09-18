<!-- Last Updated: 2024-08-30 20:32:51.121952 -->
# Execute Python

## Overview
The Execute Python node executes custom Python code within the workflow. It provides full Python capabilities for complex data processing, system operations, API calls, and integration with the Frappe framework.

## Category and Type
- **Category**: Utility
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Perform complex data processing
- Access Frappe framework functions
- Make external API calls
- Execute system operations
- Implement custom business logic
- Process files or databases
- Generate reports or analytics
- Integrate with Python libraries

## Configuration Fields

### Python Code
- **Field Type**: Code editor (required)
- **Language**: Python
- **Description**: Python code to execute
- **Context**: Has access to frappe module and workflow variables

### Return Variable
- **Field Type**: Text field (optional)
- **Description**: Variable to store return value

## Variables Usage

### Input Variables
- All workflow variables available as Python variables
- Access via variable name directly
- `frappe`: Frappe framework module available
- `doc`: Current document context (if applicable)

### Output Variables
- Return value stored in specified variable
- Can return any Python type
- Multiple values via dictionary return

## Common Use Cases

### 1. Database Operations
```python
# Query database
customers = frappe.get_all('Customer',
    filters={'status': 'Active'},
    fields=['name', 'email'])
return customers

# Update records
frappe.db.set_value('Task', task_id, 'status', 'Completed')
frappe.db.commit()
```

### 2. API Integration
```python
import requests

response = requests.post('https://api.example.com/webhook',
    json={'order_id': order_id, 'status': status})
return response.json()
```

### 3. Data Processing
```python
import pandas as pd

# Process CSV data
df = pd.DataFrame(data_list)
summary = df.groupby('category').sum()
return summary.to_dict()
```

### 4. File Operations
```python
import os
import json

# Read and process file
with open(file_path, 'r') as f:
    data = json.load(f)

# Transform data
processed = transform_data(data)

# Write result
with open(output_path, 'w') as f:
    json.dump(processed, f)
```

### 5. Business Logic
```python
# Calculate commission
def calculate_commission(sales_amount, rate_tier):
    if rate_tier == 'gold':
        return sales_amount * 0.15
    elif rate_tier == 'silver':
        return sales_amount * 0.10
    else:
        return sales_amount * 0.05

commission = calculate_commission(amount, customer_tier)
return {'commission': commission, 'net_amount': amount - commission}
```

## Best Practices

1. **Error Handling**: Always use try-except blocks
2. **Imports**: Import required modules at the top
3. **Database**: Use frappe.db methods for database operations
4. **Transactions**: Commit database changes explicitly
5. **Security**: Validate and sanitize inputs
6. **Performance**: Optimize for large datasets
7. **Documentation**: Comment complex logic
8. **Testing**: Test with edge cases

## Related Nodes
- **Variable Filter**: For JavaScript transformations
- **Frappe Exec Dotted Path**: For calling specific Frappe functions
- **Data to Doc**: For document operations
- **Call API**: For simple API calls
- **Text Intent Detection**: For ML operations

## Technical Notes
- Runs in Frappe Python environment
- Has access to all installed Python packages
- Supports async operations
- Database transactions are managed
- Errors are logged in workflow history
- Memory and execution time limits apply
- Security restrictions on system operations

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
