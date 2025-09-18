<!-- Last Updated: 2024-08-30 20:32:52.089143 -->
# WhatsApp Email Question

## Overview
The WhatsApp Email Question node collects and validates email addresses via WhatsApp. It sends a question asking for an email address and validates the response format before storing it, ensuring data quality in WhatsApp-based workflows.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Awaiting Action
- **Element Type**: Action
- **Is Chatbot Node**: Yes

## When to Use It
Use this node when you need to:
- Collect customer email addresses
- Validate email format via WhatsApp
- Build contact databases
- Enable email follow-ups
- Collect registration information
- Verify email addresses
- Create mailing lists
- Support multi-channel communication

## Configuration Fields

### Question
- **Field Type**: Textarea (required)
- **Description**: Question asking for email
- **Example**: "Please provide your email address"
- **Supports**: Variables and formatting

### Answer Variable
- **Field Type**: Text field (required)
- **Description**: Variable to store email address

### Validation Message
- **Field Type**: Text field
- **Default**: "Please enter a valid email address"
- **Description**: Message shown for invalid format

### Allow Multiple Attempts
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Allow retry on validation failure

### Timeout
- **Field Type**: Number field
- **Default**: 30 minutes
- **Description**: Wait timeout for response

## Variables Usage

### Input Variables
- `{{prompt_message}}`: Dynamic question text
- `{{validation_text}}`: Custom validation message

### Output Variables
- `{{email_variable}}`: Validated email address
- `{{email_domain}}`: Domain part of email
- `{{validation_attempts}}`: Number of attempts made

## Common Use Cases

### 1. Newsletter Signup
```
Question: "Enter your email for our newsletter"
Answer Variable: subscriber_email
Use: Add to mailing list
```

### 2. Order Confirmation
```
Question: "Provide email for order confirmation"
Answer Variable: customer_email
Use: Send invoice and updates
```

### 3. Account Registration
```
Question: "What's your email address?"
Answer Variable: user_email
Validation: Check for existing account
```

### 4. Support Ticket
```
Question: "Email for ticket updates?"
Answer Variable: contact_email
Use: Send ticket status updates
```

## Best Practices

1. **Clear Instructions**: Specify email format expected
2. **Validation Messages**: Provide helpful error messages
3. **Privacy**: Inform about email usage
4. **Duplicate Check**: Verify email uniqueness if needed
5. **Confirmation**: Consider sending verification email
6. **Format Examples**: Show example format

## Technical Notes
- Uses regex validation for email format
- Accepts standard email formats
- Case-insensitive validation
- Strips whitespace automatically
- Supports international domains
- Validates TLD existence

---

**Last Updated:** August 30, 2024 at 08:32:52 PM
