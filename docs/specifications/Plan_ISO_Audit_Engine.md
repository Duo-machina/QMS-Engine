# Plan ISO Audit Engine

## You

https://github.com/Duo-machina/trustportal

Duomachina needs to start a new engine based on this repo with the updated 9001:2026 internally with tools that can help run internal audit. 
This is a free tool by us 
So our engine will be a new repo

## ChatGPT

# Duomachina Quality Management & Audit Engine

I would develop this as a **new, independent Duomachina repository**, using Trustportal as the architectural reference rather than continuing development inside the existing repository.

The objective should be to build a free, production-grade Quality Management System (QMS) and Internal Audit Engine, initially centred on **ISO 9001:2026**.

It should be useful in two ways:

1. Duomachina uses it internally to manage its own quality management system, conduct internal audits, document findings and monitor corrective actions.
2. Other organizations can deploy it freely to manage their own QMS and perform internal audits.

This gives Duomachina an operational tool and a useful open-source contribution.

## 1. What we inherit from Trustportal

I inspected the repository's README and root structure.

<Link url="https://github.com/Duo-machina/trustportal" title="Trustportal repository"/>

The existing project already establishes several useful architectural foundations:

| Existing capability | Treatment |
|---|---|
| Framework Engine | Retain concept |
| Control Library | Retain and redesign |
| Evidence Repository | Retain |
| Risk Management | Expand |
| Audit Management | Major expansion |
| Findings and CAPA | Retain and strengthen |
| Policy Management | Retain |
| AI Assessment | Redesign with human oversight |
| Monitoring | Extend |
| Workflow Automation | Retain |
| Knowledge/RAG | Retain selectively |
| Reporting | Expand |

The existing application uses Django 5, Django REST Framework, PostgreSQL, Celery and Redis.

I would preserve the useful architectural decisions but avoid carrying forward unnecessary complexity.

## 2. ISO 9001:2026 as the initial framework

One important update: ISO 9001:2026 was officially published on 16 September 2026. It replaces ISO 9001:2015. <Cite refs={["turn356455search2","turn356455search3"]}/>

The new engine should use the 2026 edition as its primary framework.

Its initial framework structure should cover:

| Clause | Subject |
|---|---|
| 4 | Context of the organization |
| 5 | Leadership |
| 6 | Planning |
| 7 | Support |
| 8 | Operation |
| 9 | Performance evaluation |
| 10 | Improvement |

The new edition places additional emphasis on leadership, quality culture, ethical behaviour, and the distinction between risks and opportunities. <Cite refs={["turn356455search7","turn356455search25"]}/>

**Important licensing distinction:** The software can be free without redistributing ISO's copyrighted standard text. We should build our own original implementation guidance, control metadata, audit questions and workflows, with references to the licensed standard.

## 3. Proposed engine architecture

I recommend separating the engine into eight functional domains.

