/**
 * Fetch JSON from same-origin CDSS routes with session cookies.
 * Redirects to login when the server returns HTML (e.g. after auth redirect).
 */
async function cdssFetchJson(url, options = {}) {
    const opts = {
        credentials: "same-origin",
        headers: { Accept: "application/json", ...(options.headers || {}) },
        ...options,
    };
    const res = await fetch(url, opts);
    const ct = (res.headers.get("content-type") || "").toLowerCase();
    if (!ct.includes("application/json")) {
        if (res.status === 401 || res.status === 403 || res.redirected) {
            window.location.href =
                "/login?next=" + encodeURIComponent(window.location.pathname);
        }
        throw new Error("Session expired or server returned a non-JSON response.");
    }
    return res.json();
}
