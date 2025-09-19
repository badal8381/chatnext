<!-- Last Updated: 2024-08-30 20:32:51.334714 -->
# ChatGPT Message

## Overview
The ChatGPT Message node integrates OpenAI's GPT models into your workflows, enabling AI-powered text generation, analysis, summarization, and intelligent decision-making. This node can process data, generate content, extract information, and provide intelligent responses based on your prompts.

**Category**: Utilities
**Type**: Action Node
**Label**: ChatGPT Message

## When to Use
Use the ChatGPT Message node when you need to:
- Generate dynamic content (emails, messages, documents)
- Analyze and summarize text data
- Extract structured information from unstructured text
- Translate content between languages
- Make intelligent routing decisions
- Generate code or technical documentation
- Answer questions based on provided context
- Classify or categorize data
- Perform sentiment analysis
- Create personalized responses
- Generate creative content

## Configuration Fields

### 1. System Prompt
**Field Type**: Text Area (Multi-line)
**Required**: No
**Default**: Empty

**Description**: Sets the AI assistant's role, behavior, and context. This message defines how ChatGPT should respond and what persona or expertise it should embody.

**How It Works**:
- Provides context and instructions to the AI
- Remains consistent across the conversation
- Defines the AI's role and expertise
- Sets tone, style, and constraints

**Best Practices for System Prompts**:

**Professional Assistant**:
```
You are a professional customer service representative for {{company_name}}.
You should be helpful, courteous, and concise. Always maintain a professional
tone and focus on solving the customer's problem efficiently.
```

**Data Analyst**:
```
You are a data analyst expert. Analyze the provided data and return insights
in a structured format. Focus on actionable recommendations and key patterns.
Always support conclusions with data points.
```

**Content Writer**:
```
You are an experienced content writer specializing in {{industry}}.
Create engaging, SEO-friendly content that is informative and easy to read.
Use a {{tone}} tone and target {{audience}} audience.
```

**Technical Expert**:
```
You are a technical expert in {{technology}}. Provide accurate, detailed
technical information. Include code examples where relevant. Explain complex
concepts clearly.
```

**Variable Usage**:
```
You are a {{role}} for {{company_name}} in the {{department}} department.
Follow these guidelines: {{guidelines}}
Use this tone: {{communication_tone}}
Prioritize: {{priorities}}
```

**Advanced System Prompts**:

**With Output Format**:
```
You are a data extraction specialist. Extract information from the provided
text and return it in the following JSON format:
{
  "name": "extracted name",
  "email": "extracted email",
  "phone": "extracted phone",
  "summary": "brief summary"
}
Always return valid JSON. If information is not found, use null.
```

**With Constraints**:
```
You are a helpful assistant with the following constraints:
- Keep responses under {{max_words}} words
- Use only information provided in the context
- Do not make assumptions or add information
- If unsure, say "I don't have enough information"
- Format responses in {{output_format}}
```

### 2. User Prompt
**Field Type**: Text Area (Multi-line)
**Required**: Yes
**Default**: Empty

**Description**: The actual question, task, or content for ChatGPT to process. This is where you provide the specific instruction and any relevant data.

**How It Works**:
- Contains the specific task or question
- Can include variables with dynamic data
- Supports multi-line complex prompts
- This is what triggers the AI response

**Variable Usage**:
Build dynamic prompts using workflow variables:
```
Analyze this customer feedback and provide sentiment analysis:
Customer: {{customer_name}}
Feedback: {{feedback_text}}
Date: {{feedback_date}}
Product: {{product_name}}

Please provide:
1. Overall sentiment (positive/negative/neutral)
2. Key concerns mentioned
3. Suggested response
4. Priority level (high/medium/low)
```

**Prompt Examples by Use Case**:

**Email Generation**:
```
Write a professional email to {{customer_name}} regarding their order {{order_id}}.
Order Status: {{order_status}}
Expected Delivery: {{delivery_date}}
Items: {{order_items}}

The email should:
- Thank them for their purchase
- Provide order status update
- Include tracking information if available
- Offer support contact information
```

