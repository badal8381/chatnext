# Documentation Update Instructions for AI Assistant

## ⚠️ CRITICAL UPDATE PRINCIPLES (MUST FOLLOW)

### 1. **ALWAYS PRESERVE EXISTING CONTENT**
- **NEVER delete or rewrite entire documentation files**
- **ALWAYS read the existing documentation first**
- **ONLY remove content that is factually wrong or misleading**
- **PRESERVE all useful examples, use cases, and explanations**

### 2. **MINIMAL CHANGE APPROACH**
- **Make the smallest possible changes to fix issues**
- **Add missing information without removing existing content**
- **Update only the specific sections that need correction**
- **Keep the original structure and formatting intact**

### 3. **VERIFICATION BEFORE CHANGES**
Before making ANY documentation changes:
1. ✅ Read the complete existing documentation
2. ✅ Check the actual implementation in Python files
3. ✅ Verify configuration in funnel_node.json
4. ✅ Identify ONLY what is wrong or missing
5. ✅ Plan minimal changes needed

### 4. **DOCUMENTATION UPDATE WORKFLOW**
```
1. READ existing documentation →
2. COMPARE with implementation →
3. IDENTIFY issues (wrong info OR missing info) →
4. APPLY minimal fixes →
5. PRESERVE everything else
```

## 🎯 GOLDEN RULE
**"If it's not broken or missing, don't change it."**

When updating documentation:
- ✅ **DO**: Fix factual errors, add missing required fields
- ❌ **DON'T**: Rewrite, restructure, or remove valid content
- 🔧 **USE**: Edit tool for targeted fixes (not Write tool for rewrites)
- 📊 **RESULT**: Minimal diff, maximum preservation

## Purpose
This file contains instructions for updating NextAI Funnel node documentation. **Follow these instructions exactly to ensure documentation quality.**

## Quick Reference
- **Total Nodes**: 85 documented nodes
- **Source of Truth**: `apps/nextai/nextai/fixtures/funnel_node.json`
- **Documentation Location**: `apps/nextai/nextai/funnel/docs/nodes/`

## Implementation File Locations

**Python implementations by node type:**
- **Triggers**: `apps/nextai/nextai/funnel/doctype/funnel_task/triggers/[node_name].py`
- **Actions**: `apps/nextai/nextai/funnel/doctype/funnel_task/actions/[node_name].py`
- **Awaiting Actions**: `apps/nextai/nextai/funnel/doctype/funnel_task/awaiting_actions/[node_name].py`

**Note**: Some trigger nodes have different naming (e.g., `cron_node` → `on_cron_trigger.py`)

## How to Check for Updates

**Use the helper script:**
```bash
# Check all nodes
python3 apps/nextai/nextai/funnel/docs/check_documentation_updates.py

# Check specific node
python3 apps/nextai/nextai/funnel/docs/check_documentation_updates.py [node_name]
```

**Manual check:**
Compare timestamps between `funnel_node.json` "modified" field and the first line `<!-- Last Updated: -->` in documentation

## Documentation Structure

### Individual Node Documentation (`/nodes/[node_name].md`)
Each node documentation file should contain:

1. **HTML Comment** (First line): `<!-- Last Updated: [raw timestamp] -->` for easy comparison
2. **Title** (H1): Human-readable node label
3. **Overview**: Brief description of what the node does
4. **Category and Type**:
   - Category: From funnel_node.json
   - Type: Trigger/Action/Awaiting Action
   - Element Type: From funnel_node.json
5. **Configuration Fields**: Extract from `form_data` JSON in funnel_node.json
6. **Variables Usage**:
   - Input variables the node accepts
   - Output variables the node creates (from `created_variables` field)
7. **Common Use Cases**: 3-4 practical examples
8. **Best Practices** (optional): Tips for using the node effectively
9. **Technical Notes** (optional): Implementation details
10. **Last Updated**: Formatted timestamp

### Date Format
Always format dates as: `**Last Updated:** [Month Day, Year at HH:MM:SS AM/PM]`
Example: `**Last Updated:** January 23, 2025 at 05:14:27 PM`