<box border radius="lg" padding={3} gap={3}>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    **QMS & Audit Workspace**

    <text color="secondary" size="xs">Organization · Users · Departments · Processes</text>
  </box>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </box>
  <grid columns={2} gap={2}>
    {#each [{n:"Framework Engine",d:"Standards, clauses, requirements"},{n:"Process Engine",d:"Processes, owners, interactions"},{n:"Evidence Engine",d:"Documents, records, traceability"},{n:"Risk Engine",d:"Risks, opportunities, controls"},{n:"Audit Engine",d:"Programs, plans, execution"},{n:"Findings & CAPA",d:"Nonconformities, root cause, actions"},{n:"AI Intelligence",d:"Analysis, assistance, recommendations"},{n:"Monitoring Engine",d:"KPIs, reviews, overdue actions"}] as item}
      <grid-item>
        <box background="surface" border radius="md" padding={2} gap={1}>
          **{item.n}**
          <text color="secondary" size="xs">{item.d}</text>
        </box>
      </grid-item>
    {/each}
  </grid>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </box>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    **Audit Intelligence & Reporting**

    <text color="secondary" size="xs">Readiness · Performance · Compliance gaps · Improvement</text>
  </box>
</box>

### 4. Internal audit tools

This is where I would invest most of the engineering effort.

The system should have actual tools for conducting audits, rather than simply providing an audit checklist.

| Tool | Function |
|---|---|
| Audit Planner | Annual and quarterly audit schedules |
| Audit Scope Builder | Define departments, processes and criteria |
| Audit Checklist Builder | Generate questions from framework requirements |
| Auditor Assignment | Assign independent auditors |
| Evidence Collector | Collect and reference supporting evidence |
| Interview Records | Capture interview notes and observations |
| Sampling Tool | Define and record audit samples |
| Finding Register | Record nonconformities and observations |
| Root Cause Analyzer | 5 Whys, Fishbone and other methods |
| CAPA Manager | Assign and track corrective actions |
| Verification Tool | Verify effectiveness of corrective actions |
| Audit Report Generator | Generate structured audit reports |

Additional capabilities:

- Audit trails for every material change.
- Evidence versioning and document lineage.
- Auditor independence declarations.
- Finding severity and classification.
- Electronic sign-off.
- Audit programme completion tracking.
- Automated reminders and escalation.

**Critical design decision:** AI can recommend findings, identify evidence gaps and assist with root-cause analysis. It must not independently declare an organization compliant or close an audit finding.

## 5. ISO 9001:2026-specific capabilities

Beyond the general audit engine, I would include dedicated tools for:

1. Organizational context and interested-party analysis.
2. Leadership commitment and quality culture assessments.
3. Quality objectives and performance tracking.
4. Risk and opportunity registers.
5. Change management assessments.
6. Competence and training records.
7. Supplier and external-provider evaluation.
8. Operational process controls.
9. Customer satisfaction monitoring.
10. Internal audit and management review.
11. Nonconformity and corrective action management.
12. Continual improvement tracking.

The framework should be versioned. This means future editions and additional standards can be introduced without rewriting the engine.

## 6. Proposed technical stack

I would retain the proven Django foundation but modernize the implementation.

| Layer | Recommendation |
|---|---|
| Backend | Django + Django REST Framework |
| Database | PostgreSQL |
| Background jobs | Celery |
| Message broker | Redis |
| Frontend | Next.js + TypeScript |
| UI | Tailwind CSS + component system |
| Document storage | S3-compatible storage |
| Search | PostgreSQL initially |
| AI | Provider-independent AI adapter |
| Deployment | Docker Compose |
| API documentation | OpenAPI |

One architectural distinction: keep the framework engine independent of the AI engine. The application must remain fully functional without an AI provider or API key.

## 7. Proposed repository structure

I would use a modular monolith initially, rather than microservices.

```text
qms-engine/
│
├── backend/
│   ├── config/
│   ├── core/
│   ├── identity/
│   ├── organizations/
│   │
│   ├── frameworks/
│   ├── processes/
│   ├── documents/
│   ├── evidence/
│   ├── risks/
│   ├── audits/
│   ├── findings/
│   ├── corrective_actions/
│   ├── objectives/
│   ├── management_reviews/
│   ├── monitoring/
│   ├── workflows/
│   ├── reporting/
│   └── intelligence/
│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── modules/
│   └── lib/
│
├── framework_packs/
│   └── iso-9001-2026/
│
├── infrastructure/
│   ├── docker/
│   └── deployment/
│
├── tests/
│
├── docs/
│   ├── architecture/
│   ├── specifications/
│   ├── security/
│   └── framework-mapping/
│
├── docker-compose.yml
├── README.md
└── LICENSE
```

## 8. Development phases

| Phase | Deliverable |
|---|---|
| P0 | Architecture, requirements and framework data model |
| P1 | Identity, organization and framework engine |
| P2 | Process, evidence and document management |
| P3 | Audit planning and execution |
| P4 | Findings, root cause and CAPA |
| P5 | Reporting, objectives and management reviews |
| P6 | AI assistance and workflow automation |
| P7 | Security, testing and production deployment |

I would make P1–P4 the first major development milestone. That gives us a functioning internal audit system before introducing more advanced intelligence.

## 9. Free software strategy

My recommendation is to make the core engine genuinely free.

- Self-hosted deployment.
- No subscription requirement.
- No mandatory AI API.
- No artificial audit limits.
- No proprietary lock-in.
- Exportable records and evidence.
- Extensible framework architecture.

Potential future extensions can include commercial managed hosting, enterprise integrations and implementation services, without restricting the free core.

---

## 10. Two decisions before we write the specifications

There is one architectural decision that materially affects the database, permissions and deployment model.

{@body const [deployment,setDeployment] = DIL.useState("both")}
{@body const [scope,setScope] = DIL.useState("iso")}
{@body const [name,setName] = DIL.useState("QMS Engine")}
<box border radius="lg" padding={3} gap={3}>
  **1. Deployment model**
  <radio-group direction="col" value={deployment} onChange={setDeployment}>
    <radio value="single">Single organization, self-hosted only</radio>
    <radio value="both">Both single-organization and multi-organization deployments</radio>
    <radio value="multi">Multi-organization platform from the beginning</radio>
  </radio-group>
  <divider color="subtle"/>
  **2. Initial framework scope**
  <radio-group direction="col" value={scope} onChange={setScope}>
    <radio value="iso">ISO 9001:2026 only, with extensible framework architecture</radio>
    <radio value="integrated">ISO 9001:2026 + ISO 27001 + ISO 14001</radio>
    <radio value="generic">Generic QMS and compliance engine from day one</radio>
  </radio-group>
  <divider color="subtle"/>
  **3. Working repository/product name**
  <input value={name} onChange={setName} placeholder="Engine name"/>
  <button block onClick={()=>GenUI.issueNewTurn("Use these decisions for the new Duomachina engine specifications: deployment model: "+deployment+"; framework scope: "+scope+"; working name: "+name+". Continue with the architecture and detailed engineering specifications.")}>Confirm architecture decisions</button>
</box>

My default recommendation is **both deployment models, ISO 9001:2026 first, and a framework-independent architecture**.

That gives Duomachina a useful internal audit instrument immediately, without limiting the long-term platform to one standard.

## You

Use these decisions for the new Duomachina engine specifications: deployment model: single; framework scope: integrated; working name: QMS Engine. Continue with the architecture and detailed engineering specifications.

## ChatGPT

# QMS Engine — Architecture & Engineering Specifications

<badge color="success">Architecture baseline</badge> <badge>Version 0.1</badge>

**Product:** QMS Engine  
**Organization:** Duomachina  
**Product model:** Free, self-hosted software  
**Deployment:** Single organization per installation  
**Initial frameworks:** ISO 9001:2026, ISO/IEC 27001 and ISO 14001  
**Architecture:** Modular monolith  
**Primary purpose:** Quality management, integrated management systems and internal audit operations.

The architectural decision is to build one integrated management system rather than three separate compliance applications.

An organization should be able to manage quality, information security and environmental management through shared organizational records, processes, evidence, risks and audit workflows.

## 1. Product definition

QMS Engine will be an operational management system with four primary responsibilities:

1. **Management:** Manage organizational policies, processes, objectives, responsibilities and management reviews.
2. **Assurance:** Evaluate controls, collect evidence and assess management-system effectiveness.
3. **Audit:** Plan, execute, document and report internal audits.
4. **Improvement:** Manage nonconformities, corrective actions, verification and continual improvement.

It should not be positioned as an automated certification platform.

The software helps organizations maintain and evaluate their management systems. Certification decisions remain the responsibility of appropriately accredited certification bodies.

## 2. Architecture principles

| Principle | Engineering requirement |
|---|---|
| Single-tenant | One organization per installation |
| Framework-independent | Standards are configurable data packs |
| Evidence-driven | Claims must have traceable supporting records |
| Auditability | Important actions are recorded immutably |
| Human-controlled | AI cannot approve compliance or close findings |
| Offline-capable core | Core management operations do not depend on AI services |
| Extensible | New frameworks can be introduced without restructuring core modules |
| Secure by default | Least privilege, encryption and controlled access |
| Portable | Organization can export its records and documents |

**Single-tenant clarification:** Each deployment has its own database, storage and organization. We do not need multi-tenant isolation, tenant switching or SaaS billing infrastructure in this version.

We should nevertheless support multiple departments, locations, teams and users within that organization.

## 3. Integrated framework architecture

The framework engine is the foundation of the application.

It must support multiple standards without creating a separate application for each standard.

### 3.1 Initial framework editions

<box border radius="lg" gap={0}>
  <row padding={3} align="center">
    <box size="44px" radius="md" background="surface-secondary" align="center" justify="center">
      **Q**
    </box>
    <box flex="1" gap={1}>
      **ISO 9001:2026**
      <text color="secondary" size="xs">Quality Management System (QMS)</text>
      <badge color="success">Published · September 2026</badge>
    </box>
  </row>
  <divider color="subtle"/>
  <row padding={3} align="center">
    <box size="44px" radius="md" background="surface-secondary" align="center" justify="center">
      **IS**
    </box>
    <box flex="1" gap={1}>
      **ISO/IEC 27001:2022**
      <text color="secondary" size="xs">Information Security Management System (ISMS)</text>
      <badge>2024 climate-action amendment included</badge>
    </box>
  </row>
  <divider color="subtle"/>
  <row padding={3} align="center">
    <box size="44px" radius="md" background="surface-secondary" align="center" justify="center">
      **E**
    </box>
    <box flex="1" gap={1}>
      **ISO 14001:2026**
      <text color="secondary" size="xs">Environmental Management System (EMS)</text>
      <badge color="success">Published · April 2026</badge>
    </box>
  </row>
</box>
Sources: ISO's official publications for <Link url="https://www.iso.org/standard/9001" title="ISO 9001"/>, <Link url="https://www.iso.org/standard/14001" title="ISO 14001"/> and <Link url="https://www.iso.org/standard/27001" title="ISO/IEC 27001"/>. <Cite refs={["turn785347search8","turn785347search0","turn785347search6","turn785347search9"]}/>

The framework registry should store:

- Framework identifier.
- Standard name and edition.
- Publication date and status.
- Amendment references.
- Clause hierarchy.
- Requirement metadata.
- Guidance references.
- Related processes.
- Evidence expectations.
- Audit criteria.
- Framework relationships.
- Supersession and transition information.

### 3.2 Framework data hierarchy

```text
Framework
 └── Edition
      └── Clause
           └── Subclause
                └── Requirement
                     ├── Guidance
                     ├── Audit Criteria
                     ├── Evidence Expectations
                     ├── Process Mappings
                     └── Related Controls
```

A critical distinction:

**Requirements and controls are not the same thing.**

A standard requirement describes what an organization must satisfy. A control is an organizational mechanism used to satisfy or manage that requirement.

The engine must support many-to-many relationships between requirements, controls, processes, risks and evidence.

### 3.3 Integrated management system mapping

Rather than duplicate common requirements, the system should maintain shared management-system components.

For example:

| Shared component | QMS | ISMS | EMS |
|---|---|---|---|
| Organizational context | Yes | Yes | Yes |
| Leadership | Yes | Yes | Yes |
| Objectives | Quality | Security | Environmental |
| Risk management | Quality risks | Security risks | Environmental risks |
| Competence | Yes | Yes | Yes |
| Document control | Shared | Shared | Shared |
| Internal audits | Integrated | Integrated | Integrated |
| Management review | Integrated | Integrated | Integrated |
| Corrective actions | Shared | Shared | Shared |

This is the foundation of the Integrated Management System (IMS).

The application should distinguish between shared records and framework-specific interpretations. For instance, a single management review can contain separate quality, security and environmental agenda items.

## 4. Core domain architecture

I recommend 16 backend modules grouped into six domains.

<box border radius="lg" padding={3} gap={3}>
  <box gap={1}>
    **A. Organizational foundation**
    <text color="secondary" size="xs">The structure and identity of the management system.</text>
    - Identity and access
    - Organization and departments
    - Process management
  </box>
  <divider color="subtle"/>
  <box gap={1}>
    **B. Framework and governance**
    - Framework registry
    - Requirements and controls
    - Policies and document control
  </box>
  <divider color="subtle"/>
  <box gap={1}>
    **C. Assurance and evidence**
    - Evidence management
    - Risk and opportunity management
    - Compliance assessment
  </box>
  <divider color="subtle"/>
  <box gap={1}>
    **D. Audit operations**
    - Audit programme
    - Audit execution
    - Findings management
  </box>
  <divider color="subtle"/>
  <box gap={1}>
    **E. Improvement and performance**
    - Corrective actions
    - Objectives and KPIs
    - Management reviews
  </box>
  <divider color="subtle"/>
  <box gap={1}>
    **F. Intelligence and automation**
    - Workflow engine
    - AI intelligence
    - Reporting and analytics
    - Notifications and integrations
  </box>
</box>

### 4.1 Module specifications

| Module | Principal responsibilities |
|---|---|
| Identity | Users, roles, permissions, authentication |
| Organization | Departments, locations, teams, responsibilities |
| Processes | Process maps, owners, inputs, outputs, KPIs |
| Frameworks | Standards, editions, clauses, requirements |
| Controls | Organizational controls and mappings |
| Documents | Policies, procedures, versions, approvals |
| Evidence | Evidence files, records, provenance |
| Risk | Risk registers, treatment, opportunities |
| Assessment | Requirement evaluation and readiness |
| Audits | Planning, execution, sampling, reporting |
| Findings | Nonconformities, observations, opportunities |
| CAPA | Root cause, action plans, effectiveness |
| Objectives | Targets, indicators, performance |
| Reviews | Management review agendas, decisions, minutes |
| Workflow | Triggers, conditions, actions, escalation |
| Intelligence | AI assistance, search, analysis, recommendations |

## 5. Detailed database architecture

Use PostgreSQL as the system of record.

I recommend UUID primary keys, explicit foreign keys, timestamps and soft deletion only where appropriate.

The database should be divided logically by Django application rather than prematurely splitting into separate databases.

### 5.1 Organizational models

| Model | Important fields |
|---|---|
| Organization | name, registration_number, industry, timezone |
| Department | name, code, parent_department |
| Location | name, address, operational_scope |
| Team | name, department |
| Membership | user, role, department, status |
| Responsibility | user, process, responsibility_type |

### 5.2 Framework models

| Model | Important fields |
|---|---|
| Framework | code, name, publisher |
| FrameworkEdition | framework, edition, status, effective_date |
| Clause | edition, parent, number, title |
| Requirement | clause, reference, description, category |
| GuidanceReference | requirement, guidance_type, reference |
| Control | code, title, description, control_type |
| RequirementControlMap | requirement, control, mapping_type |
| FrameworkRelationship | source_requirement, target_requirement, relationship |

Do not embed all standard requirements into Python source code.

Frameworks should be loaded through versioned data packages and validated before activation.

### 5.3 Evidence and document models

| Model | Important fields |
|---|---|
| Document | title, document_type, owner, status |
| DocumentVersion | document, version, storage_key, checksum |
| DocumentApproval | document_version, approver, decision |
| EvidenceRecord | title, evidence_type, source, collected_at |
| EvidenceVersion | evidence, storage_key, checksum |
| EvidenceLink | evidence, requirement, control, audit |
| EvidenceReview | evidence_version, reviewer, outcome |
| EvidenceAccessLog | evidence, user, action, timestamp |

Evidence must preserve its provenance.

For example, an audit finding should reference the precise evidence version reviewed, not merely the latest version of a document.

### 5.4 Risk models

| Model | Important fields |
|---|---|
| Risk | title, category, description, owner |
| RiskAssessment | likelihood, impact, score, assessed_at |
| RiskTreatment | treatment_option, action_plan, owner |
| Opportunity | description, expected_benefit, owner |
| RiskControl | risk, control, effectiveness |

Support distinct risk categories for quality, information security and environmental management.

Avoid forcing all three into identical scoring criteria. Scoring methods should be configurable.

### 5.5 Audit models

These models form the most important domain of the initial release.

| Model | Purpose |
|---|---|
| AuditProgramme | Annual or periodic audit programme |
| AuditCycle | A specific audit campaign |
| Audit | Individual audit |
| AuditScope | Processes, departments, locations and frameworks |
| AuditCriteria | Requirements and other criteria being evaluated |
| AuditAssignment | Auditor and auditee assignments |
| AuditorDeclaration | Independence and conflict declarations |
| AuditChecklist | Reusable audit checklist |
| AuditQuestion | Individual audit question |
| AuditResponse | Answer and assessment |
| AuditSample | Sampling methodology and selected sample |
| AuditInterview | Interview record |
| AuditObservation | Evidence-based observation |
| AuditEvidenceLink | Link between audit and evidence |
| AuditFinding | Confirmed audit finding |
| AuditReport | Report and approval status |

### 5.6 Findings and corrective action models

| Model | Purpose |
|---|---|
| Finding | Identified nonconformity or observation |
| FindingClassification | Severity and classification |
| RootCauseAnalysis | Root-cause investigation |
| CorrectiveActionPlan | Remediation strategy |
| CorrectiveAction | Individual assigned action |
| ActionVerification | Verification of implementation |
| EffectivenessReview | Assessment of whether recurrence was prevented |
| FindingClosure | Authorized closure record |

A finding must not automatically become closed when an action is marked complete.

The workflow must require verification and an authorized closure decision.

---

## 6. Internal audit execution architecture

I would implement auditing as a state-driven workflow.

<box border radius="lg" padding={3} gap={2}>
  <title size="lg">Audit lifecycle</title>
  <list connector="solid" marker="number" gap={2}>
    <list-item>
      **Programme creation**

      Establish audit frequency, objectives, resources and coverage.
    </list-item>
    <list-item>
      **Audit planning**

      Define scope, criteria, processes, auditors and schedule.
    </list-item>
    <list-item>
      **Pre-audit preparation**

      Review documentation, previous findings and available evidence.
    </list-item>
    <list-item>
      **Audit execution**

      Conduct interviews, inspect records, perform sampling and record observations.
    </list-item>
    <list-item>
      **Finding validation**

      Validate objective evidence and classify findings.
    </list-item>
    <list-item>
      **Audit reporting**

      Prepare, review and approve the audit report.
    </list-item>
    <list-item>
      **Corrective action**

      Assign root-cause investigation and corrective actions.
    </list-item>
    <list-item>
      **Verification and closure**

      Verify implementation and effectiveness before authorized closure.
    </list-item>
  </list>
</box>

### 6.1 Audit independence

The engine should enforce auditor independence through configurable rules.

For example:

- An auditor cannot audit their own work.
- An auditor cannot approve their own corrective action.
- The audit programme owner cannot automatically approve every audit.
- Conflicts of interest must be declared.
- Overrides require justification and an audit trail.

The application should support small organizations where complete separation of responsibilities may be impractical. In those cases, it should document compensating arrangements rather than silently bypass independence requirements.

### 6.2 Audit question engine

The checklist builder should support several question types:

- Requirement verification.
- Process effectiveness.
- Document review.
- Personnel interview.
- Record sampling.
- Observation.
- Measurement and performance verification.

Each question should have:

```text
AuditQuestion
 ├── question
 ├── requirement_reference
 ├── audit_objective
 ├── expected_evidence
 ├── verification_method
 ├── response_type
 ├── mandatory
 └── guidance
```

Possible response states:

- Conforming
- Nonconforming
- Partially conforming
- Not applicable
- Not verified
- Further investigation required

These are audit-workflow states, not automatic certification scores.

## 7. Evidence management and document control

This deserves its own subsystem. A compliance platform without reliable evidence management becomes a checklist application.

### 7.1 Evidence lifecycle

```text
Collection
   ↓
Classification
   ↓
Validation
   ↓
Versioning
   ↓
Review
   ↓
Requirement Mapping
   ↓
Audit Usage
   ↓
Retention / Disposal
```

Evidence sources should include:

- Manual file uploads.
- Generated system records.
- Approved documents.
- Audit interview notes.
- Operational records.
- External integrations.
- Structured data imports.
- Photographs and scanned documents.

### 7.2 Evidence integrity

Every evidence version should have:

- SHA-256 checksum.
- Original filename.
- MIME type.
- File size.
- Uploading user or originating system.
- Collection timestamp.
- Version identifier.
- Review status.
- Retention classification.

Use object storage for files and PostgreSQL for metadata.

I recommend S3-compatible storage, allowing MinIO for self-hosted installations.

**Important:** A checksum establishes file integrity, not the truthfulness of its contents. The system must distinguish between evidence integrity, authenticity and evidential sufficiency.

### 7.3 Document lifecycle

```text
Draft
  ↓
Internal Review
  ↓
Approval
  ↓
Published
  ↓
Superseded / Withdrawn
  ↓
Archived
```

Approved documents should have controlled versions. Editing an approved document should create a new version rather than overwrite the approved version.

---

## 8. AI intelligence architecture

AI should be an assistant layer across QMS Engine, not the authority governing the management system.

I recommend six AI tools initially.

| Tool | Function |
|---|---|
| Requirement Assistant | Explain requirements using authorized references |
| Evidence Analyzer | Identify missing or inconsistent evidence |
| Audit Assistant | Suggest audit questions and sampling approaches |
| Finding Assistant | Help formulate objective findings |
| Root Cause Assistant | Support 5 Whys and Fishbone investigations |
| Management Review Assistant | Summarize trends, actions and performance |

### 8.1 AI architecture

```text
User Interface
      │
      ▼
Intelligence Gateway
      │
      ├── Context Builder
      ├── Permission Filter
      ├── Prompt Registry
      ├── Provider Adapter
      ├── Output Validator
      └── Human Review Queue
                │
                ▼
          Core Modules
```

The intelligence gateway should never have unrestricted database write access.

AI-generated output should be stored separately from approved organizational records until reviewed.

### 8.2 AI-assisted audit preparation

A particularly useful tool would be an audit preparation assistant.

It should:

1. Identify requirements within the selected audit scope.
2. Retrieve mapped processes and controls.
3. Retrieve approved procedures and available evidence.
4. Identify previously recorded findings.
5. Generate suggested audit questions.
6. Identify evidence gaps.
7. Produce a proposed audit plan.

The auditor reviews and approves the generated plan.

### 8.3 AI governance

Every AI-generated recommendation should retain:

- Model/provider identifier.
- Prompt template version.
- Input references.
- Output.
- Timestamp.
- User initiating the operation.
- Review status.
- Reviewer decision.

No external AI provider should receive confidential evidence without explicit administrative configuration and appropriate data-handling controls.

The engine must work with AI disabled.

---

## 9. Workflow and notification engine

I would build a deterministic workflow engine rather than depend entirely on Celery tasks or AI agents.

### Trigger examples

| Trigger | Possible action |
|---|---|
| Audit approaching | Notify audit owner |
| Evidence expiring | Notify document owner |
| CAPA overdue | Escalate to responsible manager |
| Risk reassessment due | Create reassessment task |
| Objective below target | Notify process owner |
| Management review due | Create review workflow |
| New finding approved | Initiate corrective action workflow |
| Action submitted | Request verification |

Workflow definitions should be stored as structured records.

```text
Workflow
 ├── Trigger
 ├── Conditions
 ├── Actions
 ├── Assigned Roles
 ├── Escalation Rules
 └── Execution History
```

Every execution must be traceable.

Celery handles asynchronous execution, Redis handles the broker, and PostgreSQL remains the authoritative workflow record.

## 10. API architecture

Use versioned REST APIs.

Base path:

`/api/v1/`

Suggested endpoint groups:

| Domain | Endpoint |
|---|---|
| Identity | `/identity/` |
| Organization | `/organizations/` |
| Processes | `/processes/` |
| Frameworks | `/frameworks/` |
| Requirements | `/requirements/` |
| Controls | `/controls/` |
| Documents | `/documents/` |
| Evidence | `/evidence/` |
| Risks | `/risks/` |
| Assessments | `/assessments/` |
| Audit programmes | `/audit-programmes/` |
| Audits | `/audits/` |
| Findings | `/findings/` |
| Corrective actions | `/corrective-actions/` |
| Objectives | `/objectives/` |
| Reviews | `/management-reviews/` |
| Workflows | `/workflows/` |
| Intelligence | `/intelligence/` |
| Reports | `/reports/` |

### Important API operations

```text
POST   /audits/
POST   /audits/{id}/plan/
POST   /audits/{id}/start/
POST   /audits/{id}/responses/
POST   /audits/{id}/observations/
POST   /audits/{id}/submit-for-review/
POST   /audits/{id}/approve-report/

POST   /findings/
POST   /findings/{id}/root-cause/
POST   /findings/{id}/corrective-actions/
POST   /corrective-actions/{id}/submit-verification/
POST   /corrective-actions/{id}/verify/
POST   /findings/{id}/close/
```

State transitions should be implemented as explicit domain operations, not arbitrary updates to model status fields.

---

## 11. Security architecture

Even as free software, QMS Engine will contain sensitive corporate information.

I recommend the following controls:

| Area | Requirement |
|---|---|
| Authentication | Secure session authentication; optional OIDC |
| Authorization | Role-based and object-level permissions |
| Passwords | Django's secure password hashing |
| Transport | HTTPS |
| Storage | Encrypted backups and protected object storage |
| Database | Least-privilege database account |
| Sessions | Secure, HTTP-only cookies |
| Audit logs | Append-only event records |
| Secrets | Environment configuration and secret management |
| Backups | Scheduled encrypted backups |
| Recovery | Tested restoration procedures |
| File uploads | Type validation, size limits and malware scanning |

### 11.1 Initial roles

- System Administrator
- IMS Manager
- Quality Manager
- Information Security Manager
- Environmental Manager
- Internal Auditor
- Lead Auditor
- Process Owner
- Document Controller
- Corrective Action Owner
- Management Reviewer
- Read-only Observer

Roles should be composable. One user may hold several responsibilities.

### 11.2 Audit trail

The audit trail is distinct from the internal audit module.

It records application activity, including:

- User authentication events.
- Permission changes.
- Document approvals.
- Evidence uploads and reviews.
- Audit plan modifications.
- Finding creation and changes.
- Corrective action decisions.
- Workflow execution.
- Administrative overrides.

Use an append-only event model with restricted write permissions and periodic integrity verification. Do not rely on a simple editable `created_at`/`updated_at` pair to provide auditability.

---

## 12. Frontend architecture

I recommend Next.js with TypeScript.

The interface should be an operational workspace rather than a conventional compliance dashboard filled with percentage indicators.

### Primary navigation

<box border radius="lg" padding={3} gap={2}>
  <row align="center" justify="between">
    **QMS Engine**
    <badge>Workspace</badge>
  </row>
  <divider color="subtle"/>
  {#each [{i:"layout-dashboard",n:"Overview"},{i:"building-2",n:"Organization"},{i:"workflow",n:"Processes"},{i:"book-open",n:"Frameworks & Controls"},{i:"file-check",n:"Documents & Evidence"},{i:"shield-alert",n:"Risks & Opportunities"},{i:"clipboard-check",n:"Internal Audits"},{i:"alert-circle",n:"Findings & CAPA"},{i:"target",n:"Objectives & KPIs"},{i:"users",n:"Management Reviews"},{i:"git-branch",n:"Workflows"},{i:"brain-circuit",n:"Intelligence"},{i:"chart-no-axes-combined",n:"Reports"},{i:"settings",n:"Administration"}] as item}
    <row align="center" gap={3} padding={{y:1}}>
      <icon name={item.i} color="secondary" size="sm"/>
      <text size="sm">{item.n}</text>
    </row>
  {/each}
</box>

### Main dashboard

The dashboard should provide:

- Active audit programmes.
- Upcoming audits.
- Outstanding findings.
- Overdue corrective actions.
- Evidence awaiting approval.
- Risk reassessment deadlines.
- Quality, security and environmental objectives.
- Management review actions.
- Recent organizational changes.

### Internal audit workspace

This should have a dedicated interface with:

1. Audit overview.
2. Audit scope and criteria.
3. Checklist.
4. Evidence collection.
5. Interviews and sampling.
6. Observations.
7. Findings.
8. Report.
9. Review and approval.

The auditor should be able to complete an audit without repeatedly navigating between unrelated sections.

## 13. Repository and implementation structure

The new repository should be independent of Trustportal.

Proposed repository:

<box border radius="lg" padding={3} gap={2}>
  <row align="center" gap={2}>
    <icon name="github" size="xl"/>
    **Duo-machina / qms-engine**
  </row>
  <text color="secondary" size="xs">Proposed repository name — not yet created.</text>
  <divider color="subtle"/>
  ```text
  qms-engine/
  ├── backend/
  │   ├── config/
  │   ├── core/
  │   ├── identity/
  │   ├── organization/
  │   ├── processes/
  │   ├── frameworks/
  │   ├── controls/
  │   ├── documents/
  │   ├── evidence/
  │   ├── risks/
  │   ├── assessments/
  │   ├── audits/
  │   ├── findings/
  │   ├── capa/
  │   ├── objectives/
  │   ├── reviews/
  │   ├── workflows/
  │   ├── intelligence/
  │   └── reporting/
  │
  ├── frontend/
  │   ├── app/
  │   ├── components/
  │   ├── modules/
  │   ├── hooks/
  │   └── lib/
  │
  ├── framework_packs/
  │   ├── iso-9001-2026/
  │   ├── iso-iec-27001-2022/
  │   └── iso-14001-2026/
  │
  ├── infrastructure/
  │   ├── docker/
  │   ├── storage/
  │   ├── backup/
  │   └── deployment/
  │
  ├── tests/
  │   ├── unit/
  │   ├── integration/
  │   ├── security/
  │   └── acceptance/
  │
  ├── docs/
  │   ├── architecture/
  │   ├── specifications/
  │   ├── api/
  │   ├── security/
  │   └── operations/
  │
  ├── .github/
  │   └── workflows/
  ├── docker-compose.yml
  ├── README.md
  ├── LICENSE
  └── CONTRIBUTING.md
  ```
</box>

### Technology baseline

| Component | Version / approach |
|---|---|
| Python | 3.12+ |
| Django | 5.2 LTS |
| Django REST Framework | Compatible stable release |
| PostgreSQL | 16+ |
| Redis | 7+ |
| Celery | 5.x |
| Next.js | Current stable |
| TypeScript | Strict mode |
| Tailwind CSS | Current stable |
| MinIO | S3-compatible storage |
| Docker | Compose deployment |

I would upgrade Trustportal's Django 5.0 foundation rather than carry its original dependency versions forward.

## 14. Testing and acceptance requirements

QMS Engine needs more than ordinary CRUD tests.

### Functional testing

- Framework installation and versioning.
- Requirement-to-control mapping.
- Evidence collection and retrieval.
- Document version control.
- Audit scheduling and execution.
- Auditor assignment and independence.
- Finding classification.
- Corrective action workflows.
- Verification and closure.
- Management review generation.

### Security testing

- Unauthorized document access.
- Cross-department permission boundaries.
- Privilege escalation.
- Evidence modification attempts.
- Audit record tampering.
- Session security.
- File upload attacks.
- API authorization.

### Integrity testing

These are particularly important:

1. An approved document cannot be silently overwritten.
2. An evidence version referenced by a finding remains identifiable.
3. A closed finding cannot be silently reopened or modified.
4. An auditor cannot approve their own work where independence rules prohibit it.
5. Every critical workflow transition produces an event.
6. AI cannot bypass approval workflows.
7. Database restoration preserves evidence relationships and audit history.

### Release acceptance

I would require:

- All critical workflow tests passing.
- No unresolved critical or high-severity security vulnerabilities.
- Successful backup and restoration tests.
- Successful Docker deployment from a clean environment.
- API documentation.
- Installation and administrator documentation.
- Framework package validation.
- Export and portability testing.

## 15. Development roadmap

I would structure development into eight milestones.

<box border radius="lg" padding={3} gap={3}>
  <list connector="solid" marker="number" gap={3}>
    <list-item>
      **M0 — Architecture and foundations**

      <badge color="success">Specification</badge>

      Repository setup, architectural decisions, data model, security baseline and framework package format.
    </list-item>
    <list-item>
      **M1 — Organizational and framework engine**

      Identity, departments, roles, processes, framework registry and requirement mapping.
    </list-item>
    <list-item>
      **M2 — Evidence and document management**

      Versioning, approvals, evidence provenance, storage and retention.
    </list-item>
    <list-item>
      **M3 — Risk and assessment engine**

      Risk registers, opportunities, controls, readiness assessments and process mapping.
    </list-item>
    <list-item>
      **M4 — Internal audit engine**

      Audit programmes, planning, assignments, checklists, execution, findings and reporting.
    </list-item>
    <list-item>
      **M5 — Corrective actions and performance**

      Root cause, CAPA, verification, objectives, KPIs and management reviews.
    </list-item>
    <list-item>
      **M6 — Intelligence and automation**

      AI assistants, deterministic workflows, notifications and analytics.
    </list-item>
    <list-item>
      **M7 — Production hardening**

      Security testing, backup, deployment, documentation and public release.
    </list-item>
  </list>
</box>

My recommendation is to make M4 the first major product milestone. At that point, Duomachina should be able to manage a complete internal audit cycle using the software.

---

## 16. Framework licensing and distribution

There is an important distinction between making the application free and redistributing standards.

The software can provide original audit templates, workflow structures, mappings and implementation tools. We should not reproduce copyrighted ISO requirements or standard text without appropriate licensing.

Framework packs should therefore support:

- Original explanatory content.
- Clause identifiers and references.
- User-supplied licensed standard documents where appropriate.
- Original audit question templates.
- User-defined organizational controls.
- Framework edition updates.
- Transition mapping.

For the software licence, I favour **Apache License 2.0**. It allows commercial and non-commercial use, modification and redistribution while providing an explicit patent licence.

## 17. How Duomachina should use it internally

I would make Duomachina the first operational deployment.

The initial internal configuration should include:

| Management area | Duomachina application |
|---|---|
| Quality | Engineering delivery, software testing, service quality |
| Information security | Access control, infrastructure, development security |
| Environmental | Hosting footprint, resource use, operational impacts |
| Processes | Engineering, consultancy, product operations |
| Evidence | Policies, technical records, testing, approvals |
| Audits | Internal engineering and management-system audits |
| CAPA | Engineering defects, process failures, audit findings |
| Management reviews | Business and management-system performance |

This also gives us an actual environment in which to validate the product before making it publicly available.

---

# 18. Immediate engineering decisions

Before moving to the implementation specification, there are three details I would settle.

{@body const [frontend,setFrontend] = DIL.useState("next")}
{@body const [auth,setAuth] = DIL.useState("local")}
{@body const [license,setLicense] = DIL.useState("apache")}
{@body const [extra,setExtra] = DIL.useState("Use Duomachina internally as the first deployment.")}
<box border radius="lg" padding={3} gap={3}>
  **1. Frontend architecture**
  <radio-group direction="col" value={frontend} onChange={setFrontend}>
    <radio value="next">Next.js + Django REST API (recommended)</radio>
    <radio value="django">Django templates + HTMX</radio>
    <radio value="react">React + Django REST API</radio>
  </radio-group>
  <divider color="subtle"/>
  **2. Authentication**
  <radio-group direction="col" value={auth} onChange={setAuth}>
    <radio value="local">Independent local authentication</radio>
    <radio value="oidc">OIDC / external identity provider only</radio>
    <radio value="hybrid">Local authentication + optional OIDC</radio>
  </radio-group>
  <divider color="subtle"/>
  **3. Open-source licence**
  <radio-group direction="col" value={license} onChange={setLicense}>
    <radio value="apache">Apache 2.0</radio>
    <radio value="mit">MIT</radio>
    <radio value="agpl">AGPL-3.0</radio>
  </radio-group>
  <divider color="subtle"/>
  **Additional engineering instructions**
  <textarea value={extra} onChange={setExtra} rows={2}/>
  <button block onClick={()=>GenUI.issueNewTurn("Finalize QMS Engine engineering decisions: frontend: "+frontend+"; authentication: "+auth+"; licence: "+license+"; additional instructions: "+extra+". Produce the implementation-ready technical specification, database relationships, state machines, API contracts and Phase 0/1 development plan.")}>Finalize engineering decisions</button>
</box>

**One strategic recommendation:** Keep QMS Engine independent of Duomachina's commercial product infrastructure. It should be a standalone open-source project with its own repository, deployment, documentation and release process. Duomachina should be its creator and maintainer, not a runtime dependency.

That gives us a reusable engineering asset rather than another application tightly coupled to the company's internal systems.

## You

Finalize QMS Engine engineering decisions: frontend: django; authentication: local; licence: apache; additional instructions: Use Duomachina internally as the first deployment.. Produce the implementation-ready technical specification, database relationships, state machines, API contracts and Phase 0/1 development plan.

## ChatGPT

# QMS Engine — Implementation-Ready Engineering Specification

<row align="center" gap={2} wrap="wrap">
  <badge color="success">Decisions finalized</badge>
  <badge color="info">Single-tenant</badge>
  <badge>Apache 2.0</badge>
</row>

QMS Engine will be an independently deployable, open-source Integrated Management System (IMS) platform maintained by Duomachina. It will support the operation, monitoring, auditing and improvement of management systems aligned with:

- ISO 9001:2026 — Quality Management System.
- ISO/IEC 27001:2022, including Amendment 1:2024 — Information Security Management System.
- ISO 14001:2026 — Environmental Management System.

These are the editions to target in the initial framework packs. ISO 9001:2026 and ISO 14001:2026 are published editions; ISO/IEC 27001:2022 remains the current edition, with its 2024 amendment. <Cite refs={["turn785347search8","turn785347search0","turn785347search6","turn785347search9"]}/>

## 1. Final engineering decisions

| Area | Decision |
|---|---|
| Product | QMS Engine |
| Repository | `Duo-machina/qms-engine` (proposed) |
| Frontend | Django templates + HTMX |
| Backend | Django + Django REST Framework |
| Authentication | Local authentication |
| Deployment | Single organization per installation |
| Database | PostgreSQL |
| Background processing | Celery + Redis |
| Evidence storage | S3-compatible object storage; MinIO for self-hosted deployment |
| AI | Optional provider adapter; disabled by default |
| License | Apache License 2.0 |
| First deployment | Duomachina internal IMS |
| Runtime dependency on Duomachina | None |

**Important architectural distinction:** QMS Engine is a Django application with a server-rendered primary interface. DRF provides a versioned API for integrations, future mobile clients and external automation. HTMX provides interactive page updates without introducing a separate frontend application.

Duomachina will be the first operational deployment, but the application must not contain Duomachina-specific assumptions, organization data, branding dependencies or infrastructure requirements.

## 2. Product boundaries

### 2.1 What QMS Engine is

QMS Engine is an operational management-system platform for:

1. Defining organizational processes and responsibilities.
2. Managing policies, procedures and controlled documents.
3. Maintaining requirements and control mappings.
4. Recording risks, opportunities and objectives.
5. Collecting and managing evidence.
6. Planning and executing internal audits.
7. Recording nonconformities and corrective actions.
8. Monitoring performance and management reviews.
9. Maintaining traceability across all these activities.

### 2.2 What it is not

The initial product will not:

- Issue ISO certificates or make certification decisions.
- Guarantee that an organization is compliant or audit-ready.
- Replace an accredited certification body.
- Automatically declare a requirement compliant based only on uploaded evidence.
- Allow AI to approve documents, close findings or authorize corrective actions.
- Require an external AI provider to operate.
- Provide multi-tenant SaaS infrastructure in the initial release.

### 2.3 Framework licensing boundary

The software will be Apache 2.0. That does not make ISO publications or their copyrighted text freely redistributable.

Framework packs should contain original explanatory material, clause identifiers, metadata, mappings, audit prompts and implementation guidance. They must not reproduce copyrighted standard text without appropriate permission. Users can reference or provide licensed standard documents where legally permitted.

---

## 3. System architecture



```mermaid
flowchart TB
    U[Users and Auditors] --> UI[Django Templates + HTMX]
    UI --> APP[Django Application]
    API[REST API v1] --> APP

    APP --> IAM[Identity and Access]
    APP --> DOM[Management System Domains]
    APP --> AUDIT[Audit and CAPA Engine]
    APP --> WF[Workflow Engine]
    APP --> INT[Optional Intelligence Gateway]

    DOM --> DB[(PostgreSQL)]
    IAM --> DB
    AUDIT --> DB
    WF --> DB
    INT --> DB

    APP --> OBJ[(S3 / MinIO Evidence Storage)]
    APP --> REDIS[(Redis)]
    REDIS --> CELERY[Celery Workers]
    CELERY --> DB
    CELERY --> OBJ
    INT --> AI[Optional AI Provider]
```



### 3.1 Application layers

| Layer | Responsibility |
|---|---|
| Presentation | Django templates, HTMX, forms, dashboards |
| API | DRF serializers, permissions, viewsets and domain commands |
| Application services | Business operations and state transitions |
| Domain models | Entities, constraints and relationships |
| Domain events | Auditable records of important operations |
| Infrastructure | Database, object storage, Redis, Celery |
| Intelligence | Optional AI provider integration |
| Framework packs | Versioned management-system framework definitions |

**Engineering rule:** views and serializers must not contain complex business logic. State transitions, permission-sensitive operations and cross-module transactions belong in application services.

### 3.2 Django application boundaries

```text
backend/
├── config/
├── core/
├── identity/
├── organization/
├── processes/
├── frameworks/
├── controls/
├── documents/
├── evidence/
├── risks/
├── assessments/
├── audits/
├── findings/
├── capa/
├── objectives/
├── reviews/
├── workflows/
├── intelligence/
├── reporting/
└── notifications/
```

Each application owns its models, services, selectors, permissions, serializers, views, tests and migrations.

Recommended internal structure:

```text
audits/
├── models/
│   ├── programme.py
│   ├── audit.py
│   ├── checklist.py
│   ├── response.py
│   └── assignment.py
├── services/
│   ├── planning.py
│   ├── execution.py
│   ├── review.py
│   └── closure.py
├── selectors/
├── api/
├── views/
├── permissions.py
├── admin.py
└── tests/
```

Use a modular monolith. Do not introduce microservices for this product. The operational complexity would outweigh the benefits at the initial deployment scale.

## 4. Technology baseline

The baseline should favour stable dependencies and a maintainable deployment rather than adopting every latest release immediately.

| Component | Initial baseline | Notes |
|---|---|---|
| Python | 3.13 | Pin exact patch in runtime image |
| Django | 5.2 LTS | Security support through April 2028 |
| Django REST Framework | Compatible stable release | Verify Django 5.2 compatibility in Phase 0 |
| PostgreSQL | 16+ | Primary system of record |
| Redis | 7+ | Broker and cache |
| Celery | 5.x | Background jobs |
| HTMX | 2.x | Interactive server-rendered UI |
| Tailwind CSS | 4.x | UI styling |
| MinIO | S3-compatible | Evidence object storage |
| Docker Compose | Current stable | Local and single-server deployment |
| Nginx | Current stable | Reverse proxy and TLS termination |

Django 6.1.4 is the latest official release surfaced by the Django downloads page, but Django 5.2 is the LTS series with a longer support window. For this system, I recommend 5.2 LTS initially, with an explicit upgrade assessment before implementation begins. <Cite refs={["turn359730search0","turn359730search1"]}/>

**Dependency policy**

- Pin all direct dependencies and lock transitive dependencies.
- Use automated dependency and vulnerability checks.
- Do not upgrade production dependencies automatically.
- Test upgrades in CI before merging.
- Maintain a supported-version policy in `docs/operations/dependency-policy.md`.

---

## 5. Database architecture and relationships

PostgreSQL is the authoritative store for organizational data, configuration, workflow state, audit records and metadata. Object storage holds binary documents and evidence files.

Use UUID primary keys for domain entities. Use explicit foreign keys, database constraints and indexes. Use `PROTECT` for relationships whose deletion could destroy audit history.

### 5.1 Entity relationship overview



```mermaid
erDiagram
    ORGANIZATION ||--o{ DEPARTMENT : contains
    ORGANIZATION ||--o{ LOCATION : operates
    ORGANIZATION ||--o{ USER_PROFILE : employs
    DEPARTMENT ||--o{ TEAM : contains
    USER_PROFILE ||--o{ MEMBERSHIP : has
    TEAM ||--o{ MEMBERSHIP : includes

    ORGANIZATION ||--o{ PROCESS : defines
    ORGANIZATION ||--o{ FRAMEWORK_INSTALLATION : adopts
    FRAMEWORK ||--o{ FRAMEWORK_EDITION : publishes
    FRAMEWORK_EDITION ||--o{ CLAUSE : contains
    CLAUSE ||--o{ REQUIREMENT : defines

    REQUIREMENT }o--o{ CONTROL : maps
    PROCESS }o--o{ CONTROL : implements
    CONTROL ||--o{ EVIDENCE_LINK : supported_by
    EVIDENCE ||--o{ EVIDENCE_VERSION : has
    EVIDENCE_VERSION ||--o{ EVIDENCE_LINK : referenced_by

    ORGANIZATION ||--o{ RISK : records
    RISK ||--o{ RISK_ASSESSMENT : assessed_by
    RISK }o--o{ CONTROL : treated_by

    AUDIT_PROGRAMME ||--o{ AUDIT : schedules
    AUDIT ||--o{ AUDIT_RESPONSE : records
    AUDIT ||--o{ FINDING : identifies
    FINDING ||--o{ CORRECTIVE_ACTION : requires
    CORRECTIVE_ACTION ||--o{ ACTION_VERIFICATION : verified_by

    ORGANIZATION ||--o{ DOCUMENT : controls
    DOCUMENT ||--o{ DOCUMENT_VERSION : versions
    ORGANIZATION ||--o{ OBJECTIVE : tracks
    ORGANIZATION ||--o{ MANAGEMENT_REVIEW : conducts
```



The diagram is a domain overview, not a complete migration specification. The detailed model definitions below are the implementation contract.

### 5.2 Organization and identity

| Model | Important fields | Relationships |
|---|---|---|
| `Organization` | `id`, `name`, `legal_name`, `registration_number`, `timezone`, `status` | Root organization |
| `Department` | `id`, `organization_id`, `name`, `code`, `parent_id` | Organization, parent department |
| `Location` | `id`, `organization_id`, `name`, `address`, `status` | Organization |
| `Team` | `id`, `department_id`, `name`, `description` | Department |
| `User` | Custom `AbstractUser`; email, username, active status | Django identity |
| `UserProfile` | `user_id`, `employee_code`, `job_title`, `status` | User |
| `Membership` | `user_id`, `department_id`, `team_id`, `effective_from`, `effective_to` | User and organizational units |
| `Role` | `name`, `description`, `system_role` | Permission definitions |
| `UserRole` | `user_id`, `role_id`, `scope_type`, `scope_id` | User and role |
| `Responsibility` | `process_id`, `user_id`, `responsibility_type` | Process and responsible user |

Use Django's permission framework as the foundation, with application-level permissions for organization, department, process and object scope.

### 5.3 Framework registry

| Model | Important fields |
|---|---|
| `Framework` | `id`, `code`, `name`, `publisher` |
| `FrameworkEdition` | `framework_id`, `edition`, `published_on`, `status`, `amendment_metadata` |
| `FrameworkInstallation` | `organization_id`, `framework_edition_id`, `adopted_on`, `status` |
| `Clause` | `edition_id`, `parent_id`, `clause_number`, `title`, `sequence` |
| `Requirement` | `clause_id`, `requirement_code`, `title`, `interpretation`, `requirement_type` |
| `GuidanceReference` | `requirement_id`, `reference_type`, `content`, `source_reference` |
| `FrameworkRelationship` | `source_requirement_id`, `target_requirement_id`, `relationship_type` |
| `RequirementControlMap` | `requirement_id`, `control_id`, `mapping_strength`, `rationale` |

Framework editions must be immutable after publication into an installation. A correction to a framework pack should create a new pack version and a controlled migration process. Existing audits must retain references to the original edition and requirement records.

`requirement_type` should distinguish, at minimum:

- Requirement.
- Guidance reference.
- Informative reference.
- Organizational interpretation.

Do not represent guidance as a mandatory requirement.

### 5.4 Controls and processes

| Model | Important fields |
|---|---|
| `Process` | `organization_id`, `code`, `name`, `owner_id`, `purpose`, `status` |
| `ProcessVersion` | `process_id`, `version`, `description`, `effective_from`, `approved_document_id` |
| `Control` | `organization_id`, `code`, `name`, `description`, `control_type`, `owner_id`, `status` |
| `RequirementControlMap` | `requirement_id`, `control_id`, `rationale` |
| `ProcessControlMap` | `process_id`, `control_id`, `implementation_notes` |
| `ControlAssessment` | `control_id`, `assessor_id`, `result`, `assessed_at`, `notes` |

A control is an organizational mechanism used to address one or more requirements. It is not automatically equivalent to a requirement.

### 5.5 Documents and evidence

| Model | Important fields |
|---|---|
| `Document` | `organization_id`, `document_code`, `title`, `document_type`, `owner_id`, `current_version_id`, `status` |
| `DocumentVersion` | `document_id`, `version_number`, `storage_key`, `checksum`, `created_by`, `created_at` |
| `DocumentApproval` | `document_version_id`, `approver_id`, `decision`, `decision_at`, `comments` |
| `EvidenceRecord` | `organization_id`, `title`, `source_type`, `owner_id`, `classification`, `status` |
| `EvidenceVersion` | `evidence_id`, `storage_key`, `checksum_sha256`, `mime_type`, `size_bytes`, `original_filename`, `collected_at`, `uploaded_by` |
| `EvidenceLink` | `evidence_version_id`, `target_type`, `target_id`, `relationship_type`, `created_by` |
| `EvidenceReview` | `evidence_version_id`, `reviewer_id`, `decision`, `reviewed_at`, `comments` |
| `EvidenceAccessLog` | `evidence_version_id`, `user_id`, `action`, `timestamp`, `request_metadata` |

For `EvidenceLink`, I recommend explicit foreign keys rather than a generic Django `GenericForeignKey` for core relationships. Create specific mapping tables for requirements, controls, risks, audit responses and findings. This preserves referential integrity.

The checksum is an integrity check: it can detect whether a file has changed. It does not prove that the evidence is authentic, sufficient or accurate.

### 5.6 Risk and opportunity

| Model | Important fields |
|---|---|
| `Risk` | `organization_id`, `code`, `title`, `description`, `category`, `owner_id`, `status` |
| `RiskAssessment` | `risk_id`, `likelihood`, `impact`, `score`, `methodology_version`, `assessed_by`, `assessed_at` |
| `RiskTreatment` | `risk_id`, `treatment_type`, `plan`, `owner_id`, `due_date`, `status` |
| `RiskControl` | `risk_id`, `control_id`, `relationship_type` |
| `Opportunity` | `organization_id`, `title`, `description`, `owner_id`, `status` |
| `OpportunityAction` | `opportunity_id`, `action`, `owner_id`, `due_date`, `status` |

Risk scoring must be configurable. Quality, information security and environmental risk assessments should not be forced into one universal scoring model.

### 5.7 Audit and corrective action

| Model | Important fields |
|---|---|
| `AuditProgramme` | `organization_id`, `name`, `period_start`, `period_end`, `owner_id`, `status` |
| `Audit` | `programme_id`, `audit_code`, `title`, `lead_auditor_id`, `scope`, `criteria`, `planned_start`, `planned_end`, `status` |
| `AuditAssignment` | `audit_id`, `user_id`, `role`, `conflict_declared`, `conflict_notes` |
| `AuditChecklist` | `audit_id`, `title`, `version`, `status` |
| `AuditQuestion` | `checklist_id`, `requirement_id`, `question`, `question_type`, `sequence` |
| `AuditResponse` | `question_id`, `result`, `response_notes`, `auditor_id`, `responded_at` |
| `AuditSample` | `response_id`, `sample_description`, `sample_reference`, `result` |
| `AuditObservation` | `audit_id`, `description`, `classification`, `evidence_reference` |
| `Finding` | `audit_id`, `requirement_id`, `classification`, `description`, `owner_id`, `status` |
| `FindingEvidence` | `finding_id`, `evidence_version_id`, `relationship_type` |
| `RootCauseAnalysis` | `finding_id`, `method`, `analysis`, `completed_by`, `completed_at` |
| `CorrectiveActionPlan` | `finding_id`, `plan`, `owner_id`, `due_date`, `status` |
| `CorrectiveAction` | `plan_id`, `description`, `owner_id`, `due_date`, `status` |
| `ActionVerification` | `action_id`, `verifier_id`, `result`, `verified_at`, `comments` |
| `EffectivenessReview` | `finding_id`, `reviewer_id`, `result`, `reviewed_at`, `notes` |
| `FindingClosure` | `finding_id`, `closed_by`, `closed_at`, `closure_reason` |

### 5.8 Objectives and management reviews

| Model | Important fields |
|---|---|
| `Objective` | `organization_id`, `code`, `title`, `framework_area`, `owner_id`, `target_value`, `unit`, `status` |
| `ObjectiveMeasurement` | `objective_id`, `value`, `measured_at`, `source`, `recorded_by` |
| `ManagementReview` | `organization_id`, `title`, `review_date`, `chair_id`, `status` |
| `ReviewAgendaItem` | `review_id`, `topic`, `framework_area`, `sequence` |
| `ReviewInput` | `review_id`, `input_type`, `source_reference`, `summary` |
| `ReviewDecision` | `review_id`, `decision`, `owner_id`, `due_date`, `status` |
| `ReviewOutput` | `review_id`, `output_type`, `description`, `owner_id` |

Management reviews can be integrated across all three frameworks while retaining separate framework-specific inputs and outputs.

### 5.9 Cross-cutting system records

These are mandatory, not optional enhancements:

- `AuditEvent`: append-only application activity record.
- `WorkflowDefinition`: trigger, condition and action configuration.
- `WorkflowExecution`: execution state and timestamps.
- `Notification`: recipient, channel, content reference and delivery status.
- `SystemSetting`: deployment-level configuration.
- `FileObject`: object storage metadata and lifecycle state.
- `ExportJob`: export request, status, output location and requesting user.

Every important business event should record the actor, object, operation, timestamp, outcome and relevant before/after state.

### 5.10 Database constraints and indexes

Implement at least these constraints:

- Unique `Organization.name` is not required; organization identity is established by its deployment record.
- Unique department code within an organization.
- Unique process code within an organization.
- Unique document code within an organization.
- Unique audit code within an organization.
- Unique finding code within an organization.
- Unique framework edition identifier within its framework.
- Unique clause number within its parent clause and edition.
- Unique requirement code within an edition.
- Unique version number within its document or evidence record.
- One current version per document.
- One active membership for a user and organizational unit where applicable.
- One active installation per framework edition per organization.

Index foreign keys and frequently filtered fields such as `status`, `owner_id`, `due_date`, `created_at`, `framework_edition_id` and `audit_id`.

Use database transactions for all critical state transitions. Do not use signals as the primary implementation mechanism for business workflows.

---

## 6. State machines and business rules

All state transitions must be performed through domain services. The frontend must not be able to change a record's status by submitting an arbitrary status value.

### 6.1 Controlled documents



```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> InternalReview: Submit
    InternalReview --> Draft: Return for revision
    InternalReview --> Approved: Approve
    Approved --> Published: Publish
    Published --> Superseded: Replace with new version
    Published --> Withdrawn: Withdraw
    Superseded --> Archived: Retention complete
    Withdrawn --> Archived: Retention complete
```



Rules:

- Drafts are editable by authorized owners.
- Reviewers cannot approve their own document where separation of duties is required.
- Approval applies to an exact document version.
- Published versions cannot be overwritten.
- Revisions create a new version and repeat the approval process.
- Superseded and withdrawn versions remain retrievable according to retention rules.

### 6.2 Evidence



```mermaid
stateDiagram-v2
    [*] --> Submitted
    Submitted --> UnderReview
    UnderReview --> Accepted
    UnderReview --> Rejected
    Rejected --> Submitted: Resubmit new version
    Accepted --> Expired: Review or validity expires
    Accepted --> Superseded: New version accepted
    Expired --> UnderReview: Reassessment
    Superseded --> Archived
```



Rules:

- Evidence records and evidence versions are separate entities.
- Every review applies to one exact version.
- A replacement file creates a new version; it never silently replaces the old object.
- Accepted evidence may be linked to multiple requirements, controls, risks and audit responses.
- Expired evidence must remain visible in historical audits.
- Evidence deletion must respect retention and legal-hold requirements.

### 6.3 Audit lifecycle



```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Planned: Approve plan
    Planned --> InPreparation: Begin preparation
    InPreparation --> InProgress: Start audit
    InProgress --> FindingsReview: Submit results
    FindingsReview --> InProgress: Return for additional work
    FindingsReview --> ReportDraft: Validate findings
    ReportDraft --> ReportReview: Submit report
    ReportReview --> ReportDraft: Return for revision
    ReportReview --> Issued: Approve report
    Issued --> Closed: Complete audit administration
```



Rules:

- An audit cannot start without approved scope, criteria, dates and assigned personnel.
- Assigned auditors must declare conflicts of interest.
- A person must not audit their own work.
- A lead auditor must approve the audit report.
- Audit results must preserve the requirement edition and criteria used at the time.
- An issued report is immutable. Corrections require a controlled amendment or addendum.
- Closing an audit does not close its findings or corrective actions.

### 6.4 Audit response results

These are assessment outcomes, not audit lifecycle states:

| Result | Meaning |
|---|---|
| Conforming | Evidence supports the audit criterion |
| Nonconforming | Evidence demonstrates failure to meet a criterion |
| Partially conforming | Some elements are met, others are not |
| Not applicable | Criterion does not apply, with rationale |
| Not verified | Insufficient verification performed |
| Further investigation | Additional work is required |

A response must include its auditor, timestamp, criterion, notes and supporting evidence references where applicable.

### 6.5 Findings



```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Submitted: Submit finding
    Submitted --> Validated: Validate finding
    Submitted --> Draft: Return for revision
    Validated --> ActionPlanning
    ActionPlanning --> ActionInProgress: Approve plan
    ActionInProgress --> VerificationPending: Submit completion
    VerificationPending --> ActionInProgress: Reject verification
    VerificationPending --> EffectivenessReview: Verify implementation
    EffectivenessReview --> ActionInProgress: Ineffective
    EffectivenessReview --> Closed: Effective and authorized closure
```



Rules:

- A finding must reference an audit or an explicitly authorized non-audit source.
- Finding classification must be configurable by the organization.
- A finding cannot be closed simply because its action is marked complete.
- Closure requires verified implementation and an effectiveness decision.
- The closure decision must be made by an authorized person who is not prohibited from reviewing their own work.
- Reopening a closed finding requires a recorded reason and an audit event.

### 6.6 Corrective actions

A corrective action follows:

`Draft → Submitted → Approved → In Progress → Submitted for Verification → Verified`

Alternative outcomes:

- `Rejected` returns the action to `In Progress`.
- `Cancelled` requires authorization and a reason.
- `Overdue` is a calculated condition, not a terminal state.

Do not model overdue as a state that prevents further action. It is a condition based on the due date and completion status.

### 6.7 Risk lifecycle

`Identified → Assessed → Treatment Planned → Treatment In Progress → Monitoring → Closed`

Reassessment returns the risk to `Assessed`. Risk closure requires an authorized decision and a recorded rationale. Residual risk must be retained after treatment.

### 6.8 Management review

`Draft → Prepared → Scheduled → In Progress → Awaiting Approval → Approved → Completed`

A completed review must retain:

- Inputs considered.
- Attendees and roles.
- Decisions.
- Resource requirements.
- Assigned actions.
- Owners and due dates.
- Approval record.

---

## 7. API contracts

The primary user interface uses Django views and forms. The REST API is a separate, stable application interface.

**API base:** `/api/v1/`

Use JSON request and response bodies, UUID identifiers, ISO 8601 timestamps and standard HTTP status codes.

### 7.1 API conventions

- `GET` retrieves resources.
- `POST` creates resources or invokes explicit domain commands.
- `PATCH` updates editable fields only.
- `DELETE` is restricted to eligible draft or non-auditable records.
- No general-purpose `PATCH {"status": "approved"}` operation.
- List endpoints support pagination, filtering, ordering and search.
- Mutating requests require authenticated users and CSRF protection where session authentication is used.
- Critical commands accept an `Idempotency-Key` header to prevent duplicate execution on retries.
- Return a consistent error format.

Example:

```json
{
  "error": {
    "code": "INVALID_STATE_TRANSITION",
    "message": "An audit cannot be issued before report approval.",
    "details": {
      "current_state": "report_review",
      "requested_action": "issue"
    }
  }
}
```

### 7.2 Endpoint map

| Domain | Endpoints |
|---|---|
| Identity | `/identity/users/`, `/identity/roles/`, `/identity/permissions/` |
| Organization | `/organization/`, `/organization/departments/`, `/organization/locations/`, `/organization/teams/` |
| Processes | `/processes/`, `/processes/{id}/versions/` |
| Frameworks | `/frameworks/`, `/frameworks/editions/`, `/frameworks/installations/` |
| Requirements | `/requirements/`, `/requirements/{id}/controls/` |
| Controls | `/controls/`, `/controls/{id}/assessments/` |
| Documents | `/documents/`, `/documents/{id}/versions/`, `/documents/{id}/approvals/` |
| Evidence | `/evidence/`, `/evidence/{id}/versions/`, `/evidence/{id}/reviews/` |
| Risks | `/risks/`, `/risks/{id}/assessments/`, `/risks/{id}/treatments/` |
| Assessments | `/assessments/`, `/assessments/{id}/results/` |
| Audit programmes | `/audit-programmes/`, `/audit-programmes/{id}/audits/` |
| Audits | `/audits/`, `/audits/{id}/assignments/`, `/audits/{id}/checklists/`, `/audits/{id}/responses/` |
| Findings | `/findings/`, `/findings/{id}/root-cause/` |
| CAPA | `/corrective-actions/`, `/corrective-actions/{id}/verification/` |
| Objectives | `/objectives/`, `/objectives/{id}/measurements/` |
| Reviews | `/management-reviews/`, `/management-reviews/{id}/decisions/` |
| Workflows | `/workflows/`, `/workflows/{id}/executions/` |
| Intelligence | `/intelligence/requests/`, `/intelligence/reviews/` |
| Reporting | `/reports/`, `/exports/` |

### 7.3 Example: create an audit

`POST /api/v1/audits/`

Request:

```json
{
  "programme": "UUID",
  "title": "Information Security Internal Audit",
  "scope": "Access management and information asset handling",
  "criteria": [
    {
      "framework_edition": "UUID",
      "requirement": "UUID"
    }
  ],
  "planned_start": "2027-02-01T09:00:00Z",
  "planned_end": "2027-02-03T16:00:00Z",
  "lead_auditor": "UUID"
}
```

Response: `201 Created`

```json
{
  "id": "UUID",
  "audit_code": "AUD-2027-001",
  "title": "Information Security Internal Audit",
  "status": "draft",
  "created_at": "2026-12-28T10:00:00Z"
}
```

The server validates the organization, audit programme and selected criteria. It does not accept an arbitrary status from the client.

### 7.4 Example: approve an audit plan

`POST /api/v1/audits/{id}/approve-plan/`

```json
{
  "comment": "Scope and audit assignments reviewed."
}
```

Response: `200 OK`

```json
{
  "id": "UUID",
  "status": "planned",
  "approved_by": "UUID",
  "approved_at": "2026-12-28T10:00:00Z"
}
```

### 7.5 Example: submit an audit response

`POST /api/v1/audits/{id}/responses/`

```json
{
  "question": "UUID",
  "result": "partially_conforming",
  "response_notes": "The process is documented but evidence of periodic review is incomplete.",
  "evidence_versions": [
    "UUID"
  ]
}
```

### 7.6 Example: submit a corrective action for verification

`POST /api/v1/corrective-actions/{id}/submit-verification/`

```json
{
  "completion_notes": "The revised procedure has been published and affected personnel trained.",
  "evidence_versions": [
    "UUID"
  ]
}
```

This moves the action to `verification_pending`. It does not close the associated finding.

### 7.7 Example: upload evidence

Use a two-step upload process:

1. `POST /api/v1/evidence/uploads/` requests an upload authorization or storage target.
2. The client uploads the file to object storage.
3. `POST /api/v1/evidence/{id}/versions/` confirms the upload and creates the version record.

The server must verify the uploaded object, calculate its SHA-256 checksum, inspect MIME type and size, and apply the configured file security checks before accepting it.

### 7.8 API documentation

Generate OpenAPI documentation from DRF and keep it versioned. The documentation must include:

- Authentication requirements.
- Role and object-level permissions.
- Request and response schemas.
- State transition rules.
- Error codes.
- Pagination and filtering.
- File upload lifecycle.
- Idempotency behaviour.

---

## 8. Local authentication and access control

Authentication is local to the installation. Do not implement OIDC as an initial dependency.

### 8.1 User model

Use a custom Django user model from the first migration.

Required features:

- Email-based login.
- Password hashing through Django's supported password hashers.
- Password reset with expiring, single-use tokens.
- Account activation and deactivation.
- Login throttling and temporary lockout.
- Session expiration.
- Secure password change.
- Administrative account recovery procedure.
- Optional TOTP MFA in the first production release; mandatory for system administrators is recommended.

Use secure, HTTP-only session cookies, `SameSite` settings appropriate to the deployment, HTTPS and CSRF protection.

### 8.2 Roles

| Role | Principal responsibility |
|---|---|
| System Administrator | Deployment and user administration |
| IMS Manager | Integrated management-system coordination |
| Quality Manager | Quality management activities |
| Information Security Manager | ISMS activities |
| Environmental Manager | EMS activities |
| Internal Auditor | Internal audit execution |
| Lead Auditor | Audit leadership and report approval |
| Process Owner | Process and control accountability |
| Document Controller | Controlled document lifecycle |
| CAPA Owner | Corrective action execution |
| Management Reviewer | Management review decisions |
| Read-only Observer | Authorized read access |

Roles should be composable. A person may have several roles, but separation-of-duty rules must still be enforced.

### 8.3 Permission model

Use three layers:

1. **Role permissions:** what operations a role can perform.
2. **Scope permissions:** which departments, locations, processes or frameworks the user can access.
3. **Object permissions:** whether the user may act on a particular document, finding, audit or evidence record.

A user who can view a document does not automatically have permission to approve it. A user who can manage a corrective action does not automatically have permission to verify it.

---

## 9. Audit trail, security and data integrity

This is a compliance-oriented system. Its audit trail is a foundational domain, not a logging add-on.

### 9.1 Application audit events

Record:

- Login, logout and authentication failures.
- User creation, deactivation and role changes.
- Permission and scope changes.
- Document submissions, approvals, publication and withdrawal.
- Evidence uploads, reviews, downloads and replacement.
- Audit planning, execution and report approval.
- Finding creation, classification and closure.
- Corrective action approval, verification and cancellation.
- Risk assessment and treatment decisions.
- Management review approvals.
- Administrative overrides.
- Data exports and backup/restore events.

Suggested fields:

```text
AuditEvent
├── id
├── actor_user_id
├── action
├── object_type
├── object_id
├── timestamp
├── outcome
├── reason
├── request_id
├── ip_address
├── user_agent
├── before_state
├── after_state
├── previous_event_hash
└── event_hash
```

The event store should be append-only at the application layer. Restrict database permissions, prevent ordinary users and application services from updating or deleting existing events, and implement periodic integrity verification. A hash chain can make tampering detectable, but it does not make the database inherently tamper-proof against a privileged infrastructure administrator.

### 9.2 Security requirements

- HTTPS for all production traffic.
- Secure cookie and session configuration.
- CSRF protection.
- Content Security Policy.
- Strict upload limits and file type validation.
- Malware scanning integration for uploaded files.
- Secrets supplied through environment configuration or a secrets manager.
- Encrypted backups.
- Object storage access controls.
- Database least privilege.
- Rate limiting on authentication and sensitive endpoints.
- Security event monitoring.
- Tested disaster recovery.
- Dependency and container vulnerability scanning.

### 9.3 Data retention

Retention must be configurable by record type and organization policy.

Records with audit significance must not be physically deleted through ordinary user operations. Support archival, retention holds and controlled disposal with recorded authorization.

### 9.4 Backup and restore

The deployment must include:

- PostgreSQL backup.
- Object storage backup.
- Encryption at rest and in transit.
- Backup integrity checks.
- Documented restore procedure.
- Scheduled restore testing.

A database-only backup is insufficient because evidence files and document objects are part of the system's records.

---

## 10. Workflows and notifications

The workflow engine should be deterministic. AI must not decide whether an audit is approved, a finding is closed or a document is published.

### 10.1 Initial workflow triggers

| Trigger | Default action |
|---|---|
| Audit approaching | Notify lead auditor and assigned personnel |
| Evidence review due | Notify evidence owner |
| Evidence expires | Notify owner and relevant process owner |
| Corrective action overdue | Notify action owner and manager |
| Risk reassessment due | Notify risk owner |
| Objective below target | Notify objective owner |
| Management review due | Notify IMS Manager |
| New finding validated | Notify responsible process owner |

### 10.2 Workflow data model

`WorkflowDefinition`:

- Name.
- Trigger type.
- Conditions JSON.
- Actions JSON.
- Enabled flag.
- Version.
- Creator and approver.

`WorkflowExecution`:

- Definition version.
- Triggering event.
- Execution state.
- Started and completed timestamps.
- Result.
- Failure details.
- Retry count.

Store the workflow definition version used for every execution. This allows historical execution to be explained even after a workflow changes.

### 10.3 Background jobs

Use Celery for:

- Notifications.
- Scheduled reminders.
- Expiry checks.
- Report generation.
- Export generation.
- Evidence integrity verification.
- Backup status checks.
- Workflow execution.

PostgreSQL remains authoritative for execution records. Redis is a transport and cache layer, not the source of truth.

---

## 11. Interface specification

Django templates provide the main application shell. HTMX is used for partial updates, filters, modals, inline editing and workflow interactions.

### 11.1 Main navigation

1. Overview
2. Organization
3. Processes
4. Frameworks and Controls
5. Documents and Evidence
6. Risks and Opportunities
7. Internal Audits
8. Findings and CAPA
9. Objectives and KPIs
10. Management Reviews
11. Workflows
12. Intelligence
13. Reports
14. Administration

### 11.2 Dashboard

The dashboard should display:

- Upcoming internal audits.
- Audits in progress.
- Open findings by classification.
- Corrective actions approaching or past due.
- Evidence awaiting review.
- Evidence approaching expiry.
- Risks awaiting reassessment.
- Objectives below target.
- Upcoming management reviews.
- Recent important system events.

Dashboard metrics must be calculated from real domain records. Avoid arbitrary compliance percentages or a single aggregate “ISO readiness score” that could misrepresent the state of the management system.

### 11.3 Audit workspace

The audit workspace is the main operational screen for auditors.

Tabs:

- Overview.
- Scope and criteria.
- Audit team.
- Checklist.
- Evidence.
- Interviews and sampling.
- Observations.
- Findings.
- Report.
- Review and approval.

Every response should allow the auditor to attach evidence, record notes and reference the applicable requirement.

### 11.4 Design requirements

- Responsive desktop and tablet layouts.
- Keyboard-accessible controls.
- Consistent status labels and action permissions.
- Clear distinction between draft and approved records.
- Explicit confirmation for irreversible or high-impact actions.
- No hidden state transitions.
- Visible record version and approval history.

---

## 12. Repository structure

Create a new repository. Do not modify the existing Trustportal repository.

```text
qms-engine/
├── backend/
│   ├── manage.py
│   ├── config/
│   │   ├── settings/
│   │   │   ├── base.py
│   │   │   ├── development.py
│   │   │   └── production.py
│   │   ├── urls.py
│   │   ├── celery.py
│   │   └── asgi.py
│   ├── core/
│   ├── identity/
│   ├── organization/
│   ├── processes/
│   ├── frameworks/
│   ├── controls/
│   ├── documents/
│   ├── evidence/
│   ├── risks/
│   ├── assessments/
│   ├── audits/
│   ├── findings/
│   ├── capa/
│   ├── objectives/
│   ├── reviews/
│   ├── workflows/
│   ├── intelligence/
│   ├── reporting/
│   └── notifications/
├── templates/
│   ├── base/
│   ├── components/
│   ├── identity/
│   ├── dashboard/
│   └── modules/
├── static/
│   ├── css/
│   ├── js/
│   └── images/
├── framework_packs/
│   ├── iso-9001-2026/
│   ├── iso-iec-27001-2022/
│   └── iso-14001-2026/
├── infrastructure/
│   ├── docker/
│   ├── nginx/
│   ├── storage/
│   ├── backup/
│   └── deployment/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── security/
│   └── acceptance/
├── docs/
│   ├── architecture/
│   ├── specifications/
│   ├── database/
│   ├── api/
│   ├── security/
│   ├── framework-packs/
│   └── operations/
├── scripts/
├── .github/
│   └── workflows/
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
├── CONTRIBUTING.md
└── SECURITY.md
```

### Repository conventions

- `backend/` contains all application logic.
- `templates/` contains server-rendered interfaces.
- `framework_packs/` contains independently versioned framework data.
- `infrastructure/` contains deployment and operational configuration.
- `tests/` contains cross-module acceptance and security tests.
- `docs/` is the authoritative engineering documentation.
- `scripts/` contains repeatable setup, validation and maintenance utilities.

Do not put framework requirements directly into Python model definitions. Framework packs must be loadable data packages.

---

# 13. Phase 0 — Architecture, foundation and repository setup

<badge color="info">Phase 0</badge> **Objective:** establish the application foundation, engineering rules, deployment environment and data model before implementing management-system functionality.

### 13.1 Phase 0 work packages

| ID | Work package | Deliverables |
|---|---|---|
| P0-01 | Repository initialization | Git repository, README, Apache 2.0 license, contribution rules |
| P0-02 | Architecture specification | Architecture decision records, module boundaries, domain map |
| P0-03 | Django foundation | Django project, environment settings, app registration |
| P0-04 | Database foundation | PostgreSQL connection, custom user model, migration conventions |
| P0-05 | Container environment | Dockerfile, Compose, PostgreSQL, Redis, MinIO |
| P0-06 | UI foundation | Django base template, navigation shell, HTMX integration |
| P0-07 | API foundation | DRF configuration, API versioning, OpenAPI |
| P0-08 | Security foundation | Session security, CSRF, password policy, environment secrets |
| P0-09 | Audit event foundation | Event model, service interface, append-only application rules |
| P0-10 | CI/CD | Formatting, linting, tests, migrations, dependency checks |
| P0-11 | Engineering documentation | Setup, architecture, security, data model and deployment guides |

### 13.2 Phase 0 technical tasks

**Repository and code quality**

- Establish branch protection.
- Require pull requests for the main branch.
- Add automated formatting and linting.
- Add type checking.
- Add test coverage reporting.
- Add dependency vulnerability scanning.
- Add secret scanning.

**Django foundation**

- Create the custom user model before the first migration.
- Separate development, test and production settings.
- Configure PostgreSQL.
- Configure DRF.
- Configure Django templates and static assets.
- Add common error handling.
- Add structured application logging.
- Establish service and selector patterns.

**Infrastructure**

The initial Compose environment should contain:

| Service | Purpose |
|---|---|
| `web` | Django application |
| `db` | PostgreSQL |
| `redis` | Celery broker and cache |
| `worker` | Celery worker |
| `beat` | Scheduled jobs |
| `minio` | Evidence and document storage |
| `nginx` | Reverse proxy |

Do not expose PostgreSQL, Redis or MinIO administration interfaces publicly in production.

### 13.3 Phase 0 acceptance criteria

- [ ] Fresh clone can be deployed using documented instructions.
- [ ] Database migrations run successfully.
- [ ] Custom user model works.
- [ ] Login and logout work.
- [ ] Permission checks are testable.
- [ ] Django templates render correctly.
- [ ] HTMX requests work.
- [ ] API responds under `/api/v1/`.
- [ ] OpenAPI documentation is available.
- [ ] Celery worker connects to Redis.
- [ ] MinIO accepts and retrieves a test object.
- [ ] Audit events can be recorded.
- [ ] CI passes.
- [ ] No secrets are committed.
- [ ] Production configuration does not use development defaults.

**Phase 0 exit condition:** a working, secure application skeleton that can be deployed from a clean environment without manual source-code modifications.

---

# 14. Phase 1 — Organization, identity and framework foundation

<badge color="info">Phase 1</badge> **Objective:** deliver the organizational foundation and framework registry needed by all subsequent QMS Engine modules.

Phase 1 is not the full management-system product. It creates the foundation on which document control, evidence, risks and auditing will be built.

### 14.1 Work package breakdown

| ID | Work package | Implementation scope |
|---|---|---|
| P1-01 | Organization | Organization profile and configuration |
| P1-02 | Departments | Department hierarchy |
| P1-03 | Locations | Organizational locations |
| P1-04 | Teams | Team and department relationships |
| P1-05 | Identity | User creation, activation, deactivation and recovery |
| P1-06 | Roles | Role and permission management |
| P1-07 | Membership | User-to-department and team assignments |
| P1-08 | Responsibilities | Process ownership and assigned responsibilities |
| P1-09 | Framework registry | Frameworks and framework editions |
| P1-10 | Framework installation | Install, activate and retire framework editions |
| P1-11 | Clause registry | Clause hierarchy and requirement records |
| P1-12 | Framework mappings | Cross-framework relationships and mappings |
| P1-13 | Framework UI | Browse frameworks, clauses and requirements |
| P1-14 | Framework import | Validated framework-pack loader |
| P1-15 | Seed data | Initial three framework packs |
| P1-16 | Testing | Permission, data integrity and framework tests |

### 14.2 Organization module

The organization administrator must be able to:

- Create and update the organization profile.
- Define departments and nested departments.
- Define locations.
- Create teams.
- Assign users to organizational units.
- Assign process responsibilities.
- Deactivate users without deleting their historical actions.

The first deployment should contain one organization record. The codebase should nevertheless keep organization references explicit on business records, even though multi-tenant hosting is outside the initial scope.

### 14.3 Identity module

Initial functionality:

- Login and logout.
- Create users.
- Activate and deactivate accounts.
- Reset passwords.
- Change passwords.
- Assign roles.
- Assign departmental scope.
- Inspect user activity.
- Manage administrator privileges.

Create the initial role definitions as system-managed records, while allowing organizations to define additional roles.

### 14.4 Framework registry

The framework registry must support:

- Framework creation.
- Framework edition registration.
- Framework pack import.
- Clause hierarchy.
- Requirement registration.
- Guidance references.
- Framework relationships.
- Framework activation and retirement.
- Edition history.
- Import validation and error reporting.

Initial packs:

<box border radius="lg" gap={3} padding={3}>
  <row align="center" justify="between">
    **ISO 9001:2026**
    <badge color="info">Initial pack</badge>
  </row>
  Quality Management System
  <divider color="subtle"/>
  <row align="center" justify="between">
    **ISO/IEC 27001:2022**
    <badge color="info">Initial pack</badge>
  </row>
  Information Security Management System, including Amendment 1:2024
  <divider color="subtle"/>
  <row align="center" justify="between">
    **ISO 14001:2026**
    <badge color="info">Initial pack</badge>
  </row>
  Environmental Management System
</box>

### 14.5 Framework pack format

Use JSON or YAML for framework metadata. I recommend YAML for human-maintained source files, validated into a strict schema before import.

Example:

```yaml
pack:
  code: iso-9001
  edition: "2026"
  publisher: ISO
  pack_version: "1.0.0"
  language: en

framework:
  name: Quality Management System
  identifier: ISO 9001

clauses:
  - number: "4"
    title: Context of the organization
    children:
      - number: "4.1"
        title: Understanding the organization and its context
        requirements:
          - code: "4.1"
            type: requirement
            title: Understanding organizational context
            guidance:
              - type: implementation_note
                content: "Original explanatory guidance maintained by the pack author."
```

This is a schema illustration, not a reproduction of ISO standard text. The final pack must have a formal JSON Schema, validation rules and copyright review.

### 14.6 Framework import pipeline



```mermaid
flowchart TD
    A[Framework Pack] --> B[Schema Validation]
    B --> C[Metadata Validation]
    C --> D[Edition and Clause Validation]
    D --> E[Relationship Validation]
    E --> F[Duplicate Detection]
    F --> G[Import Preview]
    G --> H[Authorized Import]
    H --> I[Database Transaction]
    I --> J[Import Report]
```



Import must be transactional. An invalid pack must not leave partially imported framework records.

The importer should support:

- Dry-run validation.
- Duplicate detection.
- Version comparison.
- Import reports.
- Explicit edition replacement rules.
- Mapping preservation.
- Rollback on failed import.

### 14.7 Phase 1 acceptance criteria

- [ ] An administrator can configure an organization.
- [ ] Departments, locations and teams can be created.
- [ ] Users can be assigned to organizational units.
- [ ] Roles and permissions are enforced.
- [ ] Inactive users cannot authenticate.
- [ ] User deactivation preserves historical records.
- [ ] Frameworks and editions can be registered.
- [ ] Framework packs can be validated before import.
- [ ] Framework packs can be imported transactionally.
- [ ] Clause hierarchies are navigable.
- [ ] Requirements can be linked to framework editions.
- [ ] Cross-framework mappings can be recorded.
- [ ] Framework edition records cannot be silently overwritten.
- [ ] The three initial framework packs pass validation.
- [ ] All critical operations create audit events.
- [ ] API and UI permission tests pass.

**Phase 1 exit condition:** an administrator can configure an organization, manage its users and responsibilities, install the three framework packs and browse their requirement structures.

---

# 15. Duomachina as the first deployment

Duomachina should be treated as the first real operational user of QMS Engine, not as a special version of the software.

### 15.1 Initial deployment profile

<box border radius="lg" padding={3} gap={2}>
  **Organization**

  Duomachina

  **Deployment type**

  Single-organization self-hosted installation

  **Initial management systems**

  - Quality Management System
  - Information Security Management System
  - Environmental Management System

  **Deployment ownership**

  Duomachina administration

  **Product ownership**

  QMS Engine remains an independent open-source project.
</box>

### 15.2 Initial organizational configuration

Use Duomachina's actual organizational structure when configuring the installation. Do not create fictional departments or assign responsibilities merely to populate the software.

The first configuration exercise should identify:

- Organizational context.
- Interested parties.
- Organizational boundaries and scope.
- Services and operational processes.
- Process owners.
- Management-system responsibilities.
- Policies and controlled documents.
- Existing risks and opportunities.
- Objectives and performance measures.
- Internal audit responsibilities.

This becomes the baseline for validating the product's organizational model.

### 15.3 Pilot validation

Before treating QMS Engine as Duomachina's operational IMS, run these scenarios:

1. Install all three framework packs.
2. Configure the organization and its responsibilities.
3. Create a controlled policy document.
4. Submit, review and approve a document version.
5. Upload evidence and create a new evidence version.
6. Link evidence to a requirement and control.
7. Create a risk and record its assessment.
8. Create an internal audit programme.
9. Assign an auditor and validate independence rules.
10. Record an audit response and supporting evidence.
11. Create a finding.
12. Create and approve a corrective action plan.
13. Submit an action for verification.
14. Verify the action and conduct an effectiveness review.
15. Complete a management review.
16. Export the records and verify that the relationships and history are preserved.

The pilot should expose workflow and data-model problems before the audit engine and reporting modules become expensive to change.

---

# 16. Subsequent development roadmap

Phase 0 and Phase 1 are the immediate implementation scope. The following sequence keeps later development dependent on validated foundations.

| Phase | Scope | Exit deliverable |
|---|---|---|
| 0 | Architecture and foundation | Deployable application skeleton |
| 1 | Identity, organization and frameworks | Configured IMS foundation |
| 2 | Documents and evidence | Controlled records and evidence management |
| 3 | Processes, controls and risk | Operational control and risk management |
| 4 | Assessments and internal audits | Usable internal audit engine |
| 5 | Findings and CAPA | Corrective action lifecycle |
| 6 | Objectives and management reviews | Performance and management oversight |
| 7 | Workflows, reports and intelligence | Automation and optional AI assistance |
| 8 | Hardening and release | Production-ready public release |

I would prioritize the internal audit engine as the first major operational milestone after evidence and risk management. It is the point where the framework registry, controls, documents, evidence, assignments and requirements become a coherent operational system.

---

## 17. Engineering rules that should be enforced from the start

These are non-negotiable design constraints:

1. **No silent record mutation.** Approved documents, issued audit reports, evidence versions and closed findings must retain their historical state.
2. **No arbitrary state updates.** Domain services control every important transition.
3. **No AI authority.** AI suggestions must be reviewed and accepted by an authorized human.
4. **No framework text assumptions.** Framework packs must respect copyright and licensing restrictions.
5. **No hidden tenant dependency.** The initial deployment is single-organization, but business records must have explicit organization ownership.
6. **No dependency on Duomachina services.** QMS Engine must run independently.
7. **No evidence overwrite.** New files create new versions.
8. **No audit independence bypass.** Conflicts must be detected, declared and handled through documented compensating arrangements where necessary.
9. **No destructive history cleanup.** Audit-relevant records must be retained according to policy.
10. **No compliance score without methodology.** Any reported measurement must disclose its calculation and underlying records.

## 18. Immediate implementation checklist

The first implementation sequence should be:

<box border radius="lg" padding={3} gap={3}>
  **Repository setup**
  {@body const tasks = ["Create the independent Duo-machina/qms-engine repository.","Add Apache License 2.0 and project documentation.","Create the Django project and custom user model.","Configure PostgreSQL, Redis, Celery and MinIO in Docker Compose.","Create the application module structure.","Implement settings separation and environment configuration.","Build the Django template shell and HTMX integration.","Configure DRF and OpenAPI.","Implement the audit-event foundation.","Set up CI, linting, tests and dependency scanning.","Implement Organization, Department, Location and Team.","Implement User, Membership, Role and Permission.","Implement Framework, Edition, Clause and Requirement.","Build the framework-pack schema and transactional importer.","Create and validate the three initial framework packs."]}
  {@body const [done,setDone] = DIL.useState([])}
  <row align="center" justify="between">
    <text color="secondary" size="xs" tabularNums>{done.length} of {tasks.length} completed</text>
    <text color="secondary" size="xs" tabularNums>{Math.round(done.length/tasks.length*100)}%</text>
  </row>
  <box background="surface-tertiary" radius="full" height="6px" clip>
    <box background="surface-inverted" radius="full" height="6px" width={`${done.length/tasks.length*100}%`} />
  </box>
  {#each tasks as task,i}
    <checkbox key={i} checked={done.includes(i)} onChange={v=>setDone(old=>v?[...old,i]:old.filter(x=>x!==i))}>{task}</checkbox>
  {/each}
</box>

## 19. Definition of the first usable release

The first usable release is achieved when:

- A clean installation can be deployed independently.
- An organization can configure its structure and users.
- Local authentication and role-based permissions work.
- The three framework editions can be installed and browsed.
- Framework pack imports are validated and repeatable.
- Important changes are recorded in the application audit trail.
- Backups and restores preserve the organization, user and framework data.
- Documentation is sufficient for another engineer to deploy and administer the system.

That is the correct boundary for the first release. Documents, evidence, risks and audits should follow as separate, testable development milestones rather than being rushed into the initial foundation.

**Recommended next engineering artifact:** create the Phase 0 repository implementation brief, including the exact Django app scaffold, model definitions for identity and organization, initial migrations, Docker Compose services, environment variables and CI workflow. This is the first specification that can be handed directly to Codex for implementation.