**Data Summarization**:
```
Summarize the following meeting notes into key action items:

Meeting: {{meeting_title}}
Date: {{meeting_date}}
Attendees: {{attendees}}
Notes: {{meeting_notes}}

Format the summary as:
1. Key Decisions
2. Action Items (with owners)
3. Next Steps
4. Deadlines
```

**Content Classification**:
```
Classify the following support ticket:

Subject: {{ticket_subject}}
Description: {{ticket_description}}
Customer Type: {{customer_type}}

Return classification as:
- Category: [Technical/Billing/General/Urgent]
- Priority: [High/Medium/Low]
- Department: [Support/Sales/Technical/Management]
- Estimated Resolution Time: [hours]
```

**Decision Making**:
```
Based on the following customer data, recommend the best subscription plan:

Current Usage: {{current_usage}}
Budget: {{budget}}
Company Size: {{company_size}}
Requirements: {{requirements}}
Growth Rate: {{growth_rate}}

Available Plans:
{{available_plans}}

Provide recommendation with reasoning.
```

**Code Generation**:
```
Generate a Python function that:
- Takes input: {{input_parameters}}
- Processes: {{processing_requirements}}
- Returns: {{expected_output}}
- Handles these errors: {{error_scenarios}}

Include comments and type hints.
```

**Translation**:
```
Translate the following {{source_language}} text to {{target_language}}:

{{text_to_translate}}

Maintain the professional tone and ensure technical terms are accurately translated.
```

### 3. HTML (Display Element)
**Field Type**: HTML Element
**Required**: No
**Default**: Information text

**Description**: Displays helpful information about using the node, including variable usage examples and best practices.

**Content**: Shows usage instructions and variable syntax examples.

## Variables and Output

### Input Variables
The node can access all workflow variables:
- `{{doc}}` - Current document
- `{{doc.field_name}}` - Document fields
- `{{trigger_user_id}}` - User who triggered workflow
- `{{workflow_name}}` - Current workflow name
- Custom variables from previous nodes
- Arrays and objects from API calls

### Output Variables
The ChatGPT response can be stored in workflow variables:
- Response is stored as text
- Can be parsed if JSON format is requested
- Available for use in subsequent nodes
- Can be used for conditional routing

### Response Handling
```javascript
// If response stored in 'ai_response' variable
{{ai_response}} // Full response text

// If response is JSON (requested in prompt)
{{ai_response.category}} // Access JSON fields
{{ai_response.priority}}
{{ai_response.summary}}
```

## Common Use Cases

### 1. Customer Service Automation
**System Prompt**:
```
You are a customer service AI for an e-commerce company. Be helpful,
empathetic, and solution-focused.
```

**User Prompt**:
```
Customer Query: {{customer_message}}
Order History: {{order_history}}
Previous Issues: {{previous_tickets}}

Generate an appropriate response that addresses their concern.
```

### 2. Document Generation
**System Prompt**:
```
You are a professional business document writer. Create formal,
well-structured documents.
```

**User Prompt**:
```
Create a project proposal for:
Client: {{client_name}}
Project: {{project_description}}
Budget: {{budget}}
Timeline: {{timeline}}
Deliverables: {{deliverables}}
```

### 3. Data Analysis
**System Prompt**:
```
You are a data analyst. Analyze data and provide actionable insights
in a structured format.
```

**User Prompt**:
```
Analyze this sales data and identify trends:
{{sales_data}}

Provide:
1. Top performing products
2. Seasonal patterns
3. Growth opportunities
4. Risk factors
```

### 4. Content Moderation
**System Prompt**:
```
You are a content moderator. Evaluate content for policy violations
and appropriateness.
```

**User Prompt**:
```
Review this user-generated content:
{{content}}

Check for:
- Inappropriate language
- Spam indicators
- Policy violations
- Required actions

Return: {approved: boolean, reason: string, action: string}
```

### 5. Lead Qualification
**System Prompt**:
```
You are a sales qualification expert. Evaluate leads based on
fit and readiness to buy.
```

**User Prompt**:
```
Evaluate this lead:
Company: {{company_info}}
Interaction History: {{interactions}}
Budget Range: {{budget}}
Requirements: {{requirements}}

Provide:
- Lead Score (1-100)
- Qualification Status (Qualified/Not Qualified/Needs Nurturing)
- Recommended Next Action
```