**Important**: Include seconds in the timestamp to ensure exact matching with funnel_node.json timestamps. This prevents false positives when checking for needed updates.

## What to UPDATE vs What to PRESERVE

### ❌ DO NOT REMOVE (Unless Factually Wrong):
- Working examples and use cases
- Best practices and tips
- Technical notes that are still valid
- Related nodes sections
- Common patterns and workflows
- Troubleshooting information
- Performance considerations
- Security notes

### ✅ DO UPDATE/ADD:
- Wrong field names or types
- Missing required fields
- Incorrect configuration details
- Missing branching/output handles documentation
- Wrong technical implementation details
- New features or capabilities
- Updated timestamp

### 📝 Example of GOOD Update:
```markdown
BEFORE: "This node uses JavaScript expressions..."
AFTER:  "This node uses Python expressions..."
(Only the wrong word changed, rest preserved)
```

### 📝 Example of BAD Update:
```markdown
BEFORE: [200 lines of documentation with 1 wrong field]
AFTER:  [Completely rewritten 150 lines]
(Entire documentation replaced for one small fix)
```

## Step-by-Step Update Process

### 1. Identify Changed Nodes
```bash
# Compare timestamps between funnel_node.json and documentation
# Look for nodes where funnel_node.json modified > doc Last Updated
```

### 1.5. Understand Before Documenting

**Check the implementation:**
1. Read the Python implementation file (see locations above)
2. Check `funnel_node.json` for node configuration
3. Identify required fields from `node_data["field_name"]` in code
4. Note variables created/modified in the implementation
5. Check for error handling and validations

**NEVER document without understanding the actual implementation**

### 2. Extract and Update Information

**From funnel_node.json, check:**
- `form_data`: Extract configuration fields
- `created_variables`: Variables the node outputs
- `element_type`: Trigger/Action/Awaiting Action
- `handles`: Check for branching (multiple source handles)
- `modified`: Timestamp for updates

**Update only what's needed:**
- ❌ Wrong field names or types
- ➕ Missing required fields
- ➕ Missing output handles documentation
- ✏️ Incorrect technical details


## Important Notes

1. **Variable Names**: Use `{{variable}}` syntax in documentation
2. **Field Types**: Map FormIO types correctly (textfield, textarea, checkbox, select, number)
3. **Always use Edit/MultiEdit tools** for targeted changes, never Write tool for updates



## Minimal Change Principle - IMPORTANT

### Before Making ANY Change:
1. **Ask yourself**: Is this change absolutely necessary?
2. **Can I fix the issue** with a smaller change?
3. **Am I preserving** all valid existing content?
4. **Would adding be better** than replacing?

### Change Priority Order:
1. **Fix wrong information** (highest priority - safety/correctness)
2. **Add missing required fields** (functionality critical)
3. **Add missing optional fields** (only if important for usage)
4. **Update formatting** (lowest priority - only if broken)

### Documentation Change Checklist:
```
□ Read entire existing documentation
□ Identified specific wrong/missing items
□ Planned minimal changes needed
□ Preserved all valid content
□ Only updated what was necessary
□ Verified changes against implementation
□ Kept original structure intact
□ Maintained consistent formatting
```

## Final Checklist Before Saving

✅ Did I read the existing documentation completely?
✅ Did I identify only what's wrong or missing?
✅ Did I make minimal changes?
✅ Did I preserve all valid content?
✅ Did I use Edit/MultiEdit tools (not Write)?
✅ Did I verify against implementation?

---

## Appendix: Common Field Examples

**Only use these as reference, not as templates:**

```markdown
# Example required field:
### Field Name
- **Field Type**: Text field (required)
- **Key**: `field_key`
- **Description**: What this field does
- **Default**: Default value if any

# Example branching node:
## Output Handles
This node has two output handles for branching:
- **Yes Handle** (bottom): Continues if condition passes
- **No Handle** (right): Continues if condition fails
```

**Note**: This instruction file is for AI assistant use when updating Funnel node documentation. The golden rule is: "If it's not broken or missing, don't change it."