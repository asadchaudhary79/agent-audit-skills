export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <head>
        <script src="https://cdn.example.invalid/analytics/latest/tracker.js"></script>
      </head>
      <body>{children}</body>
    </html>
  );
}
