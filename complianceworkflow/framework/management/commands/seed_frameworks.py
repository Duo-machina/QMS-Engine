from django.core.management.base import BaseCommand
from django.db import transaction
from framework.models import Framework, Clause, Control, EvidenceRequirement

class Command(BaseCommand):
    help = 'Seeds standard compliance frameworks (ISO 27001, SOC 2, GDPR, ISO 9001) into the database'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING("Starting framework seeding..."))
        
        with transaction.atomic():
            self.seed_iso27001()
            self.seed_soc2()
            self.seed_gdpr()
            self.seed_iso9001()
            
        self.stdout.write(self.style.SUCCESS("Framework seeding completed successfully!"))

    def seed_iso27001(self):
        self.stdout.write("Seeding ISO/IEC 27001:2022...")
        
        framework, created = Framework.objects.get_or_create(
            code="ISO27001",
            defaults={
                "name": "ISO/IEC 27001:2022 Information Security Management System",
                "version": "2022",
                "description": "International standard for managing information security, specifying requirements for establishing, implementing, maintaining and continually improving an information security management system (ISMS)."
            }
        )
        if not created:
            self.stdout.write("  ISO 27001 framework already exists. Skipping recreation of base framework.")
        
        # Standard Clauses
        clauses_data = [
            # Main Clauses
            {"code": "4", "title": "Context of the organization", "description": "Understanding the organization, needs of interested parties, and scope of the ISMS.", "parent_code": None, "order": 4},
            {"code": "4.1", "title": "Understanding the organization and its context", "description": "Determine external and internal issues that are relevant to its purpose and that affect its ability to achieve the intended outcome(s) of its ISMS.", "parent_code": "4", "order": 41},
            {"code": "4.2", "title": "Understanding the needs and expectations of interested parties", "description": "Determine interested parties that are relevant to the ISMS and their requirements.", "parent_code": "4", "order": 42},
            {"code": "4.3", "title": "Determining the scope of the information security management system", "description": "Determine the boundaries and applicability of the ISMS to establish its scope.", "parent_code": "4", "order": 43},
            
            {"code": "5", "title": "Leadership", "description": "Leadership and commitment, policy, and organizational roles, responsibilities and authorities.", "parent_code": None, "order": 5},
            {"code": "5.1", "title": "Leadership and commitment", "description": "Top management must demonstrate leadership and commitment with respect to the ISMS.", "parent_code": "5", "order": 51},
            {"code": "5.2", "title": "Policy", "description": "Top management must establish an information security policy.", "parent_code": "5", "order": 52},
            {"code": "5.3", "title": "Organizational roles, responsibilities and authorities", "description": "Ensure that the responsibilities and authorities for roles relevant to information security are assigned and communicated.", "parent_code": "5", "order": 53},
            
            {"code": "6", "title": "Planning", "description": "Actions to address risks and opportunities, and information security objectives.", "parent_code": None, "order": 6},
            {"code": "6.1", "title": "Actions to address risks and opportunities", "description": "Information security risk assessment and information security risk treatment planning.", "parent_code": "6", "order": 61},
            {"code": "6.2", "title": "Information security objectives and planning to achieve them", "description": "Establish information security objectives at relevant functions and levels.", "parent_code": "6", "order": 62},

            {"code": "7", "title": "Support", "description": "Resources, competence, awareness, communication, and documented information.", "parent_code": None, "order": 7},
            {"code": "7.2", "title": "Competence", "description": "Determine the necessary competence of person(s) doing work under its control.", "parent_code": "7", "order": 72},
            {"code": "7.3", "title": "Awareness", "description": "Ensure persons doing work under the organization's control are aware of the security policy.", "parent_code": "7", "order": 73},
            
            {"code": "8", "title": "Operation", "description": "Operational planning and control, information security risk assessment, and treatment.", "parent_code": None, "order": 8},
            {"code": "8.1", "title": "Operational planning and control", "description": "Plan, implement and control the processes needed to meet information security requirements.", "parent_code": "8", "order": 81},
            
            {"code": "9", "title": "Performance evaluation", "description": "Monitoring, measurement, analysis, evaluation, internal audit, and management review.", "parent_code": None, "order": 9},
            {"code": "9.1", "title": "Monitoring, measurement, analysis and evaluation", "description": "Evaluate the information security performance and the effectiveness of the ISMS.", "parent_code": "9", "order": 91},
            {"code": "9.2", "title": "Internal audit", "description": "Conduct internal audits at planned intervals to provide information on whether the ISMS conforms to requirements.", "parent_code": "9", "order": 92},
            {"code": "9.3", "title": "Management review", "description": "Top management must review the organization's ISMS at planned intervals.", "parent_code": "9", "order": 93},
            
            {"code": "10", "title": "Improvement", "description": "Continual improvement and nonconformity and corrective action.", "parent_code": None, "order": 10},
            {"code": "10.1", "title": "Continual improvement", "description": "Continually improve the suitability, adequacy and effectiveness of the ISMS.", "parent_code": "10", "order": 101},
            {"code": "10.2", "title": "Nonconformity and corrective action", "description": "React to nonconformities and take action to control, correct, and deal with consequences.", "parent_code": "10", "order": 102},
            
            # Annex A Clauses (A.5, A.6, A.7, A.8)
            {"code": "A.5", "title": "Organizational controls", "description": "Controls related to organizational policies, assets, access control, and operations.", "parent_code": None, "order": 105},
            {"code": "A.6", "title": "People controls", "description": "Controls related to human resources, background screening, terms of employment, and training.", "parent_code": None, "order": 106},
            {"code": "A.7", "title": "Physical controls", "description": "Controls related to physical security perimeters, entry control, and equipment security.", "parent_code": None, "order": 107},
            {"code": "A.8", "title": "Technological controls", "description": "Controls related to system access, cryptography, network security, and secure coding.", "parent_code": None, "order": 108},
        ]
        
        clauses_cache = {}
        for c_data in clauses_data:
            parent = clauses_cache.get(c_data["parent_code"]) if c_data["parent_code"] else None
            clause, _ = Clause.objects.get_or_create(
                framework=framework,
                code=c_data["code"],
                defaults={
                    "title": c_data["title"],
                    "description": c_data["description"],
                    "parent": parent,
                    "order": c_data["order"]
                }
            )
            clauses_cache[c_data["code"]] = clause

        # Core ISO 27001 Controls
        controls_data = [
            {
                "clause_code": "5.2",
                "code": "5.2.1",
                "title": "Establishment of Information Security Policy",
                "objective": "Provide management direction and support for information security in accordance with business requirements and relevant laws and regulations.",
                "description": "Establish, approve, and communicate an Information Security Policy.",
                "evidence_requirements": [
                    {"evidence_type": "policy", "title": "Information Security Policy", "description": "Approved main Information Security Policy document showing revision history and sign-off.", "mandatory": True}
                ]
            },
            {
                "clause_code": "A.5",
                "code": "A.5.1",
                "title": "Policies for information security",
                "objective": "Ensure information security is defined and directed in accordance with business requirements.",
                "description": "Information security policy and topic-specific policies should be defined, approved by management, published, communicated to and acknowledged by relevant personnel.",
                "evidence_requirements": [
                    {"evidence_type": "policy", "title": "Topic-Specific Security Policies", "description": "Specific policies covering Access Control, Cryptography, Clear Desk, etc.", "mandatory": True},
                    {"evidence_type": "record", "title": "Policy Communication & Acknowledgment Records", "description": "Evidence of staff receiving and acknowledging the security policies.", "mandatory": True}
                ]
            },
            {
                "clause_code": "A.5",
                "code": "A.5.9",
                "title": "Inventory of information and other associated assets",
                "objective": "Identify organization assets and define appropriate protection responsibilities.",
                "description": "An inventory of information and other associated assets, including owners, should be identified and maintained.",
                "evidence_requirements": [
                    {"evidence_type": "record", "title": "Asset Register", "description": "Current inventory list of physical, software, and information assets with designated owners and classifications.", "mandatory": True}
                ]
            },
            {
                "clause_code": "A.6",
                "code": "A.6.3",
                "title": "Information security awareness, education and training",
                "objective": "Ensure that employees and contractors are aware of and fulfill their information security responsibilities.",
                "description": "Personnel of the organization and relevant interested parties should receive appropriate awareness, education and training.",
                "evidence_requirements": [
                    {"evidence_type": "record", "title": "Security Training Records", "description": "Log of completed security awareness training courses for employees.", "mandatory": True},
                    {"evidence_type": "document", "title": "Security Awareness Training Material", "description": "Presentation slides, PDF materials, or training syllabus used for onboarding/annual training.", "mandatory": False}
                ]
            },
            {
                "clause_code": "A.7",
                "code": "A.7.2",
                "title": "Physical entry",
                "objective": "Prevent unauthorized physical access, damage and interference to the organization's information and information processing facilities.",
                "description": "Secure areas should be protected by appropriate entry controls to ensure that only authorized personnel are allowed access.",
                "evidence_requirements": [
                    {"evidence_type": "log", "title": "Physical Access Logs", "description": "Badge scans or visitor log books showing physical entry records for office facilities.", "mandatory": True},
                    {"evidence_type": "procedure", "title": "Physical Security Procedure", "description": "Document defining entry gates, visitor handling, and security guards guidelines.", "mandatory": False}
                ]
            },
            {
                "clause_code": "A.8",
                "code": "A.8.2",
                "title": "User access provision",
                "objective": "Ensure authorized user access and prevent unauthorized access to systems and services.",
                "description": "The allocation and revocation of access rights to systems and applications should be controlled and recorded.",
                "evidence_requirements": [
                    {"evidence_type": "log", "title": "Access Provisioning Records", "description": "Jira tickets or form requests proving approval before user access was granted or revoked.", "mandatory": True},
                    {"evidence_type": "policy", "title": "Access Control Policy", "description": "Approved policy outlining user registration, password rules, and administrative rights.", "mandatory": True}
                ]
            },
            {
                "clause_code": "A.8",
                "code": "A.8.20",
                "title": "Network security",
                "objective": "Protect information in networks and its supporting information processing facilities.",
                "description": "Networks and network devices should be secured, managed and controlled.",
                "evidence_requirements": [
                    {"evidence_type": "report", "title": "Network Architecture & Firewall Rules", "description": "Network diagrams showing DMZ/subnets and rules configuration export showing blocked/allowed ports.", "mandatory": True}
                ]
            },
            {
                "clause_code": "A.8",
                "code": "A.8.24",
                "title": "Use of cryptography",
                "objective": "Ensure proper and effective use of cryptography to protect the confidentiality, authenticity and integrity of information.",
                "description": "Rules for the use of cryptographic controls for protection of information should be defined and implemented.",
                "evidence_requirements": [
                    {"evidence_type": "policy", "title": "Cryptography and Key Management Policy", "description": "Policy detailing encryption algorithms used, key rotation rules, and certificate management.", "mandatory": True},
                    {"evidence_type": "certificate", "title": "SSL/TLS Certificates", "description": "Active SSL certificates showing secure connections configured on web servers.", "mandatory": False}
                ]
            },
            {
                "clause_code": "9.2",
                "code": "9.2.1",
                "title": "Internal Audit Program",
                "objective": "Verify that the ISMS is conforming to requirements and effectively implemented.",
                "description": "The organization must conduct internal audits at planned intervals.",
                "evidence_requirements": [
                    {"evidence_type": "report", "title": "Internal Audit Report", "description": "The final internal audit report detailing scope, findings, and auditor conclusions.", "mandatory": True},
                    {"evidence_type": "schedule", "title": "Internal Audit Plan/Schedule", "description": "Audit calendar showing dates and auditors assigned for auditing various clauses.", "mandatory": True}
                ]
            }
        ]

        for ctrl_data in controls_data:
            clause = clauses_cache.get(ctrl_data["clause_code"])
            if not clause:
                self.stdout.write(f"  Warning: Clause {ctrl_data['clause_code']} not found for control {ctrl_data['code']}")
                continue
                
            control, _ = Control.objects.get_or_create(
                framework=framework,
                code=ctrl_data["code"],
                defaults={
                    "clause": clause,
                    "title": ctrl_data["title"],
                    "objective": ctrl_data["objective"],
                    "description": ctrl_data["description"]
                }
            )
            
            for er_data in ctrl_data["evidence_requirements"]:
                EvidenceRequirement.objects.get_or_create(
                    control=control,
                    title=er_data["title"],
                    defaults={
                        "evidence_type": er_data["evidence_type"],
                        "description": er_data["description"],
                        "mandatory": er_data["mandatory"]
                    }
                )

    def seed_soc2(self):
        self.stdout.write("Seeding AICPA SOC 2 (Trust Services Criteria)...")
        
        framework, created = Framework.objects.get_or_create(
            code="SOC2",
            defaults={
                "name": "AICPA SOC 2 Trust Services Criteria",
                "version": "2017",
                "description": "Reporting framework defining criteria for managing customer data based on five Trust Services Criteria: Security, Availability, Processing Integrity, Confidentiality, and Privacy."
            }
        )
        if not created:
            self.stdout.write("  SOC 2 framework already exists. Skipping recreation of base framework.")

        clauses_data = [
            {"code": "CC1", "title": "Control Environment", "description": "Commitment to integrity, ethical values, board oversight, and organizational structure.", "parent_code": None, "order": 201},
            {"code": "CC2", "title": "Communication and Information", "description": "Internal and external communication of objectives and responsibilities.", "parent_code": None, "order": 202},
            {"code": "CC3", "title": "Risk Assessment", "description": "Identification, assessment, and mitigation of risks.", "parent_code": None, "order": 203},
            {"code": "CC4", "title": "Monitoring Activities", "description": "Ongoing and separate evaluations to monitor controls performance.", "parent_code": None, "order": 204},
            {"code": "CC5", "title": "Control Activities", "description": "Selection and development of control activities to mitigate risks.", "parent_code": None, "order": 205},
            {"code": "CC6", "title": "Logical Access Controls", "description": "Authorization, provisioning, modification, and restriction of logical access.", "parent_code": None, "order": 206},
            {"code": "CC7", "title": "System Operations", "description": "Vulnerability management, incident response, and monitoring of systems.", "parent_code": None, "order": 207},
            {"code": "CC8", "title": "Change Management", "description": "Authorizing, designing, testing, and implementing system changes.", "parent_code": None, "order": 208},
        ]

        clauses_cache = {}
        for c_data in clauses_data:
            parent = clauses_cache.get(c_data["parent_code"]) if c_data["parent_code"] else None
            clause, _ = Clause.objects.get_or_create(
                framework=framework,
                code=c_data["code"],
                defaults={
                    "title": c_data["title"],
                    "description": c_data["description"],
                    "parent": parent,
                    "order": c_data["order"]
                }
            )
            clauses_cache[c_data["code"]] = clause

        controls_data = [
            {
                "clause_code": "CC1",
                "code": "CC1.1",
                "title": "Commitment to Integrity and Ethical Values",
                "objective": "The entity demonstrates a commitment to integrity and ethical values.",
                "description": "Establish standards of conduct, evaluate adherence, and address deviations in a timely manner.",
                "evidence_requirements": [
                    {"evidence_type": "policy", "title": "Code of Conduct Policy", "description": "Formal policy defining organization ethics, standards of behavior, and whistleblowing procedures.", "mandatory": True},
                    {"evidence_type": "record", "title": "Employee Signature Records", "description": "Signed employee handbook or policy acceptance logs showing agreement to the Code of Conduct.", "mandatory": True}
                ]
            },
            {
                "clause_code": "CC3",
                "code": "CC3.2",
                "title": "Risk Assessment and Mitigation",
                "objective": "The entity identifies risks to the achievement of its objectives and analyzes them as a basis for determining how risks should be managed.",
                "description": "Identify and assess operational, technological, and compliance risks annually.",
                "evidence_requirements": [
                    {"evidence_type": "report", "title": "Risk Assessment Report", "description": "Annual information security risk assessment report including threat modeling and risk register.", "mandatory": True}
                ]
            },
            {
                "clause_code": "CC6",
                "code": "CC6.1",
                "title": "User Registration and Access Management",
                "objective": "The entity credentials new users and grants access based on roles.",
                "description": "Restrict access credentials and authorizations to authorized users based on role-based access control (RBAC).",
                "evidence_requirements": [
                    {"evidence_type": "record", "title": "Role-Based Access Mapping", "description": "Matrix mapping user roles to specific permission tiers across infrastructure and software services.", "mandatory": True},
                    {"evidence_type": "screenshot", "title": "Identity Provider (IdP) Active Directory List", "description": "Screenshot of Okta, Azure AD, or Google Workspace users list displaying active/inactive accounts.", "mandatory": False}
                ]
            },
            {
                "clause_code": "CC6",
                "code": "CC6.3",
                "title": "Multi-Factor Authentication (MFA)",
                "objective": "Restrict logical access to systems and data via secure authentication.",
                "description": "Implement Multi-Factor Authentication (MFA) for administrative and remote network connections.",
                "evidence_requirements": [
                    {"evidence_type": "screenshot", "title": "MFA Configuration Screenshot", "description": "Admin panel screenshot proving MFA is 'Enforced' or 'Required' globally for all users.", "mandatory": True}
                ]
            },
            {
                "clause_code": "CC7",
                "code": "CC7.1",
                "title": "Vulnerability Management",
                "objective": "Identify and evaluate vulnerabilities in systems and applications.",
                "description": "Conduct regular vulnerability scans and penetration tests on production environments.",
                "evidence_requirements": [
                    {"evidence_type": "report", "title": "External Penetration Test Report", "description": "Annual third-party network and application penetration test report with remediation logs.", "mandatory": True},
                    {"evidence_type": "report", "title": "Vulnerability Scan Reports", "description": "Monthly or quarterly automatic vulnerability scanner outputs (e.g., Nessus, AWS Inspector).", "mandatory": False}
                ]
            },
            {
                "clause_code": "CC8",
                "code": "CC8.1",
                "title": "Change Control and Deployment",
                "objective": "Ensure system changes are authorized, tested, and implemented securely.",
                "description": "Follow a formal change management process for codebase modifications, infrastructure updates, and production updates.",
                "evidence_requirements": [
                    {"evidence_type": "procedure", "title": "Change Management Procedure", "description": "Process outlining change requests, approvals, testing requirements, and rollbacks.", "mandatory": True},
                    {"evidence_type": "log", "title": "Change Log & Pull Request Approvals", "description": "Screenshots of GitHub/GitLab pull requests showing mandatory peer approvals and successful CI/CD pipeline tests.", "mandatory": True}
                ]
            }
        ]

        for ctrl_data in controls_data:
            clause = clauses_cache.get(ctrl_data["clause_code"])
            if not clause:
                self.stdout.write(f"  Warning: Clause {ctrl_data['clause_code']} not found for control {ctrl_data['code']}")
                continue
                
            control, _ = Control.objects.get_or_create(
                framework=framework,
                code=ctrl_data["code"],
                defaults={
                    "clause": clause,
                    "title": ctrl_data["title"],
                    "objective": ctrl_data["objective"],
                    "description": ctrl_data["description"]
                }
            )
            
            for er_data in ctrl_data["evidence_requirements"]:
                EvidenceRequirement.objects.get_or_create(
                    control=control,
                    title=er_data["title"],
                    defaults={
                        "evidence_type": er_data["evidence_type"],
                        "description": er_data["description"],
                        "mandatory": er_data["mandatory"]
                    }
                )

    def seed_gdpr(self):
        self.stdout.write("Seeding EU GDPR...")
        
        framework, created = Framework.objects.get_or_create(
            code="GDPR",
            defaults={
                "name": "General Data Protection Regulation (EU) 2016/679",
                "version": "2016",
                "description": "Regulation on the protection of natural persons with regard to the processing of personal data and on the free movement of such data."
            }
        )
        if not created:
            self.stdout.write("  GDPR framework already exists. Skipping recreation of base framework.")

        clauses_data = [
            {"code": "Art5", "title": "Principles relating to processing of personal data", "description": "Requirements for lawfulness, fairness, transparency, purpose limitation, and data minimization.", "parent_code": None, "order": 305},
            {"code": "Art30", "title": "Records of processing activities", "description": "Maintain record of processing activities (ROPA) under controller or processor responsibility.", "parent_code": None, "order": 330},
            {"code": "Art32", "title": "Security of processing", "description": "Implementing technical and organizational measures to ensure security appropriate to the risk.", "parent_code": None, "order": 332},
            {"code": "Art35", "title": "Data protection impact assessment (DPIA)", "description": "Conducting impact assessments when processing operations are likely to result in a high risk.", "parent_code": None, "order": 335},
        ]

        clauses_cache = {}
        for c_data in clauses_data:
            parent = clauses_cache.get(c_data["parent_code"]) if c_data["parent_code"] else None
            clause, _ = Clause.objects.get_or_create(
                framework=framework,
                code=c_data["code"],
                defaults={
                    "title": c_data["title"],
                    "description": c_data["description"],
                    "parent": parent,
                    "order": c_data["order"]
                }
            )
            clauses_cache[c_data["code"]] = clause

        controls_data = [
            {
                "clause_code": "Art5",
                "code": "GDPR-Art5-1",
                "title": "Consent and Privacy Notice Transparency",
                "objective": "Personal data shall be processed lawfully, fairly and in a transparent manner.",
                "description": "Inform data subjects how their data is collected, used, and shared, and obtain clear consent.",
                "evidence_requirements": [
                    {"evidence_type": "policy", "title": "Public Privacy Policy", "description": "Live Privacy Policy document published on the organization website detailing GDPR compliance.", "mandatory": True},
                    {"evidence_type": "screenshot", "title": "Consent Cookie Banner", "description": "Screenshot of the website's cookie compliance consent manager screen showing opt-in selections.", "mandatory": True}
                ]
            },
            {
                "clause_code": "Art30",
                "code": "GDPR-Art30-1",
                "title": "Record of Processing Activities (ROPA)",
                "objective": "Maintain documentation of personal data flows and processing activities.",
                "description": "Maintain details of categories of data subjects, types of personal data processed, and data retention schedules.",
                "evidence_requirements": [
                    {"evidence_type": "document", "title": "Record of Processing Activities (ROPA)", "description": "Detailed spreadsheet or report listing all data collection workflows, recipients, and security measures.", "mandatory": True}
                ]
            },
            {
                "clause_code": "Art32",
                "code": "GDPR-Art32-1",
                "title": "Technical Measures - Encryption and Anonymization",
                "objective": "Ensure level of security appropriate to the risk, including pseudonymization and encryption.",
                "description": "Enforce encryption for personal data at rest and in transit.",
                "evidence_requirements": [
                    {"evidence_type": "policy", "title": "Data Encryption Standards", "description": "Internal technical policy detailing encryption keys, database encryption (TDE), and transit protocols (TLS 1.3).", "mandatory": True},
                    {"evidence_type": "screenshot", "title": "Database Encryption Configuration", "description": "Server or cloud console configuration showing storage encryption is enabled.", "mandatory": False}
                ]
            },
            {
                "clause_code": "Art35",
                "code": "GDPR-Art35-1",
                "title": "Data Protection Impact Assessment Process",
                "objective": "Assess risks to data subject rights prior to starting new processing operations.",
                "description": "Define and execute a DPIA process for processing activities that present a high risk to user privacy.",
                "evidence_requirements": [
                    {"evidence_type": "procedure", "title": "DPIA Process Procedure", "description": "Procedure document detailing when and how to conduct a Data Protection Impact Assessment.", "mandatory": True},
                    {"evidence_type": "report", "title": "Completed DPIA Report", "description": "An example or recent completed assessment report for a high-risk system.", "mandatory": False}
                ]
            }
        ]

        for ctrl_data in controls_data:
            clause = clauses_cache.get(ctrl_data["clause_code"])
            if not clause:
                self.stdout.write(f"  Warning: Clause {ctrl_data['clause_code']} not found for control {ctrl_data['code']}")
                continue
                
            control, _ = Control.objects.get_or_create(
                framework=framework,
                code=ctrl_data["code"],
                defaults={
                    "clause": clause,
                    "title": ctrl_data["title"],
                    "objective": ctrl_data["objective"],
                    "description": ctrl_data["description"]
                }
            )
            
            for er_data in ctrl_data["evidence_requirements"]:
                EvidenceRequirement.objects.get_or_create(
                    control=control,
                    title=er_data["title"],
                    defaults={
                        "evidence_type": er_data["evidence_type"],
                        "description": er_data["description"],
                        "mandatory": er_data["mandatory"]
                    }
                )

    def seed_iso9001(self):
        self.stdout.write("Seeding ISO 9001:2015...")
        
        framework, created = Framework.objects.get_or_create(
            code="ISO9001",
            defaults={
                "name": "ISO 9001:2015 Quality Management System",
                "version": "2015",
                "description": "International standard specifying requirements for a Quality Management System (QMS) to demonstrate the ability to consistently provide conforming products and services."
            }
        )
        if not created:
            self.stdout.write("  ISO 9001 framework already exists. Skipping recreation of base framework.")

        clauses_data = [
            {"code": "9001-4", "title": "Context of the organization", "description": "Understanding the organization, context, scope of QMS, and QMS processes.", "parent_code": None, "order": 404},
            {"code": "9001-5", "title": "Leadership", "description": "Leadership commitment, policy, and organizational roles, responsibilities and authorities.", "parent_code": None, "order": 405},
            {"code": "9001-5.2", "title": "Policy", "description": "Establishing and communicating the quality policy.", "parent_code": "9001-5", "order": 4052},
            {"code": "9001-6", "title": "Planning", "description": "Actions to address risks/opportunities, quality objectives, and planning of changes.", "parent_code": None, "order": 406},
            {"code": "9001-6.2", "title": "Quality objectives and planning to achieve them", "description": "Establish measurable quality objectives at relevant functions and levels.", "parent_code": "9001-6", "order": 4062},
            {"code": "9001-7", "title": "Support", "description": "Resources, competence, awareness, communication, and documented information.", "parent_code": None, "order": 407},
            {"code": "9001-7.2", "title": "Competence", "description": "Ensure necessary competence of persons doing work affecting quality performance.", "parent_code": "9001-7", "order": 4072},
            {"code": "9001-8", "title": "Operation", "description": "Operational planning/control, requirements for products/services, design and development, vendor control.", "parent_code": None, "order": 408},
            {"code": "9001-8.2", "title": "Requirements for products and services", "description": "Customer communication, determining and reviewing requirements.", "parent_code": "9001-8", "order": 4082},
            {"code": "9001-8.4", "title": "Control of externally provided processes, products and services", "description": "Ensuring externally provided processes/products conform to requirements.", "parent_code": "9001-8", "order": 4084},
            {"code": "9001-9", "title": "Performance evaluation", "description": "Monitoring, measurement, analysis, evaluation, internal audit, and management review.", "parent_code": None, "order": 409},
            {"code": "9001-9.2", "title": "Internal audit", "description": "Conduct internal audits at planned intervals of QMS.", "parent_code": "9001-9", "order": 4092},
            {"code": "9001-9.3", "title": "Management review", "description": "Reviewing the organization's QMS to ensure its continuing suitability, adequacy, and effectiveness.", "parent_code": "9001-9", "order": 4093},
            {"code": "9001-10", "title": "Improvement", "description": "General improvement, nonconformity/corrective action, and continual improvement.", "parent_code": None, "order": 410},
        ]

        clauses_cache = {}
        for c_data in clauses_data:
            parent = clauses_cache.get(c_data["parent_code"]) if c_data["parent_code"] else None
            clause, _ = Clause.objects.get_or_create(
                framework=framework,
                code=c_data["code"],
                defaults={
                    "title": c_data["title"],
                    "description": c_data["description"],
                    "parent": parent,
                    "order": c_data["order"]
                }
            )
            clauses_cache[c_data["code"]] = clause

        controls_data = [
            {
                "clause_code": "9001-5.2",
                "code": "ISO9001-5.2-1",
                "title": "Quality Policy Establishment",
                "objective": "Establish, implement, and maintain a quality policy that is appropriate to the purpose and context of the organization.",
                "description": "The policy must be available and maintained as documented information, communicated, understood, and applied.",
                "evidence_requirements": [
                    {"evidence_type": "policy", "title": "Quality Policy", "description": "Approved and signed Quality Policy document stating organization's quality guidelines.", "mandatory": True}
                ]
            },
            {
                "clause_code": "9001-6.2",
                "code": "ISO9001-6.2-1",
                "title": "Quality Objectives Planning",
                "objective": "Establish quality objectives at relevant functions, levels, and processes.",
                "description": "Quality objectives must be consistent with the quality policy, measurable, and monitored.",
                "evidence_requirements": [
                    {"evidence_type": "document", "title": "Quality Objectives and Action Plan", "description": "Document outlining measurable QMS objectives, metrics, and plan to achieve them.", "mandatory": True}
                ]
            },
            {
                "clause_code": "9001-7.2",
                "code": "ISO9001-7.2-1",
                "title": "Employee Competence Records",
                "objective": "Ensure staff have required competence and acquire necessary training.",
                "description": "Determine necessary competence, ensure they are competent on basis of education/training, and retain documented evidence.",
                "evidence_requirements": [
                    {"evidence_type": "record", "title": "QMS Training and Competency Records", "description": "Staff certificates, CVs, and internal training sign-off logs showing competence.", "mandatory": True}
                ]
            },
            {
                "clause_code": "9001-8.2",
                "code": "ISO9001-8.2-1",
                "title": "Review of Product/Service Requirements",
                "objective": "Ensure the organization has the ability to meet claims for products and services offered to customers.",
                "description": "Conduct a review before committing to supply products and services to a customer.",
                "evidence_requirements": [
                    {"evidence_type": "record", "title": "Customer Contract & Requirement Reviews", "description": "Evidence of review checklists, signed contracts, or customer requirement audits.", "mandatory": True}
                ]
            },
            {
                "clause_code": "9001-8.4",
                "code": "ISO9001-8.4-1",
                "title": "Evaluation of External Providers (Vendors)",
                "objective": "Ensure externally provided processes, products, and services conform to requirements.",
                "description": "Determine and apply criteria for the evaluation, selection, monitoring of performance, and re-evaluation of external providers.",
                "evidence_requirements": [
                    {"evidence_type": "report", "title": "Vendor Evaluation Reports", "description": "Records of vendor performance reviews and questionnaires.", "mandatory": True},
                    {"evidence_type": "record", "title": "Approved Vendor List", "description": "Documented list of approved suppliers and contractors.", "mandatory": True}
                ]
            },
            {
                "clause_code": "9001-9.2",
                "code": "ISO9001-9.2-1",
                "title": "Internal QMS Audit",
                "objective": "Evaluate conformance and implementation of the QMS.",
                "description": "Conduct internal audits at planned intervals to determine if QMS conforms to requirements.",
                "evidence_requirements": [
                    {"evidence_type": "report", "title": "QMS Internal Audit Report", "description": "Internal audit reports covering QMS processes and compliance with ISO 9001.", "mandatory": True}
                ]
            },
            {
                "clause_code": "9001-9.3",
                "code": "ISO9001-9.3-1",
                "title": "Management Review Minutes",
                "objective": "Ensure continuing suitability, adequacy, effectiveness, and alignment of the QMS.",
                "description": "Top management must review the QMS at planned intervals, incorporating audit results, customer feedback, and process performance.",
                "evidence_requirements": [
                    {"evidence_type": "record", "title": "Management Review Meeting Minutes", "description": "Official minutes of the management review meetings showing inputs, decisions, and action items.", "mandatory": True}
                ]
            }
        ]

        for ctrl_data in controls_data:
            clause = clauses_cache.get(ctrl_data["clause_code"])
            if not clause:
                self.stdout.write(f"  Warning: Clause {ctrl_data['clause_code']} not found for control {ctrl_data['code']}")
                continue
                
            control, _ = Control.objects.get_or_create(
                framework=framework,
                code=ctrl_data["code"],
                defaults={
                    "clause": clause,
                    "title": ctrl_data["title"],
                    "objective": ctrl_data["objective"],
                    "description": ctrl_data["description"]
                }
            )
            
            for er_data in ctrl_data["evidence_requirements"]:
                EvidenceRequirement.objects.get_or_create(
                    control=control,
                    title=er_data["title"],
                    defaults={
                        "evidence_type": er_data["evidence_type"],
                        "description": er_data["description"],
                        "mandatory": er_data["mandatory"]
                    }
                )
