

## Transaction Management

The application follows explicit transaction boundaries to ensure data integrity, consistency, and predictable database operations.

### Transaction Rules

- The Service or Use Case layer owns transaction boundaries.
- Repositories must not commit or roll back transactions independently.
- Repositories may flush pending changes when necessary.
- All repositories participating in the same unit of work must share the same database session.
- Dependency Injection is responsible for session lifecycle management, not transaction management.
- Transactions should preferably use the `async with session.begin()` context manager.
- Exceptions must not be silently suppressed inside transactions.
- Transactions must not remain open unnecessarily during external API calls, including LLM requests.
- Each independent concurrent operation must use its own session.
- Transaction boundaries must be established before executing database operations that belong to the same unit of work.

Successful transactions are committed automatically when the transaction context manager exits normally. Failed transactions are rolled back when an exception propagates outside the transaction block.