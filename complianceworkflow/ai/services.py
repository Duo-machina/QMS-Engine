import hashlib
import json

from .clients import groq_chat, huggingface_embeddings, huggingface_zero_shot, AIClientError
from .prompts import assessment_prompt, policy_prompt


def normalize_json_response(text, default=None):
    default = default or {}
    if not text:
        return default

    raw = text.strip()
    if raw.startswith('```'):
        raw = raw.strip('`')
        if raw.lower().startswith('json'):
            raw = raw[4:].strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return default


def build_text_fingerprint(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def embed_text(text):
    result = huggingface_embeddings(text)
    vector = result.get('vector') or []
    dimension = len(vector) if isinstance(vector, list) else 0
    return {
        'vector': vector,
        'dimension': dimension,
        'model': result.get('model', ''),
        'provider': result.get('provider', 'huggingface'),
        'fallback': result.get('fallback', False),
    }


def score_control_with_groq(control, evidence_items, profile_text=''):
    messages = assessment_prompt(
        control.framework.code,
        control.code,
        control.title,
        control.objective,
        evidence_items,
        profile_text=profile_text,
    )
    response = groq_chat(
        messages,
        temperature=0.1,
        response_format={'type': 'json_object'},
    )
    payload = normalize_json_response(response.get('content', ''), default={})
    payload.setdefault('status', 'not_assessed')
    payload.setdefault('score', 0)
    payload.setdefault('confidence', 0)
    payload.setdefault('rationale', '')
    payload.setdefault('recommendation', '')
    payload['provider'] = response.get('provider', 'groq')
    payload['model'] = response.get('model', '')
    payload['fallback'] = response.get('fallback', False)
    return payload


def draft_policy_with_groq(title, document_type, outline, profile_text, control_titles):
    response = groq_chat(
        policy_prompt(title, document_type, outline, profile_text, control_titles),
        temperature=0.4,
    )
    content = response.get('content', '').strip()
    if not content:
        content = '\n'.join([
            f'# {title}',
            '',
            '## Purpose',
            'Draft generated without an LLM response.',
            '',
            '## Scope',
            profile_text or 'Scope to be defined.',
        ])
    return {
        'content': content,
        'provider': response.get('provider', 'groq'),
        'model': response.get('model', ''),
        'fallback': response.get('fallback', False),
    }


def classify_monitoring_event(text, labels):
    response = huggingface_zero_shot(text, labels)
    return response
