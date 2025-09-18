<!-- Last Updated: 2025-01-23 18:16:22.517004 -->
# ChatNext Assistant Text Question

## Overview
The ChatNext Assistant Text Question node collects text input from users through the ChatNext assistant interface. It presents a question and waits for the user's text response, with optional validation to ensure data quality. This is one of the most commonly used nodes for interactive data collection in ChatNext workflows.

**Category**: ChatNext Assistant
**Type**: Action Node (Awaiting)
**Label**: Assistant Question

## When to Use
Use the ChatNext Assistant Text Question node when you need to:
- Collect text responses from users
- Gather information like names, descriptions, or feedback
- Ask open-ended questions
- Collect email addresses with validation
- Get numeric input with validation
- Capture user preferences or comments
- Collect data that needs regex validation
- Build conversational workflows
- Create interactive forms step-by-step
- Validate user input before proceeding

## Configuration Fields

### 1. Question
**Field Type**: Text Area (3 rows)
**Required**: Yes
**Default**: Empty
**Input Format**: HTML

**Description**: The question or prompt to display to the user.

**Variable Usage**:
```
Hello {{user_name}}, what is your email address?
Please describe your issue with {{product_name}}
Enter the invoice number for order {{order_id}}
```

**Best Practices**:
- Be clear and specific about what information you need
- Provide context when necessary
- Use friendly, conversational tone
- Include format hints (e.g., "Enter date as MM/DD/YYYY")
- Keep questions concise but informative

**Examples**:
- "What is your full name?"
- "Please provide your phone number (including country code)"
- "Describe the issue you're experiencing"
- "Enter your employee ID"
- "What is your preferred delivery address?"

### 2. Render as Html
**Field Type**: Checkbox
**Required**: No
**Default**: False

**Description**: Enable HTML rendering for the question text.

**⚠️ Warning**: When enabled, displays warning: "Rendering as Html might be harmful. use this only if necessary."

**When to Enable**:
- Need formatted text (bold, italic, lists)
- Want to include links
- Need to display structured content
- Want to use colors or styling

**Security Note**: Only enable if you trust the content source. HTML rendering can pose security risks if user-generated content is included.

**HTML Examples**:
```html
<h3>Contact Information</h3>
<p>Please provide your <strong>primary email</strong> address:</p>

<ul>
  <li>Must be a valid email</li>
  <li>Will be used for notifications</li>
</ul>
```

### 3. HTML Warning (Conditional)
**Field Type**: HTML Element
**Visible When**: Render as Html = True
**Content**: Warning message about HTML rendering risks

### 4. Answer Variable
**Field Type**: Text Field
**Required**: Yes
**Default**: Empty

**Description**: Name of the variable where the user's answer will be stored.

**Naming Conventions**:
- Use descriptive names: `user_email`, `feedback_text`, `phone_number`
- No spaces or special characters
- Use underscore for multi-word: `delivery_address`
- Be consistent across workflow

**Usage in Later Nodes**:
```
{{user_email}} - Access the stored answer
{{feedback_text}} - Use in email body
{{phone_number}} - Pass to CRM system
```

### 5. Validate Answer
**Field Type**: Checkbox
**Required**: No
**Default**: False

**Description**: Enable validation of user input.

**When to Enable**:
- Need specific format (email, number)
- Want to ensure data quality
- Prevent invalid submissions
- Enforce business rules

### 6. Reply If Received Wrong Answer (Conditional)
**Field Type**: Text Field
**Required**: Yes (when validation enabled)
**Default**: "Please enter a valid answer."
**Visible When**: Validate Answer = True

**Description**: Message shown when validation fails.

**Customization Examples**:
- "Please enter a valid email address (e.g., user@example.com)"
- "Phone number must include country code (e.g., +1234567890)"
- "Please enter a number between 1 and 100"
- "Invalid format. Please use MM/DD/YYYY"
- "Employee ID must be 6 digits"

### 7. Validation Type (Conditional)
**Field Type**: Select (Dropdown)
**Required**: Yes (when validation enabled)
**Visible When**: Validate Answer = True
**Options**: Number, Email, Regex

**Description**: Type of validation to apply.

**Options Explained**:

**Number**:
- Validates numeric input
- Accepts integers and decimals
- Rejects alphabetic characters
- Use for: quantities, IDs, amounts

**Email**:
- Validates email format
- Checks for @ symbol and domain
- Standard email validation
- Use for: email addresses

**Regex**:
- Custom pattern matching
- Most flexible option
- Requires regex pattern
- Use for: custom formats, codes, IDs

### 8. Regex (Conditional)
**Field Type**: Text Field
**Required**: Yes (when validation type is Regex)
**Visible When**: Validation Type = regex

**Description**: Regular expression pattern for validation.

**Common Patterns**:

**Phone Numbers**:
```regex
^\+?[1-9]\d{1,14}$  # International format
^\d{3}-\d{3}-\d{4}$  # US format (123-456-7890)
```

**Postal/ZIP Codes**:
```regex
^\d{5}(-\d{4})?$  # US ZIP code
^[A-Z]\d[A-Z] \d[A-Z]\d$  # Canadian postal code
```

**Custom IDs**:
```regex
^EMP\d{6}$  # Employee ID (EMP followed by 6 digits)
^INV-\d{4}-\d{2}$  # Invoice (INV-2024-01)
^[A-Z]{2}\d{8}$  # Product code (AB12345678)
```

**Dates**:
```regex
^\d{2}/\d{2}/\d{4}$  # MM/DD/YYYY
^\d{4}-\d{2}-\d{2}$  # YYYY-MM-DD
```

