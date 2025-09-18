<!-- Last Updated: 2024-08-30 20:32:51.005661 -->
# Create Funnel Trigger Link

## Overview
The Create Funnel Trigger Link node generates unique URLs that trigger funnel workflows when accessed. These links enable external systems, email campaigns, or users to start workflows through web access.

## Category and Type
- **Category**: Funnel
- **Type**: Action
- **Element Type**: Action

## Configuration Fields

### Link Configuration

#### Target Funnel
- **Field Type**: Select dropdown (required)
- **Description**: Funnel to trigger
- **Source**: Available funnels

#### Link Type
- **Field Type**: Select dropdown
- **Options**:
  - One-time use
  - Multi-use
  - Time-limited
- **Default**: Multi-use

#### Expiration
- **Field Type**: DateTime field
- **Visible When**: Link Type = "Time-limited"
- **Description**: Link expiration date

### Parameters

#### Pass Parameters
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Allow URL parameters

#### Pre-defined Parameters
- **Field Type**: Key-value pairs
- **Description**: Parameters to include
- **Format**: param_name: value

#### Secure Link
- **Field Type**: Checkbox
- **Default**: false
- **Description**: Generate signed secure link

### Tracking

#### Track Clicks
- **Field Type**: Checkbox
- **Default**: true
- **Description**: Track link usage

#### Redirect After
- **Field Type**: Text field
- **Description**: URL to redirect after trigger
- **Optional**: Can show success message instead

## Variables Usage

### Input Variables
- `{{funnel_name}}`: Target funnel
- `{{link_parameters}}`: Dynamic parameters
- `{{expiry_date}}`: Link expiration

### Output Variables
- `{{trigger_link}}`: Generated URL
- `{{link_id}}`: Unique link identifier
- `{{short_link}}`: Shortened URL (if enabled)

## Common Use Cases

### 1. Email Campaign Links
```
Target Funnel: Lead Capture
Parameters: source=email, campaign={{campaign_id}}
Track Clicks: true
Generate unique links per recipient
```

### 2. QR Code Triggers
```
Target Funnel: Event Check-in
Link Type: Multi-use
Parameters: event={{event_id}}
Generate QR code from link
```

### 3. Payment Confirmation
```
Target Funnel: Payment Success
Link Type: One-time use
Secure Link: true
Redirect: Thank you page
```

### 4. Survey Links
```
Target Funnel: Customer Survey
Parameters: customer={{customer_id}}
Time-limited: 7 days
Track responses
```

### 5. Onboarding Links
```
Target Funnel: User Onboarding
Link Type: One-time use
Parameters: user={{user_email}}
Secure: true
```

## Best Practices

1. **Security**: Use secure links for sensitive workflows
2. **Expiration**: Set appropriate expiration times
3. **Tracking**: Monitor link usage and performance
4. **Parameters**: Validate parameters in target funnel
5. **Error Handling**: Handle invalid/expired links
6. **Short URLs**: Consider URL shortening for sharing
7. **Testing**: Test links before distribution

## Technical Notes
- Generates unique UUID-based links
- Supports URL parameter passing
- Implements link signing for security
- Tracks click analytics
- Handles link expiration
- Supports custom domains
- Provides link management interface
- Integrates with URL shorteners

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
