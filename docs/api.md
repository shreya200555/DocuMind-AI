# DocuMind AI API Reference

Swagger/OpenAPI is available at `http://localhost:8000/docs` while the backend is running.

## Authentication

Protected endpoints require:

```text
Authorization: Bearer <access-token>
X-Request-ID: optional
```

### Account endpoints

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `PATCH /api/auth/me`
- `POST /api/auth/change-password`
- `DELETE /api/auth/me`

## Documents

- `GET /api/documents`
- `POST /api/documents/upload`
- `GET /api/documents/{document_id}`
- `GET /api/documents/{document_id}/preview`
- `GET /api/documents/{document_id}/chunks`
- `DELETE /api/documents/{document_id}`
- `POST /api/documents/{document_id}/reprocess`

Document listing supports:

- `search`: filename substring
- `file_type`: `pdf`, `docx`, or `txt`
- `status`: `uploading`, `processing`, `ready`, or `failed`
- `sort_by`: `created_at`, `name`, `size_bytes`, or `file_type`
- `order`: `asc` or `desc`
- `limit`: 1–100
- `offset`: non-negative offset

The preview endpoint returns a bounded text excerpt and chunk count. The chunks endpoint returns page-aware chunks with pagination.

Chunk listing and uploads are subject to ownership and size rules.

## Conversations and chat

- `POST /api/chat/conversations`
- `GET /api/chat/conversations`
- `GET /api/chat/conversations/{conversation_id}`
- `PATCH /api/chat/conversations/{conversation_id}`
- `DELETE /api/chat/conversations/{conversation_id}`
- `POST /api/chat/conversations/{conversation_id}/messages`
- `POST /api/chat/conversations/{conversation_id}/messages/stream`

Chat requests accept optional `file_types`, `page_min`, and `page_max` metadata constraints.

The streaming endpoint returns Server-Sent Events. Token events contain generated text; the final done event contains citations.

Conversation and message lists support bounded `limit` and `offset` parameters.

A chat message response contains:

```json
{
  "role": "assistant",
  "content": "Grounded answer",
  "citations": [
    {
      "document_id": "uuid",
      "document_name": "Physics.pdf",
      "page_number": 42,
      "passage": "Supporting extracted passage"
    }
  ]
}
```

## AI tools

- `POST /api/tools/summarize`
- `POST /api/tools/quiz`
- `GET /api/tools/quizzes`
- `GET /api/tools/quizzes/{quiz_id}`
- `DELETE /api/tools/quizzes/{quiz_id}`
- `POST /api/tools/resume/analyze`
- `POST /api/tools/compare`

## Readiness

- `GET /api/health`

The health response includes application and database status. API responses include an `X-Request-ID` header for request correlation.
