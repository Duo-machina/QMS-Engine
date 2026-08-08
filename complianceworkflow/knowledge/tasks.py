from celery import shared_task
from django.utils import timezone
from .models import KnowledgeDocument, KnowledgeChunk
from ai.services import embed_text, build_text_fingerprint, AIClientError

def chunk_text(text, chunk_size=1000, overlap=100):
    """
    Simple sliding window chunking.
    """
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

@shared_task(bind=True)
def index_knowledge_document_task(self, document_id):
    try:
        document = KnowledgeDocument.objects.get(pk=document_id)
        document.status = 'processing'
        document.save(update_fields=['status', 'updated_at'])

        # Get content from evidence or title
        content = ""
        if document.evidence and hasattr(document.evidence, 'description'):
            content = document.evidence.description
        else:
            content = document.title

        if not content:
            document.status = 'failed'
            document.error_message = "No content found to index."
            document.save(update_fields=['status', 'error_message', 'updated_at'])
            return {'document_id': document.id, 'status': 'failed'}

        # Update fingerprint
        document.content_hash = build_text_fingerprint(content)
        
        # Chunking
        text_chunks = chunk_text(content)
        
        # Clear existing chunks
        document.chunks.all().delete()

        for i, chunk_text in enumerate(text_chunks):
            # Embedding
            embedding_data = embed_text(chunk_text)
            
            KnowledgeChunk.objects.create(
                document=document,
                chunk_index=i,
                content=chunk_text,
                token_count=len(chunk_text), # Approximation
                embedding_model=embedding_data['model'],
                embedding=embedding_data['vector'],
                embedding_dimension=embedding_data['dimension'],
                metadata={'provider': embedding_data['provider']},
            )

        document.status = 'indexed'
        document.save(update_fields=['status', 'content_hash', 'updated_at'])
        return {'document_id': document.id, 'status': 'indexed', 'chunks_created': len(text_chunks)}

    except AIClientError as exc:
        try:
            document = KnowledgeDocument.objects.get(pk=document_id)
            document.status = 'failed'
            document.error_message = str(exc)
            document.save(update_fields=['status', 'error_message', 'updated_at'])
        except KnowledgeDocument.DoesNotExist:
            pass
        raise
    except Exception as exc:
        try:
            document = KnowledgeDocument.objects.get(pk=document_id)
            document.status = 'failed'
            document.error_message = str(exc)
            document.save(update_fields=['status', 'error_message', 'updated_at'])
        except KnowledgeDocument.DoesNotExist:
            pass
        raise
