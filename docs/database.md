# Database Guide

## Supported databases

SQLite is the default local development database. PostgreSQL is recommended for production.

## Core entities

### Users

- User ID
- Name
- Email
- bcrypt password hash
- Creation timestamp

### Documents

- Owning user
- Original filename
- File type
- Upload path
- Size
- Processing status
- Page count
- Processing error

### Document chunks

- Owning document
- Ordered chunk index
- Optional PDF page number
- Clean extracted text

### Conversations

- Owning user
- Title
- Selected document IDs
- Creation timestamp

### Messages

- Owning conversation
- Role
- Markdown content
- JSON citation list
- Creation timestamp

### Generated quizzes

- Owning user
- Selected document IDs
- Title
- Difficulty
- Question collection

### Quiz questions

- Owning quiz
- Question type
- Prompt
- JSON options
- Correct answer
- Explanation

## Relationships

- One user owns many documents and conversations.
- One document owns many chunks.
- One conversation owns many messages.
- One quiz owns many quiz questions.
- Foreign keys cascade deletion for dependent chunks, messages, and quiz questions.

## Isolation

Application queries include `user_id` conditions for documents, conversations, and quizzes. Chat retrieval receives only owned document IDs.

## Migrations

Alembic manages schema evolution:

```powershell
cd backend
alembic upgrade head
alembic revision --autogenerate -m "describe change"
```

The initial migration creates the complete baseline schema.

## PostgreSQL configuration

Set `DATABASE_URL` to a PostgreSQL URL:

```text
postgresql+psycopg://user:password@host:5432/documind
```
