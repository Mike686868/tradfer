# Overview

This is an **agent-stack-mastra** project—a TypeScript-based AI automation platform built on the Mastra framework. It orchestrates AI agents, workflows, and tools to execute complex, multi-step processes with durable execution guarantees via Inngest. The project supports time-based and webhook-triggered automations (e.g., Slack, Telegram) and includes a custom Replit Playground UI for visual workflow inspection and testing.

---

# User Preferences

Preferred communication style: Simple, everyday language.

---

# System Architecture

## 1. Core Framework: Mastra

**Purpose**: Mastra is the foundational framework for building AI-powered applications with TypeScript. It provides primitives for agents, workflows, tools, and memory management.

**Key Design Decisions**:
- **Agents**: Autonomous AI entities that use LLMs to reason, select tools, and iterate until tasks complete. Agents can be composed into networks for complex, non-deterministic task execution.
- **Workflows**: Graph-based, deterministic execution flows using `createWorkflow` and `createStep`. Workflows support branching, parallel execution, suspend/resume for human-in-the-loop scenarios, and streaming results.
- **Tools**: Extend agent capabilities by calling APIs, databases, or custom functions. Tools define input/output schemas (via Zod) and execution logic.
- **Memory**: Three-tier memory system (working memory, conversation history, semantic recall) with thread-scoped and resource-scoped persistence. Uses vector embeddings for RAG-based semantic search.

**Rationale**: Mastra provides a unified, type-safe interface for coordinating AI primitives. It abstracts complexity while allowing fine-grained control over execution flow, making it suitable for both prototyping and production.

**Alternatives Considered**: Raw LLM SDKs (e.g., OpenAI SDK) lack workflow orchestration and memory management. Other frameworks (e.g., LangChain) were not selected due to Mastra's tighter integration with TypeScript and its focus on durable execution.

**Pros**:
- Unified API for 803+ models across 47 providers (OpenAI, Anthropic, Google, etc.)
- Built-in memory, streaming, and human-in-the-loop support
- Strong TypeScript integration with Zod schemas

**Cons**:
- Requires understanding of Mastra-specific patterns
- Tightly coupled to the Mastra ecosystem

---

## 2. Durable Execution: Inngest Integration

**Purpose**: Ensures workflows execute reliably in production by providing retries, state persistence, and resumption after failures.

**Key Design Decisions**:
- **Custom Inngest Layer**: Located in `src/mastra/inngest/`, this wraps Mastra workflows as Inngest functions. It enables step-level memoization, automatic retries, and real-time monitoring.
- **Workflow-to-Function Mapping**: Mastra's `createWorkflow` and `createStep` map directly to Inngest's function and step model. Each step's result is memoized, so retries skip completed steps.
- **Event-Driven Triggers**: Supports cron-based scheduling and webhook-based event triggers (e.g., Slack, Telegram).

**Rationale**: Inngest provides infrastructure-free background job execution with built-in observability. This removes the need to manage queues, retries, or state persistence manually.

**Alternatives Considered**:
- **BullMQ**: Requires Redis and lacks step-level memoization.
- **Temporal**: More complex setup; Inngest's serverless model better suits Replit's deployment model.

**Pros**:
- No infrastructure to manage (serverless)
- Built-in retry logic and step memoization
- Real-time dashboard for workflow monitoring

**Cons**:
- Additional abstraction layer over Mastra
- Vendor lock-in to Inngest's platform

---

## 3. Replit Playground UI

**Purpose**: Provides a visual interface for inspecting and testing Mastra workflows and agents. This UI is **read-only** for the AI agent—only human users can interact with it.

**Key Design Decisions**:
- **Backward Compatibility**: The Playground requires agents to use `.generateLegacy()` instead of the newer `.generate()` method. This is a temporary constraint to maintain compatibility with the Playground's event model.
- **Workflow Graph View**: Visualizes workflow nodes in plain English, making it critical that all nodes and steps have clear, descriptive names.
- **Server-Side Rendering**: Built as part of `.mastra/output/playground/index.html`, served via the Mastra development server.

**Rationale**: The Playground simplifies debugging and demonstration of workflows for non-technical users. It provides a bridge between code and visual understanding.

**Pros**:
- No additional deployment required
- Real-time workflow visualization
- Lowers barrier to entry for testing

**Cons**:
- Requires using deprecated `.generateLegacy()` method
- UI cannot be programmatically controlled by agents

---

## 4. Webhook Triggers

