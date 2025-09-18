<!-- Last Updated: 2024-08-30 20:32:51.311562 -->
# ChatGPT Multi Prompt

## Overview
The ChatGPT Multi Prompt node allows you to send multiple prompts to ChatGPT in sequence, building a conversation or performing multiple AI tasks in a single node. This is useful for complex AI workflows that require iterative processing, data extraction, or multi-step analysis.

**Category**: Utilities
**Type**: Action Node
**Label**: Multi Prompt ChatGpt

## When to Use
Use the ChatGPT Multi Prompt node when you need to:
- Send multiple related prompts to ChatGPT in sequence
- Build a conversation with context from previous responses
- Perform multi-step data analysis or extraction
- Generate content that requires multiple iterations
- Extract structured data from unstructured text using follow-up prompts
- Create complex AI workflows with sequential processing
- Refine or elaborate on initial AI responses
- Perform different types of analysis on the same data

## Configuration Fields

### 1. System Prompt
**Field Type**: Text Area (3 rows)
**Required**: No
**Default**: Empty

**Description**: Sets the AI assistant's role, behavior, and context that persists across all prompts in the sequence.

**How It Works**:
- Applies to all prompts in the sequence
- Defines the AI's expertise and behavior
- Remains consistent throughout the conversation
- Sets global constraints and formatting rules

**Best Practices**:
```
You are a data analysis expert. For all prompts:
- Provide detailed analysis with supporting data
- Use professional language
- Structure responses clearly
- Maintain consistency across responses
```

**Variable Usage**:
```
You are a {{role}} assistant for {{company_name}}.
Department: {{department}}
Context: {{business_context}}
Focus on: {{analysis_focus}}
```

### 2. Prompts (Edit Grid)
**Field Type**: Edit Grid (Dynamic list)
**Required**: No (but at least one prompt is needed)
**Default**: Empty list

**Description**: A list of prompts to send to ChatGPT sequentially. Each prompt can reference previous responses.

#### User Prompt (within Edit Grid)
**Field Type**: Text Area (3 rows)
**Required**: Yes (for each prompt entry)

**How It Works**:
- Each prompt is sent in sequence
- Later prompts can reference earlier responses
- Maintains conversation context
- Variables can be used in each prompt

**Sequential Prompt Examples**:

**Prompt 1**: Initial Analysis
```
Analyze this customer feedback:
{{feedback_text}}

Identify:
1. Main themes
2. Sentiment
3. Key issues
```

**Prompt 2**: Deep Dive
```
Based on your analysis, provide detailed recommendations for:
- The top 3 issues identified
- Include specific action items
- Estimate implementation effort
```

**Prompt 3**: Summary
```
Create an executive summary of your analysis and recommendations.
Keep it under 200 words and focus on business impact.
```

**Variable Usage in Prompts**:
```
Prompt 1: Analyze {{data_type}} for {{period}}
Prompt 2: Compare with {{benchmark}} and identify gaps
Prompt 3: Generate report in {{format}} format
```

### 3. HTML Display
**Field Type**: HTML Element
**Content**: `<b>reply is saved in '<code>chatgpt_reply</code>'</b>`

**Description**: Informational text showing where the response is stored.

### 4. Extract Data
**Field Type**: Checkbox
**Required**: No
**Default**: False

**Description**: Enable structured data extraction from the AI responses.

**How It Works**:
- When checked, reveals the Extraction Prompt field
- Processes all responses to extract structured JSON data
- Useful for converting narrative responses to structured format
- Stores extracted data in separate variable

**Use Cases**:
- Extract entities from text
- Convert analysis to structured format
- Parse specific data points from responses
- Create JSON objects from narrative

### 5. Extraction Prompt (Conditional)
**Field Type**: Text Area (3 rows)
**Required**: Yes (when Extract Data is checked)
**Visible When**: Extract Data = true
**Validation**: Must contain the word "json"

**Description**: Defines how to extract structured data from the ChatGPT responses.

