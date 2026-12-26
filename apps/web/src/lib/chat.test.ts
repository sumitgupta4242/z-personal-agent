import { describe, expect, it } from "vitest";

import { MAX_MESSAGE_LENGTH, normaliseMessage, placeholderReply } from "./chat";

describe("normaliseMessage", () => {
  it("rejects empty and whitespace-only input", () => {
    expect(normaliseMessage("")).toBeNull();
    expect(normaliseMessage("   \n\t ")).toBeNull();
  });

  it("trims surrounding whitespace", () => {
    expect(normaliseMessage("  hello Z  ")).toBe("hello Z");
  });

  it("caps very long input instead of sending it unbounded", () => {
    const long = "a".repeat(MAX_MESSAGE_LENGTH + 500);
    expect(normaliseMessage(long)).toHaveLength(MAX_MESSAGE_LENGTH);
  });
});

describe("placeholderReply", () => {
  it("is honest that no API is connected yet", () => {
    expect(placeholderReply("hi")).toContain("nothing was sent anywhere");
  });
});
