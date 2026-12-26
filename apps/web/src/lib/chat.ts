export const MAX_MESSAGE_LENGTH = 4000;

export type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  text: string;
};

/**
 * Normalise composer input before it is accepted as a message.
 * Returns null for empty/whitespace-only input so the UI can no-op
 * instead of sending a blank run to the API (which does not exist yet).
 */
export function normaliseMessage(raw: string): string | null {
  const trimmed = raw.trim();
  if (trimmed.length === 0) {
    return null;
  }
  return trimmed.slice(0, MAX_MESSAGE_LENGTH);
}

export function placeholderReply(userText: string): string {
  return (
    `Received: “${userText}”. This is the Day-6 chat shell — ` +
    "the agent API and SSE streaming arrive in later Month-1 days, " +
    "so nothing was sent anywhere."
  );
}