## Best Practices

### 1. Prompt Engineering
- **Be Specific**: Clear, detailed instructions produce better results
- **Provide Context**: Include relevant background information
- **Set Constraints**: Define limits and boundaries
- **Request Format**: Specify desired output format
- **Use Examples**: Show desired output examples in prompt

### 2. Token Management
- **Monitor Length**: GPT has token limits (4K, 8K, 16K, etc.)
- **Optimize Prompts**: Remove unnecessary information
- **Summary First**: Put most important info at beginning
- **Chunk Large Data**: Break large texts into manageable pieces

### 3. Response Validation
- **Verify Output**: Don't assume response is always correct
- **Handle Errors**: GPT might not always return expected format
- **Fallback Logic**: Have alternatives if response is unsuitable
- **Test Edge Cases**: Test with various input types

### 4. Cost Optimization
- **Cache Responses**: Store and reuse common responses
- **Batch Similar Requests**: Group similar prompts
- **Choose Right Model**: Use appropriate model size
- **Limit Retries**: Set maximum retry attempts

## Advanced Techniques

### 1. Chain of Thought
```
Solve this step by step:
1. First, identify {{problem}}
2. Then, analyze {{factors}}
3. Consider {{constraints}}
4. Finally, provide {{solution}}

Show your reasoning for each step.
```

### 2. Few-Shot Learning
```
Here are examples of the task:
Input: "Great product!" → Output: "Positive"
Input: "Terrible service" → Output: "Negative"
Input: "It's okay" → Output: "Neutral"

Now classify: {{new_input}}
```

### 3. Structured Output
```
Return your response in this exact JSON format:
{
  "status": "success|error",
  "data": {
    "field1": "value",
    "field2": "value"
  },
  "confidence": 0.0-1.0
}
```

### 4. Role Playing
```
You are {{character}} from {{context}}.
Respond to this situation as they would:
{{situation}}

Stay in character and use their typical speech patterns.
```

## Error Handling

### Common Issues

1. **Token Limit Exceeded**
   - Solution: Shorten prompt or split into multiple calls

2. **Invalid JSON Response**
   - Solution: Add explicit JSON validation in prompt

3. **Timeout**
   - Solution: Simplify prompt or increase timeout

4. **Rate Limiting**
   - Solution: Add delays between requests

5. **Unexpected Output**
   - Solution: Refine prompt with more specific instructions

### Error Recovery
```
Try: Generate response with GPT
If fails or invalid:
  → Use fallback template
  → Or route to manual review
  → Log error for analysis
```

## Integration Examples

### With Other Nodes

**Email Workflow**:
```
ChatGPT Message (Generate Email)
→ Send Mail (Send Generated Content)
→ Add Comment (Log AI Generation)
```

**Classification Workflow**:
```
ChatGPT Message (Classify)
→ Conditional Node (Route based on classification)
→ Different paths for each category
```

**Approval Workflow**:
```
ChatGPT Message (Analyze Request)
→ Update DocType (Add AI Analysis)
→ Assign User (Route to Approver)
```

## Performance Tips

1. **Response Caching**: Store common responses
2. **Parallel Processing**: Run multiple prompts simultaneously
3. **Async Execution**: Don't block workflow for long prompts
4. **Batching**: Combine related prompts when possible
5. **Model Selection**: Use smaller models for simple tasks

## Security Considerations

1. **Data Privacy**: Don't send sensitive data to GPT
2. **PII Protection**: Mask personal information
3. **API Key Security**: Store keys securely
4. **Output Validation**: Verify AI responses before using
5. **Audit Logging**: Log all AI interactions

## Limitations

1. **No Internet Access**: GPT can't browse web in this context
2. **Knowledge Cutoff**: Limited to training data date
3. **Token Limits**: Input + output must fit token limit
4. **No Memory**: Each call is independent
5. **Potential Hallucinations**: May generate incorrect information
6. **Cost**: Each API call has associated cost

## Related Nodes

- **ChatGPT Multi Prompt**: For multiple prompts in sequence
- **Text Intent Detection**: For specific intent classification
- **Call API**: For direct OpenAI API calls
- **Conditional Node**: Route based on AI response
- **Update DocType**: Store AI-generated content

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
