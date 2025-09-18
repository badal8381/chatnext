<!-- Last Updated: 2024-08-30 20:32:52.043582 -->
# WhatsApp Mobile Question

## Overview
The WhatsApp Mobile Question node collects and validates mobile phone numbers via WhatsApp. It ensures proper phone number format with country code validation for international compatibility.

## Category and Type
- **Category**: WhatsApp Messages
- **Type**: Awaiting Action
- **Element Type**: Action
- **Is Chatbot Node**: Yes

## Configuration Fields

### Question
- **Field Type**: Textarea (required)
- **Description**: Question asking for phone number
- **Example**: "Please provide your mobile number"
- **Supports**: Variables

### Answer Variable
- **Field Type**: Text field (required)
- **Description**: Variable to store phone number

### Country Code
- **Field Type**: Select dropdown
- **Description**: Expected country code
- **Default**: Auto-detect

### Validation Message
- **Field Type**: Text field
- **Default**: "Please enter a valid mobile number with country code"

### Format Example
- **Field Type**: Text field
- **Description**: Example format to show
- **Example**: "+1234567890"

## Common Use Cases
- Contact collection
- SMS verification setup
- Emergency contact
- Delivery contact
- Two-factor authentication
- Customer database

## Technical Notes
- Validates international formats
- Requires country code
- Strips formatting characters
- Validates number length
- Checks valid prefixes

---

**Last Updated:** August 30, 2024 at 08:32:52 PM
