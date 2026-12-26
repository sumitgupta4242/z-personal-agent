"use client";

import { useState } from "react";
import type { FormEvent } from "react";

import { normaliseMessage, placeholderReply } from "@/lib/chat";
import type { ChatMessage } from "@/lib/chat";

const WELCOME: ChatMessage = {
  id: "welcome",
  role: "assistant",
  text: "Hi, I am Z. This shell proves the frontend toolchain; memory, tools and approvals land in later days.",
};

export function ChatShell() {
  const [messages, setMessages] = useState<ChatMessage[]>([WELCOME]);
  const [draft, setDraft] = useState("");

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const text = normaliseMessage(draft);
    if (text === null) {
      return;
    }
    const stamp = Date.now().toString(36);
    setMessages((current) => [
      ...current,
      { id: `user-${stamp}`, role: "user", text },
      { id: `assistant-${stamp}`, role: "assistant", text: placeholderReply(text) },
    ]);
    setDraft("");
  }

  return (
    <section
      aria-label="Chat shell"
      className="flex min-h-[28rem] flex-col rounded-2xl border border-slate-200 bg-white shadow-sm"
    >
      <div className="border-b border-slate-200 px-5 py-3">
        <h2 className="text-sm font-semibold text-slate-900">Chat</h2>
        <p className="text-xs text-slate-500">
          Placeholder only — no API, model or memory is connected yet.
        </p>
      </div>

      <ul aria-live="polite" className="flex-1 space-y-3 overflow-y-auto px-5 py-4">
        {messages.map((message) => (
          <li
            key={message.id}
            className={
              message.role === "user"
                ? "ml-auto max-w-[85%] rounded-2xl bg-slate-900 px-4 py-2 text-sm text-white"
                : "mr-auto max-w-[85%] rounded-2xl bg-slate-100 px-4 py-2 text-sm text-slate-800"
            }
          >
            {message.text}
          </li>
        ))}
      </ul>

      <form onSubmit={onSubmit} className="flex gap-2 border-t border-slate-200 px-5 py-3">
        <label className="sr-only" htmlFor="chat-input">
          Message Z
        </label>
        <input
          id="chat-input"
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          placeholder="Message Z…"
          className="flex-1 rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none focus:border-slate-900"
        />
        <button
          type="submit"
          className="rounded-xl bg-slate-900 px-4 py-2 text-sm font-medium text-white disabled:opacity-40"
          disabled={normaliseMessage(draft) === null}
        >
          Send
        </button>
      </form>
    </section>
  );
}
