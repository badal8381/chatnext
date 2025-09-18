<!-- Last Updated: 2024-08-30 20:32:52.065785 -->
# WhatsApp Single Choice Question

## Overview
The WhatsApp Single Choice Question node presents multiple choice questions via WhatsApp with interactive buttons. It sends a question with up to 10 selectable options and waits for the user to choose one, enabling structured data collection through WhatsApp conversations.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Awaiting Action
- **Element Type**: Action
- **Is Chatbot Node**: Yes

## When to Use It
Use this node when you need to:
- Collect structured responses via WhatsApp
- Present menu options
- Conduct surveys or polls
- Guide users through decision trees
- Collect preferences
- Implement quick replies
- Create interactive flows
- Simplify user input

## Configuration Fields

### Question
- **Field Type**: Textarea (required)
- **Description**: The question to ask
- **Max Length**: 1024 characters
- **Supports**: Variables and emojis

### Options
- **Field Type**: List (required, 2-10 items)
- **Description**: Choice options for user
- **Max Options**: 10
- **Max Length**: 24 characters per option

### Answer Variable
- **Field Type**: Text field (required)
- **Description**: Variable to store selected option

### Footer Text
- **Field Type**: Text field (optional)
- **Description**: Additional context or instructions
- **Max Length**: 60 characters

### Timeout
- **Field Type**: Number field
- **Description**: Wait timeout in minutes
- **Default**: 30 minutes

## Variables Usage

### Input Variables
- `{{question_text}}`: Dynamic question content
- `{{option_list}}`: Dynamic options (if supported)

### Output Variables
- `{{answer_variable}}`: Selected option text
- `{{answer_index}}`: Index of selected option (0-based)
- `{{response_time}}`: Time taken to respond

## Common Use Cases

### 1. Customer Service Menu
```
Question: How can we help you today?
Options:
- Order Status
- Technical Support
- Billing Query
- Speak to Agent
Answer Variable: service_type
```

### 2. Satisfaction Survey
```
Question: How satisfied are you with our service?
Options:
- Very Satisfied
- Satisfied
- Neutral
- Dissatisfied
- Very Dissatisfied
Answer Variable: satisfaction_rating
```

### 3. Product Selection
```
Question: Which product are you interested in?
Options:
- Product A
- Product B
- Product C
- View All
Answer Variable: product_interest
```

### 4. Appointment Scheduling
```
Question: Select your preferred time slot:
Options:
- 9:00 AM
- 10:00 AM
- 11:00 AM
- 2:00 PM
- 3:00 PM
Answer Variable: appointment_time
```

### 5. Language Selection
```
Question: Choose your preferred language:
Options:
- English
- Spanish
- French
- German
Answer Variable: user_language
```

## Best Practices

1. **Clear Options**: Make options distinct and clear
2. **Option Length**: Keep options concise (max 24 chars)
3. **Logical Order**: Arrange options logically
4. **Complete Coverage**: Include all relevant options
5. **Fallback**: Provide "Other" option when needed
6. **Context**: Use footer for additional instructions
7. **Validation**: Validate response before proceeding

## Related Nodes
- **WhatsApp Question Raw**: For open-ended questions
- **WhatsApp Question Boolean**: For yes/no questions
- **Send Message WhatsApp**: For follow-up messages
- **Variable Filter**: For processing selections

## Technical Notes
- Uses WhatsApp Interactive Messages API
- Supports quick reply buttons
- Options displayed as interactive buttons
- Maintains conversation context
- Handles timeout scenarios
- Supports emoji in questions and options
- Tracks user interactions
- Mobile-optimized display

---

**Last Updated:** August 30, 2024 at 08:32:52 PM
