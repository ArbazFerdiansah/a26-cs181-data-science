import React from "react";

/**
 * Embed the deployed Streamlit dashboard inside the Kanvaz admin page.
 * Set NEXT_PUBLIC_STREAMLIT_DASHBOARD_URL to the public/proxied Streamlit URL.
 */
export default function StreamlitDashboard() {
  const dashboardUrl = process.env.NEXT_PUBLIC_STREAMLIT_DASHBOARD_URL;

  if (!dashboardUrl) {
    return (
      <div role="alert" style={{ padding: 16, borderRadius: 12, background: "#fff7e6" }}>
        URL dashboard Streamlit belum dikonfigurasi.
      </div>
    );
  }

  return (
    <section aria-label="Dashboard Data Science Gurami Mang Ujang" style={{ width: "100%" }}>
      <iframe
        src={dashboardUrl}
        title="Dashboard Data Science Gurami Mang Ujang"
        loading="lazy"
        allow="clipboard-read; clipboard-write"
        referrerPolicy="strict-origin-when-cross-origin"
        style={{ width: "100%", minHeight: "calc(100vh - 120px)", border: 0, borderRadius: 12 }}
      />
    </section>
  );
}
