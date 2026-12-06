import Link from "next/link";

export default function NotFound() {
  return (
    <main className="mx-auto grid w-full max-w-md flex-1 content-center gap-4 px-5 py-16">
      <h1 className="font-display text-4xl leading-none">Not found</h1>
      <p className="text-mute">That page does not exist, or it belongs to another account.</p>
      <Link href="/" className="w-fit underline underline-offset-4 hover:text-ink">
        Back to the start
      </Link>
    </main>
  );
}
