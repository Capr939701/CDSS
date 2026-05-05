// Apply theme immediately to prevent flashing
(function() {
    const savedTheme = localStorage.getItem("theme");
    const html = document.documentElement;
    
    if (savedTheme === "light") {
        html.classList.remove("dark-mode");
    } else {
        html.classList.add("dark-mode");
    }

    const hexToRgb = (hex) => {
        const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
        return result ? `${parseInt(result[1], 16)}, ${parseInt(result[2], 16)}, ${parseInt(result[3], 16)}` : null;
    };

    // Apply accent color immediately
    const accentColor = localStorage.getItem("accentColor");
    const accentHover = localStorage.getItem("accentHover");
    if (accentColor) {
        html.style.setProperty('--primary', accentColor);
        html.style.setProperty('--accent', accentColor);
        const rgb = hexToRgb(accentColor);
        if (rgb) {
            html.style.setProperty('--primary-rgb', rgb);
        }
        if (accentHover) {
            html.style.setProperty('--primary-hover', accentHover);
        }
    }
})();

document.addEventListener("DOMContentLoaded", () => {
    const html = document.documentElement;
    const body = document.body;

    // Apply structural settings to body
    if (localStorage.getItem("compactMode") === "true") body.classList.add("compact-mode");
    if (localStorage.getItem("sidebarCollapsed") === "true") body.classList.add("sidebar-collapsed");
    if (localStorage.getItem("animationsEnabled") === "false") body.classList.add("disable-animations");
    
    // Apply layout mode
    if (localStorage.getItem("layoutMode") === "topbar") body.classList.add("topbar-mode");

    // Handle Light/Dark Mode Toggle
    const toggleBtn = document.getElementById("modeToggle");
    const logo = document.getElementById("logo");
    
    if (toggleBtn) {
        const updateToggleUI = () => {
            const isDark = html.classList.contains("dark-mode");
            toggleBtn.innerHTML = isDark ? '<i class="fa fa-sun"></i> <span>Light Mode</span>' : '<i class="fa fa-moon"></i> <span>Dark Mode</span>';
            if (logo) logo.src = isDark ? "/static/logo-light.svg" : "/static/logo-dark.svg";
        };

        updateToggleUI();

        toggleBtn.addEventListener("click", () => {
            html.classList.toggle("dark-mode");
            const isDark = html.classList.contains("dark-mode");
            localStorage.setItem("theme", isDark ? "dark" : "light");
            updateToggleUI();
        });
    }

    // Handle Layout Toggle
    const layoutToggleBtn = document.getElementById("layoutToggle");
    if (layoutToggleBtn) {
        const updateLayoutUI = () => {
            const isTopbar = body.classList.contains("topbar-mode");
            layoutToggleBtn.innerHTML = isTopbar ? '<i class="fa fa-bars"></i> <span>Sidebar Mode</span>' : '<i class="fa fa-window-maximize"></i> <span>Topbar Mode</span>';
        };

        updateLayoutUI();

        layoutToggleBtn.addEventListener("click", () => {
            body.classList.toggle("topbar-mode");
            const isTopbar = body.classList.contains("topbar-mode");
            localStorage.setItem("layoutMode", isTopbar ? "topbar" : "sidebar");
            updateLayoutUI();
        });
    }

    // Dynamic Footer Timestamp
    updateFooterTime();
});

function updateFooterTime() {
    const footerElem = document.getElementById("footer-timestamp");
    if (footerElem) {
        const now = new Date();
        footerElem.innerText = "Last Updated: " + now.toLocaleString();
    }
}

/**
 * Global navigation helper to avoid quote nesting issues in HTML attributes
 * @param {string} url 
 */
function navTo(url) {
    if (url) window.location.href = url;
}

