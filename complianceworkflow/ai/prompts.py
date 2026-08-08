import json


def assessment_prompt(framework_code, control_code, control_title, objective, evidence_items, profile_text=''):
    evidence_block = '\n'.join(
        f"- {item['title']}: {item.get('description', '')}".strip()
        for item in evidence_items
    )
    return [
        {
            'role': 'system',
            'content': (
                'You are a compliance analyst. Return concise JSON only. '
                'Use statuses compliant, partial, non_compliant, not_applicable, or not_assessed.'
            ),
        },
        {
            'role': 'user',
            'content': json.dumps(
                {
                    'framework_code': framework_code,
                    'control_code': control_code,
                    'control_title': control_title,
                    'objective': objective,
                    'organization_profile': profile_text,
                    'evidence': evidence_block,
                    'required_output_schema': {
                        'status': 'string',
                        'score': 'integer 0-100',
                        'confidence': 'integer 0-100',
                        'rationale': 'string',
                        'recommendation': 'string',
                        'matched_evidence_indices': 'array of integers',
                    },
                },
                ensure_ascii=False,
            ),
        },
    ]


def policy_prompt(title, document_type, outline, profile_text, control_titles):
    return [
        {
            'role': 'system',
            'content': (
                'You are a policy drafter. Produce practical, enterprise-ready content with headings and clear sections.'
            ),
        },
        {
            'role': 'user',
            'content': json.dumps(
                {
                    'title': title,
                    'document_type': document_type,
                    'outline': outline,
                    'organization_profile': profile_text,
                    'controls': control_titles,
                    'instructions': [
                        'Write the full draft body.',
                        'Include sections that map cleanly to the outline.',
                        'Keep the content implementable and audit-friendly.',
                    ],
                },
                ensure_ascii=False,
            ),
        },
    ]
