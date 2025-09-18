<!-- Last Updated: 2024-08-30 20:32:51.355968 -->
# Call API

## Overview
The Call API node enables workflows to interact with external services and APIs, allowing you to send HTTP requests, receive responses, and integrate third-party services into your automation. This powerful node supports all standard HTTP methods and can handle complex authentication, headers, and payloads.

**Category**: Utilities
**Type**: Action Node
**Label**: Call API

## When to Use
Use the Call API node when you need to:
- Integrate with third-party services (CRM, ERP, payment gateways)
- Send data to external webhooks
- Fetch data from external APIs
- Trigger actions in other systems
- Synchronize data between systems
- Validate information against external sources
- Send notifications through external services
- Process payments or transactions
- Get real-time data (weather, stock prices, exchange rates)
- Submit forms to external services

## Configuration Fields

### 1. API URL
**Field Type**: Text Field
**Required**: Yes
**Default**: Empty

**Description**: The complete URL endpoint for the API call.

**How It Works**:
- Enter the full URL including protocol (http:// or https://)
- Can include path parameters and query strings
- Supports both internal and external APIs
- URL is validated before execution

**Variable Usage**:
Build dynamic URLs using variables:
- `https://api.service.com/users/{{user_id}}`
- `{{base_url}}/api/v1/{{endpoint}}`
- `https://api.company.com/orders?status={{order_status}}&date={{date}}`
- `{{webhook_url}}?token={{api_token}}`

**URL Examples**:

**External APIs**:
```
https://api.stripe.com/v1/charges
https://api.sendgrid.com/v3/mail/send
https://api.slack.com/api/chat.postMessage
https://jsonplaceholder.typicode.com/posts
```

**Internal APIs**:
```
https://erp.company.com/api/resource/Sales Order
{{internal_api_base}}/api/method/custom_app.api.get_data
http://localhost:8000/api/webhook
```

**With Parameters**:
```
https://api.service.com/search?q={{search_term}}&limit=10
https://api.weather.com/forecast?city={{city}}&units=metric
{{api_base}}/users/{{user_id}}/orders?status=pending
```

**Best Practices**:
- Always use HTTPS for sensitive data
- Store base URLs in variables for easy maintenance
- Validate URL format before using
- URL encode special characters in parameters
- Use environment-specific URLs (dev, staging, prod)

### 2. Method
**Field Type**: Select (Dropdown)
**Required**: Yes
**Default**: GET
**Options**: GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS

**Description**: The HTTP method for the request.

**Method Descriptions**:

**GET** - Retrieve data
- Used for fetching information
- Should not modify server state
- Parameters sent in URL
- Cacheable
```
Example: Get user details
URL: https://api.example.com/users/123
```

**POST** - Create new resource
- Send data in request body
- Creates new records
- Not idempotent
```
Example: Create new order
URL: https://api.example.com/orders
Body: {"product": "ABC", "quantity": 5}
```

**PUT** - Update/Replace entire resource
- Replaces complete resource
- Idempotent operation
```
Example: Update user profile
URL: https://api.example.com/users/123
Body: Complete user object
```

**PATCH** - Partial update
- Updates specific fields
- More efficient than PUT
```
Example: Update order status
URL: https://api.example.com/orders/456
Body: {"status": "shipped"}
```

**DELETE** - Remove resource
- Deletes specified resource
- Usually returns 204 No Content
```
Example: Delete a record
URL: https://api.example.com/records/789
```

**HEAD** - Get headers only
- Like GET but without body
- Used for checking existence
```
Example: Check if file exists
URL: https://api.example.com/files/document.pdf
```

**OPTIONS** - Get allowed methods
- Returns permitted operations
- Used for CORS preflight
```
Example: Check API capabilities
URL: https://api.example.com/resource
```

### 3. Payload (json)
**Field Type**: Auto-Complete Custom Component
**Required**: Yes (can be empty object {})
**Default**: {}

**Description**: The JSON data to send with the request (for POST, PUT, PATCH).

**How It Works**:
- Must be valid JSON format
- Sent in request body
- Not used for GET requests (typically)
- Supports nested objects and arrays

**Variable Usage in Payload**:
```json
{
  "customer_id": "{{doc.customer}}",
  "order_total": {{doc.grand_total}},
  "items": {{items_array}},
  "metadata": {
    "workflow": "{{workflow_name}}",
    "triggered_by": "{{trigger_user_id}}",
    "timestamp": "{{current_timestamp}}"
  }
}
```

**Common Payload Examples**:

**Create Customer**:
```json
{
  "name": "{{customer_name}}",
  "email": "{{customer_email}}",
  "phone": "{{customer_phone}}",
  "address": {
    "street": "{{address_line1}}",
    "city": "{{city}}",
    "country": "{{country}}"
  }
}
```

**Send Notification**:
```json
{
  "to": ["{{recipient_email}}"],
  "subject": "Order {{order_id}} Confirmed",
  "body": "Your order has been confirmed and will be delivered by {{delivery_date}}",
  "template_id": "order_confirmation",
  "variables": {
    "order_number": "{{order_id}}",
    "amount": {{order_total}}
  }
}
```

**Update Status**:
```json
{
  "id": "{{record_id}}",
  "status": "{{new_status}}",
  "updated_by": "{{user}}",
  "notes": "{{status_notes}}"
}
```

**Complex Nested Structure**:
```json
{
  "transaction": {
    "type": "payment",
    "amount": {{amount}},
    "currency": "{{currency}}",
    "customer": {
      "id": "{{customer_id}}",
      "email": "{{email}}"
    },
    "line_items": {{line_items_json}},
    "metadata": {
      "order_id": "{{order_id}}",
      "invoice_id": "{{invoice_id}}"
    }
  }
}
```

### 4. Headers
**Field Type**: Auto-Complete Custom Component
**Required**: No
**Default**: {}

**Description**: HTTP headers to send with the request.

**Common Headers**:

**Authentication**:
```json
{
  "Authorization": "Bearer {{api_token}}",
  "X-API-Key": "{{api_key}}",
  "X-Auth-Token": "{{auth_token}}"
}
```

**Content Type**:
```json
{
  "Content-Type": "application/json",
  "Accept": "application/json",
  "Accept-Language": "en-US"
}
```

**Custom Headers**:
```json
{
  "X-Request-ID": "{{request_uuid}}",
  "X-Client-ID": "{{client_id}}",
  "X-Webhook-Signature": "{{computed_signature}}"
}
```

**Complete Example**:
```json
{
  "Authorization": "Bearer {{access_token}}",
  "Content-Type": "application/json",
  "Accept": "application/json",
  "X-API-Version": "2.0",
  "X-Request-Source": "Workflow Automation",
  "User-Agent": "FunnelWorkflow/1.0"
}
```

### 5. Response Variable
**Field Type**: Text Field
**Required**: No
**Default**: Empty

**Description**: Variable name to store the API response for use in subsequent nodes.

**How It Works**:
- Response is stored as JSON object
- Can be accessed in later nodes
- Includes status code, headers, and body
- Variable name should be descriptive

**Variable Naming**:
- Use descriptive names: `customer_data`, `payment_response`
- Avoid spaces and special characters
- Use underscore for multi-word: `order_details`
- Consider prefixing: `api_user_data`, `ext_inventory`

**Response Structure**:
```javascript
{
  "status_code": 200,
  "headers": {
    "content-type": "application/json",
    "x-request-id": "abc123"
  },
  "body": {
    // Actual API response data
  },
  "success": true
}
```

**Accessing Response Data**:
If response variable is `api_response`:
- Full response: `{{api_response}}`
- Status code: `{{api_response.status_code}}`
- Response body: `{{api_response.body}}`
- Specific field: `{{api_response.body.user.email}}`
- Headers: `{{api_response.headers}}`

## Common API Integration Examples

### 1. Payment Processing
**Stripe Payment**:
```
URL: https://api.stripe.com/v1/charges
Method: POST
Headers: {
  "Authorization": "Bearer {{stripe_secret_key}}"
}
Payload: {
  "amount": {{amount_in_cents}},
  "currency": "usd",
  "source": "{{payment_token}}",
  "description": "Order {{order_id}}"
}
Response Variable: payment_result
```

### 2. Email Service
**SendGrid Email**:
```
URL: https://api.sendgrid.com/v3/mail/send
Method: POST
Headers: {
  "Authorization": "Bearer {{sendgrid_api_key}}",
  "Content-Type": "application/json"
}
Payload: {
  "personalizations": [{
    "to": [{"email": "{{recipient}}"}]
  }],
  "from": {"email": "noreply@company.com"},
  "subject": "{{email_subject}}",
  "content": [{
    "type": "text/html",
    "value": "{{email_body}}"
  }]
}
Response Variable: email_status
```

### 3. SMS Notification
**Twilio SMS**:
```
URL: https://api.twilio.com/2010-04-01/Accounts/{{account_sid}}/Messages.json
Method: POST
Headers: {
  "Authorization": "Basic {{base64_auth}}"
}
Payload: {
  "From": "{{twilio_phone}}",
  "To": "{{recipient_phone}}",
  "Body": "{{sms_message}}"
}
Response Variable: sms_result
```

### 4. CRM Integration
**HubSpot Contact**:
```
URL: https://api.hubapi.com/contacts/v1/contact
Method: POST
Headers: {
  "Authorization": "Bearer {{hubspot_token}}",
  "Content-Type": "application/json"
}
Payload: {
  "properties": [
    {"property": "email", "value": "{{email}}"},
    {"property": "firstname", "value": "{{first_name}}"},
    {"property": "lastname", "value": "{{last_name}}"},
    {"property": "company", "value": "{{company}}"}
  ]
}
Response Variable: crm_contact
```

### 5. Webhook Notification
**Generic Webhook**:
```
URL: {{webhook_url}}
Method: POST
Headers: {
  "Content-Type": "application/json",
  "X-Webhook-Secret": "{{webhook_secret}}"
}
Payload: {
  "event": "order.completed",
  "data": {
    "order_id": "{{order_id}}",
    "customer": "{{customer_id}}",
    "total": {{order_total}},
    "items": {{order_items}}
  },
  "timestamp": "{{current_timestamp}}"
}
Response Variable: webhook_response
```

## Error Handling

### Common HTTP Status Codes

**Success Codes (2xx)**:
- 200 OK - Request successful
- 201 Created - Resource created
- 204 No Content - Success with no body

**Client Errors (4xx)**:
- 400 Bad Request - Invalid request
- 401 Unauthorized - Authentication required
- 403 Forbidden - Access denied
- 404 Not Found - Resource doesn't exist
- 429 Too Many Requests - Rate limited

**Server Errors (5xx)**:
- 500 Internal Server Error
- 502 Bad Gateway
- 503 Service Unavailable
- 504 Gateway Timeout

### Error Handling Strategies

1. **Check Status Code**:
```
If api_response.status_code != 200
  → Handle Error
  → Log Error Details
  → Send Alert
```

2. **Retry Logic**:
```
Attempt API Call
If Failed && Retryable Error
  → Wait
  → Retry (Max 3 times)
  → If Still Fails → Error Handler
```

3. **Fallback Options**:
```
Try Primary API
If Failed
  → Try Backup API
  → Or Use Cached Data
  → Or Queue for Later
```

## Best Practices

### 1. Security
- **Never hardcode credentials** - Use variables
- **Use HTTPS** for sensitive data
- **Validate SSL certificates**
- **Implement request signing** when required
- **Rotate API keys** regularly
- **Use OAuth 2.0** when available

### 2. Performance
- **Implement timeouts** (default 30 seconds)
- **Use connection pooling**
- **Cache responses** when appropriate
- **Implement rate limiting**
- **Use pagination** for large datasets
- **Compress large payloads**

### 3. Reliability
- **Add retry logic** for transient failures
- **Log all API calls** for debugging
- **Monitor API health**
- **Have fallback options**
- **Handle partial failures**
- **Validate responses**

### 4. Maintenance
- **Version your APIs**
- **Document all integrations**
- **Use descriptive variable names**
- **Centralize configuration**
- **Test in staging first**
- **Monitor deprecation notices**

## Troubleshooting

### Request Failing
**Possible Causes**:
1. Invalid URL
2. Wrong method
3. Malformed JSON payload
4. Missing required headers
5. Authentication issues
6. Network problems
7. API service down

**Solutions**:
- Validate URL format
- Check method matches API requirements
- Use JSON validator for payload
- Verify all required headers
- Check API credentials
- Test with tools like Postman
- Check API service status

### No Response
**Possible Causes**:
1. Timeout
2. Network blocking
3. Firewall issues
4. Wrong endpoint

**Solutions**:
- Increase timeout
- Check network connectivity
- Verify firewall rules
- Confirm endpoint URL

### Invalid Response
**Possible Causes**:
1. API changed
2. Wrong content type
3. Encoding issues
4. Partial response

**Solutions**:
- Check API documentation
- Verify response format
- Handle encoding properly
- Implement response validation

## Advanced Features

### 1. Authentication Methods

**Bearer Token**:
```
Headers: {
  "Authorization": "Bearer {{token}}"
}
```

**Basic Auth**:
```
Headers: {
  "Authorization": "Basic {{base64(username:password)}}"
}
```

**API Key**:
```
Headers: {
  "X-API-Key": "{{api_key}}"
}
```

**OAuth 2.0**:
```
First: Get access token
Then: Use in Authorization header
```

### 2. Request Signing
Some APIs require request signing:
```javascript
signature = HMAC-SHA256(
  secret_key,
  method + url + timestamp + payload
)
Headers: {
  "X-Signature": "{{signature}}",
  "X-Timestamp": "{{timestamp}}"
}
```

### 3. Pagination Handling
For APIs that return paginated results:
```
Initial: GET /api/data?page=1
Check: response.has_more
Loop: GET /api/data?page={{next_page}}
Aggregate: Combine all results
```

### 4. Rate Limiting
Respect API rate limits:
```
Check: X-RateLimit-Remaining header
If low: Add delay
If exceeded: Wait until reset
Track: Request count per time window
```

## Integration Patterns

### 1. Request-Response
Simple synchronous call:
```
Call API → Process Response → Continue
```

### 2. Polling
Check status repeatedly:
```
Submit Job → Poll Status → When Complete → Get Result
```

### 3. Webhook Callback
Async with callback:
```
Submit Request with Callback URL → Continue
Later: Receive Webhook → Process Result
```

### 4. Batch Processing
Multiple API calls:
```
For Each Item → Call API → Aggregate Results
```

## Limitations

1. **Timeout**: Maximum 5 minutes per request
2. **Payload Size**: Limited to 10MB
3. **Response Size**: Limited to 10MB
4. **No Binary**: JSON/Text only (no file downloads)
5. **No Streaming**: No support for streaming APIs
6. **Rate Limits**: Subject to target API limits

## Related Nodes

- **Exec Python**: For complex API logic
- **Create DocType**: Store API responses
- **Update DocType**: Update with API data
- **Send Notification**: Alert on API results
- **Conditional Node**: Route based on response
- **Retry Node**: Implement retry logic

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
