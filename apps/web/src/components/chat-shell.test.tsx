import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { ChatShell } from "./chat-shell";

describe("ChatShell", () => {
  afterEach(() => cleanup());

  it("labels itself as a placeholder with no API connected", () => {
    render(<ChatShell />);
    expect(screen.getByText(/no API, model or memory is connected yet/i)).toBeTruthy();
  });

  it("keeps Send disabled until there is real input, then echoes locally", () => {
    render(<ChatShell />);
    const input = screen.getByLabelText("Message Z");
    const send = screen.getByRole("button", { name: "Send" }) as HTMLButtonElement;
    expect(send.disabled).toBe(true);

    fireEvent.change(input, { target: { value: "  plan my week  " } });
    expect(send.disabled).toBe(false);
    fireEvent.click(send);

    expect(screen.getByText("plan my week")).toBeTruthy();
    expect(screen.getByText(/nothing was sent anywhere/i)).toBeTruthy();
  });
});
