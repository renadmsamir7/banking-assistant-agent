CREATE OR REPLACE PROCEDURE record_demo_deposit(
    p_account_number VARCHAR,
    p_amount NUMERIC,
    p_description VARCHAR
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_account_id INTEGER;
BEGIN
    IF p_amount IS NULL OR p_amount <= 0 THEN
        RAISE EXCEPTION 'Deposit amount must be positive';
    END IF;

    UPDATE accounts
    SET balance = balance + p_amount
    WHERE account_number = p_account_number
    RETURNING account_id INTO v_account_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Account not found';
    END IF;

    INSERT INTO transactions (
        account_id,
        transaction_type,
        amount,
        description
    )
    VALUES (
        v_account_id,
        'deposit',
        p_amount,
        p_description
    );
END;
$$;
