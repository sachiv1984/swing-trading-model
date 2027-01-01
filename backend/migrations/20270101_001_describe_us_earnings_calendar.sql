-- Migration: 20270101_001_describe_us_earnings_calendar.sql
-- Description: Adds a description to the earnings calendar table; the first migration through the approved workflow (BLG-OPS-256)
-- Author: Infrastructure & Operations Owner (agent-mediated)
-- Date: 2027-01-01
-- Reversible: Yes
-- Risk assessment: Low. A table comment only: no row, column or app behaviour changes
-- Spec reference: docs/specs/data_model.md DS-50

COMMENT ON TABLE us_earnings_calendar IS
  'One row: the last US earnings calendar fetched from Alpha Vantage';
