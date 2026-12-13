import Link from "next/link";

export default function NotFoundPage() {
  return (
    <main id="main" className="error-page">
      <span className="eyebrow">404 • PAGE NOT FOUND</span>
      <h1>Page not found.</h1>
      <p>
        The page you are looking for may have moved or been updated. Explore our Smart Solutions,
        CCTV packages, or Digital Seva Kendra services.
      </p>
      <div style={{ display: "flex", flexWrap: "wrap", gap: "12px", marginTop: "12px" }}>
        <Link className="button button-primary" href="/">
          Sarathi Smart Solutions
        </Link>
        <Link className="button" href="/digital-seva-kendra">
          Digital Seva Kendra
        </Link>
      </div>
    </main>
  );
}
