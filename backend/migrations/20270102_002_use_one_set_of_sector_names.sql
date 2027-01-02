-- Migration: 20270102_002_use_one_set_of_sector_names.sql
-- Description: Renames the sector of five tickers to the name Yahoo Finance uses, so each sector has one name in the app (BLG-BE-259)
-- Author: Backend Engineering Patterns Owner (agent-mediated)
-- Date: 2027-01-02
-- Reversible: Yes
-- Risk assessment: Low. Changes a label on five rows of the ticker list; no price, signal or trade changes. Changes nothing where a row has another sector
-- Spec reference: docs/specs/api_contracts/ticker_universe_api_contract.md, Sector Names

UPDATE ticker_universe SET sector = 'Consumer Cyclical' WHERE ticker = 'AMZN' AND sector = 'Consumer Discretionary';
UPDATE ticker_universe SET sector = 'Technology' WHERE ticker = 'CRWV' AND sector = 'Cloud Computing Services';
UPDATE ticker_universe SET sector = 'Financial Services' WHERE ticker = 'HSBA.L' AND sector = 'Financials';
UPDATE ticker_universe SET sector = 'Industrials' WHERE ticker = 'RKLB' AND sector = 'Aerospace & Defense';
UPDATE ticker_universe SET sector = 'Consumer Defensive' WHERE ticker = 'ULVR.L' AND sector = 'Consumer Staples';
