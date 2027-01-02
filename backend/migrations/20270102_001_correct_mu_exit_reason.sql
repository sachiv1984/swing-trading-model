-- Migration: 20270102_001_correct_mu_exit_reason.sql
-- Description: Corrects one trade's exit reason (MU, sold 2026-09-30) from Stop Loss Hit to Manual Exit, as its owner confirmed (BLG-BE-248)
-- Author: Backend Engineering Patterns Owner (agent-mediated)
-- Date: 2027-01-02
-- Reversible: Yes
-- Risk assessment: Low. Changes a label on one trade and its position; no price, share count or P&L changes. Changes nothing where that trade does not exist
-- Spec reference: docs/specs/data_model.md, Exit Reason Values (DS-34)

UPDATE trade_history SET exit_reason = 'Manual Exit'
WHERE ticker = 'MU' AND exit_date = DATE '2026-09-30' AND exit_price = 1058.60 AND exit_reason = 'Stop Loss Hit';

UPDATE positions SET exit_reason = 'Manual Exit'
WHERE ticker = 'MU' AND exit_date = DATE '2026-09-30' AND exit_price = 1058.60 AND exit_reason = 'Stop Loss Hit';
