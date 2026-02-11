export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body style={{ fontFamily: 'Arial, sans-serif', margin: 24, maxWidth: 1000 }}>
        <header style={{ marginBottom: 20 }}>
          <h1>LegisScout</h1>
          <nav style={{ display: 'flex', gap: 12 }}>
            <a href="/">Search</a>
            <a href="/coverage">Source coverage</a>
          </nav>
        </header>
        {children}
      </body>
    </html>
  );
}
