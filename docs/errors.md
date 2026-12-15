# Error Catalog

| Code | HTTP | Title | Extension fields | Client behavior |
|---|---:|---|---|---|
| RESOURCE_NOT_FOUND | 404 | Resource not found | none | Show not found message |
| USER_NOT_FOUND | 404 | User not found | none | Request authentication |
| FORBIDDEN | 403 | Forbidden | none | Show access denied |
| VALIDATION_ERROR | 422 | Validation error | errors | Highlight invalid fields |
| NO_AVAILABLE_BICYCLES | 409 | No available bicycles | bicycle_id, available_count | Show bicycle availability |
| RESOURCE_CONFLICT | 409 | Resource conflict | resource, reason | Explain the conflict |
| DATABASE_UNAVAILABLE | 503 | Database unavailable | Retry-After header | Retry later |
| INTERNAL_ERROR | 500 | Internal server error | none | Show generic error |

All errors use application/problem+json.
The request identifier is returned in X-Request-ID and request_id.
