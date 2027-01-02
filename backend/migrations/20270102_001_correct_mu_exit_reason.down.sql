UPDATE trade_history SET exit_reason = 'Stop Loss Hit'
WHERE ticker = 'MU' AND exit_date = DATE '2026-09-30' AND exit_price = 1058.60 AND exit_reason = 'Manual Exit';

UPDATE positions SET exit_reason = 'Stop Loss Hit'
WHERE ticker = 'MU' AND exit_date = DATE '2026-09-30' AND exit_price = 1058.60 AND exit_reason = 'Manual Exit';
