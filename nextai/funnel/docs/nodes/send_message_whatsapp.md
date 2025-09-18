<!-- Last Updated: 2024-08-30 20:32:52.175273 -->
# Send WhatsApp Message

## Overview
The Send WhatsApp Message node sends text messages to WhatsApp users or groups. It supports rich text formatting, emojis, and variable interpolation for personalized messaging.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Action
- **Element Type**: Action

## Configuration Fields

### Message
- **Field Type**: Textarea (required)
- **Description**: The message content to send
- **Supports**: Variables, emojis, formatting

### To Number
- **Field Type**: Text field
- **Description**: Recipient's WhatsApp number (with country code)
- **Format**: +1234567890

## Common Use Cases
- Send welcome messages
- Order confirmations
- Status updates
- Automated responses
- Notification alerts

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
