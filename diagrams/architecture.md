# Solution Architecture and System Models

Games Workshop AI-Assisted Anti-Scalping Purchase Protection System

The prototype uses a Decision Intelligence approach within a single Streamlit application. Deterministic rules determine risk; optional AI assistance orders existing evidence for a simulated human reviewer. The following models describe the December 3 validation-revision source code, not a proposed production deployment.

## 1. Component view

```mermaid
flowchart TB
    U[Simulated order source] --> UI
    H[Simulated reviewer] --> UI
    subgraph APP[Anti-scalping prototype]
        UI["«component» Streamlit interface<br/>app.py"]
        S["«component» OrderService<br/>services.py"]
        P["«component» PolicyRepository<br/>policy_repository.py"]
        R["«component» RiskAnalyzer<br/>analyzer.py"]
        A["«component» AIReviewAssistant<br/>review_assistant.py"]
        G["«component» GeminiClient<br/>gemini_client.py"]
        D[(In-memory results, decisions and audit log)]
        UI -->|Analyze, review, query status| S
        S -->|Product ID / policy lookup| P
        S -->|Grounded order| R
        S -->|Read and write| D
        UI -->|Original risk result| A
        A -->|Optional minimized prompt| G
        A -->|Locally rendered brief| UI
    end
    G -->|JSON evidence ordering request| API[Gemini API]
    API -->|Response text| G
```

Arrows show logical calls or information flow. These are modules in one process, not separately deployed microservices. The Mermaid component-style view uses labeled nodes rather than native UML provided/required-interface symbols.

| Component | Responsibility |
|---|---|
| Streamlit | Collect synthetic inputs, display results, invoke review and brief generation. |
| OrderService | Validate orders, retrieve policy, coordinate analysis, store original results and review decisions, maintain audit history. |
| PolicyRepository | Return a matching synthetic ProductPolicy or no match. |
| RiskAnalyzer | Check purchase limits and other indicators; calculate weighted score and analysis status. |
| AIReviewAssistant | Construct minimized context, validate evidence ordering, render local facts or fallback. |
| GeminiClient | Call the configured external model; read credentials and model name from environment variables. |

## 2. Class diagram

```mermaid
classDiagram
    direction LR
    class Order {
        +str order_id
        +str customer_id
        +str product_id
        +int quantity
        +int purchase_limit
        +int recent_attempts
        +int similar_order_count
        +float checkout_seconds
    }
    class ProductPolicy {
        +str product_id
        +int purchase_limit
        +str source_id
        +str source_title
        +str version
    }
    class PolicyRepository {
        +get_policy(product_id)
    }
    class RiskIndicator {
        +str name
        +bool triggered
        +float weight
        +str explanation
    }
    class RiskResult {
        +str order_id
        +float score
        +str status
        +bool review_required
        +str explanation
        +str policy_source_id
        +str policy_source_title
        +str policy_version
        +bool grounded
    }
    class RiskAnalyzer {
        +evaluate_risk(order)
    }
    class OrderService {
        +validate_order(order)
        +analyze_order(order)
        +current_status(order_id)
        +review_order(result, action, comment, reviewer)
        +get_audit_records(order_id)
    }
    class ReviewDecision {
        +str order_id
        +str action
        +str previous_status
        +str new_status
        +str comment
        +str reviewer
        +datetime timestamp
    }
    class AuditRecord {
        +str order_id
        +str event
        +str status
        +str details
        +datetime timestamp
    }
    class AIReviewAssistant {
        +build_context(result)
        +build_prompt(context)
        +create_brief(result)
    }
    class ReviewBrief {
        +str status
        +str text
        +str source
    }
    class GeminiClient {
        +__call__(prompt)
    }
    OrderService *-- RiskAnalyzer
    OrderService *-- PolicyRepository
    OrderService --> RiskResult : stores copies
    OrderService --> ReviewDecision : stores
    OrderService --> AuditRecord : records
    OrderService ..> Order : validates
    PolicyRepository *-- ProductPolicy : stores
    RiskAnalyzer ..> Order : evaluates
    RiskAnalyzer ..> RiskResult : returns
    RiskResult *-- "0..4" RiskIndicator : contains
    AIReviewAssistant ..> RiskResult : reads
    AIReviewAssistant ..> ReviewBrief : returns
    AIReviewAssistant ..> GeminiClient : optional callable
```

Optional fields and internal storage attributes are simplified for readability. `GeminiClient` is one possible injected callable, not a mandatory dependency. The original `ReviewFlag` design is represented by `RiskResult.review_required` in the implementation.

## 3. Sequence diagram — Analysis and review