**How It Works**:
- Applied after all prompts are complete
- Extracts structured data from the conversation
- Must request JSON format output
- Can reference all previous responses

**Extraction Examples**:

**Customer Data Extraction**:
```
From the conversation above, extract the following in JSON format:
{
  "customer_name": "",
  "issues": [],
  "sentiment": "",
  "priority": "",
  "recommended_actions": []
}
```

**Analysis Summary**:
```
Convert the analysis into this JSON structure:
{
  "summary": "brief summary",
  "key_findings": ["finding1", "finding2"],
  "metrics": {
    "score": 0,
    "confidence": 0
  },
  "next_steps": []
}
```

**Entity Extraction**:
```
Extract all mentioned entities in JSON format:
{
  "people": [],
  "companies": [],
  "products": [],
  "locations": [],
  "dates": [],
  "amounts": []
}
```

### 6. HTML Display (Conditional)
**Field Type**: HTML Element
**Visible When**: Extract Data = true
**Content**: `<b>json response is saved in '<code>chatgpt_response</code>'</b>`

**Description**: Shows where the extracted JSON data is stored.

## Variables and Output

### Input Variables
All workflow variables are accessible:
- `{{doc}}` - Current document
- `{{doc.field_name}}` - Document fields
- Custom variables from previous nodes
- Arrays and objects for iteration

### Output Variables

#### Without Data Extraction
- **`chatgpt_reply`**: Contains the final response text from all prompts

#### With Data Extraction
- **`chatgpt_reply`**: Contains the conversation text
- **`chatgpt_response`**: Contains the extracted JSON data

### Accessing Responses
```javascript
// Text response
{{chatgpt_reply}}

// Extracted JSON (if enabled)
{{chatgpt_response.customer_name}}
{{chatgpt_response.issues[0]}}
{{chatgpt_response.metrics.score}}
```

## Common Use Cases

### 1. Progressive Analysis
**Scenario**: Analyze data with increasing detail

**Prompts**:
1. "Provide overview of sales data: {{sales_data}}"
2. "Identify top 3 trends from your analysis"
3. "For each trend, provide actionable recommendations"
4. "Create implementation timeline for recommendations"

### 2. Content Generation Pipeline
**Scenario**: Create multi-format content

**Prompts**:
1. "Write a blog post about {{topic}}"
2. "Create 5 social media posts from the blog content"
3. "Generate email newsletter version"
4. "Extract key quotes for graphics"

### 3. Data Processing Workflow
**Scenario**: Process and structure unstructured data

**Prompts**:
1. "Summarize this document: {{document}}"
2. "Extract all mentioned dates and events"
3. "Identify all stakeholders and their roles"
4. "Create action items from the document"

**With Extraction**: Convert to JSON structure

### 4. Customer Support Analysis
**System Prompt**:
```
You are a customer support analyst. Analyze tickets for patterns and solutions.
```

**Prompts**:
1. "Categorize this support ticket: {{ticket_content}}"
2. "Identify root cause of the issue"
3. "Suggest solution based on similar past tickets"
4. "Draft response to customer"

**Extraction Prompt**:
```
Extract ticket analysis in JSON format:
{
  "category": "",
  "root_cause": "",
  "solution": "",
  "priority": "",
  "estimated_time": ""
}
```

### 5. Document Review Process
**Prompts**:
1. "Review this contract for key terms: {{contract}}"
2. "Identify any risks or concerns"
3. "Compare with standard template and note differences"
4. "Provide recommendations for negotiation"

## Best Practices

### 1. Prompt Sequencing
- **Build Context**: Each prompt should build on previous ones
- **Clear References**: Reference previous responses explicitly
- **Logical Flow**: Order prompts from general to specific
- **Avoid Redundancy**: Don't repeat questions

### 2. System Prompt Design
- **Consistent Voice**: Define personality once
- **Global Rules**: Set formatting and constraints
- **Role Definition**: Establish expertise
- **Output Standards**: Define quality expectations

