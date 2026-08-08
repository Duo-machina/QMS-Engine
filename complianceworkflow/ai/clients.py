import json
import urllib.error
import urllib.request

from .config import settings


class AIClientError(RuntimeError):
    pass


def _post_json(url, payload, headers=None, timeout=None):
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode('utf-8'),
        headers={
            'Content-Type': 'application/json',
            **(headers or {}),
        },
        method='POST',
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout or settings.request_timeout) as response:
            return json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode('utf-8', errors='ignore')
        raise AIClientError(f'HTTP {exc.code}: {body}') from exc
    except urllib.error.URLError as exc:
        raise AIClientError(str(exc)) from exc


def groq_chat(messages, *, model=None, temperature=0.2, response_format=None):
    if not settings.groq_api_key:
        return {
            'content': '',
            'raw': None,
            'provider': 'groq',
            'model': model or settings.groq_model,
            'fallback': True,
        }

    payload = {
        'model': model or settings.groq_model,
        'messages': messages,
        'temperature': temperature,
    }
    if response_format:
        payload['response_format'] = response_format

    data = _post_json(
        'https://api.groq.com/openai/v1/chat/completions',
        payload,
        headers={'Authorization': f'Bearer {settings.groq_api_key}'},
    )
    content = data['choices'][0]['message']['content']
    return {
        'content': content,
        'raw': data,
        'provider': 'groq',
        'model': payload['model'],
        'fallback': False,
    }


def huggingface_embeddings(text):
    if not settings.hf_api_token:
        return {
            'vector': [],
            'provider': 'huggingface',
            'model': settings.hf_embedding_model,
            'fallback': True,
        }

    url = f"https://api-inference.huggingface.co/pipeline/feature-extraction/{settings.hf_embedding_model}"
    data = _post_json(
        url,
        {
            'inputs': text,
            'options': {'wait_for_model': True},
        },
        headers={'Authorization': f'Bearer {settings.hf_api_token}'},
    )

    vector = data[0] if isinstance(data, list) and data and isinstance(data[0], list) else data
    return {
        'vector': vector,
        'provider': 'huggingface',
        'model': settings.hf_embedding_model,
        'fallback': False,
    }


def huggingface_zero_shot(text, labels):
    if not settings.hf_api_token:
        return {
            'labels': labels,
            'scores': [0 for _ in labels],
            'provider': 'huggingface',
            'model': settings.hf_zero_shot_model,
            'fallback': True,
        }

    url = f"https://api-inference.huggingface.co/models/{settings.hf_zero_shot_model}"
    data = _post_json(
        url,
        {
            'inputs': text,
            'parameters': {'candidate_labels': labels},
            'options': {'wait_for_model': True},
        },
        headers={'Authorization': f'Bearer {settings.hf_api_token}'},
    )
    return {
        'labels': data.get('labels', labels),
        'scores': data.get('scores', []),
        'provider': 'huggingface',
        'model': settings.hf_zero_shot_model,
        'fallback': False,
    }
