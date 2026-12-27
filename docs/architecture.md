# Security architecture
```mermaid
flowchart LR
 U[API client] --> I[API key identity]
 I --> V[Input validation]
 V --> P[Deterministic agent proposal]
 P --> A[Tool allowlist and role authorization]
 A -->|Read| D[Document sandbox]
 D --> O[Output validation]
 O --> R[Response]
 A -->|Review request| H[Human approval queue]
 H -->|Admin approval| R
 A --> L[Audit events]
 V --> L
 O --> L
```
The API key determines the role server-side; the client cannot choose its own role. All tools are explicitly authorized. Audit events omit raw prompts.
