# Add vehicle temperature checks

## Purpose

Capture pre-trip and post-trip vehicle temperature checks.

## Capabilities

- Create and register records.
- Retrieve an individual record by its identifier.
- List all registered records.
- Update existing records.
- Remove records when they are no longer required.
- Track creation and update timestamps.

## Module

```javascript
import { VehicleTemperatureCheck } from "./vehicle-temperature-check.js";

const manager = new VehicleTemperatureCheck();
```

## Record structure

Each record must contain a unique string id. Additional properties can be supplied according to the application's operational requirements.

## Current scope

This module provides an independent in-memory feature implementation. Persistent storage, authentication, API integration, and application-specific UI integration should be connected by the consuming application.
