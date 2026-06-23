export function DbStackLoader() {
  return (
    <svg
      viewBox="0 0 24 24"
      className="size-4 shrink-0 text-lavender"
      fill="none"
      aria-hidden="true"
    >
      {/* static cylinder silhouette */}
      <path
        d="M3 5V19A9 3 0 0 0 21 19V5"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
        opacity="0.2"
      />
      {/* layer 1: top cap */}
      <ellipse
        cx="12"
        cy="5"
        rx="9"
        ry="3"
        stroke="currentColor"
        strokeWidth="2"
        className="db-loader-layer"
        style={{ animationDelay: "0s" }}
      />
      {/* layer 2: upper divider */}
      <path
        d="M3 10.3A9 3 0 0 0 21 10.3"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
        className="db-loader-layer"
        style={{ animationDelay: "0.22s" }}
      />
      {/* layer 3: lower divider */}
      <path
        d="M3 15.6A9 3 0 0 0 21 15.6"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
        className="db-loader-layer"
        style={{ animationDelay: "0.44s" }}
      />
    </svg>
  );
}
