# API Reference Guide

## Introduction
This document describes the REST API for the User Service.

## Authentication
All requests must include the `Authorization` header.

## Endpoints

### GET /users
Returns a list of users.

```json
[
  { "id": 1, "name": "Alice" }
]
```

### POST /users
Creates a new user.
**Arguments:**
- `name` (string): The full name of the user.
- `email` (string): The email address.

## Dependencies
This service relies on the `AuthService` for token validation.
