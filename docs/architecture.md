# Unspoken — Architecture & Technical Contracts

## High-Level Flow
Browser / Mobile Web (React + Vite) -> REST API + WebSocket -> FastAPI -> Services & Game Engine -> Async SQLAlchemy 2.0 -> PostgreSQL (or SQLite for local/test).

## Core Principles
1. **Server Authority:** Online actions are validated by `engine.validate_action(state, player_id, action)` before mutating state.
2. **Privacy by Design:** `engine.get_player_view(state, player_id)` strips secret hands, hidden cards, unrevealed facts, drawer words, and assigned identities before sending over WebSockets.
3. **Same Device Parity:** Local games enforce explicit pass-device handoff screens (`HandoffScreen`) wherever hidden information exists.
