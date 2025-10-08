<!-- Last Updated: 2024-08-30 20:32:51.994043 -->

# WhatsApp Yes/No Question

## Overview

The WhatsApp Yes/No Question node asks binary questions via WhatsApp with button-based responses. It provides a simple
way to collect yes/no decisions through interactive buttons.

## Category and Type

- **Category**: WhatsApp Messages
- **Type**: Awaiting Action
- **Element Type**: Action
- **Is Chatbot Node**: Yes

## Configuration Fields

### Question

- **Field Type**: Textarea (required)
- **Description**: Yes/no question to ask
- **Example**: "Do you want to receive updates?"
- **Supports**: Variables

### Answer Variable

- **Field Type**: Text field (required)
- **Description**: Variable to store response (true/false)

### Yes Button Text

- **Field Type**: Text field
- **Default**: "Yes"
- **Max Length**: 20 characters

### No Button Text

- **Field Type**: Text field
- **Default**: "No"
- **Max Length**: 20 characters

### Timeout

- **Field Type**: Number field
- **Default**: 30 minutes

## Output Handles

This node has **two output handles** for branching based on the user's response:

- **Yes Handle** (bottom): Workflow continues here if user selects "Yes"
- **No Handle** (bottom): Workflow continues here if user selects "No"

## Common Use Cases

- Confirmations
- Opt-in/opt-out
- Agreement acceptance
- Continue/stop decisions
- Preference settings
- Quick surveys

## Technical Notes

- Uses interactive button messages
- Returns boolean value
- Supports custom button labels
- Mobile-optimized display
- Clear visual buttons

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
