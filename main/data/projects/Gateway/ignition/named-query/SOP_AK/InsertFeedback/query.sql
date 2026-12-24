INSERT INTO FeedbackHistory (
    sop_id,
    phase,
    std_time,
    deviation,
    deviation_reason,
    corrective_reason,
    created_at
)
VALUES (
    :sopId,
    :phase,
    :stdTime,
    :deviation,
    :deviationReason,
    :correctiveReason,
    GETDATE()
);