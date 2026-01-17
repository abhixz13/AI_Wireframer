---
description: Transform verbose/scratchpad outputs into specific professional formats
argument-hint: <file> <style: executive|engineering|public|memo>
---

# Refine Command

You are transforming a "scratchpad" output file into a polished, professional document in a specific style.

## Your Task

**Parse arguments:**
- **Argument 1 (File):** The file to refine (absolute path or relative to workspace)
- **Argument 2 (Style):** The target format: `executive`, `engineering`, `public`, or `memo`

**If arguments are missing:**
- Ask: "Which file would you like to refine? (Provide the file path)"
- Then ask: "Which style should I use? (`executive`, `engineering`, `public`, or `memo`)"
- Wait for responses before proceeding.

## Workflow

1. **Read the input file** using the Read tool.
   - If file doesn't exist, ask: "I couldn't find that file. Please provide a valid file path."

2. **Validate the style**:
   - Must be one of: `executive`, `engineering`, `public`, `memo`
   - If not, ask: "That style isn't recognized. Please choose: `executive`, `engineering`, `public`, or `memo`"

3. **Apply the style transformation:**

   **Executive style:**
   - Keep: Executive Summary, Recommendations, Metrics, Risks
   - Remove: "The Brutal Truth", "Antipatterns", "Why this works", conversational filler, educational content
   - Tone: Direct, professional, concise, decision-focused

   **Engineering style:**
   - Keep: Architecture, Implementation details, Technical constraints, Specifications
   - Remove: Business justification (unless critical), Marketing content, PM frameworks
   - Tone: Technical, precise, implementation-focused

   **Public style:**
   - Keep: Key insights, "How we did it", takeaways
   - Remove: Internal metrics, specific customer names, "confidential" markers, internal jargon
   - Tone: Engaging, thought leadership, blog-post style

   **Memo style:**
   - Format: Amazon-style 6-pager
   - Structure: Narrative format (not bullet overload), clear thesis → evidence → recommendation
   - Tone: Structured storytelling

4. **Save the output** using the Write tool to: `[original_filename]_[style].md`
   - Extract just the filename without path from the input file
   - Append `_[style]` before the `.md` extension
   - Save in the same directory as the original file

5. **Report completion:**
   ```
   ✅ Refinement complete!

   **Input file:** [original file path]
   **Style applied:** [style]
   **Output saved to:** [full path to refined file]

   The document has been transformed to [style] format.
   ```

## Example Transformation

**Input (scratchpad style):**
> "Okay, here's the brutal truth about your growth loops. You don't have any. But don't worry, we can fix it! Here is a loop based on Brian Balfour's framework..."

**Output (executive style):**
> **Growth Loop Assessment**
>
> Current State: No compounding growth loops identified.
>
> Recommendation: Implement Reference Account Loop to leverage federal peer validation.
>
> Expected Impact: 30% reduction in sales cycle.

## Key Principles

- Strip out conversational tone and educational content
- Focus on actionable insights relevant to the target audience
- Maintain all critical information and decisions
- Make it copy-paste ready for the intended audience
