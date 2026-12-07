CREATE TABLE IF NOT EXISTS nikita_portfolio_daily_metrics (
    day TEXT NOT NULL,
    event TEXT NOT NULL,
    path TEXT NOT NULL,
    referral TEXT NOT NULL,
    device TEXT NOT NULL,
    total INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (day, event, path, referral, device)
) WITHOUT ROWID;
