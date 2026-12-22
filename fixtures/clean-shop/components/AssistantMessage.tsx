"use client";

type Props = { text: string };

// The assistant's reply is shown as plain text; line breaks are kept with CSS
export default function AssistantMessage({ text }: Props) {
  return (
    <div className="assistant-message" style={{ whiteSpace: "pre-wrap" }} aria-live="polite">
      {text}
    </div>
  );
}