```mermaid
sequenceDiagram
    actor U as Order source
    participant UI as Streamlit
    participant S as OrderService
    participant P as PolicyRepository
    participant R as RiskAnalyzer
    participant A as AIReviewAssistant
    participant G as GeminiClient / API
    actor H as Reviewer
    U->>UI: Analyze synthetic order
    UI->>S: analyze_order(order)
    S->>S: Validate fields and reject duplicate ID
    alt Invalid or duplicate order
        S-->>UI: ValueError
        Note over UI: Display error, no new result
    else Valid order
        S->>S: Record ORDER_VALIDATED
        S->>P: get_policy(product_id)
        P-->>S: ProductPolicy or None
        alt No matching policy
            Note over S: Store ungrounded POLICY_REVIEW_REQUIRED result
            S->>S: Record POLICY_LOOKUP
        else Policy found
            S->>S: Record POLICY_LOOKUP and apply retrieved limit
            S->>R: evaluate_risk(grounded_order)
            R-->>S: RiskResult
            S->>S: Attach policy reference and record RISK_ANALYZED
        end
        S-->>UI: Original RiskResult
        opt Prepare review brief
            H->>UI: Request brief
            UI->>A: create_brief(result)
            alt Missing policy or no brief needed
                A-->>UI: ABSTAINED or NOT_REQUIRED
            else Grounded evidence requires review
                opt Gemini enabled
                    A->>G: Prompt with triggered evidence
                    G-->>A: Response text or error
                    Note over A: Validate integer IDs, fallback on failure
                end
                A-->>UI: Render local facts in selected or default order
            end
            UI->>S: Append REVIEW_BRIEF to audit log
        end
        opt Review required and no decision recorded
            H->>UI: Action, reviewer name and comment
            UI->>S: review_order(result, action, comment, reviewer)
            S->>S: Validate action, original result and review conditions
            S->>S: Store decision and HUMAN_REVIEW audit event
            S-->>UI: ReviewDecision
            UI->>S: current_status(order_id) after rerun
            S-->>UI: Current status
        end
    end
```

Gemini is not called for missing-policy or normal results. It receives policy ID/version, score, status and triggered evidence, not order ID, customer ID or reviewer comments. It cannot record a review decision. The interface writes the brief audit event directly to the service's audit list.

## 4. State diagram — Recorded transaction status

```mermaid
stateDiagram-v2
    [*] --> Intake
    Intake --> InvalidInput: validation fails or duplicate ID
    InvalidInput --> [*]: no new recorded result
    Intake --> PolicyLookup: valid order
    PolicyLookup --> POLICY_REVIEW_REQUIRED: no policy
    PolicyLookup --> RiskAnalysis: policy found
    RiskAnalysis --> NORMAL: score below 1
    RiskAnalysis --> UNCERTAIN: score 1 to below 2
    RiskAnalysis --> REVIEW_REQUIRED: score at least 2
    NORMAL --> [*]
    UNCERTAIN --> Review
    REVIEW_REQUIRED --> Review
    POLICY_REVIEW_REQUIRED --> Review
    Review --> APPROVED: APPROVE
    Review --> CORRECTED: CORRECT with reason
    Review --> REJECTED: REJECT
    Review --> ESCALATED: ESCALATE
    APPROVED --> [*]
    CORRECTED --> [*]
    REJECTED --> [*]
    ESCALATED --> [*]: external follow-up pending
```

Intake, PolicyLookup, RiskAnalysis, InvalidInput and Review are conceptual processing stages, not stored transaction status values. Review brief statuses are separate from transaction statuses. Escalation ends the prototype workflow but does not resolve the real-world issue. A second review is rejected; the original analysis remains unchanged.

## 5. Design-to-implementation verification

| Earlier design | Implemented behavior |
|---|---|
| Separate purchase-rule component | PolicyRepository supplies the limit; RiskAnalyzer checks it. |
| ReviewFlag class | RiskResult contains review_required, indicators and explanation. |
| Status Manager and Audit Store | OrderService owns in-memory results, decisions and audit records; Streamlit also appends brief events. |
| AI review explanation | AI orders supplied evidence IDs only; local code renders all facts. |
| Missing policy | POLICY_REVIEW_REQUIRED; UI displays Not evaluated (internal score placeholder is 0.0). |
| Authorized human review | Simulated reviewer name and action checks, not real authentication. |
| Escalation | Pending external follow-up; no reopening or policy correction workflow implemented. |
| Invalid order / analysis error state | Input validation raises ValueError; no persisted INVALID_ORDER or general ERROR state. Unexpected analysis failures are not comprehensively handled. |

No source code changes are proposed by this document. Production authentication, durable audit storage and live store integration remain out of scope. Validation results are maintained separately in `VALIDATION.md`.