## Variables Available

### Input Variables
The node can access all workflow variables:
- `{{doc}}` - Current document context
- `{{user}}` - User information
- `{{trigger_data}}` - Data from workflow trigger
- Custom variables from previous nodes

### Output Variables
**Primary Output**: Stored in the specified answer variable
- Contains the validated text input from user
- Available for all subsequent nodes
- Can be used in conditions and routing

**Example Usage**:
If answer variable is `customer_email`:
```
{{customer_email}} - Use in email nodes
{{customer_email}} - Store in database
{{customer_email}} - Display in messages
```

## Common Use Cases

### 1. Email Collection with Validation
```
Question: "Please provide your email address for order updates"
Render as HTML: No
Answer Variable: customer_email
Validate Answer: Yes
Validation Type: Email
Wrong Answer Reply: "Please enter a valid email address (e.g., name@company.com)"
```

### 2. Feedback Collection
```
Question: "How was your experience with our service today?"
Render as HTML: No
Answer Variable: service_feedback
Validate Answer: No
```

### 3. Employee ID Validation
```
Question: "Enter your 6-digit employee ID"
Answer Variable: employee_id
Validate Answer: Yes
Validation Type: Regex
Regex: ^[0-9]{6}$
Wrong Answer Reply: "Employee ID must be exactly 6 digits"
```

### 4. Phone Number Collection
```
Question: "What's the best phone number to reach you?"
Answer Variable: contact_phone
Validate Answer: Yes
Validation Type: Regex
Regex: ^\+?[1-9]\d{1,14}$
Wrong Answer Reply: "Please enter a valid phone number with country code"
```

### 5. Order Number Lookup
```
Question: "Enter your order number (starts with ORD-)"
Answer Variable: order_number
Validate Answer: Yes
Validation Type: Regex
Regex: ^ORD-\d{6}$
Wrong Answer Reply: "Order number must be in format ORD-123456"
```

## Best Practices

### 1. Question Design
- **Be Specific**: Clear about what you're asking
- **Provide Context**: Why you need the information
- **Format Hints**: Show expected format
- **Keep Simple**: One question at a time

### 2. Validation Strategy
- **Always Validate**: Critical data (emails, IDs)
- **User-Friendly Messages**: Clear error messages
- **Test Patterns**: Test regex thoroughly
- **Consider Edge Cases**: International formats

### 3. Variable Management
- **Descriptive Names**: Clear variable names
- **Consistent Naming**: Same pattern throughout
- **Document Usage**: Note where variables are used
- **Avoid Overwriting**: Unique names for each question

### 4. User Experience
- **Progressive Disclosure**: Ask essential questions first
- **Helpful Errors**: Specific validation messages
- **Examples**: Show format examples
- **Allow Corrections**: Let users retry

## Integration Examples

### Sequential Questions
```
Text Question (Name) →
Text Question (Email) →
Text Question (Phone) →
Create Contact Record
```

### Conditional Routing
```
Text Question (Issue Type) →
Conditional Node →
  If "technical" → Technical Support Flow
  If "billing" → Billing Support Flow
  If "general" → General Support Flow
```

### Data Collection Form
```
Text Question 1 → Store in var1
Text Question 2 → Store in var2
Text Question 3 → Store in var3
Create Document with all variables
```

## Troubleshooting

### User Input Not Stored
**Possible Causes**:
1. Variable name has spaces or special characters
2. Variable name conflicts with system variables
3. Validation failing silently

**Solutions**:
- Use underscore instead of spaces
- Check variable isn't reserved
- Test without validation first

### Validation Always Fails
**Possible Causes**:
1. Regex pattern incorrect
2. Validation type mismatch
3. Extra whitespace in input

**Solutions**:
- Test regex pattern online
- Verify validation type selection
- Trim whitespace in processing

### HTML Not Rendering
**Possible Causes**:
1. Checkbox not enabled
2. Invalid HTML syntax
3. Security restrictions

**Solutions**:
- Enable "Render as HTML"
- Validate HTML syntax
- Check security settings

## Advanced Usage

### Multi-Language Support
```html
<div>
  <p>{{language == 'es' ? 'Por favor, ingrese su correo' : 'Please enter your email'}}</p>
</div>
```

### Dynamic Validation
Use variables in regex pattern:
```
Regex: {{validation_pattern}}
Where validation_pattern is set based on country/region
```

### Conditional Questions
Chain questions based on previous answers:
```
If {{answer1}} contains "business":
  → Ask for company name
Else:
  → Ask for personal details
```

## Limitations

1. **Text Only**: Cannot collect files or images
2. **Single Input**: One text field per node
3. **No Rich Text**: User cannot format their input
4. **Synchronous**: Waits for user response
5. **No Multi-line**: For longer text, use textarea-type nodes

## Related Nodes

- **ChatNext Assistant Form Question**: For complex forms
- **ChatNext Assistant Question Single Choice**: For predefined options
- **ChatNext Assistant Multi Actions**: For button selections
- **ChatNext Assistant AI Q&A Agent**: For conversational input
- **WhatsApp Question Nodes**: Similar for WhatsApp channel

## Security Considerations

1. **HTML Rendering**: Use cautiously with user content
2. **Input Sanitization**: Validate and sanitize all input
3. **PII Handling**: Be careful with sensitive data
4. **Storage**: Consider encryption for sensitive answers
5. **Regex Safety**: Avoid overly complex patterns that could cause delays

---

**Last Updated:** January 23, 2025 at 06:16:22 PM
