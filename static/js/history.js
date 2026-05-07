let historyData = [];
let pendingAction = null;

// ─── Fetch & Render ───────────────────────────────────────────────────────────

async function fetchHistory() {
    const listEl = document.getElementById("historyList");
    if (!listEl) return;
    try {
        const response = await cdssFetchJson("/api/history");
        if (response.status === "success") {
            historyData = response.data;
            renderHistory(historyData);
        } else {
            throw new Error(response.message);
        }
    } catch (error) {
        console.error("Error fetching history:", error);
        listEl.innerHTML =
            `<div class="empty-history"><i class="fa fa-triangle-exclamation"></i><p>Failed to load history: ${error.message}</p></div>`;
    }
}

function renderHistory(items) {
    const list = document.getElementById("historyList");
    const clearBtn = document.getElementById("clearBtn");
    if (!list) return;

    if (!items || items.length === 0) {
        list.innerHTML = `
            <div class="empty-history">
                <i class="fa fa-folder-open"></i>
                <p>No prescriptions found. Start a new diagnosis!</p>
                <button onclick="location.href='/'" class="reset-btn"
                    style="width:auto;padding:10px 20px;margin-top:20px;">
                    Go to Dashboard
                </button>
            </div>`;
        clearBtn.style.display = "none";
        return;
    }

    clearBtn.style.display = "flex";
    list.innerHTML = "";

    items.forEach((item, index) => {
        const div = document.createElement("div");
        div.className = "history-item";
        div.setAttribute("data-id", item.id);
        div.innerHTML = `
            <div class="history-info">
                <h4><i class="fa fa-file-medical"></i> ${item.predicted_disease}</h4>
                <p><i class="fa fa-calendar-day"></i> ${item.date} |
                   <i class="fa fa-chart-line"></i> Confidence: ${item.confidence}%</p>
            </div>
            <div class="history-actions">
                <button class="btn-icon btn-view" data-index="${index}" title="View &amp; Download">
                    <i class="fa fa-eye"></i>
                </button>
                <button class="btn-icon btn-delete" data-id="${item.id}" title="Delete">
                    <i class="fa fa-trash"></i>
                </button>
            </div>`;
        list.appendChild(div);
    });

    // Attach event listeners after DOM is built
    document.querySelectorAll(".btn-view").forEach(btn => {
        btn.onclick = () => viewPrescription(historyData[parseInt(btn.dataset.index)]);
    });

    document.querySelectorAll(".btn-delete").forEach(btn => {
        btn.onclick = () => {
            const id = btn.dataset.id;
            showConfirm(
                "Delete Prescription",
                "Are you sure you want to delete this prescription? This cannot be undone.",
                () => actualDelete(id)
            );
        };
    });
}

// ─── Confirm Modal ────────────────────────────────────────────────────────────

function showConfirm(title, message, action) {
    document.getElementById("confirmTitle").innerText = title;
    document.getElementById("confirmMessage").innerText = message;
    document.getElementById("confirmModal").style.display = "flex";
    // Store the callback — executed by the Yes button via executeConfirm()
    pendingAction = action;
}

function closeConfirmModal() {
    document.getElementById("confirmModal").style.display = "none";
    pendingAction = null;
}

// Called by the "Yes, Proceed" button in the HTML
async function executeConfirm() {
    if (typeof pendingAction !== "function") return;

    const yesBtn = document.getElementById("confirmYes");
    const originalLabel = yesBtn.innerHTML;
    yesBtn.disabled = true;
    yesBtn.innerHTML = '<i class="fa fa-spinner fa-spin"></i> Processing...';

    try {
        await pendingAction();
    } catch (err) {
        console.error("Action error:", err);
        showToast("Error: " + (err.message || "Something went wrong."), "error");
    } finally {
        yesBtn.disabled = false;
        yesBtn.innerHTML = originalLabel;
        closeConfirmModal();
    }
}

// ─── Delete single record ─────────────────────────────────────────────────────

async function actualDelete(id) {
    const response = await cdssFetchJson("/api/delete_prescription", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id: id })
    });

    if (response.status === "success") {
        // Animate the card out without a full page refetch
        const card = document.querySelector(`.history-item[data-id="${id}"]`);
        if (card) {
            card.style.transition = "opacity 0.3s ease, transform 0.3s ease, max-height 0.3s ease";
            card.style.opacity = "0";
            card.style.transform = "translateX(30px)";
            setTimeout(() => {
                card.remove();
                if (document.querySelectorAll(".history-item").length === 0) {
                    renderHistory([]);
                }
            }, 320);
        }
        showToast("Prescription deleted.", "success");
    } else {
        throw new Error(response.message || "Delete failed");
    }
}

// ─── Clear all history ────────────────────────────────────────────────────────

