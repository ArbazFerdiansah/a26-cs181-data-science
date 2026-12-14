/**
 * Next.js App Router route handler example.
 * Save as app/api/gurami-forecast/route.ts in the Kanvaz web project.
 * Keep the API URL and key server-only; do not prefix the key with NEXT_PUBLIC_.
 */
export const runtime = "nodejs";

export async function POST(request: Request) {
  const apiUrl = process.env.GURAMI_FORECAST_API_URL;
  const apiKey = process.env.GURAMI_FORECAST_API_KEY;

  if (!apiUrl) {
    return Response.json(
      { detail: "GURAMI_FORECAST_API_URL belum dikonfigurasi di server." },
      { status: 503 },
    );
  }

  let payload: unknown;
  try {
    payload = await request.json();
  } catch {
    return Response.json({ detail: "Request body harus berupa JSON." }, { status: 400 });
  }

  try {
    const upstream = await fetch(apiUrl, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(apiKey ? { "X-API-Key": apiKey } : {}),
      },
      body: JSON.stringify(payload),
      cache: "no-store",
    });

    const responseText = await upstream.text();
    return new Response(responseText, {
      status: upstream.status,
      headers: { "Content-Type": upstream.headers.get("content-type") ?? "application/json" },
    });
  } catch {
    return Response.json({ detail: "Layanan prediksi tidak dapat dihubungi." }, { status: 502 });
  }
}
