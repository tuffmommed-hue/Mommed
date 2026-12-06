export default function Loading() {
  return (
    <main className="mx-auto w-full max-w-5xl flex-1 px-5 py-10" aria-busy="true" aria-label="Loading client">
      <div className="h-10 w-64 rounded-lg bg-panel motion-safe:animate-pulse" />
      <div className="mt-8 grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,22rem)]">
        <div className="h-64 rounded-2xl bg-panel motion-safe:animate-pulse" />
        <div className="h-64 rounded-2xl bg-panel motion-safe:animate-pulse" />
      </div>
    </main>
  );
}