function clearAllHistory() {
    showConfirm(
        "Clear All History",
        "CRITICAL: This will permanently delete ALL saved prescriptions. This cannot be undone. Proceed?",
        async () => {
            const response = await cdssFetchJson("/api/clear_history", { method: "POST" });
            if (response.status === "success") {
                historyData = [];
                renderHistory([]);
                showToast("All prescriptions cleared.", "success");
            } else {
                throw new Error(response.message || "Failed to clear history");
            }
        }
    );
}

// ─── View / Download modal ────────────────────────────────────────────────────

function viewPrescription(item) {
    if (!item) return;

    document.getElementById("modalDiseaseHeader").innerText = item.predicted_disease;
    document.getElementById("modalDisease").innerText = item.predicted_disease;
    document.getElementById("modalMedicine").innerText = item.medicine || "-";
    document.getElementById("modalDosage").innerText = item.dosage || "-";
    document.getElementById("modalAdvice").innerText = item.prescription || "-";
    document.getElementById("modalInstructions").innerText = item.general_instructions || "-";
    document.getElementById("modalDate").innerText =
        "Date: " + (item.date ? new Date(item.date).toLocaleDateString() : "N/A");

    // Populate Patient Info
    document.getElementById("modalPatientName").innerText = item.patient_name || "Anonymous";
    document.getElementById("modalPatientId").innerText = item.patient_id || "N/A";
    document.getElementById("modalPatientDob").innerText = item.patient_dob || "N/A";
    document.getElementById("modalPatientWeight").innerText = item.patient_weight || "--";
    document.getElementById("modalPatientAllergies").innerText = item.patient_allergies || "None";

    const dlBtn = document.getElementById("modalDownloadBtn");
    dlBtn.onclick = () => {
        const originalContent = dlBtn.innerHTML;
        dlBtn.innerHTML = '<i class="fa fa-spinner fa-spin"></i> Generating PDF...';
        dlBtn.style.pointerEvents = "none";
        dlBtn.style.opacity = "0.7";

        try {
            window.location.href = `/api/download_prescription?id=${item.id}`;
            setTimeout(() => {
                dlBtn.innerHTML = '<i class="fa fa-check"></i> PDF Downloaded';
                dlBtn.style.background = "#10b981";
                dlBtn.style.opacity = "1";
                setTimeout(() => {
                    dlBtn.innerHTML = originalContent;
                    dlBtn.style.background = "";
                    dlBtn.style.pointerEvents = "all";
                }, 2000);
            }, 1500);
        } catch (err) {
            console.error("Download Error:", err);
            dlBtn.innerHTML = '<i class="fa fa-exclamation-triangle"></i> Error';
            dlBtn.style.background = "#ef4444";
            dlBtn.style.pointerEvents = "all";
        }
    };

    document.getElementById("viewModal").style.display = "flex";
}

function closeModal() {
    document.getElementById("viewModal").style.display = "none";
}

// ─── Toast notifications ──────────────────────────────────────────────────────

function showToast(message, type = "success") {
    let container = document.getElementById("toastContainer");
    if (!container) {
        container = document.createElement("div");
        container.id = "toastContainer";
        container.style.cssText = [
            "position:fixed", "bottom:24px", "right:24px",
            "display:flex", "flex-direction:column", "gap:10px",
            "z-index:9999", "pointer-events:none"
        ].join(";");
        document.body.appendChild(container);
    }

    const color = type === "success" ? "#10b981" : "#ef4444";
    const icon  = type === "success" ? "fa-circle-check" : "fa-circle-xmark";

    const toast = document.createElement("div");
    toast.style.cssText = [
        "background:var(--surface,#1e293b)",
        "color:var(--text,#f1f5f9)",
        `border-left:4px solid ${color}`,
        "border-radius:8px",
        "padding:12px 18px",
        "font-size:0.9rem",
        "display:flex",
        "align-items:center",
        "gap:10px",
        "box-shadow:0 4px 20px rgba(0,0,0,.4)",
        "opacity:0",
        "transform:translateX(20px)",
        "transition:opacity .3s ease,transform .3s ease",
        "pointer-events:auto",
        "min-width:260px"
    ].join(";");
    toast.innerHTML = `<i class="fa ${icon}" style="color:${color}"></i> ${message}`;
    container.appendChild(toast);

    requestAnimationFrame(() => {
        toast.style.opacity = "1";
        toast.style.transform = "translateX(0)";
    });

    setTimeout(() => {
        toast.style.opacity = "0";
        toast.style.transform = "translateX(20px)";
        setTimeout(() => toast.remove(), 320);
    }, 3500);
}

// ─── Close modals on outside click ───────────────────────────────────────────

window.onclick = function (event) {
    const viewModal    = document.getElementById("viewModal");
    const confirmModal = document.getElementById("confirmModal");
    if (event.target === viewModal)    closeModal();
    if (event.target === confirmModal) closeConfirmModal();
};

// ─── Init ─────────────────────────────────────────────────────────────────────
fetchHistory();
