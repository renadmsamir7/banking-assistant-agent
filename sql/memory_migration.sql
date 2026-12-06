
BEGIN;

-- Store customer conversations
CREATE TABLE IF NOT EXISTS conversations (

    conversation_id BIGSERIAL PRIMARY KEY,

    customer_id INTEGER NOT NULL,

    title VARCHAR(255) NOT NULL
        DEFAULT 'New conversation',

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_conversation_customer
        FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
        ON DELETE CASCADE
);


-- Store individual conversation messages
CREATE TABLE IF NOT EXISTS conversation_messages (

    message_id BIGSERIAL PRIMARY KEY,

    conversation_id BIGINT NOT NULL,

    role VARCHAR(20) NOT NULL,

    content TEXT NOT NULL,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_message_conversation
        FOREIGN KEY (conversation_id)
        REFERENCES conversations(conversation_id)
        ON DELETE CASCADE,

    CONSTRAINT valid_message_role
        CHECK (role IN ('user', 'assistant')),

    CONSTRAINT nonempty_message_content
        CHECK (LENGTH(TRIM(content)) > 0)
);


-- Optimize customer conversation retrieval
CREATE INDEX IF NOT EXISTS idx_conversations_customer
    ON conversations (
        customer_id,
        updated_at DESC
    );


-- Optimize message history retrieval
CREATE INDEX IF NOT EXISTS idx_messages_conversation
    ON conversation_messages (
        conversation_id,
        message_id
    );

COMMIT;
