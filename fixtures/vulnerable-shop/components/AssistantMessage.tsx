"use client";

type Props = { text: string };

// Renders the assistant's reply with simple formatting (bold and line breaks)
export default function AssistantMessage({ text }: Props) {
  const html = text.replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/\n/g, "<br/>");
  return <div className="assistant-message" dangerouslySetInnerHTML={{ __html: html }} />;
}
