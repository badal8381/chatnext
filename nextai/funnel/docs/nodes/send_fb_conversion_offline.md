<!-- Last Updated: 2024-08-30 20:32:51.562425 -->
# Send Facebook Offline Conversion

## Overview
The Send Facebook Offline Conversion node sends offline conversion events to Facebook for ad optimization. It tracks offline actions like in-store purchases or phone orders, connecting them to Facebook ad campaigns.

## Category and Type
- **Category**: Integration
- **Type**: Action
- **Element Type**: Action

## Configuration Fields

### Event Configuration

#### Event Name
- **Field Type**: Select dropdown (required)
- **Options**: Purchase, Lead, CompleteRegistration, Custom
- **Description**: Conversion event type

#### Event Time
- **Field Type**: DateTime field
- **Default**: Current time
- **Description**: When conversion occurred

#### Event Value
- **Field Type**: Number field
- **Description**: Conversion value (revenue)

#### Currency
- **Field Type**: Select dropdown
- **Default**: USD
- **Description**: Currency code

### Customer Information

#### Email Hash
- **Field Type**: Text field
- **Description**: SHA256 hashed email

#### Phone Hash
- **Field Type**: Text field
- **Description**: SHA256 hashed phone

#### External ID
- **Field Type**: Text field
- **Description**: Customer identifier

### Attribution

#### Event Source URL
- **Field Type**: Text field
- **Description**: Source URL if applicable

#### Order ID
- **Field Type**: Text field
- **Description**: Unique order identifier

## Variables Usage

### Input Variables
- `{{customer_email}}`: For hashing
- `{{order_value}}`: Conversion value
- `{{order_id}}`: Order reference

### Output Variables
- `{{conversion_sent}}`: Success status
- `{{event_id}}`: Facebook event ID

## Common Use Cases

### 1. Offline Purchase
```
Event: Purchase
Value: {{order_total}}
Customer: {{customer_data}}
Track ROI from ads
```

### 2. Phone Orders
```
Event: Purchase
Source: Phone
Link to ad campaigns
```

### 3. Store Visits
```
Event: Custom (StoreVisit)
Track foot traffic from ads
```

## Best Practices

1. **Data Privacy**: Hash PII properly
2. **Event Deduplication**: Use unique order IDs
3. **Timing**: Send events promptly
4. **Value Accuracy**: Report accurate values
5. **Testing**: Use test events first
6. **Compliance**: Follow privacy laws

## Technical Notes
- Uses Facebook Conversions API
- Requires access token setup
- Hashes customer data for privacy
- Supports batch event sending
- Implements retry logic
- Handles rate limiting

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
