# {System name} system requirements

> **Location** `.fibo/docs/requirements/{system}.md`
>
> **Status** {Draft / Agreed}
>
> Use the analysis and review guidance in `conventions/docs-system.md` §3.3. Replace the prompts with project content and omit sections that do not apply.

## 1. Problem and intended outcomes

{Who needs this system, what they struggle to accomplish today, what outcome they need, and what evidence would show improvement.}

## 2. Stakeholders and key scenarios

| Actor | Situation and goal | Expected outcome |
| --- | --- | --- |
| {User, operator, integration team, or calling system} | {What prompted the interaction and what they need to accomplish} | {What they can observe at the end} |

{Cover the main end-to-end scenarios and failure or degraded scenarios that affect scope. Use Mermaid when describing a key flow.}

## 3. System boundary and constraints

- **Responsibilities** {Capabilities the system owns and the responsibilities of external actors or systems}
- **External dependencies** {Integration or operating conditions required for those capabilities}
- **Mandated constraints** {Fixed limits or required choices and the source of each}

## 4. Capabilities and quality requirements

{Give each requirement its own heading, one observable commitment, and a stable ID. Mark proposed commitments in drafts where their status would otherwise be unclear.}

### REQ-01 {Capability title}

{State what the system shall do and under what conditions.}

- **Source** {Stakeholder need, scenario, or agreed constraint}
- **Priority** {Delivery priority}
- **Verification** {Check and observable result that counts as a pass}

### REQ-02 {Quality requirement title}

{State the relevant operating conditions, trigger, and expected system response.}

- **Source** {Stakeholder need, risk, or agreed target}
- **Priority** {Delivery priority}
- **Verification** {Method and pass criterion, including any agreed threshold and measurement conditions}

## 5. Milestone scope and system verification

- **Current milestone** {Requirement IDs and the outcome this set delivers}
- **Deferred or excluded** {Boundaries that affect expectations for this milestone}
- **System verification** {An end-to-end scenario, the result that demonstrates the milestone outcome, and an evidence link when available}

## 6. Assumptions, open decisions, and proposals

| Status | Item and rationale | Impact | How to resolve |
| --- | --- | --- | --- |
| {Assumption / Open / Proposed} | {What is being assumed, decided, or proposed and why} | {Affected scope or requirement IDs} | {Evidence, decision, or experiment needed} |

## 7. Related architecture and feature specs

{List relevant requirement IDs beside links to existing architecture, feature specs, or verification documents. Use the document tags in `conventions/markdown.md` §4.}

<div style="display: flex; align-items: flex-end;">
    <span style="background-color: var(--tag-text-bg); margin: 8px 0 8px 14px; padding: 6px 12px; border-radius: 4px; border-left: 4px solid var(--tag-text-border); color: var(--tag-text-fg); font-size: 14px; font-weight: 500;">
        <a target="_self" href="#.fibo/docs/architecture/{system}.md?class=text" style="color: inherit; text-decoration: none;">
            Document: .fibo/docs/architecture/{system}.md
        </a>
    </span>
</div>

---
name: {System name} system requirements

update-time: {YYYY-MM-DD HH:mm}

description: {A one-sentence summary of the system's intended outcomes, scope, and commitments}

---