**Purpose**: Enable third-party services (Slack, Telegram, Linear, GitHub) to trigger Mastra workflows via HTTP webhooks.

**Key Design Decisions**:
- **Trigger Registration Pattern**: Each connector (e.g., Slack, Telegram) has a dedicated file in `src/triggers/` that exports a `register{Connector}Trigger()` function. This function creates an API route using `registerApiRoute` from `src/mastra/inngest`.
- **Payload Forwarding**: Triggers pass the full webhook payload to the handler function, allowing consumers to pick what they need. Minimal filtering happens at the trigger level.
- **Handler Interface**: Handlers receive `(mastra: Mastra, triggerInfo: TriggerInfo)` where `triggerInfo` includes `type`, `params`, and the raw `payload`.

**Rationale**: This pattern centralizes webhook logic in reusable modules, making it easy to add new connectors. It follows a clear two-step process: (1) create trigger file, (2) register in `src/mastra/index.ts`.

**Pros**:
- Modular, easy to extend
- Minimal boilerplate per connector
- Clear separation between routing and business logic

**Cons**:
- Each connector requires manual registration
- No automatic webhook discovery

---

## 5. Memory and Storage

**Purpose**: Persist conversation threads, messages, and working memory across application restarts.

**Key Design Decisions**:
- **Storage Adapters**: Supports LibSQL (local file or remote), PostgreSQL (with pgvector), Redis (via Upstash). Configured via `new LibSQLStore()`, `new PostgresStore()`, or `new UpstashStore()`.
- **Thread and Resource Scoping**: Each conversation is identified by a `thread` (globally unique ID) and `resource` (user/entity). This enables per-user or per-conversation memory isolation.
- **Semantic Recall**: Uses vector embeddings (via storage provider) to retrieve contextually relevant past messages. Requires an embedding model (e.g., OpenAI embeddings).
- **Working Memory**: Allows agents to maintain persistent scratchpads (Markdown or Zod schema) that survive across sessions.

**Rationale**: Memory is essential for stateful agents. The two-tier scoping (thread vs. resource) provides flexibility for both chat-based and multi-user scenarios.

**Alternatives Considered**:
- **In-Memory Storage**: Not durable, unsuitable for production.
- **Drizzle ORM**: May be added later but not currently used.

**Pros**:
- Pluggable storage backends
- Semantic search for long-term context
- Schema-validated working memory

**Cons**:
- Requires external database (except LibSQL `:memory:`)
- Vector search adds complexity

---

## 6. Model Routing

**Purpose**: Provide a unified interface for accessing 803+ models from 47 providers.

**Key Design Decisions**:
- **Provider String Format**: Models are specified as `"provider/model-name"` (e.g., `"openai/gpt-4o"`). Mastra auto-detects API keys from environment variables (e.g., `OPENAI_API_KEY`).
- **Fallback Support**: Agents can specify multiple models as fallbacks. If the primary model fails (e.g., rate limit), Mastra switches to the next.
- **Mix-and-Match**: Different steps or agents can use different models (e.g., GPT-4o for reasoning, Claude for code generation).

**Rationale**: Avoids vendor lock-in and simplifies model swapping. Auto-detection of API keys reduces configuration overhead.

**Pros**:
- Single API for all providers
- No need to install provider-specific SDKs
- Graceful fallbacks

**Cons**:
- Requires API keys in environment variables
- Limited to providers supported by Mastra

---

## 7. Streaming and Real-Time Updates

**Purpose**: Provide incremental responses from agents and workflows for better UX.

**Key Design Decisions**:
- **Agent Streaming**: `.stream()` (for AI SDK v5) and `.streamLegacy()` (for v4) return async iterators that yield text chunks, tool calls, and finish events.
- **Workflow Streaming**: Steps can emit custom events via `writer.write()`. Agent streams can be piped into step writers for chained streaming.
- **Tool Streaming**: Tools receive a `writer` argument to emit intermediate results during execution.

**Rationale**: Streaming improves perceived performance and enables real-time UIs (e.g., chat interfaces). The writer pattern provides a standard way to emit events from any execution context.

**Pros**:
- Real-time feedback for long-running operations
- Composable streaming across agents, tools, and workflows
- Compatible with AI SDK v5's `useChat` hook

**Cons**:
- Requires async iteration in consuming code
- Writer API must be awaited to avoid stream locking

---

## 8. Error Handling and Retries

**Purpose**: Gracefully handle transient failures in workflows and steps.

