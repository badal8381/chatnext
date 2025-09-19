<!-- Last Updated: 2024-08-30 20:32:52.019242 -->
# WhatsApp Raw Question

## Overview
The WhatsApp Raw Question node collects free-form text responses from WhatsApp users. It sends a question and waits for the user's text reply, storing it in a variable for use in the workflow.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Awaiting Action
- **Element Type**: Action
- **Is Chatbot Node**: Yes

## Configuration Fields

### Question
- **Field Type**: Textarea (required)
- **Description**: The question to ask the user
- **Supports**: Variables, formatting

### Answer Variable
- **Field Type**: Text field (required)
- **Description**: Variable name to store the user's response

### Validation
- **Field Type**: Checkbox
- **Description**: Enable answer validation

### Error Message
- **Field Type**: Text field
- **Visible When**: Validation enabled
- **Description**: Message shown when validation fails

## Best Practices
1. **Clear Configuration**: Set up node parameters clearly
2. **Error Handling**: Implement proper error handling
3. **Testing**: Test all workflow paths
4. **Documentation**: Document complex configurations
5. **Performance**: Consider performance implications

## Related Nodes
See other nodes in the same category for related functionality.

## Technical Notes
- Integrates with system APIs
- Handles asynchronous operations
- Maintains workflow state
- Supports error recovery
- Implements retry mechanisms

---

**Last Updated:** August 30, 2024 at 08:32:52 PM
