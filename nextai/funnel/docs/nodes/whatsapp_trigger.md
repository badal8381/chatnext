<!-- Last Updated: 2024-08-30 20:32:51.702398 -->
# WhatsApp Trigger

## Overview
The WhatsApp Trigger node initiates workflows when WhatsApp messages are received. It can trigger on any message, first message only, or specific text patterns, enabling automated WhatsApp conversation flows and bot interactions.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Trigger
- **Element Type**: Trigger
- **Is Chatbot Node**: Yes

## Configuration Fields

### Trigger On Any Message
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Trigger workflow on any incoming WhatsApp message

### Trigger On First Message Only
- **Field Type**: Checkbox
- **Visible When**: Trigger On Any Message = true
- **Description**: Only trigger on the first message in a conversation

### Trigger On Text Match
- **Field Type**: Checkbox
- **Visible When**: Trigger On Any Message = false
- **Description**: Trigger only when message matches specific text

### Trigger Text
- **Field Type**: Text field (required when text match enabled)
- **Visible When**: Trigger On Text Match = true
- **Description**: Text to match (case insensitive)

## Created Variables
- `last_whatsapp_message`: Contains the message that triggered the workflow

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

**Last Updated:** August 30, 2024 at 08:32:51 PM
