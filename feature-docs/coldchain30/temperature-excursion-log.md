# Add temperature excursion logging

## Purpose

Track out-of-range temperature events and their resolution.

## Capabilities

- Create and register records.
- Retrieve an individual record by its identifier.
- List all registered records.
- Update existing records.
- Remove records when they are no longer required.
- Track creation and update timestamps.

## Module

```javascript
import { TemperatureExcursionLog } from "./temperature-excursion-log.js";

const manager = new TemperatureExcursionLog();
```

## Record structure

Each record must contain a unique string id. Additional properties can be supplied according to the application's operational requirements.

## Current scope

This module provides an independent in-memory feature implementation. Persistent storage, authentication, API integration, and application-specific UI integration should be connected by the consuming application.