### 3. Data Extraction
- **Clear Schema**: Define exact JSON structure
- **Validation**: Include format requirements
- **Completeness**: Request all needed fields
- **Fallbacks**: Handle missing data gracefully

### 4. Performance Optimization
- **Prompt Efficiency**: Combine related queries
- **Token Management**: Monitor total token usage
- **Response Caching**: Store and reuse when possible
- **Error Handling**: Plan for API failures

## Advanced Techniques

### 1. Conversation Building
```
Prompt 1: "Analyze the problem: {{problem}}"
Prompt 2: "Based on your analysis, what are the root causes?"
Prompt 3: "For each root cause, suggest solutions"
Prompt 4: "Rank solutions by feasibility and impact"
```

### 2. Iterative Refinement
```
Prompt 1: "Generate initial draft: {{requirements}}"
Prompt 2: "Improve the draft focusing on clarity"
Prompt 3: "Add specific examples and data"
Prompt 4: "Create final polished version"
```

### 3. Multi-Perspective Analysis
```
Prompt 1: "Analyze from customer perspective"
Prompt 2: "Analyze from business perspective"
Prompt 3: "Analyze from technical perspective"
Prompt 4: "Synthesize all perspectives"
```

### 4. Validation Chain
```
Prompt 1: "Process this data: {{input}}"
Prompt 2: "Verify accuracy of processing"
Prompt 3: "Identify any inconsistencies"
Prompt 4: "Provide confidence score"
```

## Error Handling

### Common Issues

1. **Token Limit Exceeded**
   - Solution: Reduce number of prompts or shorten content

2. **Context Lost Between Prompts**
   - Solution: Reference previous responses explicitly

3. **Invalid JSON Extraction**
   - Solution: Provide clearer extraction schema

4. **Timeout on Multiple Prompts**
   - Solution: Reduce prompt count or complexity

### Recovery Strategies
```
Try: Execute all prompts
If fails at prompt N:
  → Use responses from prompts 1 to N-1
  → Log failure point
  → Optionally retry from prompt N
```

## Integration Examples

### With Other Nodes

**Document Processing**:
```
Read Document → Multi Prompt Analysis → Update Document → Send Report
```

**Customer Interaction**:
```
Receive Message → Multi Prompt Response → Extract Data → Send Reply
```

**Data Pipeline**:
```
Fetch Data → Multi Prompt Processing → Store Results → Trigger Next
```

## Performance Considerations

1. **Total Processing Time**: Multiple prompts take longer
2. **Token Usage**: Cumulative across all prompts
3. **API Rate Limits**: Multiple calls count toward limits
4. **Context Window**: Total conversation must fit in model context
5. **Cost**: Each prompt incurs API costs

## Limitations

1. **Sequential Only**: Prompts run in order, not parallel
2. **Shared Context**: All prompts share same conversation
3. **No Branching**: Cannot conditionally skip prompts
4. **Token Accumulation**: Each prompt adds to total tokens
5. **Single Model**: All prompts use same model version

## Related Nodes

- **ChatGPT Message**: For single prompt interactions
- **Text Intent Detection**: For classification tasks
- **Call API**: For direct OpenAI API access
- **Conditional Node**: Route based on extracted data
- **Loop Node**: For iterating over multiple items

## Tips for Success

1. **Plan the Conversation**: Map out prompt sequence before building
2. **Test Incrementally**: Test each prompt before adding next
3. **Monitor Token Usage**: Track cumulative token consumption
4. **Use Extraction Wisely**: Only extract when structured data needed
5. **Handle Edge Cases**: Plan for incomplete or unexpected responses
6. **Document Purpose**: Comment on why each prompt is needed
7. **Validate Output**: Verify extracted JSON structure
8. **Consider Alternatives**: Sometimes multiple single prompts are better

---

**Last Updated:** August 30, 2024 at 08:32:51 PM
