<!-- Last Updated: 2024-08-30 20:32:51.265010 -->
# Single Choice Question

## Overview
The Single Choice Question node presents users with a multiple-choice question in the ChatNext Assistant interface, allowing them to select exactly one option from a predefined list. This node creates branching workflows where different user selections can lead to different paths in the funnel process. It's ideal for surveys, decision trees, and guided workflows.

## Category and Type
- **Category**: ChatNext Assistant
- **Type**: Action
- **Element Type**: Action

## When to Use It
Use this node when you need to:
- Present multiple choice questions
- Create branching workflows based on user selection
- Conduct surveys or polls
- Guide users through decision trees
- Collect categorical data
- Implement approval/rejection processes
- Route users to different paths based on choices
- Create interactive quizzes or assessments

## Configuration Fields

### Question Content
- **Question**: Textarea (required)
  - The question text to display to users
  - HTML format input supported
  - Fixed size with 3 rows
  - Can include formatting and variables
  - Supports `{{variable}}` interpolation

### Answer Options
- **Options**: Data grid (required, at least 1 option)
  - **Option**: Text field (required)
    - The text displayed as a choice option
    - Plain text format
    - Each option should be clear and distinct
    - Users will see these as clickable buttons or radio buttons

### Response Handling
- **Answer Variable**: Text field (required)
  - Name of variable where the selected answer will be stored
  - Description: "Name of variable where the answer from user to be stored into"
  - The variable will contain the selected option text

### Error Handling
- **Reply If Received Wrong Answer**: Text field (required)
  - Default: "please select from the options"
  - Message shown when user provides invalid input
  - Helps guide users back to valid choices

### Internal Configuration (hidden fields)
- **node_label**: Hidden field
  - Automatically calculated from question text
  - Default: "Single Choice Question"
  - Used for node display in the workflow builder

- **Output Handles Array Field**: Hidden field
  - Default: "options"
  - System field for managing multiple output paths

- **Output Handle Key Field**: Hidden field
  - Default: "option"
  - System field for routing based on selected option

## Variables Usage

### Input Variables
Use variables to make questions dynamic:
- `{{user_name}}`: Personalize questions
- `{{product_name}}`: Context-specific questions
- `{{previous_answer}}`: Reference earlier responses

### Output Variables
This node creates:
- **Answer Variable** (as specified): Contains the selected option text
- Available for use in subsequent nodes as `{{answer_variable_name}}`

### Example Variable Usage
```
Question: "How would you rate your experience with {{product_name}}, {{user_name}}?"
Options:
- Excellent
- Good
- Fair
- Poor

Answer stored in: {{satisfaction_rating}}
```

## Common Use Cases

### 1. Customer Satisfaction Survey
```
Question: "How satisfied are you with our service?"
Options:
- Very Satisfied
- Satisfied
- Neutral
- Dissatisfied
- Very Dissatisfied
Answer Variable: customer_satisfaction
```

### 2. Support Priority Level
```
Question: "What is the priority level of your issue?"
Options:
- Critical (System Down)
- High (Major Impact)
- Medium (Minor Impact)
- Low (General Inquiry)
Answer Variable: issue_priority
```

### 3. Product Interest Survey
```
Question: "Which product category interests you most?"
Options:
- Software Solutions
- Hardware Products
- Consulting Services
- Training Programs
Answer Variable: product_interest
```

### 4. Appointment Preference
```
Question: "What is your preferred appointment time?"
Options:
- Morning (9 AM - 12 PM)
- Afternoon (12 PM - 5 PM)
- Evening (5 PM - 8 PM)
- Weekend
Answer Variable: appointment_preference
```

### 5. Approval Workflow
```
Question: "Do you approve this request?"
Options:
- Approve
- Reject
- Request More Information
Answer Variable: approval_decision
```

### 6. Department Routing
```
Question: "Which department can best help you?"
Options:
- Sales
- Technical Support
- Billing
- General Inquiry
Answer Variable: department_selection
```

## Best Practices

### Question Design
1. **Clear and Concise**: Write questions that are easy to understand
2. **Neutral Tone**: Avoid leading or biased questions
3. **Single Concept**: Ask about one thing at a time
4. **Complete Options**: Include all reasonable answer choices
5. **Mutually Exclusive**: Ensure options don't overlap

### Option Configuration
1. **Descriptive Labels**: Use clear, specific option text
2. **Logical Order**: Arrange options in a logical sequence
3. **Balanced Choices**: Provide balanced positive/negative options
4. **Avoid "Other"**: When possible, include specific options instead
5. **Consistent Format**: Use consistent formatting across options

### Variable Management
1. **Descriptive Names**: Use clear variable names like "satisfaction_rating"
2. **Consistent Naming**: Follow naming conventions across your workflow
3. **Document Variables**: Keep track of what each variable stores
4. **Validation**: Consider validating answers in subsequent nodes

### User Experience
1. **Context**: Provide enough context for users to make informed choices
2. **Progress**: Show progress in multi-question sequences
3. **Error Messages**: Use helpful, encouraging error messages
4. **Accessibility**: Ensure options are accessible to all users

### Workflow Design
1. **Branching Logic**: Plan different paths for different answers
2. **Default Paths**: Consider what happens with unexpected inputs
3. **Loop Prevention**: Avoid creating infinite loops with error handling
4. **Testing**: Test all possible answer paths thoroughly

## Related Nodes
- **Assistant Message**: For providing context before questions
- **Assistant Multi Actions**: For more complex action-based choices
- **Assistant Text Question**: For open-ended follow-up questions
- **Variable Filter**: For processing or transforming answers
- **Trigger Funnel**: For starting different processes based on answers
- **Assistant Form Question**: For collecting structured additional information
- **Send Notification**: For notifying about specific answer choices
- **Data to Doc**: For saving survey responses
- **ChatGPT Message**: For AI-powered follow-up based on answers

## Technical Notes
- Creates multiple output handles automatically based on options
- Each option can lead to a different workflow path
- Supports both button-style and radio button interfaces
- Answer validation ensures users select from available options
- Error handling redirects users back to the question
- Integrates seamlessly with ChatNext Assistant interface
- Supports mobile and desktop interfaces
- Can handle dynamic option lists through variables
- Automatically logs user selections for analytics
- Supports internationalization for multi-language options

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
