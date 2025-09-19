<!-- Last Updated: 2024-08-30 20:32:51.540438 -->
# Send Facebook WhatsApp Conversion

## Overview
The Send Facebook WhatsApp Conversion node tracks WhatsApp interactions as conversion events for Facebook ads. It helps optimize ad campaigns by reporting WhatsApp-based conversions.

## Category and Type
- **Category**: Integration
- **Type**: Action
- **Element Type**: Action

## Configuration Fields

### Event Details

#### Event Type
- **Field Type**: Select dropdown (required)
- **Options**:
  - WhatsApp Message
  - WhatsApp Lead
  - WhatsApp Purchase
  - Custom Event

#### WhatsApp Number
- **Field Type**: Text field (required)
- **Description**: Customer WhatsApp number

#### Conversation Value
- **Field Type**: Number field
- **Description**: Value of conversion

### Campaign Attribution

#### Campaign ID
- **Field Type**: Text field
- **Description**: Facebook campaign ID

#### Ad Set ID
- **Field Type**: Text field
- **Description**: Facebook ad set ID

#### Ad ID
- **Field Type**: Text field
- **Description**: Specific ad ID

## Variables Usage

### Input Variables
- `{{whatsapp_number}}`: Customer number
- `{{conversion_value}}`: Transaction value
- `{{campaign_data}}`: Campaign info

### Output Variables
- `{{event_sent}}`: Delivery status
- `{{attribution_id}}`: Attribution reference

## Common Use Cases

### 1. WhatsApp Orders
Track orders placed via WhatsApp from ad campaigns

### 2. Lead Generation
Report WhatsApp inquiries as leads

### 3. Customer Service
Track support conversions from ads

## Technical Notes
- Integrates with Facebook Conversions API
- Links WhatsApp to ad campaigns
- Supports custom event parameters
- Handles data privacy requirements

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