**Key Design Decisions**:
- **Workflow-Level Config**: `retryConfig: { attempts, delay }` applies to all steps unless overridden.
- **Step-Level Config**: Individual steps can specify `retries: N` to override workflow-level settings.
- **Abort Signals**: Tools and steps can receive `abortSignal` to cancel long-running operations.

**Rationale**: Transient failures (network issues, rate limits) should not require manual intervention. Retries are opt-in to avoid masking bugs.

**Pros**:
- Configurable at multiple levels
- Supports abort signals for cancellation
- Inngest provides additional retry guarantees

**Cons**:
- Default behavior is no retries (must opt-in)
- Retry logic can mask underlying issues if misconfigured

---

# External Dependencies

## Third-Party Services

1. **Inngest** (`inngest`, `@inngest/realtime`):
   - **Purpose**: Durable workflow execution with retries, state persistence, and real-time monitoring.
   - **Integration**: Custom layer in `src/mastra/inngest/` wraps Mastra workflows as Inngest functions.
   - **Environment Variables**: `INNGEST_EVENT_KEY` (production), `INNGEST_SIGNING_KEY`.

2. **Slack** (`@slack/web-api`):
   - **Purpose**: Send/receive messages, interact with Slack channels.
   - **Integration**: Webhook trigger in `src/triggers/slackTriggers.ts`.
   - **Environment Variables**: `SLACK_BOT_TOKEN`, `SLACK_SIGNING_SECRET`.

3. **Telegram** (`telegramTriggers.ts`):
   - **Purpose**: Receive messages from Telegram bots.
   - **Integration**: Webhook trigger in `src/triggers/telegramTriggers.ts`.
   - **Environment Variables**: `TELEGRAM_BOT_TOKEN`.

4. **Exa** (`exa-js`):
   - **Purpose**: Advanced search API (likely for RAG or data retrieval).
   - **Integration**: Used in tools or workflows for external data fetching.
   - **Environment Variables**: `EXA_API_KEY`.

5. **OpenRouter** (`@openrouter/ai-sdk-provider`):
   - **Purpose**: Aggregated LLM provider (access to multiple models via one API).
   - **Integration**: Used as a model provider alternative to direct OpenAI/Anthropic.
   - **Environment Variables**: `OPENROUTER_API_KEY`.

## AI Model Providers

- **OpenAI** (`@ai-sdk/openai`): GPT-4o, GPT-4o-mini, etc. (`OPENAI_API_KEY`)
- **Anthropic**: Claude models (`ANTHROPIC_API_KEY`)
- **Google Gemini**: Gemini models (`GOOGLE_API_KEY`)
- **xAI**: Grok models (`XAI_API_KEY`)
- **Groq**: Fast inference models (`GROQ_API_KEY`)
- **DeepSeek**: DeepSeek models (`DEEPSEEK_API_KEY`)
- **Mistral**: Mistral models (`MISTRAL_API_KEY`)

## Database and Storage

1. **PostgreSQL** (`@mastra/pg`, `@types/pg`):
   - **Purpose**: Persistent storage for memory, threads, and working memory. Requires `pgvector` extension for semantic recall.
   - **Environment Variables**: `DATABASE_URL`.

2. **LibSQL** (`@mastra/libsql`):
   - **Purpose**: Lightweight SQLite-based storage (local file or remote).
   - **Configuration**: `url: "file:path/to/db.db"` or `url: ":memory:"`.

3. **Upstash Redis** (`@mastra/upstash`):
   - **Purpose**: Redis storage for memory and vector search.
   - **Environment Variables**: `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN`, `UPSTASH_VECTOR_REST_URL`, `UPSTASH_VECTOR_REST_TOKEN`.

## Logging and Observability

- **Pino** (`pino`, `@mastra/loggers`): Structured JSON logging for production. Configured via `ProductionPinoLogger` in `src/mastra/index.ts`.
- **Mastra Loggers**: Built-in console and Pino loggers for development and production.

## Build and Development Tools

- **TypeScript** (`typescript`, `tsx`, `ts-node`): Type safety and development runtime.
- **Prettier** (`prettier`): Code formatting.
- **Mastra CLI** (`mastra`): Development server (`mastra dev`), build (`mastra build`), and type checking (`tsc`).

## Notes

- **Drizzle ORM**: Not currently used but may be added later for database migrations.
- **Postgres Requirement**: While `@mastra/pg` is installed, the application may not be using Postgres initially. The code agent may add it later if needed.