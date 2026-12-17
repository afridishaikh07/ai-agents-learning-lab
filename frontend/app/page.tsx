"use client";

import Link from "next/link";
import { type FormEvent, useEffect, useRef, useState } from "react";
import MarkdownRenderer from "@/components/chat/markdown-renderer";

type Framework = "strands" | "langgraph";

type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  text: string;
  weatherAgentUsed?: boolean;
  orderAgentUsed?: boolean;
};

type Conversation = {
  messages: ChatMessage[];
  threadId: string | null;
};

type FrameworkConversations = Record<Framework, Conversation>;

type FrameworkChatResponse = {
  framework: Framework;
  response: string;
  thread_id: string;
  metadata: {
    supervisor_agent: boolean;
    weather_agent_used: boolean;
    order_agent_used: boolean;
  };
};

type Order = {
  order_id: string;
  customer_id: string;
  customer_name: string;
  email?: string;
  products?: Array<{ name: string; quantity: number; unit_price: number }>;
  total_amount?: number;
  currency?: string;
  status?: string;
  payment_status?: string;
  estimated_delivery?: string | null;
};

const FRAMEWORKS: { id: Framework; label: string }[] = [
  { id: "strands", label: "Strands" },
  { id: "langgraph", label: "LangGraph" },
];

function createEmptyConversations(): FrameworkConversations {
  return {
    strands: { messages: [], threadId: null },
    langgraph: { messages: [], threadId: null },
  };
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isChatResponse(
  value: unknown,
  expectedFramework: Framework,
): value is FrameworkChatResponse {
  if (!isRecord(value) || !isRecord(value.metadata)) {
    return false;
  }

  return (
    value.framework === expectedFramework &&
    typeof value.response === "string" &&
    typeof value.thread_id === "string" &&
    typeof value.metadata.supervisor_agent === "boolean" &&
    typeof value.metadata.weather_agent_used === "boolean" &&
    typeof value.metadata.order_agent_used === "boolean"
  );
}

function getApiError(value: unknown): string | undefined {
  if (!isRecord(value)) {
    return undefined;
  }

  return typeof value.detail === "string" ? value.detail : undefined;
}

export default function Home() {
  const [framework, setFramework] = useState<Framework>("strands");
  const [conversations, setConversations] = useState<FrameworkConversations>(
    createEmptyConversations,
  );
  const [draft, setDraft] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isOrdersOpen, setIsOrdersOpen] = useState(false);
  const [orders, setOrders] = useState<Order[]>([]);
  const [ordersError, setOrdersError] = useState<string | null>(null);
  const [isOrdersLoading, setIsOrdersLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const activeConversation = conversations[framework];
  const { messages, threadId } = activeConversation;
  const hasAnyConversation = FRAMEWORKS.some(
    ({ id }) =>
      conversations[id].messages.length > 0 ||
      conversations[id].threadId !== null,
  );

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  useEffect(() => {
    if (!isOrdersOpen) {
      return;
    }

    function closeOnEscape(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setIsOrdersOpen(false);
      }
    }

    window.addEventListener("keydown", closeOnEscape);
    return () => window.removeEventListener("keydown", closeOnEscape);
  }, [isOrdersOpen]);

  async function openOrdersModal() {
    setIsOrdersOpen(true);
    setOrdersError(null);
    setIsOrdersLoading(true);

    try {
      const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/+$/, "");
      if (!apiBaseUrl) {
        throw new Error("Set NEXT_PUBLIC_API_BASE_URL to connect to the API.");
      }

      const response = await fetch(`${apiBaseUrl}/api/v1/orders`);
      const payload: unknown = await response.json();
      if (!response.ok) {
        throw new Error(getApiError(payload) ?? "Could not load orders.");
      }
      if (
        !isRecord(payload) ||
        !Array.isArray(payload.orders)
      ) {
        throw new Error("The API returned an invalid orders response.");
      }

      setOrders(payload.orders as Order[]);
    } catch (requestError) {
      setOrdersError(
        requestError instanceof Error ? requestError.message : "Could not load orders.",
      );
    } finally {
      setIsOrdersLoading(false);
    }
  }

  async function sendMessage(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const message = draft.trim();
    if (!message || isLoading) {
      return;
    }

    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      text: message,
    };
    setConversations((currentConversations) => ({
      ...currentConversations,
      [framework]: {
        ...currentConversations[framework],
        messages: [...currentConversations[framework].messages, userMessage],
      },
    }));
    setDraft("");
    setError(null);
    setIsLoading(true);

    try {
      const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/+$/, "");
      if (!apiBaseUrl) {
        throw new Error("Set NEXT_PUBLIC_API_BASE_URL to connect to the API.");
      }

      const response = await fetch(`${apiBaseUrl}/api/v1/${framework}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message,
          ...(threadId ? { thread_id: threadId } : {}),
        }),
      });

      let payload: unknown;
      try {
        payload = await response.json();
      } catch {
        throw new Error("The API returned an unreadable response.");
      }

      if (!response.ok) {
        throw new Error(
          getApiError(payload) ?? `The API request failed (${response.status}).`,
        );
      }
      if (!isChatResponse(payload, framework)) {
        throw new Error(`The API response did not match the ${framework} chat contract.`);
      }

      setConversations((currentConversations) => ({
        ...currentConversations,
        [framework]: {
          threadId: payload.thread_id,
          messages: [
            ...currentConversations[framework].messages,
            {
              id: crypto.randomUUID(),
              role: "assistant",
              text: payload.response,
              weatherAgentUsed: payload.metadata.weather_agent_used,
              orderAgentUsed: payload.metadata.order_agent_used,
            },
          ],
        },
      }));
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Something went wrong while contacting the API.",
      );
    } finally {
      setIsLoading(false);
    }
  }

  function startNewConversation() {
    setConversations(createEmptyConversations());
    setDraft("");
    setError(null);
  }

  function selectFramework(nextFramework: Framework) {
    if (isLoading || nextFramework === framework) {
      return;
    }
    setFramework(nextFramework);
    setDraft("");
    setError(null);
  }

  return (
    <main className="min-h-screen bg-[#f5f7fb] px-4 py-8 text-slate-900 sm:px-6 lg:px-8">
      <div className="mx-auto flex min-h-[calc(100vh-4rem)] w-full max-w-5xl flex-col">
        <header className="mb-10 flex items-center justify-between">
          <Link className="flex items-center gap-3" href="/" aria-label="AI Agents Lab home">
            <span className="flex size-10 items-center justify-center rounded-xl bg-indigo-600 text-lg font-bold text-white shadow-sm">
              A
            </span>
            <span>
              <span className="block text-sm font-semibold tracking-tight">AI Agents Lab</span>
              <span className="block text-xs text-slate-500">Multi-agent weather and order demo</span>
            </span>
          </Link>
          <div className="hidden items-center gap-2 rounded-full border border-emerald-200 bg-white px-3 py-1.5 text-xs font-medium text-emerald-800 sm:flex">
            <span className="size-2 rounded-full bg-emerald-500" />
            {framework === "strands" ? "Strands supervisor" : "LangGraph supervisor"}
          </div>
        </header>

        <section className="mb-6">
          <p className="mb-3 text-xs font-semibold uppercase tracking-[0.18em] text-indigo-600">
            Agent orchestration
          </p>
          <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
            <div>
              <h1 className="text-3xl font-semibold tracking-tight text-slate-950 sm:text-4xl">
                Ask the supervisor
              </h1>
              <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600 sm:text-base">
                General questions get a direct answer. Ask about current weather
                or customer orders and the supervisor can route to a specialist.
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-3">
              <div
                aria-label="Select framework"
                className="inline-flex rounded-lg border border-slate-200 bg-white p-1"
                role="group"
              >
                {FRAMEWORKS.map((option) => (
                  <button
                    aria-pressed={framework === option.id}
                    className={`rounded-md px-3 py-2 text-sm font-medium transition disabled:cursor-not-allowed ${framework === option.id
                      ? "bg-indigo-600 text-white shadow-sm"
                      : "text-slate-600 hover:bg-slate-100"
                      }`}
                    disabled={isLoading}
                    key={option.id}
                    onClick={() => selectFramework(option.id)}
                    type="button"
                  >
                    {option.label}
                  </button>
                ))}
              </div>
              <button
                className="w-fit rounded-lg border border-amber-300 bg-amber-50 px-3.5 py-2 text-sm font-medium text-amber-800 transition hover:border-amber-400 hover:bg-amber-100"
                type="button"
                onClick={openOrdersModal}
              >
                View orders
              </button>
              <button
                className="w-fit rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm font-medium text-slate-700 transition hover:border-slate-400 hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50"
                type="button"
                onClick={startNewConversation}
                disabled={isLoading || !hasAnyConversation}
              >
                New conversation
              </button>
            </div>
          </div>
        </section>

        <section
          aria-label={`${framework} chat`}
          className="flex min-h-[30rem] flex-1 flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-[0_20px_60px_-40px_rgba(15,23,42,0.35)]"
        >
          <div className="flex items-center justify-between border-b border-slate-100 px-5 py-4 sm:px-6">
            <div className="flex items-center gap-3">
              <div className="flex size-9 items-center justify-center rounded-full bg-indigo-50 text-indigo-700">
                ✦
              </div>
              <div>
                <h2 className="text-sm font-semibold text-slate-900">Supervisor chat</h2>
                <p className="text-xs text-slate-500">
                  {threadId
                    ? `${framework === "strands" ? "Strands session" : "LangGraph checkpoint"} active`
                    : `Start a ${framework === "strands" ? "Strands" : "LangGraph"} conversation`}
                </p>
              </div>
            </div>
            <span className="rounded-full bg-slate-100 px-2.5 py-1 text-[11px] font-medium text-slate-600">
              Groq · {framework === "strands" ? "Strands" : "LangGraph"}
            </span>
          </div>

          <div
            aria-live="polite"
            className="flex flex-1 flex-col gap-5 overflow-y-auto px-4 py-6 sm:px-6"
          >
            {messages.length === 0 ? (
              <div className="m-auto w-full max-w-xl py-8 text-center">
                <div className="mx-auto mb-4 flex size-12 items-center justify-center rounded-2xl bg-indigo-50 text-xl text-indigo-700">
                  ✦
                </div>
                <h3 className="text-base font-semibold text-slate-900">
                  What would you like to know?
                </h3>
                <p className="mt-2 text-sm leading-6 text-slate-500">
                  Try a general question, current weather, or an order request.
                </p>
                <div className="mt-5 flex flex-wrap justify-center gap-2">
                  {["What is an AI agent?", "What is the weather in Mumbai?", "Show order ORD-1001"].map((suggestion) => (
                    <button
                      className="rounded-full border border-slate-200 bg-white px-3 py-2 text-xs text-slate-600 transition hover:border-indigo-200 hover:bg-indigo-50 hover:text-indigo-700"
                      key={suggestion}
                      onClick={() => setDraft(suggestion)}
                      type="button"
                    >
                      {suggestion}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              messages.map((message) => (
                <article
                  className={`flex ${message.role === "user" ? "justify-end" : "justify-start"}`}
                  key={message.id}
                >
                  <div
                    className={`max-w-[88%] rounded-2xl px-4 py-3 sm:max-w-[78%] ${message.role === "user"
                      ? "rounded-br-md bg-indigo-600 text-white"
                      : "rounded-bl-md bg-slate-100 text-slate-800"
                      }`}
                  >
                    {message.role === "assistant" ? (
                      <MarkdownRenderer content={message.text} />
                    ) : (
                      <p className="whitespace-pre-wrap text-sm leading-6">
                        {message.text}
                      </p>
                    )}
                    {message.role === "assistant" && (
                      <div className="mt-3 flex flex-wrap gap-2">
                        {message.weatherAgentUsed && (
                          <div className="inline-flex items-center gap-1.5 rounded-full border border-sky-200 bg-white px-2.5 py-1 text-[11px] font-medium text-sky-800">
                            <span aria-hidden="true">☁</span>
                            Weather Agent used
                          </div>
                        )}
                        {message.orderAgentUsed && (
                          <div className="inline-flex items-center gap-1.5 rounded-full border border-amber-200 bg-white px-2.5 py-1 text-[11px] font-medium text-amber-800">
                            <span aria-hidden="true">📦</span>
                            Order Agent used
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                </article>
              ))
            )}

            {isLoading && (
              <div className="flex justify-start" role="status" aria-label="Waiting for supervisor">
                <div className="flex items-center gap-3 rounded-2xl rounded-bl-md bg-slate-100 px-4 py-3 text-sm text-slate-600">
                  <span className="size-4 animate-spin rounded-full border-2 border-indigo-200 border-t-indigo-600" />
                  Supervisor is thinking…
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {error && (
            <div
              className="mx-4 mb-3 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800 sm:mx-6"
              role="alert"
            >
              {error}
            </div>
          )}

          <form className="border-t border-slate-100 p-4 sm:p-5" onSubmit={sendMessage}>
            <label className="sr-only" htmlFor="chat-message">
              Message the supervisor
            </label>
            <div className="flex items-end gap-3 rounded-xl border border-slate-200 bg-slate-50 p-2 focus-within:border-indigo-300 focus-within:ring-2 focus-within:ring-indigo-100">
              <textarea
                className="max-h-36 min-h-11 flex-1 resize-y bg-transparent px-2 py-2 text-sm leading-5 text-slate-900 outline-none placeholder:text-slate-400"
                id="chat-message"
                maxLength={10_000}
                onChange={(event) => setDraft(event.target.value)}
                onKeyDown={(event) => {
                  if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
                    event.preventDefault();
                    event.currentTarget.form?.requestSubmit();
                  }
                }}
                placeholder="Ask a question, check weather, or manage an order…"
                rows={1}
                value={draft}
              />
              <button
                className="flex h-10 shrink-0 items-center gap-2 rounded-lg bg-indigo-600 px-4 text-sm font-medium text-white transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-indigo-300"
                disabled={!draft.trim() || isLoading}
                type="submit"
              >
                {isLoading ? "Sending" : "Send"}
                <span aria-hidden="true">↗</span>
              </button>
            </div>
            <p className="mt-2 px-1 text-[11px] text-slate-400">
              Weather data comes from Open-Meteo. The browser never receives your Groq API key.
            </p>
          </form>
        </section>
      </div>

      {isOrdersOpen && (
        <div
          aria-labelledby="orders-modal-title"
          aria-modal="true"
          className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/45 p-4"
          onMouseDown={(event) => {
            if (event.target === event.currentTarget) {
              setIsOrdersOpen(false);
            }
          }}
          role="dialog"
        >
          <div className="flex max-h-[85vh] w-full max-w-4xl flex-col overflow-hidden rounded-2xl bg-white shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
              <div>
                <h2 className="text-lg font-semibold text-slate-950" id="orders-modal-title">
                  Orders
                </h2>
                <p className="text-xs text-slate-500">Data used by the Order Agent</p>
              </div>
              <button
                aria-label="Close orders"
                className="rounded-lg px-3 py-2 text-sm text-slate-500 hover:bg-slate-100"
                onClick={() => setIsOrdersOpen(false)}
                type="button"
              >
                Close
              </button>
            </div>
            <div className="overflow-y-auto p-5">
              {isOrdersLoading && (
                <p className="text-sm text-slate-500">Loading orders…</p>
              )}
              {ordersError && (
                <p className="rounded-lg border border-rose-200 bg-rose-50 p-3 text-sm text-rose-800" role="alert">
                  {ordersError}
                </p>
              )}
              {!isOrdersLoading && !ordersError && (
                <div className="grid gap-3 md:grid-cols-2">
                  {orders.map((order) => (
                    <article className="rounded-xl border border-slate-200 p-4" key={order.order_id}>
                      <div className="flex items-start justify-between gap-3">
                        <div>
                          <h3 className="font-semibold text-slate-900">{order.order_id}</h3>
                          <p className="text-sm text-slate-600">{order.customer_name}</p>
                        </div>
                        <span className="rounded-full bg-slate-100 px-2 py-1 text-xs font-medium capitalize text-slate-700">
                          {order.status ?? "unknown"}
                        </span>
                      </div>
                      <dl className="mt-3 grid grid-cols-2 gap-2 text-xs">
                        <div>
                          <dt className="text-slate-400">Customer</dt>
                          <dd className="text-slate-700">{order.customer_id}</dd>
                        </div>
                        <div>
                          <dt className="text-slate-400">Payment</dt>
                          <dd className="text-slate-700">{order.payment_status ?? "—"}</dd>
                        </div>
                        <div>
                          <dt className="text-slate-400">Total</dt>
                          <dd className="text-slate-700">
                            {order.currency ?? ""} {order.total_amount?.toLocaleString() ?? "—"}
                          </dd>
                        </div>
                        <div>
                          <dt className="text-slate-400">Delivery</dt>
                          <dd className="text-slate-700">{order.estimated_delivery ?? "—"}</dd>
                        </div>
                      </dl>
                      {order.products && order.products.length > 0 && (
                        <ul className="mt-3 border-t border-slate-100 pt-3 text-xs text-slate-600">
                          {order.products.map((product) => (
                            <li key={`${order.order_id}-${product.name}`}>
                              {product.quantity}× {product.name}
                            </li>
                          ))}
                        </ul>
                      )}
                    </article>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </main>
  );
}
